# กระดูกปีก seraph (เติมหลัง S.save): armature `seraph_rig` + น้ำหนักต่อจุดของ _h/_l + action `seraph.beat`
import os, math, numpy as np, bpy
from mathutils import Vector
from common import A, ss
from gkit import Rig, rv, TAU
import models as M
def bones():
    Y = 0; B = [('root', None, A(0, 0, -.25), M.SH), ('arm1', 'root', M.SH, M.EL), ('arm2', 'arm1', M.EL, M.WR), ('hand', 'arm2', M.WR, M.HN)]
    seen = {}
    for name, b, t, w in M.seraph_layout():
        if name in seen: continue
        seen[name] = 1; B.append((name, dict(p='hand', s='arm2', t='arm1')[name[0]], b, t))
    return B
def attach(path, S, clay):
    md = next((m for m in S.models if m.name == 'seraph'), None)
    if md is None: return
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path))
    am = bpy.data.armatures.new('seraph_rig'); ob = bpy.data.objects.new('seraph_rig', am); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT')
    for n, par, h, t in bones():
        e = am.edit_bones.new(n); e.head = h.tolist(); e.tail = t.tolist(); e.align_roll((0, 1, 0))
        if par: e.parent = am.edit_bones[par]
    bpy.ops.object.mode_set(mode='OBJECT'); ob['model'] = 'seraph'
    parts = md.pieces[0].parts
    for lod in 'hl':
        o = bpy.data.objects.get('seraph_' + lod)
        if o is None: continue
        groups = {n: o.vertex_groups.new(name=n) for n, *_ in bones()}; off = 0
        for p in parts:
            V = p.V if (lod == 'h' and not clay) else (p.L[0] if not clay else None)
            if clay: from fxkit import clean; V = p.V[clean(p.V, p.F)[0]]
            if V is None: continue
            W = p.bw(V); names = list(W); Mx = np.stack([np.clip(W[n], 0, 1) for n in names], 1); Mx[Mx < .01] = 0; Mx /= Mx.sum(1, keepdims=True)
            for j, n in enumerate(names):
                for i in np.nonzero(Mx[:, j])[0]: groups[n].add([off + int(i)], float(Mx[i, j]), 'REPLACE')
            off += len(V)
        assert off == len(o.data.vertices), (off, len(o.data.vertices))
        mod = o.modifiers.new('rig', 'ARMATURE'); mod.object = ob; o.parent = ob
    beat(Rig(ob)); bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 37
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path), compress=True); print('rig ok', len(am.bones), 'bones')

# ---------------- ท่าตีปีก 1.2 วิ ----------------
DOWN = .44      # สัดส่วนช่วงตีลง (เร็ว แรง)
def wave(u):      # 1 = ปีกยกสุด, -1 = กดสุด
    u %= 1
    return math.cos(math.pi * u / DOWN) if u < DOWN else -math.cos(math.pi * (u - DOWN) / (1 - DOWN))
def upk(u):      # น้ำหนักช่วงยกปีก (พับ) 0..1
    u %= 1; return math.sin(math.pi * (u - DOWN) / (1 - DOWN)) ** 2 if u > DOWN else 0.
def dnk(u):      # ช่วงตีลง (กางเต็ม)
    u %= 1; return math.sin(math.pi * u / DOWN) ** 2 if u < DOWN else 0.
def pose(t, u):
    # หมุนรอบ +Y: ค่าบวก = ปลายปีกลง · รอบ +Z: ค่าบวก = กวาดไปหน้า (+Y) · รอบ +X: บิด
    R = {}; L = {}
    a1 = -30 * wave(u) + 4; a2 = -15 * wave(u - .07) + 34 * upk(u - .02); a3 = -12 * wave(u - .13) + 40 * upk(u - .07)
    R['arm1'] = (10 * dnk(u - .06) - 5 * upk(u), a1, 20 * dnk(u - .03) - 8 * upk(u))
    R['arm2'] = (4 * dnk(u - .10), a2, 4 * dnk(u - .08) - 8 * upk(u))
    R['hand'] = (6 * dnk(u - .15) - 4 * upk(u - .05), a3, -6 * upk(u - .08))
    for k in range(8):      # ขนปีกนอก: ตามหลังทีละนิด ปลายงอสวนแรงลม กางตอนตีลง หุบตอนยก
        d = .10 + .012 * (7 - k); vel = wave(u - d) - wave(u - d - .06); sp = dnk(u - .12) * 5 - upk(u - .05 - .008 * k) * 1.
        fold = upk(u - .06 - .008 * k)
        R[f'p{k+1}'] = (-vel * (16 - .8 * k), vel * (20 - 1.2 * k) + sp * (3.5 - k) / 3.5 * -1 - fold * (44 - 6.2 * k), 0)
    for k in range(6):
        d = .09 + .016 * k; vel = wave(u - d) - wave(u - d - .06)
        R[f's{k+1}'] = (-vel * 13, vel * 10 - upk(u - .08 - .01 * k) * (14 - 1.5 * k), 0)
    for k in range(2):
        vel = wave(u - .08 - .03 * k) - wave(u - .14 - .03 * k); R[f't{k+1}'] = (-vel * 8, -a1 * .35 * (k + 1) / 2, 0)
    for n, v in R.items(): L[n] = rv((v[0], 0, 0)) if False else rv((0, 0, v[2])) @ rv((0, v[1], 0)) @ rv((v[0], 0, 0))
    bob = -.06 * wave(u - .05)
    return L, (0, 0, bob * 0)
def beat(rg):
    ac = rg.action('seraph.beat', 1.2, pose, loop=True)
    rg.ob.animation_data.action = ac
    if ac.slots: rg.ob.animation_data.action_slot = ac.slots[0]
    bpy.context.scene.render.fps = 30
