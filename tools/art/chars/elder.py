"""The "Elderly Witch" of the design sheet of four = character 3, version 2 (head3_v2.blend: waist-long hair, long beard;
fit0_v2.blend: slim robe, hat v2), put together as assemble.py does (tuck, actions, emotes), then the Unity files and pictures.
python build_head.py 5 save ; python elder.py [OUT_DIR]   (builds fit0_witch.blend: outfit v2, longer and fuller)
Writes OUT_DIR/elderly_witch.blend, .glb, _phone.glb, .fbx (meshes, Humanoid), _anim.fbx (the actions), .png, _phone.png."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.abspath(sys.argv[1]) if sys.argv[1:] else HERE
NAME = 'elderly_witch'
import numpy as np, bpy
import assemble, toon, unity

# the sheet's robe: longer (cream petals and blue panels nearly to the floor) and fuller at the hem than version 2
if os.environ.get('FIT', '1') == '1':
    import subprocess                                    # its own process: the toon tools keep per-file images
    subprocess.run([sys.executable, '-c', f"import sys; sys.path.insert(0, {HERE!r}); import fit0v2; fit0v2.LONG, fit0v2.ROBE_R = "
                    f"{float(os.environ.get('LONG', .14))}, {float(os.environ.get('ROBE_R', .42))}; fit0v2.main({HERE!r} + '/fit0_witch.blend')"],
                   check=True, cwd=HERE, stdout=subprocess.DEVNULL)
rg = assemble.assemble(fit=HERE + '/fit0_witch.blend', head=HERE + '/head3_witch.blend', adopt=('Hair', 'Beard'))
assemble.tuck(rg)
if os.environ.get('ANIM', '1') == '1':
    import anim, emotes
    anim.bake(rg)
    emotes.bake(rg)
os.makedirs(OUT, exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{NAME}.blend', compress=True, copy=True)

PC = ['rig', 'head3_h', 'eyes3_h', 'brows3_h', 'beard3_h', 'hair3_hat_h', 'fit0_h', 'hat1_h']
PHONE = ['rig', 'head3_l', 'eyes3_l', 'brows3_l', 'beard3_l', 'hair3_hat_l', 'fit0_l', 'hat1_l']
FLAT = dict(gold=(.83, .50, .11), gem=(.04, .50, .95))
METAL = ('gold',)
ad = rg.animation_data
if ad: ad.action = None
for p in rg.pose.bones: p.matrix_basis.identity()
unity.export(f'{OUT}/{NAME}.glb', PC, rg, FLAT, METAL)
unity.export(f'{OUT}/{NAME}_phone.glb', PHONE, rg, FLAT, METAL)
unity.export(f'{OUT}/{NAME}.fbx', PC, rg, FLAT, METAL, fbx=True)
if bpy.data.actions:                                     # the actions, on the rig alone (as assemble.py's char3_anim.fbx)
    bpy.ops.object.select_all(action='DESELECT'); rg.select_set(True); bpy.context.view_layer.objects.active = rg
    ad = rg.animation_data or rg.animation_data_create()
    ad.action = bpy.data.actions.get('idle') or bpy.data.actions[0]
    if hasattr(ad, 'action_slot') and ad.action.slots: ad.action_slot = ad.action.slots[0]
    bpy.ops.export_scene.fbx(filepath=f'{OUT}/{NAME}_anim.fbx', use_selection=True, add_leaf_bones=False, object_types={'ARMATURE'},
                             bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, bake_anim_simplify_factor=0.0)
    ad.action = None
    for p in rg.pose.bones: p.matrix_basis.identity()
    print('anim fbx', len(bpy.data.actions), 'actions')
for nm, names in (('PC', PC), ('phone', PHONE)):
    tri = {n: sum(len(p.vertices) - 2 for p in bpy.data.objects[n].data.polygons) for n in names if n != 'rig'}
    print('tris %s: %d  %s' % (nm, sum(tri.values()), tri))

# ---------- pictures ----------
toon.setup(samples=int(os.environ.get('SPP', 9)))
bpy.context.scene.frame_set(0)
SHOW = PC[1:]
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    o.hide_render = o.name not in SHOW
    o.hide_viewport = False
    if o.name in SHOW and not o.name.startswith('eyes'):
        toon.outline(o, .8 if o.name.startswith('head') else 1.0)
V = np.array([bpy.data.objects['hat1_h'].matrix_world @ v.co for v in bpy.data.objects['hat1_h'].data.vertices])
top = V[:, 2].max() + .03
mid = top / 2
shots = [toon.shot(a, 0, (0, .01, mid), top * 1.04, 600, 800) for a in (0, 90, 180, 30)]
shots.append(toon.shot(8, 0, (0, -.03, 1.60), .40, 600, 800))
toon.sheet(shots, 5, f'{OUT}/{NAME}.png', ['front', 'side', 'back', '3/4', 'face'])
for o in [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.endswith('.line')]:
    o.hide_render = o.name not in PHONE
    if o.name in PHONE and not o.name.startswith('eyes') and o.name + '.line' not in bpy.data.objects:
        toon.outline(o, .8 if o.name.startswith('head') else 1.0)
for o in bpy.data.objects:
    if o.name.endswith('.line'): o.hide_render = o.name[:-5] not in PHONE
shots = [toon.shot(a, 0, (0, .01, mid), top * 1.04, 600, 800) for a in (0, 90, 180)]
toon.sheet(shots, 3, f'{OUT}/{NAME}_phone.png', ['phone: front', 'side', 'back'])
print('picture', f'{OUT}/{NAME}.png')
