"""Live data of the running simulator, read only. Needs the bridge FinalCallATC_AF4_bridge.dll in Documents\\Aerofly FS 4\\external_dll.
python live.py show <seconds> [part of a name ...]       prints matching numbers once a second
python live.py record <file.jsonl.gz> <seconds>          writes five samples a second
python live.py read <file.jsonl.gz> [part of a name ...] prints a recording, one line a second"""
import ctypes, gzip, json, re, sys, time
DEFAULT = ('IndicatedAirspeed', 'VerticalSpeed', 'EngineRotationSpeed', 'Simulation.Time')
def once():
    """what the shared memory holds now; now and then only the beginning, while the bridge is writing"""
    k = ctypes.WinDLL('kernel32', use_last_error=True); k.OpenFileMappingW.restype = k.MapViewOfFile.restype = ctypes.c_void_p
    k.MapViewOfFile.argtypes = [ctypes.c_void_p] + [ctypes.c_uint32] * 3 + [ctypes.c_size_t]; k.UnmapViewOfFile.argtypes = k.CloseHandle.argtypes = [ctypes.c_void_p]
    h = k.OpenFileMappingW(4, False, 'Local\\AeroflyFS4Data')
    if not h: return None
    p = k.MapViewOfFile(h, 4, 0, 0, 0); s = ctypes.string_at(p).decode('latin1') if p else None
    if p: k.UnmapViewOfFile(p)
    k.CloseHandle(h); return s
def raw():
    """complete JSON text of the simulator, or None when it does not run, no flight is loaded or the bridge is missing"""
    for _ in range(10):
        s = once()
        if not s: return None
        try: json.loads(s); return s
        except ValueError: time.sleep(.002)
def values(s, parts=()):
    """numbers whose name contains one of the parts (all without parts); a name that occurs more than once keeps its last value"""
    return {n: float(v) for n, v in re.findall(r'"([^"]+)":(-?[\d.]+(?:[eE][+-]?\d+)?)', s or '') if not parts or any(p in n for p in parts)}
line = lambda s, parts: '  '.join('%s=%.5g' % (n.replace('Aircraft.', ''), v) for n, v in values(s, parts or DEFAULT).items())
def show(seconds, *parts):
    for _ in range(int(seconds)): print(line(raw(), parts) or 'no data: simulator closed, no flight loaded or bridge missing', flush=True); time.sleep(1)
def record(fn, seconds):
    t0 = time.time(); n = 0; old = None
    with gzip.open(fn, 'wt', encoding='utf-8') as f:
        while time.time() - t0 < float(seconds):
            s = raw()
            if s and s != old: f.write(json.dumps(dict(t=round(time.time() - t0, 2), raw=s)) + '\n'); n += 1
            old = s; time.sleep(.2)
    print(n, 'samples in', fn)
def recording(fn):
    """list of (seconds, text); a file cut off in the middle is read as far as it goes"""
    out = []
    try:
        with gzip.open(fn, 'rt', encoding='utf-8') as f:
            for l in f: q = json.loads(l); out.append((q['t'], q['raw']))
    except (EOFError, ValueError): pass
    return out
def read(fn, *parts):
    last = -1
    for t, s in recording(fn):
        if t >= last + 1: print('%7.1f' % t, line(s, parts)); last = t
if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] not in ('show', 'record', 'read'): sys.exit(__doc__)
    dict(show=show, record=record, read=read)[sys.argv[1]](*sys.argv[2:])
