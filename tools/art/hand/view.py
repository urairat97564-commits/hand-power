import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, time; from spec import *; from sculpt import *; from cage import *; from rig import *; import parts, look
c = int(sys.argv[1]); hi = int(sys.argv[2]); bpy.ops.wm.read_factory_settings(use_empty=True); h = Hand(c); t = time.time(); ck = f'o/cache{c}{hi}.npz'
from mathutils.bvhtree import BVHTree
if not os.path.exists(ck) or max(os.path.getmtime(f) for f in ('spec.py', 'sculpt.py', 'cage.py')) > os.path.getmtime(ck):
    s = sculpt(h); o, T = cage(h, s, parts.HEM.get(c)); q, N, C = fit(h, o, T, s, hi); np.savez(ck, SP=co(s), SF=np.array([tuple(p.vertices) for p in s.data.polygons if len(p.vertices) == 4]), P=co(q), F=np.array([tuple(p.vertices) for p in q.data.polygons]), N=N, C=C); bpy.ops.wm.read_factory_settings(use_empty=True)
Z = np.load(ck); T = BVHTree.FromPolygons([tuple(p) for p in Z['SP']], [tuple(map(int, f)) for f in Z['SF']]); q = obj('q', Z['P'], Z['F']); N, C = Z['N'], Z['C']; S = parts.build(h, q, T, N, C, hi); print('ch', c, 'hi', hi, 'verts', sum(len(L['P']) for L in S.L), 'tris', sum(len(f) - 2 for L in S.L for f in L['F']), 't', round(time.time() - t, 1))
q.hide_render = True; look.setup(330, 400, 8)
for nm in sys.argv[3:]:
    m = parts.mesh('m', S, h, [skin(h, L['P'], L['N'], L['I'], L['w'], POSE[nm], L.get('mush')) for L in S.L]); look.clay(m, attr='col')
    for i, d in enumerate([(-.15, .05, 1), (-1, .25, .45), (.35, .15, -1)]): look.shot(f'{os.getcwd()}/o/k{c}_{nm}{i}.png', d, at=(-.6, 7. if nm != 'fist' else 4.5, .8), size=21 if nm != 'fist' else 17)
    m.hide_render = True
