"""Packed-size check for fit0 / hat1 (the game format is not fixed yet: this writes a plausible quantised one and measures it).
Vertex 32 B: pos i16x4, normal i8x4, uv u16x2, mask u8x4, outline oct i8x4, bones u8x4, weights u8x4; index u16. Maps: WebP."""
import io, os, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy
from PIL import Image

bpy.ops.wm.open_mainfile(filepath=HERE + '/fit0.blend')
rg = bpy.data.objects['rig']
bone = {b.name: i for i, b in enumerate(rg.data.bones)}


def mesh_bytes(o):
    me = o.data
    me.calc_loop_triangles()
    n = len(me.loops)
    li = np.zeros(n, np.int32); me.loops.foreach_get('vertex_index', li)

    def get(data, attr, k, ln=n):
        a = np.zeros(ln * k, 'f4'); data.foreach_get(attr, a); return a.reshape(ln, k)
    P = get(me.vertices, 'co', 3, len(me.vertices))[li]
    N = get(me.loops, 'normal', 3)
    uv = get(me.uv_layers['UVMap'].data, 'uv', 2)
    ol = get(me.uv_layers['outline'].data, 'uv', 2)
    col = get(me.color_attributes['Col'].data, 'color', 4)
    B, W = np.zeros((len(me.vertices), 4), 'u1'), np.zeros((len(me.vertices), 4), 'u1')
    for v in me.vertices:
        g = sorted(((w.weight, bone[o.vertex_groups[w.group].name]) for w in v.groups), reverse=True)[:4]
        q = [int(round(w * 255)) for w, _ in g]
        q[0] += 255 - sum(q)
        for k, ((_, b), x) in enumerate(zip(g, q)): B[v.index, k], W[v.index, k] = b, x
    rec = np.zeros(n, dtype=[('p', 'i2', 4), ('n', 'i1', 4), ('t', 'u2', 2), ('c', 'u1', 4), ('o', 'i1', 4), ('b', 'u1', 4), ('w', 'u1', 4)])
    rec['p'][:, :3] = np.round(P / 2.5 * 32767); rec['n'][:, :3] = np.round(N * 127); rec['t'] = np.round(np.clip(uv, 0, 1) * 65535)
    rec['c'] = np.round(col * 255); rec['o'][:, :2] = np.round((ol * 2 - 1) * 127); rec['b'] = B[li]; rec['w'] = W[li]
    U, inv = np.unique(rec, return_inverse=True)
    T = np.array([t.loops[:] for t in me.loop_triangles])
    idx = inv.ravel()[T].astype('u2')
    raw = U.tobytes() + idx.tobytes()
    return len(U), len(T), len(raw), len(zlib.compress(raw, 9))


def webp(name, size, q, ids=None):
    im = bpy.data.images[name]
    a = np.zeros(im.size[0] * im.size[1] * 4, 'f4'); im.pixels.foreach_get(a)
    a = (np.clip(a.reshape(im.size[1], im.size[0], 4)[::-1], 0, 1) * 255 + .5).astype(np.uint8)
    parts = [a[..., :3]] if (a[..., 3] > 250).all() else [a[..., :3], np.repeat(a[..., 3:], 3, 2)]     # material id as its own image
    tot = 0
    for n, p in enumerate(parts):
        b = io.BytesIO()
        if n and ids:       # the id plane keeps its own size and hard edges: it carries the untint mask of thin gold lines
            Image.fromarray(p[..., 0]).resize((ids, ids), Image.NEAREST).save(b, 'WEBP', lossless=True, method=6)
        else:
            Image.fromarray(p).resize((size, size), Image.LANCZOS).save(b, 'WEBP', quality=q, method=6)
        tot += b.tell()
    return tot


for lod, plan in (('h', (('fit0', 2048, ('color', 'ilm', 'normal')), ('hat1', 1024, ('color', 'ilm', 'normal')))),
                  ('l', (('fit0', 1024, ('color', 'ilm')), ('hat1', 512, ('color', 'ilm'))))):
    total = 0
    for piece, size, maps in plan:
        nv, nt, raw, gz = mesh_bytes(bpy.data.objects[f'{piece}_{lod}'])
        half = lambda m: size // 2 if m == 'ilm' else size                 # ilm RGB ships at half size, its id plane at full
        tex = {m: webp(f'{piece}_{m}', half(m), {'color': 82, 'ilm': 85, 'normal': 80}[m], size if m == 'ilm' else None) for m in maps}
        total += raw + sum(tex.values())
        print(f'{piece}_{lod}: {nt} tris {nv} verts, mesh {raw / 1024:.0f} KB (zlib {gz / 1024:.0f}), maps@{size} (ilm: rgb half + id full) ' + ' '.join(f'{k} {v / 1024:.0f}' for k, v in tex.items()) + ' KB')
    print(f'  {lod} total {total / 1048576:.2f} MB')
