"""Unity files for a character (the export of hat0.py, shared): .glb for glTFast, .fbx for a Humanoid avatar.
export(path, names, rig, FLAT, METAL, fbx=False)
The toon node materials do not travel through glTF / FBX, so for the export each slot gets a plain Principled material
with the same colour map (or flat colour from FLAT). The vertex colour `Col` (tint masks, outline width) is left out:
glTFast multiplies vertex colours into the colour. The .blend keeps everything."""
import os
import bpy


def colour_map(m):
    if not m.node_tree: return None
    for nd in m.node_tree.nodes:
        if nd.type == 'TEX_IMAGE' and nd.image and nd.label not in ('ilm', 'id') and nd.image.colorspace_settings.name != 'Non-Color' \
                and not any(nd.image.name.endswith(x) for x in ('_sdf', '_ring', '_ilm', '_id')):
            return nd.image
    return None


def unity_material(m, FLAT, METAL):
    name = m.name + '_pbr'
    u = bpy.data.materials.get(name)
    if u: return u
    u = bpy.data.materials.new(name)
    u.use_nodes = True
    u.use_backface_culling = True
    nt = u.node_tree
    bs = nt.nodes.get('Principled BSDF')
    img = colour_map(m)
    base = m.name.split('.')[0]
    if img is not None:
        tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
        nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
    else:
        c = FLAT.get(base, (.7, .7, .7))
        bs.inputs['Base Color'].default_value = (*c, 1)
    metal = base in METAL
    bs.inputs['Roughness'].default_value = .35 if metal or 'gem' in base else .85
    bs.inputs['Metallic'].default_value = .8 if metal else 0.0
    return u


def export(path, names, rg, FLAT, METAL=(), fbx=False):
    swapped, parents = [], []
    for n in names:
        o = bpy.data.objects[n]
        if o.type != 'MESH': continue
        if o.parent and not fbx:                             # skinned meshes at the root (glTF ignores their node transform)
            parents.append((o, o.parent)); mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        for sl in o.material_slots:
            swapped.append((sl, sl.material))
            sl.material = unity_material(sl.material, FLAT, METAL)
    bpy.ops.object.select_all(action='DESELECT')
    for n in names:
        o = bpy.data.objects[n]
        o.hide_viewport = False
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = rg
    if fbx:
        bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y',
                                 add_leaf_bones=False, bake_anim=False, path_mode='COPY', embed_textures=True, mesh_smooth_type='FACE',
                                 use_armature_deform_only=False, primary_bone_axis='Y', secondary_bone_axis='X')
    else:
        kw = dict(filepath=path, export_format='GLB', use_selection=True, export_skins=True, export_morph=True,
                  export_apply=False, export_yup=True, export_image_format='AUTO')
        props = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
        if 'export_vertex_color' in props: kw['export_vertex_color'] = 'NONE'
        kw = {k: v for k, v in kw.items() if k in props or k == 'filepath'}
        bpy.ops.export_scene.gltf(**kw)
    for sl, m in swapped: sl.material = m
    for o, p in parents: mw = o.matrix_world.copy(); o.parent = p; o.matrix_world = mw
    for m in [m for m in bpy.data.materials if m.name.endswith('_pbr')]: bpy.data.materials.remove(m)
    print(os.path.splitext(path)[1][1:], os.path.basename(path), os.path.getsize(path) // 1024, 'KB')
