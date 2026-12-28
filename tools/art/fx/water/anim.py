# กระดูก + ท่า (ฉลาม, หนวด) ใส่ลง water.blend   ·   python anim.py = ใส่ใหม่โดยไม่ต้องอบภาพ
import sys, os, math
import numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..', HD + '/../../guardian']
from common import *
import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree
from gkit import Rig, K, rv
import tentacle as TN

def armature(md):
    name = md.name + '_rig'; sc = bpy.context.scene
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old)
    ar = bpy.data.armatures.new(name); ob = bpy.data.objects.new(name, ar); sc.collection.objects.link(ob); ob['model'] = md.name
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT'); E = {}
    for n, (h, t, p) in md.bones.items(): b = E[n] = ar.edit_bones.new(n); b.head = Vector(h); b.tail = Vector(t); b.roll = 0
    for n, (h, t, p) in md.bones.items():
        if p: E[n].parent = E[p]
    bpy.ops.object.mode_set(mode='OBJECT'); return ob
def skin(md, arm):
    parts = [p for pc in md.pieces for p in pc.parts]; kd = KDTree(sum(len(p.V) for p in parts)); pid = []
    for i, p in enumerate(parts):
        for v in p.V: kd.insert(v, len(pid)); pid.append(i)
    kd.balance(); names = list(md.bones)
    for ob in [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.get('model') == md.name]:
        V = np.array([v.co[:] for v in ob.data.vertices]) + np.array(ob.location); own = np.array([pid[kd.find(v)[1]] for v in V]); Wm = np.zeros((len(V), len(names)))
        for i in np.unique(own):
            z = np.nonzero(own == i)[0]
            for n, w in parts[i].wf(V[z] + md.com).items(): Wm[z, names.index(n)] += w
        drop = np.argsort(-Wm, axis=1)[:, 4:]; np.put_along_axis(Wm, drop, 0, 1); Wm[Wm < .004] = 0; Wm /= Wm.sum(1, keepdims=True)
        ob.vertex_groups.clear()
        for j, n in enumerate(names):
            z = np.nonzero(Wm[:, j])[0]
            if not len(z): continue
            g = ob.vertex_groups.new(name=n)
            for i in z: g.add([int(i)], float(Wm[i, j]), 'REPLACE')
        ob.modifiers.clear(); m = ob.modifiers.new('rig', 'ARMATURE'); m.object = arm; ob.parent = arm

# ---------- ฉลาม ----------
CHAIN = (('s1', 3.0), ('s2', 6.4), ('s3', 10.4), ('s4', 14.0), ('s5', 17.0))
def swim_vec(t):      # → {กระดูก: (x, y, z) องศา}, ตำแหน่ง root
    ph = t / 1.2 * math.tau; D = {}; s = math.sin
    for i, (n, a) in enumerate(CHAIN): D[n] = A(0, 0, a * s(ph - .72 * i))
    D['tail_up'] = A(0, 0, 22 * s(ph - .72 * 5)); D['tail_lo'] = A(0, 0, 20 * s(ph - .72 * 5 - .35))
    D['root'] = A(1.2 * s(2 * ph), 4.5 * s(ph - .5), -2.6 * s(ph + .7)); D['head'] = A(0, -2.0 * s(ph - .5), -3.6 * s(ph + .35))
    D['pec.R'] = A(10 * s(ph + .5), 11 * s(ph + .9), 7 * s(ph + .6)); D['pec.L'] = A(-10 * s(ph + .5), 11 * s(ph + .9), 7 * s(ph + .6))      # สวนจังหวะกัน
    D['dorsal'] = A(0, 6 * s(ph - 1.1), 2.5 * s(ph - 1.4)); D['jaw'] = A(-.9 - .9 * s(ph), 0, 0)
    return D, A(.045 * s(ph + 1.3), 0, .012 * s(2 * ph + .5))
def bite_vec(t):
    D, loc = swim_vec(0); k = lambda *P: float(K(t, *P))
    env = k((0, 0), (.2, .35), (.52, 1), (.8, 0))
    for i, (n, a) in enumerate(CHAIN): D[n] = D[n] + A(0, 0, env * a * .55 * math.sin(t * math.tau * 3.2 - .8 * i))
    for n in ('tail_up', 'tail_lo'): D[n] = D[n] + A(0, 0, env * 13 * math.sin(t * math.tau * 3.2 - 4.0))
    D['jaw'] = D['jaw'] + A(k((0, 0), (.1, 3), (.3, -46), (.38, -49), (.45, .9), (.53, -8), (.61, .6), (.7, 0), (.8, 0)), 0, 0)
    D['head'] = D['head'] + A(k((0, 0), (.1, -4), (.3, 19), (.38, 21), (.45, -7), (.6, 3), (.8, 0)), k((0, 0), (.45, 0), (.53, -9), (.61, 9), (.69, -4), (.8, 0)), k((0, 0), (.45, 0), (.53, 18), (.61, -16), (.69, 10), (.75, -3), (.8, 0)))
    D['root'] = D['root'] + A(k((0, 0), (.3, -6), (.46, 5), (.8, 0)), 0, k((0, 0), (.45, 0), (.53, -6), (.61, 6), (.69, -3), (.8, 0)))
    f = k((0, 0), (.3, -15), (.46, 17), (.65, -4), (.8, 0)); D['pec.R'] = D['pec.R'] + A(0, f, 0); D['pec.L'] = D['pec.L'] + A(0, -f, 0)
    return D, loc + A(0, k((0, 0), (.14, -.08), (.3, .02), (.45, .24), (.62, .14), (.8, 0)), 0)
def shark_actions(arm):
    R = Rig(arm)
    f = lambda V: (lambda D, loc: ({n: rv(v) for n, v in D.items()}, loc))(*V)
    R.action('shark.swim', 1.2, lambda t, u: f(swim_vec(t)), loop=True)
    R.action('shark.bite', .8, lambda t, u: f(bite_vec(t)))

# ---------- หนวด ----------
NB = TN.NB
U = (TN.JS[:-1] + TN.JS[1:]) / 2 / TN.LEN
_d = np.array([TN.BONES[f't{i+1:02d}'][1] - TN.BONES[f't{i+1:02d}'][0] for i in range(NB)])
PHI0 = np.degrees(np.unwrap(np.arctan2(_d[:, 1], _d[:, 2])))
def prof(*P): return interp(U, P)
S_ = prof((0, -6), (.16, -27), (.38, -6), (.56, 34), (.72, 36), (.86, 82), (1, 245))      # ท่าขู่ตัว S
SW = 11 * np.sin(U * 5.2 + .3) * ss(.05, .4, U)
COIL = 55 + 640 * U
MID = prof((0, 12), (.25, 20), (.5, 85), (.75, 215), (1, 470))
UP = prof((0, 0), (.3, -8), (.6, -24), (1, -75))
OVER = prof((0, 10), (.22, 4), (.45, 26), (.68, 70), (.85, 120), (1, 215))
WIND = prof((0, -10), (.22, -30), (.45, -52), (.7, -72), (.88, -88), (1, -30))
SLAM = prof((0, 18), (.18, 64), (.36, 99), (.55, 113), (.75, 112), (.9, 101), (1, 78))
def rise_pose(t):
    phi, sw = np.zeros(NB), np.zeros(NB)
    for i in range(NB):
        tt = max(t - U[i] * .22, 0)
        phi[i] = K(tt, (0, COIL[i]), (.14, COIL[i] * 1.06), (.40, MID[i]), (.68, UP[i]), (.94, OVER[i]), (1.16, S_[i] - 10 * U[i]), (1.38, S_[i]))
        sw[i] = SW[i] * float(K(tt, (0, 0), (.9, .5), (1.38, 1))) + 15 * math.sin(U[i] * 7 - t * 9) * float(K(t, (0, .3), (.5, 1), (1.3, 0))) * U[i]
    return phi, sw, A(0, 0, float(K(t, (0, -.32), (.14, -.34), (.45, -.04), (.6, 0), (1.6, 0))))
def whip_pose(t):
    phi, sw = np.zeros(NB), np.zeros(NB)
    for i in range(NB):
        tt = min(max(t - U[i] * .16, 0), .94)
        phi[i] = K(tt, (0, S_[i]), (.30, WIND[i]), (.52, SLAM[i]), (.62, SLAM[i] - 7 * U[i]), (.94, S_[i]))
        sw[i] = SW[i] * float(K(tt, (0, 1), (.3, -.6), (.52, .1), (.62, .1), (.94, 1)))
    return phi, sw, A(0, 0, 0)
def tent_L(phi, sw, loc):
    L, prev = {}, np.eye(3)
    for i in range(NB):
        G = rv((0, float(sw[i]), 0)) @ rv((-float(phi[i] - PHI0[i]), 0, 0)); L[f't{i+1:02d}'] = prev.T @ G; prev = G
    return L, loc
def tentacle_actions(arm):
    R = Rig(arm)
    R.action('tentacle.rise', 1.6, lambda t, u: tent_L(*rise_pose(t)))
    R.action('tentacle.whip', 1.1, lambda t, u: tent_L(*whip_pose(t)))

def rig_all(path, models):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path))
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    for md in models:
        if not hasattr(md, 'bones'): continue
        arm = armature(md); skin(md, arm)
        (shark_actions if md.name == 'shark' else tentacle_actions)(arm)
        arm.animation_data.action = None
        for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path), compress=True); print('rigged', os.path.getsize(path) // 1024, 'KB')
if __name__ == '__main__':
    import models as M
    rig_all(HD + '/water.blend', [M.shark(), M.tentacle()])
