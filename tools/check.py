"""Checks a plane's .tmd files before they go into the simulator: python check.py <source folder of the plane> [folder of stock aircraft]
FAIL lines most likely stop the plane from loading or leave something dead. HINT lines were never seen in a stock aircraft, which can still work."""
import collections, glob, math, os, re, sys
from concurrent.futures import ProcessPoolExecutor
import tmd

STOCK = r'C:\Program Files (x86)\Steam\steamapps\common\Aerofly FS 4 Flight Simulator\aircraft'
PHYSICS = 'DynamicObjects'
fails = 0
def fail(*a):
    global fails; fails += 1; print('FAIL', *a)

def links(objs, files):
    """brackets balance, names are unique, every reference exists; properties ending in ID point to physics objects, others stay in their own list"""
    for f in files:
        t = re.sub(r'//.*', '', open(f, encoding='utf-8-sig', errors='replace').read())
        if t.count('<') != t.count('>'): fail('brackets do not balance:', f)
    names = collections.defaultdict(collections.Counter)
    for o in objs:
        names[o['section']][o['name']] += 1
        if o['cls'] == 'magnetic_compass': names[o['section']][o['name'] + 'Card'] += 1      # Aerofly adds the body of the card itself
    for s, c in names.items():
        for n, k in c.items():
            if k > 1: fail('name used %d times in %s: %s' % (k, s, n))
    for o in objs:
        for p, target, q in tmd.refs(o):
            s = PHYSICS if p.endswith('ID') else o['section']
            if target not in names[s]: fail('%s.%s -> %s.%s: no such object in %s' % (o['name'], p, target, q, s))

def published(objs):
    """what graphics, sounds and click spots read by ID must be published, and its name must not end in Output (they would read 0 without any message)"""
    cls = {o['name']: o['cls'] for o in objs if o['section'] == PHYSICS}
    freed = {(t, q) for o in objs if o['cls'] == 'output_free' for _, t, q in tmd.refs(o)}
    for o in objs:
        for p, t, q in tmd.refs(o):
            c = cls.get(t)
            if c is None: continue
            if p.endswith('ID'):
                if t.endswith('Output'): fail('%s.%s -> %s: name ends in Output, reads 0' % (o['name'], p, t))
                if q == 'Output' and not (c.startswith(('output', 'input_', 'event_', 'needle')) or (t, q) in freed): print('HINT', '%s.%s -> %s (%s): not published by an output or output_free' % (o['name'], p, t, c))
            elif o['section'] == PHYSICS and q == 'Output' and c in ('output', 'output_free', 'input_button'): fail('%s.%s -> %s: an object of class %s cannot be read here' % (o['name'], p, t, c))

def scan_folder(d):
    """classes with their properties and types, and the outputs that are read of each class, in one aircraft folder"""
    objs = [o for f in sorted(glob.glob(d + '/*.tmd')) for o in tmd.read(f)]
    known = collections.defaultdict(lambda: collections.defaultdict(set)); cls = {}
    for o in objs:
        known[o['cls']]
        cls.setdefault((o['section'], o['name']), o['cls'])
        for depth, t, p, _ in o['props']:
            if depth == 16: known[o['cls']][p].add(t)
    outs = {(cls.get((PHYSICS if p.endswith('ID') else o['section'], t)), q) for o in objs for p, t, q in tmd.refs(o)}
    return {c: {p: set(t) for p, t in v.items()} for c, v in known.items()}, outs

def classes(objs, folder, stock):
    """every class, property and type should also occur in another aircraft"""
    own = os.path.basename(folder).lower()
    dirs = [d.rstrip('/\\') for q in (stock, os.path.dirname(folder)) for d in glob.glob(q + '/*/')]
    dirs = [d for d in dirs if os.path.basename(d).lower() != own]
    if not dirs: print('SKIPPED class check: no other aircraft in', stock); return
    known = {}; outs = set()
    with ProcessPoolExecutor(8) as ex:
        for k, u in ex.map(scan_folder, dirs):
            outs |= u
            for c, props in k.items():
                q = known.setdefault(c, {})
                for p, t in props.items(): q.setdefault(p, set()).update(t)
    said = set()
    def hint(*a):
        if a not in said: said.add(a); print('HINT', *a)
    for o in objs:
        c = o['cls']
        if c not in known: hint('class not in any stock aircraft:', c); continue
        for depth, t, p, _ in o['props']:
            if depth != 16: continue
            if p not in known[c]: hint('property not in any stock aircraft: %s.%s' % (c, p))
            elif t not in known[c][p]: hint('type of %s.%s is %s, in stock aircraft %s' % (c, p, t, sorted(known[c][p])))
    cls = {(o['section'], o['name']): o['cls'] for o in objs}
    for o in objs:
        for p, t, q in tmd.refs(o):
            c = cls.get((PHYSICS if p.endswith('ID') else o['section'], t))
            if c and (c, q) not in outs: hint('output not read in any stock aircraft: %s.%s' % (c, q))
    print('compared with', len(dirs), 'aircraft folders')

def states(objs, folder, plane):
    """start states name only objects that exist; sound files and mesh names exist"""
    have = {(o['cls'], o['name']): {p[2] for p in o['props']} for o in objs}
    for f in sorted(glob.glob('%s/%s_*.tmd' % (folder, plane))):
        for o in tmd.read(f):
            if (o['cls'], o['name']) not in have: fail(os.path.basename(f) + ': no object', o['cls'], o['name'])
    files = {f.lower() for f in os.listdir(folder)}; used = set()
    for o in objs:
        for _, _, p, v in o['props']:
            if p == 'SoundFile' and v and v.lower() not in files: fail('no sound file', v, 'for', o['name'])
            if p == 'GeometryList' and o['cls'] != 'graphics_human': used |= set(v.split())
    tgi = '%s/%s.tgi' % (folder, plane)
    if not os.path.exists(tgi): print('SKIPPED mesh names: no', tgi); return
    meshes = set(re.findall(r'\[name\]\s*\[(\w+)\]', open(tgi, encoding='utf-8', errors='replace').read()))
    for n in sorted(used - meshes): fail('mesh is not in the model:', n)

LIMIT = {0: 887., 1: 480.}      # turning and sliding joints: highest rates seen in aircraft that work
def joints(objs):
    """damping rate (Kd / mass or inertia that the joint moves) of joints that are not locked"""
    num = lambda s: [float(x) for x in s.split()]
    P = lambda o: {p: v for _, _, p, v in o['props']}
    B = {o['name']: P(o) for o in objs if o['cls'] == 'rigidbody'}; J = {o['name']: P(o) for o in objs if o['cls'] == 'multibody_joint'}
    kids = collections.defaultdict(list)
    for p in J.values(): kids[p.get('Body0')].append(p.get('Body1'))
    def below(b, seen=()): return [b] + [y for x in kids[b] if x not in seen for y in below(x, (*seen, b))]
    for n, p in J.items():
        try:
            a = num(p['X0']); k = math.hypot(*a); a = [x / k for x in a]; o = num(p['R0']); I = M = 0
            for b in below(p['Body1']):
                m = float(B[b]['Mass']); l = num(B[b]['InertiaLength']); d = [x - y for x, y in zip(num(B[b]['R0']), o)]; M += m
                I += m * (sum(x * x for x in d) - sum(x * y for x, y in zip(d, a)) ** 2) + m / 12 * sum(a[i] ** 2 * (sum(x * x for x in l) - l[i] ** 2) for i in range(3))
            t = int(p['Type']); rate = float(p['Kd']) / (M if t else I)
        except (KeyError, ValueError, ZeroDivisionError) as e: print('HINT joint', n, 'not calculated:', repr(e)); continue
        if t in LIMIT and rate > LIMIT[t] and p.get('InputLock') not in ('1.0', '1'): print('HINT joint %s: damping rate %.0f/s is above %.0f, the physics may become unstable' % (n, rate, LIMIT[t]))

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    folder = os.path.abspath(sys.argv[1]); plane = os.path.basename(folder); main = '%s/%s.tmd' % (folder, plane)
    if not os.path.exists(main): sys.exit('not found: ' + main)
    files = [f for f in (main, folder + '/controls.tmd') if os.path.exists(f)]
    objs = [o for f in files for o in tmd.read(f)]
    print(plane, dict(collections.Counter(o['section'] for o in objs)))
    links(objs, files); published(objs); states(objs, folder, plane); joints(objs); classes(objs, folder, sys.argv[2] if len(sys.argv) > 2 else STOCK)
    print('RESULT', 'FAIL %d' % fails if fails else 'PASS'); sys.exit(fails > 0)
