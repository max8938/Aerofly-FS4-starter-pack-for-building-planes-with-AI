"""Finds two faults that Blender does not show but Aerofly does:
  UV    triangles whose texture coordinates collapse to a point or line (black speckles in Aerofly)
  BACK  faces that are seen from behind from a seat (not drawn in Aerofly: holes)
blender -b plane.blend --python check_model.py -- [x,y,z of an eye ...]      eyes in metres, X forward, Y left, Z up; objects with Glass, Lens or Disk in the name are looked through"""
import bpy, math, sys
from collections import Counter
from mathutils import Vector
eyes = [tuple(map(float, a.split(','))) for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])]
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    me = o.data
    if not me.uv_layers: print('UV    %-28s has no texture coordinates' % o.name); continue
    me.calc_loop_triangles(); uv = me.uv_layers.active.data; bad = 0
    for t in me.loop_triangles:
        a, b, c = (uv[i].uv for i in t.loops); p, q = b - a, c - a; m = max(p.length_squared, q.length_squared)
        bad += m < 1e-10 or abs(p.x * q.y - p.y * q.x) < m * 2e-3
    if bad: print('UV    %-28s %d of %d triangles collapsed' % (o.name, bad, len(me.loop_triangles)))
for o in bpy.data.objects:
    if any(k in o.name for k in ('Glass', 'Lens', 'Disk')): o.hide_viewport = True
bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get(); n = 720 * 250
for e in eyes:
    c = Counter(); at = {}; E = Vector(e)
    for i in range(720):
        for j in range(-110, 140):
            a, h = math.radians(i * .5), math.radians(j * .5); d = Vector((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))
            hit, p, normal, _, ob, _ = bpy.context.scene.ray_cast(dep, E, d)
            if hit and normal.dot(d) > .02: c[ob.name] += 1; at.setdefault(ob.name, '(%.3f %.3f %.3f)' % tuple(p))
    print('BACK  from', e, '%.3f %% of the view' % (100 * sum(c.values()) / n)); [print('      %-28s %d rays, first at %s' % (k, v, at[k])) for k, v in c.most_common(8)]
print('CHECKED', len(bpy.data.objects), 'objects,', len(eyes), 'eyes')
