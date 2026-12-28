# sanity checks of rig / weights: hinge directions, joint positions, weight limits, pose penetration, FBX export
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy
from mathutils import Quaternion
import rig, body
bpy.ops.wm.read_factory_settings(use_empty=True)
rg = rig.build(); J = rig.joints()
print('elbow', J['LowerArm'].round(4), 'wrist', J['Hand'].round(4))
for n, child, want in (('LowerArm_L', 'Hand_L', -1), ('LowerArm_R', 'Hand_R', -1), ('LowerLeg_L', 'Foot_L', 1), ('UpperLeg_R', 'LowerLeg_R', 1)):
    rig.pose('apose', rg); h0 = rg.pose.bones[child].head.copy()
    rg.pose.bones[n].rotation_quaternion = Quaternion((1, 0, 0), .5); bpy.context.view_layer.update()
    dy = rg.pose.bones[child].head.y - h0.y
    print(n, '+X moves child', 'front' if dy < 0 else 'back', 'ok' if dy * want > 0 else 'WRONG')
B = body.Body(); names = B.bone_names(); W = B.mesh_weights()
print('weights max n', (W > 0).sum(1).max(), 'sum', W.sum(1).min().round(4), W.sum(1).max().round(4), 'tris', len(B.F))
o = B.object(rg)
arm = sum(W[:, names.index(f'{b}_{s}')] for b in ('LowerArm', 'LowerArmTwist', 'Hand') for s in 'LR') > .9
for p in rig.ALL_POSES:
    rig.pose(p, rg)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); V = np.array([v.co for v in e.data.vertices])
    d = B.group_sdf(V[arm], 'torso', cull=False)
    ok = max(np.linalg.norm(np.array(rg.pose.bones[f'Hand_{s}'].head) - np.array(rg.pose.bones[f'LowerArm_{s}'].head)) - rig.FORE for s in 'LR')
    print(f'{p:9s} forearm into torso {max(0, -d.min()) * 1000:.0f} mm  bone len err {ok:.1e}', 'hand L', np.array(rg.pose.bones['Hand_L'].head).round(2))
rig.pose('apose', rg)
bpy.ops.export_scene.fbx(filepath='/tmp/claude-0/s/679342124998/scratchpad/o/chars/head/t.fbx', add_leaf_bones=False, object_types={'ARMATURE', 'MESH'})
print('fbx ok')
