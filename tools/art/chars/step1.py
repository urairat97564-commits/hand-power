# Step 1 picture: mannequin with bones in the A-pose and the 7 arm poses; also saves chars/base.blend
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy
import rig, body, toon
OUT = os.environ.get('O', '.') + '/chars/head'
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
toon.setup(samples=int(os.environ.get('SPP', 8)))
rg = rig.build()
B = body.Body(elder=True)
o = B.object(rg)
o.data.materials.append(toon.material('mannequin', 'skin', color=(.55, .36, .27)))
toon.outline(o)
print('bones', len(rg.data.bones), 'body tris', len(B.F), round(time.time() - t0, 1), 's')
core = [n for n in rig.order(rg) if not any(k in n for k in ('Skirt', 'Cape', 'Hair', 'Beard', 'Hat', 'Sleeve'))]
top = [toon.shot_bones(rg, a, 0, (0, 0, 1.04), 2.16, w, 900) for a, w in ((0, 600), (35, 520), (90, 420), (180, 600))]
toon.sheet(top, 4, OUT + '/step1_apose.png', ['A front', '3/4', 'left side', 'back'])
rows, lab = [], []
for az, el in ((0, 4), (60, 12)):
    for n in rig.TEST_POSES:
        rig.pose(n, rg)
        rows.append(toon.shot_bones(rg, az, el, (0, -.03, 1.38), 1.75, 330, 500, names=core))
        lab.append(n if az == 0 else n + ' 60deg')
rig.pose('apose', rg)
toon.sheet(rows, 7, OUT + '/step1_poses.png', lab)
bpy.ops.wm.save_as_mainfile(filepath=HERE + '/base.blend', compress=True)
print('done', round(time.time() - t0, 1), 's')
