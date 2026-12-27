#!/usr/bin/env python3
"""pack.py <blend> <name> <outdir>          -> meshes, clips, textures
   pack.py --clips <blend> <name> [outdir]  -> <name>_a.bin only
Run with bpy's python, -I. The .blend is loaded with use_scripts=False. Format: FORMAT.md"""
import sys, os, json, struct, io
import numpy as np, bpy
from mathutils import Matrix

RATE = 30          # clip time unit (ticks per second); keys are kept every 2nd tick (15 fps) ...
TOL = .012         # ... and in between wherever 15 fps would move a vertex more than this (metres)
# game = C * blender: game x = Blender Y, game y (up) = Blender Z, game z = Blender X  (a rotation, det +1)
C = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float)
C4 = np.eye(4); C4[:3, :3] = C
DRAGON_SD = ['f_up', 'f_low', 'f_meta', 'f_foot', 'f_toe', 'h_up', 'h_low', 'h_meta', 'h_foot', 'h_toe', 'w_hum', 'w_fore'] + [f'w_fin{f}_{j}' for f in range(5) for j in range(4)]
DRAGON = [f'spine{i:02d}' for i in range(24)] + ['head', 'jaw'] + [f'{n}.{s}' for s in 'RL' for n in DRAGON_SD]

class Sections:
    def __init__(s): s.b = bytearray()
    def put(s, data):
        o = len(s.b); s.b += data; s.b += b'\0' * (-len(s.b) % 4); return o
    def write(s, path, head):
        j = json.dumps(head, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
        open(path, 'wb').write(b'GRD1' + struct.pack('<I', len(j)) + j + s.b)

def load(path):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path), use_scripts=False)
    S = bpy.context.scene
    rigs = [o for o in S.objects if o.type == 'ARMATURE']; assert len(rigs) == 1, 'expected one armature'
    return S, rigs[0]

def bone_order(rig):
    names = [b.name for b in rig.data.bones]
    if set(names) == set(DRAGON): names = DRAGON
    par = [names.index(rig.data.bones[n].parent.name) if rig.data.bones[n].parent else -1 for n in names]
    assert all(p < i for i, p in enumerate(par)), 'parent must come before child'
    assert len(names) <= 256
    return names, par

def mat4(m): return np.array(m, float)

def rest_globals(rig, names):
    W = mat4(rig.matrix_world)
    return np.array([C4 @ W @ mat4(rig.data.bones[n].matrix_local) for n in names])

def set_action(rig, act):
    for p in rig.pose.bones: p.matrix_basis = Matrix.Identity(4)
    ad = rig.animation_data or rig.animation_data_create()
    ad.action = act
    if act.slots: ad.action_slot = act.slots[0]

def goto(S, f):
    i = int(np.floor(f + 1e-6)); S.frame_set(i, subframe=max(0.0, min(f - i, .999999)))

def pose_globals(rig, names):
    W = mat4(rig.matrix_world)
    return np.array([C4 @ W @ mat4(rig.pose.bones[n].matrix) for n in names])

def quat(R):
    q = Matrix(R.tolist()).to_quaternion(); return np.array([q.x, q.y, q.z, q.w])

def bone_boxes(objs, names, rest):
    """8 corners of the rest box of the vertices each bone moves: the error of a skin matrix over the box is largest at a corner"""
    lo = np.full((len(names), 3), np.inf); hi = -lo
    for o in objs:
        W = mat4(o.matrix_world); gi = {g.index: names.index(g.name) for g in o.vertex_groups if g.name in names}
        for v in o.data.vertices:
            p = C @ (W[:3, :3] @ np.array(v.co) + W[:3, 3])
            for g in v.groups:
                if g.group in gi and g.weight > .002: b = gi[g.group]; lo[b] = np.minimum(lo[b], p); hi[b] = np.maximum(hi[b], p)
    used = np.isfinite(lo[:, 0])
    box = np.array([[[(lo if k >> a & 1 == 0 else hi)[b, a] for a in range(3)] + [1] for k in range(8)] for b in np.where(used)[0]])
    return np.where(used)[0], box

def fk(q, t, par):
    q = q / np.linalg.norm(q, axis=1, keepdims=True); x, y, z, w = q.T
    L = np.tile(np.eye(4), (len(q), 1, 1)); L[:, :3, 3] = t
    L[:, :3, :3] = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]).transpose(2, 0, 1)
    for i, p in enumerate(par):
        if p >= 0: L[i] = L[p] @ L[i]
    return L

def pack_clips(S, rig, names, par, path):
    rest = rest_globals(rig, names)
    local = lambda G: np.array([np.linalg.solve(G[par[i]], G[i]) if par[i] >= 0 else G[i] for i in range(len(names))])
    L0 = local(rest); nb = len(names); sec = Sections(); clips = []; worst_scale = 0
    meshes = [o for o in S.objects if o.type == 'MESH']
    used, box = bone_boxes(meshes, names, rest); inv = np.linalg.inv(rest)
    src = S.render.fps / S.render.fps_base
    for act in sorted(bpy.data.actions, key=lambda a: a.name):
        set_action(rig, act); a, b = act.frame_range; sec_len = (b - a) / src
        n = max(2, int(round(sec_len * RATE)) + 1); L = []; G = []
        for k in range(n):
            goto(S, a + (b - a) * k / (n - 1)); g = pose_globals(rig, names); G.append(g); L.append(local(g))
        L = np.array(L); G = np.array(G)
        sc = np.linalg.norm(L[:, :, :3, :3], axis=2); worst_scale = max(worst_scale, np.abs(sc - 1).max())
        q = np.array([[quat(L[f, i, :3, :3]) for i in range(nb)] for f in range(n)])
        for f in range(1, n): q[f] *= np.where((q[f] * q[f - 1]).sum(1) < 0, -1, 1)[:, None]
        t = L[:, :, :3, 3].copy()
        loop = bool(np.abs(G[0, :, :3, 3] - G[-1, :, :3, 3]).max() < .002 and np.abs(G[0, :, :3, :3] - G[-1, :, :3, :3]).max() < .005)
        qi = np.round(q * 32767).astype('<i2')
        if loop:   # make the seam bit-exact; -q and q are the same rotation
            qi[-1] = qi[0] * np.where((qi[0] * q[-2]).sum(1) < 0, -1, 1)[:, None]; t[-1] = t[0]
        keys = sorted(set(range(0, n, 2)) | {n - 1})
        for i in [i for i in range(n) if i not in keys]:   # neighbours i-1 and i+1 are keys
            mid = fk((q[i - 1] + q[i + 1]) / 2, (t[i - 1] + t[i + 1]) / 2, par)
            d = (mid[used] @ inv[used] - G[i][used] @ inv[used])[:, :3]
            if np.linalg.norm(box @ d.transpose(0, 2, 1), axis=2).max() > TOL: keys.append(i)
        keys.sort()
        rot = [i for i in range(nb) if np.abs(q[:, i] - q[0, i]).max() > 6e-5]
        still = [i for i in range(nb) if i not in rot]
        trn = [i for i in range(nb) if np.abs(t[:, i] - t[0, i]).max() > 5e-4]
        trs = [i for i in range(nb) if i not in trn and np.abs(t[0, i] - L0[i, :3, 3]).max() > 5e-4]
        off = sec.put(qi[0, still].astype('<i2').tobytes())
        sec.put(qi[keys][:, rot].astype('<i2').tobytes())
        sec.put(t[0, trs].astype('<f4').tobytes())
        sec.put(t[keys][:, trn].astype('<f4').tobytes())
        clips.append(dict(name=act.name, frames=len(keys), fps=round((n - 1) / sec_len, 6), loop=loop, seconds=round(sec_len, 6), offset=off, keys=keys, rot=rot, trs=trs, trn=trn))
    assert worst_scale < 1e-3, f'bone scale/shear {worst_scale} not supported'
    head = dict(kind='clips', bones=names, parents=par,
                rest=[[round(float(x), 6) for x in m[:3].ravel()] for m in rest],
                t0=[[round(float(x), 6) for x in m[:3, 3]] for m in L0],
                rotation='local, relative to parent, rest pose included (xyzw/32767)', clips=clips)
    sec.write(path, head)
    for c in clips: print(f"  clip {c['name']:8s} {c['seconds']:.2f}s {c['frames']:3d} keys of {c['keys'][-1]+1} ticks loop={c['loop']!s:5s} rot {len(c['rot'])}/{nb} trn {len(c['trn'])} trs {len(c['trs'])}")

def tipsify(tri, nv, k=24):
    """vertex-cache triangle order (Sander et al. 2007)"""
    T = tri.tolist(); adj = [[] for _ in range(nv)]
    for t, f in enumerate(T):
        for v in f: adj[v].append(t)
    live = [len(a) for a in adj]; stamp = [0] * nv; done = bytearray(len(T)); dead = []; out = []; s = k + 1; cur = 0; f = T[0][0] if T else -1
    while f >= 0:
        ring = []
        for t in adj[f]:
            if done[t]: continue
            done[t] = 1; out.append(t)
            for v in T[t]:
                ring.append(v); dead.append(v); live[v] -= 1
                if s - stamp[v] > k: stamp[v] = s; s += 1
        f = -1; best = -1
        for v in ring:
            if live[v] > 0:
                p = s - stamp[v] if s - stamp[v] + 2 * live[v] <= k else 0
                if p > best: best = p; f = v
        if f < 0:
            while dead:
                v = dead.pop()
                if live[v] > 0: f = v; break
            while f < 0 and cur < nv:
                if live[cur] > 0: f = cur
                cur += 1
    assert len(out) == len(T)
    return tri[out]

def quant255(w):
    x = w * 255; i = np.floor(x).astype(int); r = 255 - i.sum(1)
    order = np.argsort(-(x - i), axis=1, kind='stable')
    rank = np.empty_like(order); np.put_along_axis(rank, order, np.arange(4)[None].repeat(len(w), 0), 1)
    return (i + (rank < r[:, None])).astype(np.uint8)

def pack_mesh(obj, rig, names, par, path):
    md = [m for m in obj.modifiers if m.type == 'ARMATURE']
    assert len(obj.modifiers) == 1 and md and not md[0].use_deform_preserve_volume and md[0].use_vertex_groups, 'only a plain armature modifier is supported'
    assert not obj.data.shape_keys
    me = obj.data.copy(); W = mat4(obj.matrix_world)
    assert all(p.loop_total == 3 for p in me.polygons), 'triangulate first'
    me.calc_tangents(uvmap=me.uv_layers.active.name)
    nl = len(me.loops); nv = len(me.vertices)
    def get(coll, attr, n, dt=np.float32):
        a = np.zeros(len(coll) * n, dt); coll.foreach_get(attr, a); return a.reshape(-1, n) if n > 1 else a
    co = get(me.vertices, 'co', 3).astype(float) @ W[:3, :3].T + W[:3, 3]
    vi = get(me.loops, 'vertex_index', 1, np.int32)
    R = C @ W[:3, :3]; NM = C @ np.linalg.inv(W[:3, :3]).T
    unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-12)
    N = unit(get(me.loops, 'normal', 3) @ NM.T); T = unit(get(me.loops, 'tangent', 3) @ R.T)
    sign = get(me.loops, 'bitangent_sign', 1); sign = np.where(sign * np.sign(np.linalg.det(W[:3, :3])) < 0, -1, 1)
    uv = get(me.uv_layers.active.data, 'uv', 2).astype(float); uv[:, 1] = 1 - uv[:, 1]     # image top row = v 0
    P = co @ C.T
    # weights
    gi = {g.index: names.index(g.name) for g in obj.vertex_groups if g.name in names}
    bi = np.zeros((nv, 4), np.uint8); bw = np.zeros((nv, 4)); dropped = 0
    for v in me.vertices:
        w = sorted(((g.weight, gi[g.group]) for g in v.groups if g.group in gi and g.weight > 0), reverse=True)
        assert w, f'vertex {v.index} has no bone weight'
        if len(w) > 4: dropped += 1
        for k, (val, b) in enumerate(w[:4]): bw[v.index, k] = val; bi[v.index, k] = b
    bw /= bw.sum(1, keepdims=True); w8 = quant255(bw); bi[w8 == 0] = 0
    if dropped: print('  warning: %d vertices had more than 4 weights' % dropped)
    lo, hi = P.min(0), P.max(0); poff = (lo + hi) / 2; pscale = np.maximum((hi - lo) / 2, 1e-6) / 32767
    ulo, uhi = uv.min(0), uv.max(0); uscale = np.maximum(uhi - ulo, 1e-9) / 65535
    V = np.zeros(nl, np.dtype([('p', '<i2', 3), ('s', '<i2'), ('n', 'i1', 4), ('t', 'i1', 4), ('u', '<u2', 2), ('b', 'u1', 4), ('w', 'u1', 4)]))
    assert V.dtype.itemsize == 28
    V['p'] = np.round((P[vi] - poff) / pscale); V['s'] = sign; V['n'][:, :3] = np.round(N * 127); V['t'][:, :3] = np.round(T * 127)
    V['u'] = np.round((uv - ulo) / uscale); V['b'] = bi[vi]; V['w'] = w8[vi]
    # weld identical corners (same Blender vertex, uv, normal, sign; tangents that differ only by rounding noise merge)
    key = np.c_[vi, V['u'], V['n'][:, :3], sign.astype(int)].astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
    bad = (V['t'][:, :3].astype(float) * V['t'][first[inv], :3]).sum(1) / 127**2 < .98
    if bad.any():
        key = np.c_[key, np.where(bad, np.arange(nl) + 1, 0)]
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
    U = V[first]
    tsum = np.zeros((len(U), 3)); np.add.at(tsum, inv, T); U['t'][:, :3] = np.round(unit(tsum) * 127)
    tri = inv.reshape(-1, 3); mi = get(me.polygons, 'material_index', 1, np.int32)
    ranges = []; idx = []; count = 0
    for s, slot in enumerate(obj.material_slots):
        sel = tri[mi == s]
        if not len(sel): continue
        M = slot.material; bsdf = next(n for n in M.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        alpha = round(float(bsdf.inputs['Alpha'].default_value), 4); thin = M.name.startswith('thin') or alpha < 1
        em = round(float(bsdf.inputs['Emission Strength'].default_value), 4)
        sel = tipsify(sel, len(U))
        ranges.append(dict(name=M.name, first=count, count=sel.size, thin=thin, alpha=alpha, emissive=em)); idx.append(sel.ravel()); count += sel.size
    idx = np.concatenate(idx)
    # vertices in order of first use
    u, f = np.unique(idx, return_index=True); order = u[np.argsort(f)]; remap = np.full(len(U), -1); remap[order] = np.arange(len(order))
    U = U[order]; idx = remap[idx]
    it = 'u16' if len(U) <= 65535 else 'u32'
    sec = Sections()
    head = dict(kind='mesh', bones=names, parents=par, rest=[[round(float(x), 6) for x in m[:3].ravel()] for m in rest_globals(rig, names)],
                posScale=pscale.tolist(), posOffset=poff.tolist(), uvScale=uscale.tolist(), uvOffset=ulo.tolist(), stride=28,
                vertexCount=len(U), indexCount=len(idx), indexType=it, ranges=ranges)
    head['vertexOffset'] = sec.put(U.tobytes()); head['indexOffset'] = sec.put(idx.astype('<u2' if it == 'u16' else '<u4').tobytes())
    sec.write(path, head)
    bpy.data.meshes.remove(me)
    print(f"  mesh {os.path.basename(path)}: {len(U)} vertices ({nv} in Blender), {len(idx)//3} triangles, {it}, ranges " + ', '.join(f"{r['name']}:{r['count']//3}" for r in ranges))

def textures(name, out, game=False):
    from PIL import Image
    def img(kind):
        for i in bpy.data.images:
            if i.packed_file and os.path.splitext(i.name)[0].endswith('_' + kind):
                return Image.open(io.BytesIO(bytes(i.packed_file.data)))
    col, nor, glow, rough, metal = (img(k) for k in ('color', 'normal', 'glow', 'rough', 'metal'))
    assert col and nor, 'colour and normal images are required'
    grey = lambda im, size, d: im.convert('RGB').getchannel(0).resize((size, size), Image.LANCZOS) if im else Image.new('L', (size, size), d)
    # --game: ขนาดเล็กสำหรับโหลดในเกม (แรงเรียบ normal เบาๆ + ขั้นหยาบขึ้น ไม่เห็นต่างระยะใกล้)
    for suf, sc, sn, sg in (('', 2048, 1536 if game else 2048, 1024), ('_s', 1024, 768 if game else 1024, 512)):
        col.convert('RGB').resize((sc, sc), Image.LANCZOS).save(f'{out}/{name}_c{suf}.webp', quality=(86 if not suf else 82) if game else 88, method=6)
        n = nor.convert('RGB').resize((sn, sn), Image.LANCZOS)
        # lossless: lossy WebP halves the resolution of red/green difference and wrecks normals. Rounding to a step keeps it small.
        step = np.array([4, 4, 16] if game else [2, 2, 8] if not suf else [4, 4, 8], float)
        a = np.stack([np.array(n.getchannel(0)), np.array(n.getchannel(1)), np.array(grey(rough, sn, 128))], 2)
        if game:
            from PIL import ImageFilter
            a = np.array(Image.fromarray(a).filter(ImageFilter.SMOOTH))
        Image.fromarray(np.minimum(np.round(a / step) * step, 255).astype(np.uint8)).save(f'{out}/{name}_n{suf}.webp', lossless=True, quality=80, method=6)
        g = grey(glow, sg, 0)
        if metal: g = Image.merge('RGB', (g, grey(metal, sg, 0), Image.new('L', (sg, sg), 0)))
        if game and metal:     # สองช่องคนละความหมาย: ต้องไม่สูญเสีย (lossy ปนสีข้ามช่อง)
            Image.fromarray(np.minimum(np.round(np.array(g) / 16.) * 16, 255).astype(np.uint8)).save(f'{out}/{name}_g{suf}.webp', lossless=True, quality=80, method=6)
        else: g.save(f'{out}/{name}_g{suf}.webp', quality=90, method=6)

def sizes(name, out):
    print('\nsize table (bytes)')
    total = {}
    for label, files, limit in (('PC', ['_h.bin', '_a.bin', '_c.webp', '_n.webp', '_g.webp'], 4.5e6), ('phone', ['_l.bin', '_a.bin', '_c_s.webp', '_n_s.webp', '_g_s.webp'], 1.3e6)):
        t = 0
        for f in files:
            s = os.path.getsize(f'{out}/{name}{f}'); t += s; print(f'  {label:6s}{name + f:24s}{s:>10,}')
        print(f'  {label:6s}{"TOTAL":24s}{t:>10,}  target <= {int(limit):,}  {"OK" if t <= limit else "OVER"}')

def attach(S, rig):
    """--attach: a mesh parented to one bone (a held weapon) joins the body mesh of the same LOD, 100 % on that bone"""
    held = [o for o in S.objects if o.type == 'MESH' and o.parent is rig and o.parent_type == 'BONE']
    for o in held: o.hide_set(False); o.hide_viewport = False      # a hidden object keeps a stale world matrix
    rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
    for o in held:
        low = o.name.endswith('_l'); bone = o.parent_bone
        body = next(m for m in S.objects if m.type == 'MESH' and m.name.endswith('_l' if low else '_h'))
        W = o.matrix_world.copy(); o.data = o.data.copy(); o.parent = None; o.matrix_world = Matrix.Identity(4)
        o.data.transform(body.matrix_world.inverted() @ W); o.matrix_world = body.matrix_world.copy()
        o.vertex_groups.clear(); o.vertex_groups.new(name=bone).add(range(len(o.data.vertices)), 1.0, 'REPLACE')
        for x in (o, body): x.hide_set(False); x.hide_viewport = False; x.hide_select = False
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); body.select_set(True); bpy.context.view_layer.objects.active = body
        n = len(body.data.polygons) + len(o.data.polygons); name = o.name
        bpy.ops.object.join(); assert len(body.data.polygons) == n
        print(f'  attach {name} -> {body.name} (bone {bone}), {n} triangles')
    rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()

def main(argv):
    game = '--game' in argv; held = '--attach' in argv; argv = [a for a in argv if a not in ('--game', '--attach')]
    only = argv[0] == '--clips'
    if only: argv = argv[1:]
    blend, name = argv[:2]; out = argv[2] if len(argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
    os.makedirs(out, exist_ok=True)
    S, rig = load(blend)
    if held: attach(S, rig)
    names, par = bone_order(rig)
    if not only:
        meshes = {o.name: o for o in S.objects if o.type == 'MESH'}
        for s in 'hl':
            o = next(o for n, o in meshes.items() if n.endswith('_' + s))
            rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
            pack_mesh(o, rig, names, par, f'{out}/{name}_{s}.bin')
        rig.data.pose_position = 'POSE'
        textures(name, out, game)
    pack_clips(S, rig, names, par, f'{out}/{name}_a.bin')
    if game:     # เกมอ่าน .bin แบบ gzip
        import gzip
        for f in ['_a'] if only else ['_h', '_l', '_a']:
            d = open(f'{out}/{name}{f}.bin', 'rb').read(); open(f'{out}/{name}{f}.bin', 'wb').write(gzip.compress(d, 9, mtime=0))
    if only: print(f'  {name}_a.bin {os.path.getsize(f"{out}/{name}_a.bin"):,} bytes')
    else: sizes(name, out)

if __name__ == '__main__': main(sys.argv[1:])
