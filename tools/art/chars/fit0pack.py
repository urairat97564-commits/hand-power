"""Packed-size check for fit0 / hat1 in the agreed format (run: python fit0pack.py).
Vertex 24 B: position u16x3, normal oct i8x2, uv u16x2, mask+line RGBA4444, outline oct i8x2, bones u8x4, weights u8x3 + pad;
index u16. Maps: WebP; `_id` lossless, full size. PC: colour 2048, ilm 1024, normal 1024. Phone: colour 1024, ilm 512, no normal
(hat1: half of these). Mesh is reported raw and deflated (the totals use the deflated size, as a download would)."""
import io, os, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy
from PIL import Image

bpy.ops.wm.open_mainfile(filepath=HERE + '/fit0.blend')
rg = bpy.data.objects['rig']
bone = {b.name: i for i, b in enumerate(rg.data.bones)}


def oct_(n):
    t = n / np.maximum(np.abs(n).sum(1, keepdims=True), 1e-9)
    return np.where(t[:, 2:] >= 0, t[:, :2], (1 - np.abs(t[:, 1::-1])) * np.sign(t[:, :2] + 1e-12))


def mesh_bytes(o):
    me = o.data
    me.calc_loop_triangles()
    n = len(me.loops)
    li = np.zeros(n, np.int32); me.loops.foreach_get('vertex_index', li)

    def get(data, attr, k, ln=n):
        a = np.zeros(ln * k, 'f4'); data.foreach_get(attr, a); return a.reshape(ln, k)
    P = get(me.vertices, 'co', 3, len(me.vertices))[li]
    col = np.round(get(me.color_attributes['Col'].data, 'color', 4) * 15).astype('u2')
    B, W = np.zeros((len(me.vertices), 4), 'u1'), np.zeros((len(me.vertices), 3), 'u1')
    for v in me.vertices:
        g = sorted(((w.weight, bone[o.vertex_groups[w.group].name]) for w in v.groups), reverse=True)[:4]
        for k, (w, b) in enumerate(g):
            B[v.index, k] = b
            if k < 3: W[v.index, k] = int(round(w * 255))
    rec = np.zeros(n, dtype=[('p', 'u2', 3), ('n', 'i1', 2), ('t', 'u2', 2), ('c', 'u2'), ('o', 'i1', 2), ('b', 'u1', 4), ('w', 'u1', 3), ('pad', 'u1')])
    rec['p'] = np.round((P + 1.25) / 2.5 * 65535)
    rec['n'] = np.round(oct_(get(me.loops, 'normal', 3)) * 127)
    rec['t'] = np.round(np.clip(get(me.uv_layers['UVMap'].data, 'uv', 2), 0, 1) * 65535)
    rec['c'] = col[:, 0] | col[:, 1] << 4 | col[:, 2] << 8 | col[:, 3] << 12
    rec['o'] = np.round((get(me.uv_layers['outline'].data, 'uv', 2) * 2 - 1) * 127)
    rec['b'], rec['w'] = B[li], W[li]
    assert rec.dtype.itemsize == 24
    T = np.array([t.loops[:] for t in me.loop_triangles])
    U, first, inv = np.unique(rec, return_index=True, return_inverse=True)
    idx = inv.ravel()[T]
    order = np.full(len(U), -1); seq = idx.ravel()
    _, pos = np.unique(seq, return_index=True)                      # vertices in first-use order deflate better
    rank = np.argsort(np.argsort(pos))
    raw = U[np.argsort(rank)].tobytes() + rank[idx].astype('u2').tobytes()
    return len(U), len(T), len(raw), len(zlib.compress(raw, 9))


def webp(name, size, q=None):
    im = bpy.data.images[name]
    a = np.zeros(im.size[0] * im.size[1] * 4, 'f4'); im.pixels.foreach_get(a)
    a = (np.clip(a.reshape(im.size[1], im.size[0], 4)[::-1], 0, 1) * 255 + .5).astype(np.uint8)
    b = io.BytesIO()
    if q is None:           # id plane: exact values, hard edges
        Image.fromarray(a[..., 0]).resize((size, size), Image.NEAREST).save(b, 'WEBP', lossless=True, quality=100, method=6)
    else:
        if im.get('tint_alpha'):    # RGB and tint weight resized apart; exact keeps the RGB where the weight is low
            rgb = Image.fromarray(a[..., :3]).resize((size, size), Image.LANCZOS)
            rgb.putalpha(Image.fromarray(a[..., 3]).resize((size, size), Image.LANCZOS))
            rgb.save(b, 'WEBP', quality=q, alpha_quality=100, exact=True, method=6)
        else:
            Image.fromarray(a[..., :3]).resize((size, size), Image.LANCZOS).save(b, 'WEBP', quality=q, method=6)
    return b.tell()


for lod, label in (('h', 'PC'), ('l', 'phone')):
    total = raw_total = 0
    for piece, full in (('fit0', 2048), ('hat1', 1024)):
        col = full if lod == 'h' else full // 2
        plan = dict(color=(col, 80 if lod == 'h' else 72), ilm=(col // 2, 82 if lod == 'h' else 75), id=(col, None))
        if lod == 'h': plan['normal'] = (col // 2, 78)
        nv, nt, raw, gz = mesh_bytes(bpy.data.objects[f'{piece}_{lod}'])
        tex = {m: webp(f'{piece}_{m}_l' if lod == 'l' and f'{piece}_{m}_l' in bpy.data.images else f'{piece}_{m}', *p) for m, p in plan.items()}
        total += gz + sum(tex.values()); raw_total += raw + sum(tex.values())
        print(f'{piece}_{lod}: {nt} tris {nv} verts, mesh {raw / 1024:.0f} KB (deflated {gz / 1024:.0f}); ' +
              ', '.join(f'{m}@{plan[m][0]} {v / 1024:.0f}' for m, v in tex.items()) + ' KB')
    print(f'  {label} outfit+hat: {total / 1048576:.3f} MB  (with raw mesh {raw_total / 1048576:.3f} MB)')
