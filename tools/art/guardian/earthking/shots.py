# ภาพตรวจจาก earthking.blend: python shots.py [stage|pose|low|close] → stage2.png pose.png low.png close.png (compare.png เมื่อมี REF)
import sys, os, math, tempfile, numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import bpy
from mathutils import Vector, Matrix
from PIL import Image
from gkit import Rig, rv, both
OUT = os.environ.get('O', '.') + '/earthking'; BG = (12, 10, 12); A = lambda *v: np.array(v, float)
def load(lod='h'):
    bpy.ops.wm.open_mainfile(filepath=HD + '/earthking.blend'); S = bpy.context.scene
    for l in 'hl': o = bpy.data.objects[f'earthking_{l}']; o.hide_render = o.hide_viewport = l != lod
    bpy.data.objects['rig'].hide_render = True
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.24, .21, .22, 1); mx.inputs[7].default_value = (.012, .010, .012, 1); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(mx.outputs[2], bg.inputs[0])
    for rot, e, col in (((.85, 0, 2.6), 3.4, (1, .95, .88)), ((1.2, 0, 4.4), 1.8, (1, .72, .45)), ((1.0, 0, .5), 2.0, (.8, .85, 1))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = col; o = bpy.data.objects.new('s', l); o.rotation_euler = rot; S.collection.objects.link(o)
    S.render.engine = 'CYCLES'; S.cycles.samples = 12; S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.view_settings.view_transform = 'Standard'; S.render.threads_mode = 'FIXED'; S.render.threads = 2
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co; return S
T = tempfile.mkdtemp()
def shot(az, el, t, size, w, h, ortho=True):
    S = bpy.context.scene; co = S.camera; c = co.data; z, e, t = math.radians(az), math.radians(el), Vector(t); d = 14 if ortho else size; co.location = t + Vector((math.cos(z) * math.cos(e), math.sin(z) * math.cos(e), math.sin(e))) * d; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler()
    c.type = 'ORTHO' if ortho else 'PERSP'; c.ortho_scale = size; c.lens = 50; S.render.resolution_x, S.render.resolution_y = w, h; f = f'{T}/{len(os.listdir(T))}.png'; S.render.filepath = f; bpy.ops.render.render(write_still=True); return Image.open(f).convert('RGB')
def stage():
    load(); R = Image.new('RGB', (1600, 940), BG)
    for i, (az, el) in enumerate(((90, 3), (180, 3), (270, 3), (58, 10))): R.paste(shot(az, el, (0, -.05, 1.84), 4.0, 400, 470), (i * 400, 0))
    R.paste(shot(78, 0, (0, .5, 2.92), 1.55, 520, 470), (0, 470)); R.paste(shot(48, 8, (1.20, .18, 1.45), 1.35, 520, 470), (520, 470)); R.paste(shot(68, -6, (0, 0, 1.9), 7.6, 400, 470, False), (1040, 470))
    tiny = shot(90, 0, (0, 0, 1.8), 4.0, 140, 140); R.paste(tiny, (1450, 600)); R.paste(tiny.resize((70, 70), Image.LANCZOS), (1490, 760)); R.save(OUT + '/stage2.png')
    ref = os.environ.get('REF')
    if ref:
        a = Image.open(ref).convert('RGB').crop((575, 0, 1135, 275)).resize((1200, 589), Image.LANCZOS); Q = Image.new('RGB', (1600, 589 + 470), BG); Q.paste(a, (0, 0)); Q.paste(R.crop((0, 0, 1600, 470)), (0, 589)); Q.save(OUT + '/compare.png')
def close():      # ภาพใกล้ตรวจรอยโหว่
    load(); R = Image.new('RGB', (1600, 1000), BG)
    V = ((5, 0, (0, .5, 2.9), 1.3), (90, -35, (0, .6, 2.6), 1.4), (135, 5, (0, -.2, 2.75), 1.6), (30, -5, (.75, .1, 2.2), 1.2), (90, -55, (0, 0, 1.6), 2.0), (10, -10, (1.25, .2, 1.35), 1.2), (120, 15, (.7, .2, .4), 1.4), (215, 25, (0, -.8, 2.6), 1.9))
    for i, (az, el, t, sz) in enumerate(V): R.paste(shot(az, el, t, sz, 400, 500), (i % 4 * 400, i // 4 * 500))
    R.save(OUT + '/close.png')
def hand():      # กำปั้นขวา 4 มุม
    load(); R = Image.new('RGB', (1600, 450), BG)
    for i, (az, el) in enumerate(((90, 0), (45, 10), (0, 5), (140, 0))): R.paste(shot(az, el, (1.25, .12, 1.40), 1.1, 400, 450), (i * 400, 0))
    R.save(OUT + '/hand.png')
def low():
    load('l'); R = Image.new('RGB', (1600, 470), BG)
    for i, (az, el) in enumerate(((90, 3), (270, 3), (58, 10))): R.paste(shot(az, el, (0, -.05, 1.84), 4.0, 440, 470), (i * 440, 0))
    R.paste(shot(90, 0, (0, 0, 1.8), 4.0, 220, 220), (1350, 120)); R.save(OUT + '/low.png')
# ---------- ท่าทดสอบ ----------
def half(M, k=.5):
    q = Matrix(M.tolist()).to_quaternion(); ax, an = q.to_axis_angle(); return np.array(Matrix.Rotation(an * k, 3, ax))
def frame(d, pole):
    d = d / np.linalg.norm(d); p = pole - d * (pole @ d); p /= np.linalg.norm(p); return np.stack([d, p, np.cross(d, p)], 1)
def ik(rig, L, up, lo, end, target, pole, restpole, loc):      # สองท่อน: หมุน up/lo ให้ปลาย (หัวกระดูก end) ถึง target
    G, X = rig.fk(L, loc); a, b, e = rig.H[up], rig.H[lo], rig.H[end]; l1, l2 = np.linalg.norm(b - a), np.linalg.norm(e - b); S = X[up]; u = target - S; d = min(np.linalg.norm(u), l1 + l2 - .002); u = u / np.linalg.norm(u)
    ca = max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))); v = pole - u * (pole @ u); v /= np.linalg.norm(v); E = S + u * ca * l1 + v * math.sqrt(1 - ca * ca) * l1; W = S + u * d
    Gu = frame(E - S, pole) @ frame(b - a, restpole).T; Gl = frame(W - E, pole) @ frame(e - b, restpole).T; L[up] = G[rig.P[up]].T @ Gu; L[lo] = Gu.T @ Gl; return Gl
def poses(rig):
    L = {}; both(L, 'clavicle', (0, -14, 0)); both(L, 'shoulder', (0, -122, 0)); both(L, 'pauldron', (0, -42, 0)); both(L, 'elbow', (0, -14, 0)); yield L, A(0, 0, 0)
    L = {}; loc = A(0, -.14, -.76); both(L, 'clavicle', (0, 14, 14))
    for n, a in (('spine1', -12), ('spine2', -12), ('spine3', -11), ('chest', -9), ('neck', 16), ('head', 20)): L[n] = rv((a, 0, 0))
    for sd, m in (('R', 1), ('L', -1)):
        M = A(m, 1, 1); Gl = ik(rig, L, f'thigh.{sd}', f'shin.{sd}', f'foot.{sd}', rig.H[f'foot.{sd}'], A(.45 * m, 1, 0), A(0, 1, 0), loc); L[f'foot.{sd}'] = Gl.T
        ik(rig, L, f'shoulder.{sd}', f'elbow.{sd}', f'wrist.{sd}', A(1.08, .80, .19) * M, A(m, -.5, .3), A(0, -1, 0), loc)
        L[f'twist.{sd}'] = np.eye(3); G, _ = rig.fk(L, loc); L[f'wrist.{sd}'] = G[f'twist.{sd}'].T @ rv((14, 0, 0)); L[f'pauldron.{sd}'] = half(L[f'shoulder.{sd}'], .4)
    L['blade1'] = rv((-22, 0, 0)); yield L, loc
    L = {n: rv((0, 0, 10)) for n in ('spine1', 'spine2', 'spine3', 'chest')}; yield L, A(0, 0, 0)
    L = {'neck': rv((0, 0, 20)), 'head': rv((0, 0, 28)), 'jaw': rv((-14, 0, 0))}; yield L, A(0, 0, 0)
def apply(rig, L, loc):
    for n in rig.N:
        pb = rig.ob.pose.bones[n]; pb.rotation_mode = 'QUATERNION'; l = L.get(n, np.eye(3)); pb.rotation_quaternion = Matrix((rig.B[n].T @ l @ rig.B[n]).tolist()).to_quaternion()
    rig.ob.pose.bones['root'].location = Vector((rig.B['root'].T @ loc).tolist()); bpy.context.view_layer.update()
def pose():
    load(); rig = Rig(bpy.data.objects['rig']); R = Image.new('RGB', (1600, 940), BG)
    for i, (L, loc) in enumerate(poses(rig)):
        apply(rig, L, loc)
        ev = bpy.data.objects['earthking_h'].evaluated_get(bpy.context.evaluated_depsgraph_get()).data; V = np.zeros(len(ev.vertices) * 3); ev.vertices.foreach_get('co', V); V = V.reshape(-1, 3); print('pose', i, 'zmin %.3f' % V[:, 2].min(), 'handmin %.3f' % V[np.abs(V[:, 0]) > .95][:, 2].min())
        V = (((90, 4), (150, 8)), ((65, 12), (180, 5)), ((90, 6), (270, 8)), ((90, 6), (40, 8)))[i]; t, sz = ((0, 0, 2.15), 4.5) if i == 0 else ((0, .2, 1.6), 4.3) if i < 3 else ((0, .3, 2.75), 2.2)
        for j, (az, el) in enumerate(V): R.paste(shot(az, el, t, sz, 400, 470), (i * 400, j * 470))
    R.save(OUT + '/pose.png')
if __name__ == '__main__':
    for k in sys.argv[1:] or ['stage', 'pose', 'low', 'close']: dict(stage=stage, pose=pose, low=low, close=close, hand=hand)[k]()
