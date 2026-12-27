# สัตว์สี่ขา: โครงกระดูกเดียวกันทุกตัว ต่างที่สัดส่วน หัว หู หาง ลายขน
from akit import *
def V3(*v): return A(*v)
# เกาะ uv ของหัวและตาได้พื้นที่ภาพมากกว่าตัว แล้วจัดเรียงใหม่
def biguv(o, uv, F, k):
    n = len(F); par = np.arange(n)
    def fd(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    d = {}
    for i in range(n):
        for c in range(3):
            key = (int(F[i, c]), int(round(uv[i, c, 0] * 1e5)), int(round(uv[i, c, 1] * 1e5)))
            if key in d: par[fd(i)] = fd(d[key])
            else: d[key] = i
    r = np.array([fd(i) for i in range(n)]); u = uv.copy()
    for a in np.unique(r): m = r == a; c = u[m].reshape(-1, 2).mean(0); u[m] = c + (u[m] - c) * k[m].mean()
    me = o.data; me.uv_layers.active.data.foreach_set('uv', u.ravel()); act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=False, scale=True, margin=.004); bpy.ops.object.mode_set(mode='OBJECT'); q = np.zeros(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', q); q = q.reshape(-1, 3, 2); assert q.min() > -.01 and q.max() < 1.01, (q.min(), q.max()); return q
# ลำดับกระดูก (ทุกตัวสี่ขาเหมือนกัน เกมจึงใช้ท่าเดียวกันได้)
BN = ['pelvis', 'spine', 'chest', 'neck', 'head', 'jaw', 'earL', 'earR', 'tail0', 'tail1', 'tail2', 'tail3', 'uaL', 'faL', 'paL', 'uaR', 'faR', 'paR', 'thL', 'shL', 'hkL', 'thR', 'shR', 'hkR']
PA = [-1, 0, 1, 2, 3, 4, 4, 4, 0, 8, 9, 10, 2, 12, 13, 2, 15, 16, 0, 18, 19, 0, 21, 22]
def skel(J):      # J = จุดข้อ (ซ้ายที่ x บวก) → [(ชื่อ แม่ หัว ปลาย)]
    m = lambda p: A(-p[0], p[1], p[2]); H = dict(pelvis=(J['hipc'], J['mid']), spine=(J['mid'], J['chest']), chest=(J['chest'], J['neck']), neck=(J['neck'], J['skull']), head=(J['skull'], J['nose']), jaw=(J['jaw'], J['chin']), earL=(J['ear0'], J['ear1']), earR=(m(J['ear0']), m(J['ear1'])))
    for i in range(4): H[f'tail{i}'] = (J['tail'][i], J['tail'][i + 1])
    for s, f in (('L', lambda p: A(*p)), ('R', m)): H['ua' + s] = (f(J['sho']), f(J['elb'])); H['fa' + s] = (f(J['elb']), f(J['wri'])); H['pa' + s] = (f(J['wri']), f(J['toe'])); H['th' + s] = (f(J['hip']), f(J['kne'])); H['sh' + s] = (f(J['kne']), f(J['hoc'])); H['hk' + s] = (f(J['hoc']), f(J['htoe']))
    return [(n, BN[PA[i]] if PA[i] >= 0 else None, A(*H[n][0]), A(*H[n][1])) for i, n in enumerate(BN)]
def legs(S, J, r, paw, k=.02, toes=True):      # r = [ไหล่ ศอก ข้อมือ อุ้ง | สะโพก เข่า ข้อเท้า อุ้ง]
    S.chain([J['sho'], J['elb'], J['wri'], J['pawc']], [r[0], r[1], r[2], r[3]], k, mir=True); S.chain([J['hip'], J['kne'], J['hoc'], J['hpaw']], [r[4], r[5], r[6], r[7]], k, mir=True)
    for c in (J['pawc'], J['hpaw']):
        S.ell((c[0], c[1] + paw[1] * .35, paw[2] * .95), paw, k * .8, mir=True)
        if toes:
            for i, dx in enumerate((-.62, -.21, .21, .62)): S.ell((c[0] + dx * paw[0], c[1] + paw[1] * (1.12 if abs(dx) < .4 else .92), paw[2] * .72), (paw[0] * .30, paw[1] * .42, paw[2] * .70), k * .28, mir=True)
# วางลูกตาให้ฝังพอดีผิว: (x,z) บนหน้า → จุดศูนย์กลางใต้ผิว หันตามผิว + ค่าเอียงออกข้าง
def seat(V, Q, x, z, r, out, yaw=None, pitch=0., bone='head', ymin=None):
    F = np.concatenate([Q[:, :3], Q[:, [0, 2, 3]]]); T = BVHTree.FromPolygons(V.tolist(), F.tolist()); h = T.ray_cast(Vector((x, 9, z)), Vector((0, -1, 0))); p, n = A(*h[0]), A(*h[1])
    a = math.atan2(n[0], n[1]) if yaw is None else yaw; f = A(math.sin(a) * math.cos(pitch), math.cos(a) * math.cos(pitch), math.sin(pitch)); rt = np.cross(f, [0, 0, 1.]); rt /= np.linalg.norm(rt); up = np.cross(rt, f); return (p - f * (r - out), (r, r, r), bone, np.stack([rt, f, up], 1))
def seatx(V, Q, y, z, r, out, fwd=.35, up=0., bone='head'):      # ตาอยู่ข้างหัว (กวาง แกะ กระต่าย)
    F = np.concatenate([Q[:, :3], Q[:, [0, 2, 3]]]); T = BVHTree.FromPolygons(V.tolist(), F.tolist()); p = A(*T.ray_cast(Vector((9, y, z)), Vector((-1, 0, 0)))[0]); f = A(1, fwd, up); f /= np.linalg.norm(f); rt = np.cross(f, [0, 0, 1.]); rt /= np.linalg.norm(rt); return (p - f * (r - out), (r, r, r), bone, np.stack([rt, f, np.cross(rt, f)], 1))
# ตาสมจริง: ช่องตาทรงอัลมอนด์ ขอบตาดำ ม่านตาเป็นเส้นใย เงาเปลือกตาบน แสงสะท้อนเล็กๆ · นอกช่อง = เปลือกตาสีขน (r)
def eyes2(C, r, iris, aw, ah, ri, rp, slit=False, tilt=.12, rim=(.035, .026, .024), lid=None, white=(.30, .22, .18), rw=.30):
    r = r.copy()
    for i, (ce, ra, bone, R) in enumerate(C['eyes'], 1):
        for s in (1, -1):
            m = C['t'] == i * s
            if not m.any(): continue
            d = (C['P'][m] * A(s, 1, 1) - A(*ce)) @ R; x, z, f = d[:, 0], d[:, 2], d[:, 1]; c, n = math.cos(tilt), math.sin(tilt); u, v = (x * c + z * n) / aw, (z * c - x * n) / ah; g = np.clip(1 - np.abs(u) ** 2.1, 0, 1) ** .72; e = np.where(v > 0, np.abs(v) - g, np.abs(v) - g * .86) + np.maximum(np.abs(u) - 1, 0) * 2; e = np.where(f < 0, 2, e)
            q = np.hypot(x, z) / ri; an = np.arctan2(z, x); fib = .5 + .5 * np.sin(an * 23 + 3 * np.sin(an * 7)); ic = mix(np.broadcast_to(A(*iris) * .62, (m.sum(), 3)), np.clip(A(*iris) * 1.30, 0, 1), ss(.45, -.75, z / ri)); ic = ic * (.86 + .24 * fib * ss(.2, .6, q))[:, None]; ic = mix(ic, A(*iris) * .22, ss(.78, 1.0, q))
            sx, sz = {False: (1, 1), True: (.55, 1.2), 'h': (1.45, .62)}[slit]; pq = np.hypot(x / (rp * sx), z / (rp * sz)); ic = mix(ic, A(.012, .011, .014), ss(1.10, .90, pq)); k = mix(ic, A(*white), ss(.98, 1.06, q)); k = k * (.42 + .58 * ss(.95, .15, v))[:, None]
            k = mix(k, A(.62, .72, .84), .34 * ss(.75, .45, np.abs(v - .52)) * ss(.62, .25, np.abs(u + .05)) * ss(1.1, .8, q)); k = mix(k, A(1, 1, 1), ss(1, .62, np.hypot(x * s + ri * .30, z - ri * .40) / (ri * .22))); k = mix(k, A(.75, .82, .9), .5 * ss(1, .5, np.hypot(x * s - ri * .34, z + ri * .42) / (ri * .15)))
            l = r[m] if lid is None else mix(r[m], A(*lid), .8 * ss(1.1, .3, e)); l = l * (.78 + .22 * ss(.2, .9, e))[:, None]; o = mix(l, A(*rim), ss(rw * 1.35, rw * .9, e)); r[m] = mix(o, k, ss(.05, -.07, e))
    return r
# ผ้า/ปลอกคอ: ตัดผิวช่วงที่เลือกมายกขึ้นเหนือขน
def patch(V, Q, sel, up, n, bone_w, thick=.004, sm=3):
    F = np.concatenate([Q[:, :3], Q[:, [0, 2, 3]]]); N = vn(V, F); c = V[Q].mean(1); q = Q[sel(c, N[Q].mean(1))]; i, inv = np.unique(q, return_inverse=True); q = inv.reshape(-1, 4); P = V[i]; M = N[i]
    if sm: P = smooth(P, q, sm)
    U = up(P, M) if callable(up) else up; P = P + M * np.reshape(U, (-1, 1)); o = obj('cloth', P, q); act(o); tri(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, n / len(o.data.polygons)); bpy.ops.object.modifier_apply(modifier='d'); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = thick; m.offset = -1; bpy.ops.object.modifier_apply(modifier='s'); tri(o); v, f = arr(o); bpy.data.objects.remove(o); return v, f, bone_w(v)
def finish(name, V, Q, J, eyes, tris, col, coats, flow_len=.03, stroke=.0035, tex=512, extra=(), fur=None, face=2.1, comb=None):
    reset(); B = skel(J) if isinstance(J, dict) else J; o = obj(name, V, Q); hiV, hiF = V, np.concatenate([Q[:, :3], Q[:, [0, 2, 3]]]); hiN = vn(hiV, hiF); hb = A(*(J['skull'] if isinstance(J, dict) else [b for b in B if b[0] == 'head'][0][2])); hs = np.linalg.norm((J['nose'] if isinstance(J, dict) else [b for b in B if b[0] == 'head'][0][3]) - hb)
    if face > 1.01:      # ลดหน้า: หัวเก็บรายละเอียดไว้มากกว่าตัว
        vg = o.vertex_groups.new(name='k'); g = 1 - .60 * ss(1.35, .9, np.linalg.norm(V - (hb + A(0, hs * .45, 0)), axis=1) / hs); [vg.add([int(i) for i in np.nonzero((g > a - .05) & (g <= a + .05))[0]], float(a), 'REPLACE') for a in np.arange(.2, 1.01, .1)]; act(o); tri(o)
        for _ in range(4):
            if len(o.data.polygons) < tris[0] * 1.06: break
            m = o.modifiers.new('d', 'DECIMATE'); m.vertex_group = 'k'; m.vertex_group_factor = 1; m.ratio = max(.02, tris[0] / len(o.data.polygons)); bpy.ops.object.modifier_apply(modifier='d')
        o.vertex_groups.clear(); tri(o)
    decim(o, tris[0]); W, rig = autow(o, B); bv, bf = arr(o); PV, PF, PW, PT = [bv], [bf], [W], [np.zeros(len(bf), int)]; n = len(bv)
    for t, (c, r, bone, R) in enumerate(eyes, 1):
        for mx in (1, -1):
            v, f = sphere((0, 0, 0), r, 16, 10); v = v @ (R.T if R is not None else np.eye(3)) + A(*c); 
            if mx < 0: v = v * A(-1, 1, 1); f = f[:, ::-1]
            w = np.zeros((len(v), len(B))); w[:, [b[0] for b in B].index(bone)] = 1; PV.append(v); PF.append(f + n); PW.append(w); PT.append(np.full(len(f), t * mx)); n += len(v)
    for t, (v, f, w) in enumerate(extra): PV.append(v); PF.append(f + n); PW.append(w); PT.append(np.full(len(f), 100 + t)); n += len(v)
    V, F, W, T = map(np.concatenate, (PV, PF, PW, PT)); bpy.data.objects.remove(o); o = obj(name, V, F); uv = uvs(o)
    if face > 1.01: hw = W[:, [i for i, b in enumerate(B) if b[0] in ('head', 'jaw', 'earL', 'earR')]].sum(1)[F].mean(1); uv = biguv(o, uv, F, np.where(T == 0, 1 + (face - 1) * hw, np.where(np.abs(T) < 100, 3.4, 1.0)))
    assert len(o.data.polygons) == len(F)
    # ทิศผิวเนียนจากโมเดลละเอียด
    N = vn(V, F); tr = BVHTree.FromPolygons(hiV.tolist(), hiF.tolist())
    for i in range(len(bv)):
        q, _, f, d = tr.find_nearest(Vector(V[i])); m = hiN[hiF[f]].mean(0); N[i] = m / np.linalg.norm(m)
    ao = aov(np.concatenate([hiV, V[len(bv):]]), np.concatenate([hiF, F[len(bf):] - len(bv) + len(hiV)]), N, V, 48, .35 * np.ptp(V[:, 2]))
    # อบสี
    ID, bc = raster(uv, tex); m = ID >= 0; f = ID[m]; w = np.clip(bc[m], 0, 1).astype(float); w /= w.sum(1, keepdims=True); P = (V[F[f]] * w[..., None]).sum(1); Nn = (N[F[f]] * w[..., None]).sum(1); Nn /= np.linalg.norm(Nn, axis=1, keepdims=True); Ao = (ao[F[f]] * w).sum(1); Wt = (W[F[f]] * w[..., None]).sum(1); t = T[f]
    D = np.stack([(b[3] - b[2]) / np.linalg.norm(b[3] - b[2]) for b in B]); 
    for i, b in enumerate(B):
        if b[0] in ('pelvis', 'spine', 'chest', 'neck', 'head', 'jaw', 'body'): D[i] = -D[i]
    def flow(p, n, wt):
        g = wt @ D + A(0, 0, -.25)
        if comb is not None: g = comb(p, n, wt, [b[0] for b in B], g)
        g = g - (g * n).sum(1, keepdims=True) * n; return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)
    VT = np.zeros(len(V), int); VT[F.ravel()] = np.repeat(T, 3); VF = flow(V, N, W); FM = np.where(VT == 0, 1. if fur is None else fur(V, N, W, [b[0] for b in B]), 0.)
    for e in eyes: FM = FM * (.0 + 1. * ss(1.25, 3.3, np.linalg.norm(np.c_[np.abs(V[:, 0]), V[:, 1:]] - A(*e[0]) - A(0, 0, .25) * e[1][0], axis=1) / e[1][0]))      # รอบตาขนสั้นมาก ไม่บังตา
    fl = flow(P, Nn, Wt); wv = P + (np.stack([ns(P, 22, s) for s in (3, 5, 7)], 1) - .5) * .012; q = wv - fl * (wv * fl).sum(1, keepdims=True) * (1 - stroke / flow_len); st = .6 * ns(q, 1 / stroke, 1) + .4 * ns(q, 1 / stroke / 2.3, 2)
    C = dict(P=P, N=Nn, W=Wt, B=[b[0] for b in B], st=st, t=t, J=J, eyes=eyes, ao=Ao); TX = []
    for c in coats:
        rgb = col(C, c); body = (t == 0) | (t >= 100); rgb = np.where(body[:, None], rgb * (.84 + .32 * st)[:, None] * (.50 + .50 * Ao ** .8)[:, None], rgb); im = np.zeros((tex, tex, 3)); im[m] = np.clip(rgb, 0, 1); im[~m] = im[m].mean(0); TX.append((im * 255).round().astype(np.uint8))
    # โมเดลเบา: ลดหน้าจากตัวเดิม เก็บ uv
    me = o.data; kd_v = V.copy(); lo = o.copy(); lo.data = me.copy(); bpy.context.scene.collection.objects.link(lo); decim(lo, tris[1]); lv, lf = arr(lo); u = np.zeros(len(lo.data.loops) * 2); lo.data.uv_layers.active.data.foreach_get('uv', u); lu = u.reshape(-1, 3, 2); nr = np.array([np.argmin(((kd_v - p) ** 2).sum(1)) for p in lv])
    L = []
    for v, f, uu, nn, ww, ff, fm in ((V, F, uv, N, W, VF, FM), (lv, lf, lu, N[nr], W[nr], VF[nr], FM[nr])):      # แยกจุดตาม uv
        key = np.concatenate([f.reshape(-1, 1), np.round(uu.reshape(-1, 2) * 8192).astype(int)], 1); U, inv = np.unique(key, axis=0, return_inverse=True); i = U[:, 0]; g = np.argsort(-ww[i], 1)[:, :4]; gw = np.take_along_axis(ww[i], g, 1); gw /= gw.sum(1, keepdims=True); L.append((np.c_[v[i], nn[i], U[:, 1:] / 8192], g.astype(np.uint8), gw, inv.reshape(-1, 3), np.c_[ff[i], fm[i]]))
    # .blend: โมเดล + กระดูก + ภาพขน
    img = bpy.data.images.new(name, tex, tex); img.pixels.foreach_set(np.concatenate([TX[0][::1] / 255, np.ones((tex, tex, 1))], 2).astype(np.float32).ravel()); img.pack(); mt = bpy.data.materials.new('coat'); mt.use_nodes = True; ti = mt.node_tree.nodes.new('ShaderNodeTexImage'); ti.image = img; pb = mt.node_tree.nodes['Principled BSDF']; mt.node_tree.links.new(ti.outputs[0], pb.inputs[0]); pb.inputs['Roughness'].default_value = .8; me.materials.append(mt); lo.name = name + '_far'; lo.hide_render = True; lo.hide_viewport = True
    me.normals_split_custom_set_from_vertices(N.tolist()); [o.vertex_groups.new(name=b[0]) for b in B]
    for i in range(len(V)):
        for j in np.nonzero(W[i] > .01)[0]: o.vertex_groups[int(j)].add([i], float(W[i, j]), 'REPLACE')
    md = o.modifiers.new('rig', 'ARMATURE'); md.object = rig; o.parent = rig
    for i, x in enumerate(TX[1:]): g = bpy.data.images.new(f'{name}_{i + 2}', tex, tex); g.pixels.foreach_set(np.concatenate([x / 255, np.ones((tex, tex, 1))], 2).astype(np.float32).ravel()); g.pack(); g.use_fake_user = True
    os.makedirs('o', exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'o/{name}.blend'), compress=True)
    np.savez(f'o/{name}.npz', names=[b[0] for b in B], par=np.array([[b[0] for b in B].index(b[1]) if b[1] else -1 for b in B]), head=np.array([b[2] for b in B]), tail=np.array([b[3] for b in B]), tex=np.array(TX), own=int(fur is not None), eye=np.array([[*e[0], e[1][0]] for e in eyes]), **{f'{k}{i}': x for i, l in enumerate(L) for k, x in zip('vgwfh', l)}); print(name, 'hi', len(L[0][0]), 'v', len(F), 't · lo', len(L[1][0]), 'v', len(lf), 't · tex', len(TX))
def eyecol(C, c, iris, white=(.96, .96, .93), pupil=1.0, slit=False):      # ลูกตาวาวแบบอนิเมะ
    n = len(C['t']); r = np.zeros((n, 3))
    for i, (ce, ra, bone, R) in enumerate(C['eyes'], 1):
        for s in (1, -1):
            m = C['t'] == i * s
            if not m.any(): continue
            d = (C['P'][m] * A(s, 1, 1) - A(*ce)); d = d @ (R if R is not None else np.eye(3)) / np.broadcast_to(ra, 3); x, z = d[:, 0], d[:, 2]; q = np.hypot(x, z); f = d[:, 1] > 0
            pq = np.hypot(x / (.30 if slit else 1), z) if slit else q; col = mix(np.broadcast_to(A(*iris) * .55, (m.sum(), 3)), np.clip(A(*iris) * 1.35, 0, 1), ss(.5, -.6, z)); col = mix(col, A(.02, .018, .03), ss(.50 * pupil + .06, .50 * pupil - .04, pq)); col = mix(col, A(.03, .025, .035), ss(.80, .90, q)); hx = np.hypot((x * s + .26), z - .34); h2 = np.hypot((x * s - .26), z + .30); col = mix(col, A(1, 1, 1), ss(.25, .19, hx)); col = mix(col, A(.85, .92, 1), .75 * ss(.14, .09, h2)); col[~f] = A(.03, .025, .035); r[m] = col
    return r
