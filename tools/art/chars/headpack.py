"""Packed size of the head side (head, eyes, brows, beard, one hair) for the agreed game format, measured the way
fit0pack.py does it. Vertex 24 B: pos i16x3, normal oct i8x2, outline oct i8x2, uv u16x2, mask (hair, width) u8x2,
bones u8x4, weights u8x4; index u16; shape keys: moved vertices only, u16 index + 3 x i8. Maps: WebP (id: lossless)."""
import io, os, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np, bpy
from PIL import Image

bpy.ops.wm.open_mainfile(filepath=HERE + '/head3.blend')
rg = bpy.data.objects['rig']
bone = {b.name: i for i, b in enumerate(rg.data.bones)}


def get(data, attr, k, n, t='f4'):
    a = np.zeros(n * k, t); data.foreach_get(attr, a); return a.reshape(n, k)


def octa(v):
    v = v / np.maximum(np.abs(v).sum(1, keepdims=True), 1e-9)
    xy = v[:, :2].copy()
    low = v[:, 2] < 0
    xy[low] = (1 - np.abs(v[low][:, 1::-1])) * np.where(v[low][:, :2] >= 0, 1, -1)
    return np.round(xy * 127)


def mesh_bytes(o):
    me = o.data
    me.calc_loop_triangles()
    n, nv = len(me.loops), len(me.vertices)
    li = get(me.loops, 'vertex_index', 1, n, 'i4').ravel()
    P = get(me.vertices, 'co', 3, nv)
    col = get(me.color_attributes['Col'].data, 'color', 4, nv)
    B, W = np.zeros((nv, 4), 'u1'), np.zeros((nv, 4), 'u1')
    for v in me.vertices:
        g = sorted(((w.weight, bone[o.vertex_groups[w.group].name]) for w in v.groups), reverse=True)[:4]
        q = [int(round(w * 255)) for w, _ in g]
        q[0] += 255 - sum(q)
        for k, ((_, b), x) in enumerate(zip(g, q)): B[v.index, k], W[v.index, k] = b, x
    rec = np.zeros(n, dtype=[('p', 'i2', 3), ('n', 'i1', 2), ('o', 'i1', 2), ('t', 'u2', 2), ('c', 'u1', 2), ('b', 'u1', 4), ('w', 'u1', 4)])
    assert rec.dtype.itemsize == 24
    rec['p'] = np.round(P[li] / 2.5 * 32767)
    rec['n'] = octa(get(me.loops, 'normal', 3, n))
    rec['o'] = np.round((get(me.uv_layers['outline'].data, 'uv', 2, n) * 2 - 1) * 127)
    rec['t'] = np.round(np.clip(get(me.uv_layers['UVMap'].data, 'uv', 2, n), 0, 1) * 65535)
    rec['c'] = np.round(col[li][:, 2:] * 255); rec['b'] = B[li]; rec['w'] = W[li]
    U, first, inv = np.unique(rec, return_index=True, return_inverse=True)
    T = np.array([t.loops[:] for t in me.loop_triangles])
    raw = U.tobytes() + inv.ravel()[T].astype('u2').tobytes()
    keys = b''
    if me.shape_keys:
        for k in me.shape_keys.key_blocks[1:]:
            D = (get(k.data, 'co', 3, nv) - P)[li[first]]
            m = np.nonzero(np.abs(D).max(1) > 1.5e-4)[0]
            scale = max(np.abs(D).max(), 1e-9)
            keys += np.float32(scale).tobytes() + m.astype('u2').tobytes() + np.round(D[m] / scale * 127).astype('i1').tobytes()
    return len(U), len(T), raw, keys


def webp(name, size, q=80, lossless=False):
    im = bpy.data.images[name]
    a = get_pixels(im)
    b = io.BytesIO()
    pic = Image.fromarray(a[..., 0] if lossless else a[..., :3])
    pic.resize((size, size), Image.NEAREST if lossless else Image.LANCZOS).save(b, 'WEBP', quality=q, lossless=lossless, method=6)
    return b.tell()


def get_pixels(im):
    a = np.zeros(im.size[0] * im.size[1] * 4, 'f4'); im.pixels.foreach_get(a)
    return (np.clip(a.reshape(im.size[1], im.size[0], 4)[::-1], 0, 1) * 255 + .5).astype(np.uint8)


PLAN = dict(h=dict(head3_face_color=1024, head3_face_sdf=512, head3_ilm=512, head3_skin_color=64, head3_skin_ilm=256, head3_skin_id=64,
                   eyes3_color=512, hair3_color=1024, hair3_ring=512, hair3_ilm=512, hair3_id=256),
            l=dict(head3_face_color=512, head3_face_sdf=256, head3_ilm=256, head3_skin_color=32, head3_skin_ilm=128, head3_skin_id=32,
                   eyes3_color=256, hair3_color=512, hair3_ring=256, hair3_ilm=256, hair3_id=128))
for lod, plan in PLAN.items():
    geo = key = gz = 0
    for piece in ('head3', 'eyes3', 'brows3', 'beard3', 'hair3'):
        nv, nt, raw, keys = mesh_bytes(bpy.data.objects[f'{piece}_{lod}'])
        geo += len(raw); key += len(keys); gz += len(zlib.compress(raw + keys, 9))
        print(f'  {piece}_{lod}: {nt} tris {nv} verts, mesh {len(raw) / 1024:.0f} KB, keys {len(keys) / 1024:.0f} KB')
    tex = {n: webp(n, s, 80, n.endswith('_id')) for n, s in plan.items()}
    T = sum(tex.values())
    print(f'{lod}: mesh {geo / 1024:.0f} + keys {key / 1024:.0f} + maps {T / 1024:.0f} = {(geo + key + T) / 1048576:.3f} MB; '
          f'mesh+keys zlib {gz / 1024:.0f} KB -> {(gz + T) / 1048576:.3f} MB')
    print('  maps KB', {n.replace('3', ''): round(v / 1024, 1) for n, v in tex.items()})
