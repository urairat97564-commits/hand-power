#!/usr/bin/env python3
"""pack.py <blend> <element> <outdir>  ->  fx_<el>.bin (_h + _l) · fx_<el>_s.bin (_l) · fx_<el>_{c,n,g}[_s].webp
รันด้วย python ของ bpy และ -I · โหลด .blend แบบ use_scripts=False · รูปแบบจุด 28 ไบต์เหมือนตัวแพ็กผู้พิทักษ์
model space = พิกัด Blender ตรงๆ (หน้า +Y ขึ้น +Z) · จุดของแต่ละชิ้นวัดจากจุดหมุน (origin ของ _h)"""
import sys, os, io, gzip, importlib.util
import numpy as np, bpy
from PIL import Image

def load_gp():
    for p in ('/home/user/hand-power/tools/art/guardian/pack/pack.py', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../guardian/pack/pack.py')):
        if os.path.exists(p):
            sys.dont_write_bytecode = True
            s = importlib.util.spec_from_file_location('gpack', p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
    raise SystemExit('guardian pack.py not found')
GP = load_gp()

def mesh(o, pivot):
    me = o.data.copy(); W = np.array(o.matrix_world, float)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    me.calc_tangents(uvmap=me.uv_layers.active.name)
    def get(coll, attr, n, dt=np.float32):
        a = np.zeros(len(coll) * n, dt); coll.foreach_get(attr, a); return a.reshape(-1, n) if n > 1 else a
    co = get(me.vertices, 'co', 3).astype(float) @ W[:3, :3].T + W[:3, 3] - pivot
    vi = get(me.loops, 'vertex_index', 1, np.int32)
    unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-12)
    N = unit(get(me.loops, 'normal', 3) @ np.linalg.inv(W[:3, :3])); T = unit(get(me.loops, 'tangent', 3) @ W[:3, :3].T)
    sign = get(me.loops, 'bitangent_sign', 1)
    uv = get(me.uv_layers.active.data, 'uv', 2).astype(float); uv[:, 1] = 1 - uv[:, 1]
    bpy.data.meshes.remove(me)
    return co[vi], N, T, np.where(sign < 0, -1, 1), np.clip(uv, 0, 1), vi

def pack(objs, names, pivots, path):
    """objs: {key: object} · key = ชื่อชิ้น (+ '_l' สำหรับตัวเบา)"""
    parts = {}; V_all = []; I_all = []; nv = 0; ni = 0; data = []
    lo = np.full(3, np.inf); hi = -lo
    for k, o in objs.items():
        base = k[:-2] if k.endswith('_l') else k
        d = mesh(o, pivots[base]); data.append((k, d)); lo = np.minimum(lo, d[0].min(0)); hi = np.maximum(hi, d[0].max(0))
    poff = (lo + hi) / 2; pscale = np.maximum((hi - lo) / 2, 1e-6) / 32767
    for k, (P, N, T, sign, uv, vi) in data:
        V = np.zeros(len(P), np.dtype([('p', '<i2', 3), ('s', '<i2'), ('n', 'i1', 4), ('t', 'i1', 4), ('u', '<u2', 2), ('b', 'u1', 4), ('w', 'u1', 4)]))
        V['p'] = np.round((P - poff) / pscale); V['s'] = sign; V['n'][:, :3] = np.round(N * 127); V['t'][:, :3] = np.round(T * 127); V['u'] = np.round(uv * 65535)
        key = np.c_[vi, V['u'], V['n'][:, :3], sign.astype(int)].astype(np.int64)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
        U = V[first]; tri = GP.tipsify(inv.reshape(-1, 3), len(U))
        idx = tri.ravel(); u, f = np.unique(idx, return_index=True); order = u[np.argsort(f)]; remap = np.full(len(U), -1); remap[order] = np.arange(len(order))
        U = U[order]; idx = remap[idx] + nv
        parts[k] = [ni, len(idx)]; V_all.append(U); I_all.append(idx); nv += len(U); ni += len(idx)
    V = np.concatenate(V_all); I = np.concatenate(I_all); assert nv <= 65535, nv
    sec = GP.Sections()
    head = dict(kind='fx', stride=28, posScale=pscale.tolist(), posOffset=poff.tolist(), vertexCount=nv, indexCount=ni, parts=parts,
                pivot={n: [round(float(x), 5) for x in pivots[n]] for n in names})
    head['vertexOffset'] = sec.put(V.tobytes()); head['indexOffset'] = sec.put(I.astype('<u2').tobytes())
    sec.write(path, head)
    d = open(path, 'rb').read(); open(path, 'wb').write(gzip.compress(d, 9, mtime=0))
    print(f'  {os.path.basename(path)}: {nv} vertices {ni//3} triangles {os.path.getsize(path):,} bytes')

def textures(el, out):
    def img(kind):
        for i in bpy.data.images:
            if i.packed_file and os.path.splitext(i.name)[0].endswith('_' + kind):
                return Image.open(io.BytesIO(bytes(i.packed_file.data)))
    col, nor, glow, rough, metal = (img(k) for k in ('color', 'normal', 'glow', 'rough', 'metal'))
    grey = lambda im, s: im.convert('RGB').getchannel(0).resize((s, s), Image.LANCZOS)
    for suf, sc, sn, sg, q, step in (('', 1024, 1024, 512, 82, (6, 6, 24)), ('_s', 512, 512, 256, 78, (6, 6, 24))):
        col.convert('RGB').resize((sc, sc), Image.LANCZOS).save(f'{out}/fx_{el}_c{suf}.webp', quality=q, method=6)
        n = nor.convert('RGB').resize((sn, sn), Image.LANCZOS)
        a = np.stack([np.array(n.getchannel(0)), np.array(n.getchannel(1)), np.array(grey(rough, sn))], 2)
        from PIL import ImageFilter
        a = np.array(Image.fromarray(a).filter(ImageFilter.SMOOTH))
        st = np.array(step, float)
        Image.fromarray(np.minimum(np.round(a / st) * st, 255).astype(np.uint8)).save(f'{out}/fx_{el}_n{suf}.webp', lossless=True, quality=80, method=6)
        g = Image.merge('RGB', (grey(glow, sg), grey(metal, sg), Image.new('L', (sg, sg), 0)))
        Image.fromarray(np.minimum(np.round(np.array(g) / 16.) * 16, 255).astype(np.uint8)).save(f'{out}/fx_{el}_g{suf}.webp', lossless=True, quality=80, method=6)

def main(blend, el, out):
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend), use_scripts=False)
    for o in bpy.context.scene.objects: o.hide_viewport = False; o.hide_set(False)      # ของที่ซ่อนไว้ไม่ถูกคำนวณ matrix_world (จุดกำเนิดของ _l หาย)
    bpy.context.view_layer.update()
    ms = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
    names = sorted(n[:-2] for n in ms if n.endswith('_h'))
    piv = {n: np.array(ms[n + '_h'].matrix_world.translation, float) for n in names}
    high = {n: ms[n + '_h'] for n in names}; low = {n + '_l': ms[n + '_l'] for n in names}
    pack({**high, **low}, names, piv, f'{out}/fx_{el}.bin')
    pack(low, names, piv, f'{out}/fx_{el}_s.bin')
    textures(el, out)
    for label, fs, lim in (('PC', ['.bin', '_c.webp', '_n.webp', '_g.webp'], 1.7e6), ('phone', ['_s.bin', '_c_s.webp', '_n_s.webp', '_g_s.webp'], .55e6)):
        sz = [os.path.getsize(f'{out}/fx_{el}{f}') for f in fs]
        print(f'  {label}: {sz} total {sum(sz):,} limit {int(lim):,} {"OK" if sum(sz) <= lim else "OVER"}')

main(*sys.argv[1:4])
