# ภาพตรวจจาก thundergod.blend: python shots.py [stage|pose|low|close] → stage2.png pose.png low.png close.png (compare.png เมื่อมี REF)
import sys, os, math, tempfile, numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import bpy
from mathutils import Vector, Matrix
from PIL import Image
from gkit import Rig, rv
import body as B, rig as RG
from body import A, nrm, rot, lerp
OUT = os.environ.get('O', '.') + '/thundergod'; BG = (14, 12, 18); MX = A(-1, 1, 1); T = tempfile.mkdtemp()
def load(lod='h'):
    bpy.ops.wm.open_mainfile(filepath=HD + '/thundergod.blend'); S = bpy.context.scene
    for n, l in (('thundergod_h', 'h'), ('hammer', 'h'), ('thundergod_l', 'l'), ('hammer_l', 'l')): o = bpy.data.objects[n]; o.hide_render = o.hide_viewport = l != lod
    bpy.data.objects['rig'].hide_render = True
    rg = bpy.data.objects['rig']
    if rg.animation_data: rg.animation_data.action = None      # ภาพนิ่งใช้ท่าพัก
    for pb in rg.pose.bones: pb.matrix_basis.identity()
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.24, .22, .27, 1); mx.inputs[7].default_value = (.010, .009, .014, 1); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(mx.outputs[2], bg.inputs[0])
    for r_, e, col in (((.85, 0, 2.6), 3.4, (1, .95, .90)), ((1.2, 0, 4.4), 1.7, (.75, .60, 1.)), ((1.0, 0, .5), 2.2, (.85, .88, 1))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = col; o = bpy.data.objects.new('s', l); o.rotation_euler = r_; S.collection.objects.link(o)
    S.render.engine = 'CYCLES'; S.cycles.samples = 12; S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.view_settings.view_transform = 'Standard'; S.render.threads_mode = 'FIXED'; S.render.threads = 2
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co
    return Rig(bpy.data.objects['rig'])
def shot(az, el, t, size, w, h, ortho=True):
    S = bpy.context.scene; co = S.camera; c = co.data; z, e, t = math.radians(az), math.radians(el), Vector(t); d = 12 if ortho else size; co.location = t + Vector((math.cos(z) * math.cos(e), math.sin(z) * math.cos(e), math.sin(e))) * d; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler()
    c.type = 'ORTHO' if ortho else 'PERSP'; c.ortho_scale = size; c.lens = 50; S.render.resolution_x, S.render.resolution_y = w, h; f = f'{T}/{len(os.listdir(T))}.png'; S.render.filepath = f; bpy.ops.render.render(write_still=True); return Image.open(f).convert('RGB')
# ---------- ท่าทดสอบ ----------
def half(M, k=.5):
    q = Matrix(M.tolist()).to_quaternion(); ax, an = q.to_axis_angle(); return np.array(Matrix.Rotation(an * k, 3, ax))
def frame(d, pole):
    d = nrm(d); p = nrm(pole - d * (pole @ d)); return np.stack([d, p, np.cross(d, p)], 1)
def ik(rig, L, up, lo, end, target, pole, restpole, loc):      # สองท่อน: ให้หัวกระดูก end ถึง target · คืนทิศรวมท่อนล่าง
    G, X = rig.fk(L, loc); a, b, e = rig.H[up], rig.H[lo], rig.H[end]; l1, l2 = np.linalg.norm(b - a), np.linalg.norm(e - b); S = X[up]; u = target - S; d = min(np.linalg.norm(u), l1 + l2 - .002); u = nrm(u)
    ca = max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))); v = nrm(pole - u * (pole @ u)); E = S + u * ca * l1 + v * math.sqrt(1 - ca * ca) * l1; W = S + u * d
    Gu = frame(E - S, pole) @ frame(b - a, restpole).T; Gl = frame(W - E, pole) @ frame(e - b, restpole).T; L[up] = G[rig.P[up]].T @ Gu; L[lo] = Gu.T @ Gl; return Gl
def swing_twist(M, ax):      # แยกส่วนบิดรอบแกน ax
    q = Matrix(M.tolist()).to_quaternion(); v = A(q.x, q.y, q.z); p = ax * (v @ ax); n = math.sqrt(q.w ** 2 + p @ p)
    return 2 * math.atan2((v @ ax) / n, q.w / n) if n > 1e-9 else 0.
def arm(rig, L, loc, sd, wrist, Gw, pole):      # IK แขน + กระดูกบิดรับครึ่งหนึ่งของการหมุนข้อมือ
    Gl = ik(rig, L, f'shoulder.{sd}', f'elbow.{sd}', f'wrist.{sd}', wrist, pole, A(0, -1, 0), loc)
    ax = nrm(rig.H[f'wrist.{sd}'] - rig.H[f'elbow.{sd}']); R = Gl.T @ Gw; an = swing_twist(R, ax); an = (an + math.pi) % (2 * math.pi) - math.pi; tw = rot(ax, an * .6); L[f'twist.{sd}'] = tw; L[f'wrist.{sd}'] = tw.T @ R
    L[f'pauldron.{sd}'] = half(L[f'shoulder.{sd}'], .28); return Gl
def two_hands(rig, L, loc, R, d, poleR, poleL):      # R = จุดจับมือขวา, d = ท้าย → หัว · คืนความคลาดของมือซ้าย (ม.)
    d = nrm(d); G, X = rig.fk(L, loc); a = B.FIST_AXIS; e1 = A(*(B.WRI - B.GRIP)); e1 = nrm(e1 - a * (e1 @ a)); e1L = e1 * MX
    def wframe(sd, grip, e_rest, toward):
        q = nrm(toward - grip); q = nrm(q - d * (q @ d)); Gw = np.stack([d, q, np.cross(d, q)], 1) @ np.stack([a, e_rest, np.cross(a, e_rest)], 1).T
        return Gw, grip - Gw @ ((B.GRIP - B.WRI) * (MX if sd == 'L' else A(1, 1, 1)))
    PL = R - d * (RG.GRIP_L - RG.GRIP_R)
    for sd, grip, er, pole in (('R', R, e1, poleR), ('L', PL, e1L, poleL)):
        Gw, W = wframe(sd, grip, er, X[f'shoulder.{sd}']); arm(rig, L, loc, sd, W, Gw, pole)
    L.update(RG.grip_left()); G, X = rig.fk(L, loc)
    head = X['wrist.R'] + G['wrist.R'] @ (B.GRIP - rig.H['wrist.R']) + G['wrist.R'] @ a * RG.GRIP_R; dd = G['wrist.R'] @ a
    pl = X['wrist.L'] + G['wrist.L'] @ ((B.GRIP - B.WRI) * MX); return float(np.linalg.norm(pl - (head - dd * RG.GRIP_L)))
def clav(L, up, fwd):
    L['clavicle.R'] = rv((0, -up, fwd)); L['clavicle.L'] = rv((0, up, -fwd))
def poses(rig):
    # 1) ถือสองมือเฉียง
    L = {}; loc = A(0, 0, -.04); clav(L, 4, 14); legs(rig, L, loc)
    e = two_hands(rig, L, loc, A(.30, .50, 1.55), A(.72, .12, .62), A(1, -.5, -.6), A(-1, -.5, -.6)); yield 'two-hand', L, loc, e
    # 2) ยกเหนือหัว
    L = {}; loc = A(0, 0, -.02); clav(L, 30, 4); L['chest'] = rv((5, 0, 0)); legs(rig, L, loc)
    e = two_hands(rig, L, loc, A(.40, .36, 3.02), A(1, 0, .05), A(1, -.2, -.1), A(-1, -.2, -.1))
    for sd in 'RL': L[f'pauldron.{sd}'] = half(L[f'shoulder.{sd}'], .12)
    yield 'overhead', L, loc, e
    # 3) ย่อลึก
    L = {}; loc = A(0, -.10, -.48); clav(L, 4, 14)
    for n, a_ in (('spine1', -8), ('spine2', -7), ('chest', -6), ('neck', 9), ('head', 10)): L[n] = rv((a_, 0, 0))
    for c, k in (('front', -1), ('back', 1)):
        L[f'{c}1'] = rv((-42 * k if c == 'back' else 38, 0, 0)); L[f'{c}2'] = rv((12 * k if c == 'back' else 12, 0, 0))
    for sd, m in (('R', 1), ('L', -1)): L[f'side1.{sd}'] = rv((0, -40 * m, 0))
    legs(rig, L, loc); e = two_hands(rig, L, loc, A(.30, .66, 1.12), A(.75, .35, .45), A(1, -.5, -.4), A(-1, -.5, -.4)); yield 'squat', L, loc, e
    # 4) บิดตัว 40 องศา
    L = {n: rv((0, 0, 10)) for n in ('spine1', 'spine2', 'chest')}; L['hips'] = rv((0, 0, 10)); loc = A(0, 0, -.06); clav(L, 4, 14); legs(rig, L, loc)
    G, X = rig.fk(L, loc); Rz = rv((0, 0, 40)); e = two_hands(rig, L, loc, Rz @ A(.30, .50, 1.55), Rz @ A(.72, .12, .62), Rz @ A(1, -.5, -.6), Rz @ A(-1, -.5, -.6)); yield 'twist40', L, loc, e
def legs(rig, L, loc):
    for sd, m in (('R', 1), ('L', -1)):
        Gl = ik(rig, L, f'thigh.{sd}', f'shin.{sd}', f'foot.{sd}', rig.H[f'foot.{sd}'], A(.35 * m, 1, 0), A(0, 1, 0), loc); G, _ = rig.fk(L, loc); L[f'foot.{sd}'] = G[f'shin.{sd}'].T
def apply(rig, L, loc):
    for n in rig.N:
        pb = rig.ob.pose.bones[n]; pb.rotation_mode = 'QUATERNION'; l = L.get(n, np.eye(3)); pb.rotation_quaternion = Matrix((rig.B[n].T @ l @ rig.B[n]).tolist()).to_quaternion()
    rig.ob.pose.bones['root'].location = Vector((rig.B['root'].T @ np.asarray(loc, float)).tolist()); bpy.context.view_layer.update()
def verts(name):
    o = bpy.data.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get()); me = o.data; V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); return V.reshape(-1, 3)
def stretch():      # ด่านตัวเลข: ขอบยืด > 4 เท่า และ > 4 ซม.
    o = bpy.data.objects['thundergod_h']; E = np.zeros(len(o.data.edges) * 2, int); o.data.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); R = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', R); R = R.reshape(-1, 3); V = verts('thundergod_h')
    a = np.linalg.norm(R[E[:, 0]] - R[E[:, 1]], axis=1); b = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); bad = (b > 4 * a) & (b > .04)
    if bad.any():
        names = [g.name for g in o.vertex_groups]; from collections import Counter
        print('  bad at', Counter(names[max(o.data.vertices[i].groups, key=lambda g: g.weight).group] for i in E[bad, 0]).most_common(6))
    return int(bad.sum()), float((b - a).max())
def pose():
    rig = load(); R = Image.new('RGB', (1600, 940), BG)
    for i, (name, L, loc, err) in enumerate(poses(rig)):
        apply(rig, L, loc); bad, mx = stretch(); V = verts('thundergod_h'); print('pose', name, 'grip_err %.4f m' % err, 'bad_edges', bad, 'max_growth %.3f' % mx, 'zmin %.3f' % V[:, 2].min())
        t = (0, .1, 1.75 if name == 'overhead' else 1.35 if name == 'squat' else 1.55); sz = 4.1 if name == 'overhead' else 3.6
        for j, (az, el) in enumerate(((90, 4), (45, 10))): R.paste(shot(az, el, t, sz, 400, 470), (i * 400, j * 470))
    R.save(OUT + '/pose.png')
def stage():
    rig = load(); R = Image.new('RGB', (1600, 1060), BG); t = (0, -.2, 1.55); sz = 3.45
    for i, (az, el) in enumerate(((90, 2), (0, 2), (270, 2), (55, 8))):
        im = shot(az, el, t, sz, 400, 500)
        if i == 1: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        R.paste(im, (i * 400, 0))
    R.paste(shot(76, 2, (0, .2, 2.34), 1.15, 560, 560), (0, 500))
    R.paste(shot(66, -4, (0, -.2, 1.6), 6.4, 400, 500, False), (1150, 560))
    tiny = shot(90, 0, t, sz, 140, 140); R.paste(tiny, (1050, 700)); R.paste(tiny.resize((70, 70), Image.LANCZOS), (1085, 870))
    gen = poses(rig); name, L, loc, err = next(gen); apply(rig, L, loc)
    R.paste(shot(74, 6, (.14, .48, 1.42), 1.25, 480, 560), (565, 500))
    R.save(OUT + '/stage2.png')
    ref = os.environ.get('REF')
    if ref:
        apply(rig, {}, (0, 0, 0)); a = Image.open(ref).convert('RGB').crop((570, 15, 1135, 260)).resize((1600, 694), Image.LANCZOS); Q = Image.new('RGB', (1600, 694 + 640), BG); Q.paste(a, (0, 0))
        for i, az in enumerate((90, 0, 270)):
            im = shot(az, 2, t, 3.25, 533, 640)
            if i == 1: im = im.transpose(Image.FLIP_LEFT_RIGHT)
            Q.paste(im, (i * 533, 694))
        Q.save(OUT + '/compare.png')
def low():
    load('l'); R = Image.new('RGB', (1600, 500), BG); t = (0, -.2, 1.55)
    for i, (az, el) in enumerate(((90, 2), (270, 2), (55, 8))): R.paste(shot(az, el, t, 3.45, 450, 500), (i * 450, 0))
    R.paste(shot(90, 0, t, 3.45, 220, 220), (1365, 140)); R.save(OUT + '/low.png')
def close():      # ภาพใกล้ตรวจรอยโหว่
    load(); R = Image.new('RGB', (1600, 1000), BG)
    V = ((90, 0, (0, .35, 2.3), .8), (20, -20, (0, .3, 2.1), 1.0), (30, -5, (.65, -.2, 1.95), 1.1), (55, 5, (-1.03, -.12, .9), .7), (60, 25, (.6, .1, .15), .9), (270, 10, (0, -.5, 1.9), 1.5), (90, -30, (0, .2, 1.1), 1.5), (10, 0, (1.03, -.15, .9), .7))
    for i, (az, el, t, sz) in enumerate(V): R.paste(shot(az, el, t, sz, 400, 500), (i % 4 * 400, i // 4 * 500))
    R.save(OUT + '/close.png')
if __name__ == '__main__':
    for k in sys.argv[1:] or ['stage', 'pose', 'low', 'close']: dict(stage=stage, pose=pose, low=low, close=close)[k]()
