from kit import *
RK = (.50, .485, .47); TOPG = (.30, .50, .14)
def remesh(P, obs, vx, smooth=2, disp=None):      # รวมก้อนเป็นผิวเดียว (Voxel Remesh ของ Blender) แล้วดันรายละเอียด
    J = bmesh.new()
    for b in obs: me = bpy.data.meshes.new('t'); b.to_mesh(me); J.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new('r'); J.to_mesh(me); ob = bpy.data.objects.new('r', me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('v', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vx; m.use_smooth_shade = True; s = ob.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = smooth
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); b = bmesh.new(); b.from_mesh(e.to_mesh()); e.to_mesh_clear(); bpy.data.objects.remove(ob); b.normal_update()
    if disp:
        N = [v.normal.copy() for v in b.verts]
        for v, n in zip(b.verts, N): v.co += n * disp(v.co, n)
    return b
def deci(b, ratio):
    me = bpy.data.meshes.new('d'); b.to_mesh(me); ob = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); o = bmesh.new(); o.from_mesh(e.to_mesh()); e.to_mesh_clear(); bpy.data.objects.remove(ob); return o
def strata(k=.13, f=1.0):      # ชั้นหิน ร่องแตก
    def d(p, n):
        z = p.z * 1.35 * f + .5 * noise.noise(p * .35); s = abs(z % 1 - .5) * 2; c = noise.noise(p * 1.7 * f); w = max(0, 1 - abs(noise.noise(Vector((p.x * .8, p.y * .8, p.z * .18)) * f)) * 9)
        return k * ((s ** .5 - .6) * (1 - abs(n.z)) + .8 * c - .9 * w * (1 - abs(n.z) * .7)) + .35 * k * noise.noise(p * 4.2 * f)
    return d
def grassy(t=.62):      # สีผิวบนเป็นหญ้า/มอส
    def f(c, n): m = max(0, min(1, (n.z - t + .22 * noise.noise(c * 1.4)) * 5)); return (lerp(1, .62, m), lerp(1, 1.0, m), lerp(1, .34, m))
    return f
def tuft(P, x, y, z, r, sd): P.add(rock(P, r, sd, (1, 1, .55), 0, P.seg(2, 1), .3), 4, (.24, .42, .11), 'box', 80, lambda c, n: .75 + .45 * max(0, n.z), T_(x, y, z))
# ซุ้มหินธรรมชาติ: เดินลอดใต้ ปีนหินขั้นบันไดขึ้นไปยืนบนสันได้
def arch(P):
    A = []; n = 15
    for i in range(n): t = math.pi * i / (n - 1); r = 1.55 + .75 * abs(math.cos(t)) ** 2 + .25 * math.sin(i * 2.7); A.append(rock(P, r, i + 3, (1.1, 1.05, .92), 5, 3)); bmesh.ops.translate(A[-1], vec=(6.6 * math.cos(t), .5 * math.sin(i * 1.3), 6.0 * math.sin(t) ** .8 - .3), verts=A[-1].verts)
    for x, y, r, z in ((-8.2, .6, 2.4, .4), (8.0, -.7, 2.6, .5), (-6.9, -1.7, 1.7, 0), (7.4, 1.9, 1.8, .2)): b = rock(P, r, int(r * 100), (1.1, 1, 1), 6, 3); bmesh.ops.translate(b, vec=(x, y, z), verts=b.verts); A.append(b)
    b = remesh(P, A, .24, 2, strata(.16)); g = b; b = b if P.hi else deci(b, .10); b = deci(b, .62) if P.hi else b; P.add(b, 9, RK, 'box', 60, grassy()); P.S.append(dict(t='g', ob=[g], h=.35, nc=0)); return arch_steps(P)
def arch_steps(P):      # ก้อนหินเรียงเป็นขั้นจากพื้นขึ้นสันซุ้ม (ห่างกันกระโดดถึง)
    for i, (x, y, z, r) in enumerate(((11.6, -4.6, .55, 1.05), (12.9, -2.7, 1.35, 1.15), (13.0, -.4, 2.2, 1.2), (11.9, 1.5, 3.05, 1.15), (10.2, 2.2, 3.9, 1.05), (8.5, 1.9, 4.7, .9))):
        A = [rock(P, r, 40 + i, (1.12, 1.05, .8), 4, 3)]; bmesh.ops.translate(A[0], vec=(0, 0, -r * .62), verts=A[0].verts); k = 0; h = z - r * 1.0
        while h > -.4: b = rock(P, r * (1.0 + .10 * k), 60 + i * 7 + k, (1.0, 1.0, .85), 5, 3); bmesh.ops.translate(b, vec=(.12 * math.sin(k * 2.1 + i), .12 * math.cos(k * 1.7), h - z), verts=b.verts); A.append(b); h -= r * .95; k += 1
        b = remesh(P, A, .16, 3, strata(.07, 1.6)); top = z
        for v in b.verts: v.co.z = min(v.co.z, -.02 + .035 * noise.noise(v.co * 1.5)); v.co += Vector((x, y, z))
        P.S.append(dict(t='g', ob=[b], h=.25, nc=0)); P.add(deci(b, .42 if P.hi else .10), 9, tint(RK, .94 + .04 * (i % 3)), 'box', 60, grassy(.7))
def boulder(P, sd, r, sz):
    A = [rock(P, r, sd, sz, 7, 4)]; b2 = rock(P, r * .62, sd + 9, (1, 1, .8), 6, 3); bmesh.ops.translate(b2, vec=(r * .85, r * .35, -r * .2), verts=b2.verts); A.append(b2); b = remesh(P, A, r * .062, 1, strata(r * .05, 1.7 / r)); P.S.append(dict(t='g', ob=[b], h=.25, nc=0)); P.add(deci(b, .5 if P.hi else .08), 9, RK, 'box', 60, grassy())
    for v in b.verts: pass
def boulder1(P): boulder(P, 5, 1.5, (1.15, 1, .85))
def boulder2(P): boulder(P, 12, 2.1, (1.0, 1.1, 1.25))
# ---------- เกาะลอย ----------
def isle_shape(P, r, sd, d, top=.10, vx=.2):
    R = random.Random(sd); A = []; a = rock(P, 1, sd, (r, r, r * .30), 0, 4, .10); bmesh.ops.translate(a, vec=(0, 0, -r * .28), verts=a.verts); A.append(a)
    for i in range(int(5 + r * 2)): g, q = R.random() * TAU, r * .72 * math.sqrt(R.random()); k = (1 - q / r) ; b = rock(P, r * (.26 + .22 * R.random()), sd * 7 + i, (.8, .8, 1.1 + d * k * 1.6), 5, 3); bmesh.ops.translate(b, vec=(q * math.cos(g), q * math.sin(g), -r * (.40 + d * k * .62)), verts=b.verts); A.append(b)
    b = remesh(P, A, vx, 2, strata(.05 + r * .018, 1.4 / max(1, r * .45)))
    for v in b.verts:
        if v.co.z > -top: v.co.z = -top * .5 + .05 * noise.noise(v.co * .9) * min(1, r / 2) + (v.co.z + top) * .05
        q = math.hypot(v.co.x, v.co.y)
        if v.co.z > -top * 1.2 and q < r * .8: v.co.z = lerp(v.co.z, 0 + .05 * noise.noise(v.co * .7) * min(1, r / 3), .8)
    return b
def isle_top(c, n): m = max(0, min(1, (n.z - .55 + .2 * noise.noise(c * 1.6)) * 5)) * max(0, min(1, (c.z + .55) * 3)); return (lerp(1, .56, m), lerp(1, 1.04, m), lerp(1, .26, m))
def fstone(P, sd, r):
    b = isle_shape(P, r, sd, 1.25, .12, r * .085); P.S.append(dict(t='g', ob=[b], h=.2, nc=0)); P.add(deci(b, .5 if P.hi else .09), 9, RK, 'box', 60, isle_top)
    for i in range(P.seg(5, 2)): g = P.rr(0, TAU); q = r * P.rr(.55, .8); tuft(P, q * math.cos(g), q * math.sin(g), .02, P.rr(.12, .24), i + sd)
    crystal_(P, .0, .0, -r * 1.75, r * .75, r * .16)
def crystal_(P, x, y, z, h, r, col=(.12, .72, .95)): P.add(lathe_([(0, -.1 * h), (r * .8, 0), (r, h * .55), (r * .55, h * .82), (0, h)], 6), 10, col, 'box', 10, lambda c, n: .6 + .6 * max(0, n.z * .5 + .5), T_(x, y, z, 0, math.pi))
lathe_ = lathe
def fstone1(P): fstone(P, 3, 1.25)
def fstone2(P): fstone(P, 8, 1.6)
def skyisle(P):      # เกาะใหญ่ มีศาลาคริสตัล
    from m_castle import column, crystal, SLAB as SL, rubble
    b = isle_shape(P, 6.4, 21, .34, .25, P.seg(.26, .3)); P.S.append(dict(t='g', ob=[b], h=.4, nc=0)); P.add(deci(b, .42 if P.hi else .07), 9, RK, 'box', 60, isle_top); n = 8
    for r, z in ((3.3, .16), (2.9, .32)): P.add(lathe([(0, z), (r - .05, z), (r, z - .05), (r, -.3)], P.seg(32, 8)), 20, tint(SL, .92), 'box', 25); P.cyl(0, 0, r, -.3, z)
    k0 = len(P.parts); s0 = len(P.S)
    for i in range(n):
        a = TAU * (i + .5) / n
        if i in (3, 5): column(P, 2.45 * math.cos(a), 2.45 * math.sin(a), 1.4 if i == 3 else .8, .22, True, i)
        else: column(P, 2.45 * math.cos(a), 2.45 * math.sin(a), 3.0, .22, False, i)
    for i in range(n):
        a0, a1 = TAU * (i + .5) / n, TAU * (i + 1.5) / n
        if i in (2, 3, 4, 5): continue
        x0, y0, x1, y1 = 2.45 * math.cos(a0), 2.45 * math.sin(a0), 2.45 * math.cos(a1), 2.45 * math.sin(a1); block(P, (x0 + x1) / 2, (y0 + y1) / 2, 3.60, math.hypot(x1 - x0, y1 - y0) + .22, .46, .36, math.atan2(y1 - y0, x1 - x0), SL, 20, .04, i); P.box((x0 + x1) / 2, (y0 + y1) / 2, math.atan2(y1 - y0, x1 - x0), math.hypot(x1 - x0, y1 - y0) / 2 + .1, .23, 3.42, 3.78)
    for r, z in ((.95, .5), (.65, .72)): P.add(lathe([(0, z), (r - .04, z), (r, z - .04), (r, .2)], 8), 20, SL, 'box', 25); P.cyl(0, 0, r * .96, .1, z)
    P.add(lathe([(.50, .725), (.56, .725), (.56, .74), (.50, .74)], P.seg(32, 10)), 10, (.10, .62, .95), 'box', 20); crystal(P, 0, 0, 1.15, 1.35, .30, (.20, .95, .85)); P.L.append([0, 1.7, 0]); rubble(P, -2.2, 2.6, 1.0, 9, .18, .4, z=.05)
    for i, (a, q) in enumerate(((.4, 4.9), (1.5, 5.1), (2.9, 4.8), (4.0, 5.0), (5.2, 4.7))): tuft(P, q * math.cos(a), q * math.sin(a), .1, P.rr(.35, .6), i)
    for i in range(5): a = i * 1.3; crystal_(P, 2.2 * math.cos(a), 2.2 * math.sin(a), -4.3 - .4 * (i % 3), 1.5, .3)
    P.T.append([4, 4.3 * math.cos(3.6), -.02, 4.3 * math.sin(3.6), .62, 1.0]); P.T.append([5, 4.4 * math.cos(.95), -.02, 4.4 * math.sin(.95), .5, 2.0])
MODELS = dict(arch=(arch, 0), boulder1=(boulder1, 0), boulder2=(boulder2, 0), fstone1=(fstone1, None), fstone2=(fstone2, None), skyisle=(skyisle, None))
