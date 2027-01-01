"""char3.blend = one rig + head3 set (head3.blend) + outfit and hat (fit0.blend) + the animations (anim.py).
Re-run after any of the two sources changed:  python assemble.py  [--fbx DIR]
The rig is the one of fit0.blend (rig.chains + the fit0 / hat1 chains); head3 weights are checked against it."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy

HEAD = ['head3', 'eyes3', 'brows3', 'beard3', 'hair3', 'hair3_hat']
PIECES = [f'{n}_{l}' for l in 'hl' for n in HEAD + ['fit0', 'hat1']]
OUT_BLEND = HERE + '/char3.blend'


def bone_table(rg):
    return {b.name: np.array(b.matrix_local) for b in rg.data.bones}


def assemble(fit=HERE + '/fit0.blend', head=HERE + '/head3.blend', adopt=()):
    """adopt: bone name prefixes whose rest place is taken from the head's rig (a head with its own hair / beard chains)."""
    bpy.ops.wm.open_mainfile(filepath=fit)
    rg = bpy.data.objects['rig']
    mine = bone_table(rg)
    with bpy.data.libraries.load(head, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in PIECES]
    head = [o for o in dst.objects if o]
    bad = set()
    head_rig = None
    for o in head:
        bpy.context.scene.collection.objects.link(o)
        other = o.parent if o.parent and o.parent.type == 'ARMATURE' else next((m.object for m in o.modifiers if m.type == 'ARMATURE'), None)
        if other and other != rg:                                        # every bone the piece uses must sit where ours does
            head_rig = other
            theirs = bone_table(other)
            used = {o.vertex_groups[g.group].name for v in o.data.vertices for g in v.groups if g.weight > 1e-3}
            bad |= {b for b in used if b not in mine or np.abs(mine[b] - theirs[b]).max() > 1e-3}
        o.parent = rg
        o.matrix_parent_inverse.identity()
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = rg
    take = sorted(b for b in bad if b.startswith(tuple(adopt)) and b in mine) if adopt else []
    if take:
        other = next(m.object for o in head for m in o.modifiers if m.type == 'ARMATURE' and m.object != rg) if any(
            m.type == 'ARMATURE' and m.object != rg for o in head for m in o.modifiers) else None
        src = {b.name: (b.head_local.copy(), b.tail_local.copy(), b.z_axis.copy()) for b in head_rig.data.bones}
        bpy.context.view_layer.objects.active = rg
        bpy.ops.object.mode_set(mode='EDIT')
        for b in take:
            eb = rg.data.edit_bones[b]
            h, t, z = src[b]
            eb.head, eb.tail = h, t
            eb.align_roll(z)
        bpy.ops.object.mode_set(mode='OBJECT')
        print('adopted from the head rig:', take)
        bad -= set(take)
    assert not bad, f'head3 weights use bones that differ from the assembled rig: {sorted(bad)}'
    for o in list(bpy.data.objects):
        if o != rg and o.name not in PIECES: bpy.data.objects.remove(o)
    # appended copies of shared data -> the originals. A second ToonG group is never lit by the previews (hair in shadow tone).
    for coll in (bpy.data.node_groups, bpy.data.materials, bpy.data.images):
        for x in list(coll):
            stem, _, num = x.name.rpartition('.')
            if num.isdigit() and coll.get(stem) and (coll is not bpy.data.images or tuple(coll[stem].size) == tuple(x.size)):
                x.user_remap(coll[stem]); coll.remove(x)
    bpy.data.orphans_purge(do_recursive=True)
    missing = [n for n in PIECES if n not in bpy.data.objects]
    for n in PIECES:
        o = bpy.data.objects.get(n)
        if not o: continue
        hide = n.endswith('_l') or n == 'hair3_h'
        o.hide_viewport = o.hide_render = hide
        if o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks[1:]: k.value = 0
    for i in bpy.data.images:
        if i.source in ('FILE', 'GENERATED') and not i.packed_file and i.users: i.pack()
    bpy.context.scene.render.fps = 30
    bpy.context.preferences.filepaths.save_version = 0
    print('assembled: bones', len(rg.data.bones), 'objects', len(bpy.data.objects), 'missing', missing,
          'images', sorted(f'{i.name}@{i.size[0]}' for i in bpy.data.images if i.users))
    return rg


def tuck(rg):
    """Hair and beard lie on the shoulders: press the mantle down under them (rest pose), so locks are not cut by the cloth.
    Changes only outfit vertices, at most 3.5 cm, never closer than 6 mm to the body; layers move together."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import body
    B = body.Body(elder=True)
    man = B.object(rg)
    body_tree = BVHTree.FromPolygons([tuple(v.co) for v in man.data.vertices], [list(p.vertices) for p in man.data.polygons])
    bpy.data.objects.remove(man)
    for lod in 'hl':
        V, F, n = [], [], 0
        for name in (f'hair3_{lod}', f'hair3_hat_{lod}', f'beard3_{lod}'):
            me = bpy.data.objects[name].data
            V += [tuple(v.co) for v in me.vertices]
            F += [[i + n for i in p.vertices] for p in me.polygons]
            n += len(me.vertices)
        hair = BVHTree.FromPolygons(V, F)
        o = bpy.data.objects[f'fit0_{lod}']
        me = o.data
        tags = o['tags'].split(',')
        tag = np.zeros(len(me.vertices), int); me.attributes['tag'].data.foreach_get('value', tag)
        P = np.array([v.co for v in me.vertices])
        cloth = np.isin(tag, [tags.index('mantle')]) & (P[:, 2] > 1.14)
        axis = np.stack([0 * P[:, 0], 0 * P[:, 0] + .004, np.minimum(P[:, 2], 1.36) - .02], 1)
        out = P - axis
        out /= np.linalg.norm(out, axis=1, keepdims=True)
        need = np.zeros(len(P))
        for i in np.nonzero(cloth)[0]:
            hit = hair.ray_cast(Vector(P[i] + out[i] * .006), Vector(-out[i]), .048)
            if hit[0] is not None:
                need[i] = min(.035, hit[3] - .006 + .004)
        # spread over neighbours (all layers close by), so the dent is soft
        near = [np.nonzero(cloth & (np.linalg.norm(P - P[i], axis=1) < .045))[0] if cloth[i] else None for i in range(len(P))]
        d = np.zeros(len(P))
        for i in np.nonzero(cloth)[0]:
            j = near[i]
            d[i] = (need[j] * (1 - .45 * np.linalg.norm(P[j] - P[i], axis=1) / .045)).max()
        moved = 0
        for i in np.nonzero(d > .001)[0]:
            room = body_tree.find_nearest(Vector(P[i]))[3]
            step = min(d[i], max(0.0, (room if room is not None else .05) - .006))
            me.vertices[i].co = Vector(P[i] - out[i] * step)
            moved += step > .001
        me.update()
        print(f'tuck fit0_{lod}: {moved} mantle vertices pressed under hair / beard, max {1000 * d.max():.0f} mm')


def save():
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    print('char3.blend', os.path.getsize(OUT_BLEND) // 1024, 'KB')


def export(path, names, anim):
    bpy.ops.wm.open_mainfile(filepath=OUT_BLEND)
    bpy.ops.object.select_all(action='DESELECT')
    want = {}
    for n in ['rig'] + names:
        o = bpy.data.objects[n]; o.hide_viewport = False; o.hide_set(False); o.select_set(True)
        if o.type == 'MESH':
            o.data.calc_loop_triangles(); want[n] = len(o.data.loop_triangles)
    rg = bpy.data.objects['rig']
    if anim:                                             # the exporter only takes actions of an animated object
        ad = rg.animation_data or rg.animation_data_create()
        ad.action = bpy.data.actions['idle']
        ad.action_slot = ad.action.slots[0]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, add_leaf_bones=False, colors_type='LINEAR', object_types={'ARMATURE', 'MESH'},
                             bake_anim=anim, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, bake_anim_simplify_factor=0.0)
    return len(rg.data.bones), want


def fbx_test(folder):
    """char3_h / _l .fbx (rig + pieces) and char3_anim.fbx (rig + actions); each re-imported and compared."""
    for tag, names, anim in (('h', [n for n in PIECES if n.endswith('_h')], False), ('l', [n for n in PIECES if n.endswith('_l')], False), ('anim', [], True)):
        f = f'{folder}/char3_{tag}.fbx'
        nb, want = export(f, names, anim)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=f)
        probs, got = [], {}
        for o in bpy.data.objects:
            if max(abs(v - 1) for v in o.matrix_world.to_scale()) > 1e-3: probs.append(o.name + ' scaled')
            if o.type == 'ARMATURE' and len(o.data.bones) != nb: probs.append(f'bones {len(o.data.bones)} != {nb}')
            if o.type == 'MESH':
                o.data.calc_loop_triangles(); got[o.name] = len(o.data.loop_triangles)
                W = [[g.weight for g in v.groups if g.weight > 1e-4] for v in o.data.vertices]
                if max(map(len, W)) > 4 or min(sum(w) for w in W) < .99: probs.append(o.name + ' weights')
        if got != want: probs.append(f'tris {got} != {want}')
        acts = sorted({a.name.split('|')[-1] for a in bpy.data.actions})
        print(f'fbx {tag}: {os.path.getsize(f) // 1024} KB, {len(got)} meshes, {sum(got.values())} tris, bones {nb}, actions {len(acts)} {acts}, problems {probs or "none"}')


if __name__ == '__main__':
    t0 = time.time()
    rg = assemble()
    tuck(rg)
    if os.path.exists(HERE + '/anim.py'):
        import anim, emotes
        anim.bake(rg)
        emotes.bake(rg)
    save()
    if '--fbx' in sys.argv: fbx_test(sys.argv[sys.argv.index('--fbx') + 1])
    print('done', round(time.time() - t0), 's')
