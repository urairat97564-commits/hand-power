# ภาพตรวจจาก cosmic.blend: python shots.py [stage|pose|low|close] → stage2.png pose.png low.png close.png (compare.png เมื่อมี REF)
import sys, os, math, tempfile, numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import bpy
from mathutils import Vector, Matrix
from PIL import Image
from scipy.spatial import cKDTree
from gkit import Rig, rv
OUT = os.environ.get('O', '.') + '/cosmic'; BG = (33, 37, 47); A = lambda *v: np.array(v, float)
def load(lod='h'):
    bpy.ops.wm.open_mainfile(filepath=HD + '/cosmic.blend'); S = bpy.context.scene
    for o in bpy.data.objects:
        if o.type == 'MESH': low = o.name.endswith('_l'); o.hide_render = o.hide_viewport = low != (lod == 'l')
    bpy.data.objects['rig'].hide_render = True
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.16, .17, .24, 1); mx.inputs[7].default_value = (.016, .019, .027, 1); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(mx.outputs[2], bg.inputs[0])
    for rot, e, col in (((.85, 0, 2.6), 2.6, (1, .96, .92)), ((1.2, 0, 4.4), 1.4, (.75, .7, 1)), ((1.0, 0, .5), 1.6, (.7, .85, 1)), ((1.35, 0, 3.6), .9, (.8, .9, 1))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = col; o = bpy.data.objects.new('s', l); o.rotation_euler = rot; S.collection.objects.link(o)
    S.render.engine = 'CYCLES'; S.cycles.samples = 14; S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.cycles.transparent_max_bounces = 16; S.view_settings.view_transform = 'Standard'; S.render.threads_mode = 'FIXED'; S.render.threads = 2
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co; return S
T = tempfile.mkdtemp()
def shot(az, el, t, size, w, h):
    S = bpy.context.scene; co = S.camera; c = co.data; z, e, t = math.radians(az), math.radians(el), Vector(t); co.location = t + Vector((math.cos(z) * math.cos(e), math.sin(z) * math.cos(e), math.sin(e))) * 12; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler()
    c.type = 'ORTHO'; c.ortho_scale = size; S.render.resolution_x, S.render.resolution_y = w, h; f = f'{T}/{len(os.listdir(T))}.png'; S.render.filepath = f; bpy.ops.render.render(write_still=True); return Image.open(f).convert('RGB')
VIEWS = ((90, 0), (0, 0), (270, 0), (122, 4))
def rest():      # ท่าตั้งต้น (ไม่มีแอนิเมชัน)
    ob = bpy.data.objects['rig']
    if ob.animation_data: ob.animation_data.action = None
    for pb in ob.pose.bones: pb.matrix_basis.identity()
    bpy.context.view_layer.update()
def fullrow():
    mpp = 3.0 / 365.5; R = Image.new('RGB', (1600, 800), BG)
    for i, (az, el) in enumerate(VIEWS): R.paste(shot(az, el, (0, 0, (398 - 217) * mpp), 390 * mpp, 400, 800), (i * 400, 0))
    return R
def stage():
    load(); rest(); row = fullrow(); R = Image.new('RGB', (1600, 1400), BG); R.paste(row, (0, 0))
    R.paste(shot(78, 0, (0, 0, 2.66), .92, 600, 600), (0, 800)); R.paste(shot(100, 4, (0, 0, 2.08), 1.05, 600, 600), (600, 800))
    tiny = shot(90, 0, (0, 0, 1.52), 3.3, 220, 220); R.paste(tiny, (1290, 850)); R.paste(tiny.resize((110, 110), Image.LANCZOS), (1345, 1150)); R.save(OUT + '/stage2.png')
    ref = os.environ.get('REF')
    if ref:
        a = Image.open(ref).convert('RGB'); Q = Image.new('RGB', (1600, 1600), BG)
        for i, (x0, x1) in enumerate(((766, 965), (963, 1133), (1125, 1325), (1310, 1495))):
            q = a.crop((x0, 22, x1, 412)); q = q.resize((round(q.width * 800 / 390), 800), Image.BICUBIC); Q.paste(q, (i * 400 + 200 - q.width // 2, 0))
        Q.paste(row, (0, 800)); Q.save(OUT + '/compare.png')
def close():
    load(); rest(); R = Image.new('RGB', (1600, 1000), BG)
    V = ((90, 0, (0, 0, 2.54), .55), (35, -12, (0, 0, 2.5), .55), (45, 5, (.70, .02, 1.38), .55), (90, 0, (0, 0, 1.45), .75), (270, 8, (0, 0, 2.2), .8), (60, -30, (.3, 0, 2.15), .7), (70, 5, (.28, .1, .5), .8), (110, -35, (0, 0, 1.45), .9))
    for i, (az, el, t, sz) in enumerate(V): R.paste(shot(az, el, t, sz, 400, 500), (i % 4 * 400, i // 4 * 500))
    R.save(OUT + '/close.png')
def low():
    load('l'); rest(); R = Image.new('RGB', (1600, 800), BG)
    for i, (az, el) in enumerate(((90, 0), (0, 0), (270, 0))): R.paste(shot(az, el, (0, 0, 1.49), 3.2, 440, 800), (i * 440, 0))
    R.paste(shot(90, 0, (0, 0, 1.52), 3.3, 220, 220), (1350, 250)); R.save(OUT + '/low.png')
# ---------- ท่าทดสอบ ----------
def sym(L, n, v):      # ข้างขวาเป็นเมทริกซ์ → ข้างซ้ายกลับกระจก
    M = np.diag([-1., 1, 1]); L[n + '.R'] = v; L[n + '.L'] = M @ v @ M
def half(M, k):
    ax, an = Matrix(M.tolist()).to_quaternion().to_axis_angle(); return np.array(Matrix.Rotation(an * k, 3, ax))
def poses():
    I = np.eye(3)
    def arms(cl, sh, el, wr, extra=None):
        L = {}; sym(L, 'clavicle', cl); sym(L, 'shoulder', sh); sym(L, 'elbow', el); sym(L, 'wrist', wr); sym(L, 'pauldron', half(sh, .35)); L.update(extra or {}); return L
    yield 'beam', arms(rv((0, 0, 8)), rv((0, 0, 14)) @ rv((82, 0, 0)), rv((8, 0, 0)), rv((10, 0, 0)), {'chest': rv((-6, 0, 0))}), (90, 40)
    yield 'open', arms(rv((0, -16, 0)), rv((0, -115, 0)), rv((0, -18, 0)), I, {'head': rv((14, 0, 0))}), (90, 40)
    yield 'gather', arms(rv((0, 0, 10)), rv((0, 0, 28)) @ rv((38, -6, 0)), rv((0, 0, 26)) @ rv((72, 0, 0)), rv((0, 0, 8)), {'head': rv((-12, 0, 0)), 'neck': rv((-6, 0, 0)), 'spine2': rv((-6, 0, 0))}), (90, 35)
    L = {}; 
    for sd, m in (('R', 1), ('L', -1)):
        k = 1. if m > 0 else .55; L[f'thigh.{sd}'] = rv((42 * k, -4 * m, 0)); L[f'shin.{sd}'] = rv((-78 * k, 0, 0)); L[f'foot.{sd}'] = rv((-18 * k, 0, 0))
        for i, a in enumerate((10, 8, 4, 0, 0)): L[f'cape{i + 1}.{sd}'] = rv((-a, -a * .5 * m, 0))
    L['front1'] = rv((20, 0, 0)); L['front2'] = rv((-14, 0, 0))
    yield 'knees', L, (25, 90)
    L = {n: rv((0, 0, 35 / 3)) for n in ('spine1', 'spine2', 'chest')}; L['head'] = rv((0, 0, -14)); yield 'twist', L, (90, 45)
def apply(rig, L, loc=(0, 0, 0)):
    for n in rig.N:
        pb = rig.ob.pose.bones[n]; pb.rotation_mode = 'QUATERNION'; l = L.get(n, np.eye(3)); pb.rotation_quaternion = Matrix((rig.B[n].T @ l @ rig.B[n]).tolist()).to_quaternion()
    rig.ob.pose.bones['root'].location = Vector((rig.B['root'].T @ np.asarray(loc, float)).tolist()); bpy.context.view_layer.update()
def verts(o):
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; V = np.zeros(len(ev.vertices) * 3); ev.vertices.foreach_get('co', V); V = V.reshape(-1, 3); M = np.array(o.matrix_world); return V @ M[:3, :3].T + M[:3, 3]
def parts(o):      # กลุ่มน้ำหนักหลักของแต่ละจุด
    g = {x.index: x.name for x in o.vertex_groups}; return np.array([g[max(v.groups, key=lambda q: q.weight).group] for v in o.data.vertices])
def fit_rings(rig, L, o, dom):      # หมุนวงแหวนหาแนวที่ไม่ชนแขน/เกราะ (แอนิเมชันใช้หลักเดียวกัน)
    apply(rig, L); V = verts(o); thin = np.zeros(len(V), bool)
    for p in o.data.polygons:
        if o.data.materials[p.material_index].name.startswith('thin'): thin[list(p.vertices)] = True
    T = cKDTree(V[~thin]); rng = np.random.default_rng(3); found = {}
    for k in (1, 2):
        ro = bpy.data.objects[f'ring{k}']; base = np.array([v.co[:] for v in ro.data.vertices]); pb = rig.ob.pose.bones[f'ring{k}']; bpy.context.view_layer.update(); c = verts(ro).mean(0); W = verts(ro) - c; G = rig.fk(L)[0]['chest']
        best = (1e9, 0, np.eye(3))
        for i in range(700):
            R = np.eye(3) if i == 0 else rv(rng.normal(0, 1, 3) * (12 if i < 300 else 35)); Q = W @ (G @ R @ G.T).T + c; d, _ = T.query(Q, distance_upper_bound=.03); hit = int((d < .022).sum()); ang = math.acos(max(-1, min(1, (np.trace(R) - 1) / 2)))
            if (hit, ang) < (best[0], best[1]): best = (hit, ang, R)
            if hit == 0 and i > 300: break
        L[f'ring{k}'] = best[2]; found[k] = (best[0], round(math.degrees(best[1])))
    return found
def pose():
    load(); rest(); rig = Rig(bpy.data.objects['rig']); o = bpy.data.objects['cosmic_h']; dom = parts(o); R = Image.new('RGB', (2000, 1100), BG)
    E = np.array([e.vertices[:] for e in o.data.edges]); apply(rig, {}); V0 = verts(o); l0 = np.linalg.norm(V0[E[:, 0]] - V0[E[:, 1]], axis=1)
    arm = np.array([d.split('.')[0] in ('elbow', 'twist', 'wrist', 'index1', 'index2', 'index3', 'mid1', 'mid2', 'mid3', 'pinky1', 'pinky2', 'pinky3', 'thumb1', 'thumb2', 'thumb3') for d in dom]); leg = np.array([d.split('.')[0] in ('thigh', 'shin', 'foot') for d in dom]); cape = np.array([d.startswith('cape') for d in dom])
    for i, (name, L, az) in enumerate(poses()):
        hit = fit_rings(rig, L, o, dom); apply(rig, L); V = verts(o); l = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); bad = (l > 4 * l0) & (l > .04)
        cl = lambda m: int((cKDTree(V[m]).query(V[cape], distance_upper_bound=.02)[0] < .012).sum()) if m.any() else 0
        print('pose', name, 'bad edges', int(bad.sum()), sorted(set(dom[E[bad, 0]])), 'max ratio %.1f max stretch %.3f m' % ((l / np.maximum(l0, 1e-6))[l > .04].max(), (l - l0).max()), 'ring hits', hit, 'cape near leg', cl(leg), 'cape near arm', cl(arm), 'zmin %.3f' % V[:, 2].min())
        for j, a in enumerate(az): R.paste(shot(a, 4, (0, .1, 1.55), 3.4, 400, 550), (i * 400, j * 550))
    R.save(OUT + '/pose.png')
if __name__ == '__main__':
    for k in sys.argv[1:] or ['stage', 'pose', 'low', 'close']: dict(stage=stage, pose=pose, low=low, close=close)[k]()
