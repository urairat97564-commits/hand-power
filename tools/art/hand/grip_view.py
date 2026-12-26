# มือกำไม้คฑา: t8.py c · ไม้ = แท่งตามแกน x ที่ (y 8.8, z 2.8) ซม. เหมือนในเกม + บอกว่าไม้จมเนื้อเท่าไร
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; from spec import *; from sculpt import *; from rig import *; import parts, look
from mathutils.bvhtree import BVHTree
c = int(sys.argv[1]); import json; G = json.load(open('grip.json'))[c]; R = G['R']; POSE['grip'] = (G['f'], 1.5)
bpy.ops.wm.read_factory_settings(use_empty=True); h = Hand(c); Z = np.load(f'o/cache{c}1.npz'); T = BVHTree.FromPolygons([tuple(p) for p in Z['SP']], [tuple(map(int, f)) for f in Z['SF']]); q = obj('q', Z['P'], Z['F']); S = parts.build(h, q, T, Z['N'], Z['C'], 1); q.hide_render = True; look.setup(420, 420, 8)
O = [skin(h, L['P'], L['N'], L['I'], L['w'], POSE['grip'], L.get('mush')) for L in S.L]; m = parts.mesh('m', S, h, O); look.clay(m, attr='col')
P = np.concatenate([np.asarray(o[0] if isinstance(o, tuple) else o) for o in O]); r = np.hypot(P[:, 1] - G['y'], P[:, 2] - G['z']); print('เข้าใกล้แกนสุด', r.min().round(2), 'จุดในไม้', int((r < R).sum()), 'จาก', len(P))
bpy.ops.mesh.primitive_cylinder_add(radius=R, depth=26, location=(0, G['y'], G['z']), rotation=(0, math.pi / 2, 0)); s = bpy.context.object; look.clay(s, (.45, .25, .1))
for i, d in enumerate([(-1, .15, .5), (-.4, .2, 1), (.9, .1, .5), (0, .2, -1)]): look.shot(f'{os.getcwd()}/o/s{c}_{i}.png', d, at=(0, 7, 1.5), size=20)
