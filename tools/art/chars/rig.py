"""Shared wizard skeleton (metres, front = -Y, up = +Z, character's left = +X, A-pose arms 45 deg down).
build() -> armature object 'rig'; pose(name) poses it (7 arm test poses + apose/relaxed + walk/kneeup)."""
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector, Quaternion

A = lambda *v: np.array(v, float)
FRONT, UP = A(0, -1, 0), A(0, 0, 1)
UPPER, FORE, HANDLEN = .285, .25, .09
ARM_DIR = {s: A(m * math.sqrt(.5), 0, -math.sqrt(.5)) for s, m in (('L', 1), ('R', -1))}


def nrm(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-12)


def joints(variant='elder'):
    """Named joint positions. Left side only for limbs (mirror x for right). Other ages: copy and edit."""
    J = dict(Hips=A(0, 0, .96), Spine=A(0, 0, 1.03), Chest=A(0, 0, 1.15), UpperChest=A(0, 0, 1.27),
             Neck=A(0, .012, 1.445), Head=A(0, .008, 1.53), HeadTop=A(0, .008, 1.77), HeadCentre=A(0, 0, 1.63),
             Eye=A(.037, -.0311, 1.605), Shoulder=A(.03, 0, 1.41), UpperArm=A(.19, 0, 1.38),
             UpperLeg=A(.09, 0, .92), LowerLeg=A(.09, -.004, .50), Foot=A(.09, .02, .09), Toes=A(.09, -.12, .03), ToeTip=A(.09, -.19, .03))
    d = ARM_DIR['L']
    J['LowerArm'] = J['UpperArm'] + UPPER * d          # elbow (±.3915, 0, 1.1785)
    J['Hand'] = J['LowerArm'] + FORE * d               # wrist (±.5683, 0, 1.0017)
    J['HandTip'] = J['Hand'] + HANDLEN * d
    return J


def chains(J):
    """Physics chains: name -> (parent bone, list of points, hinge X axis). Override entries to refit."""
    C = {}
    for s, m in (('L', 1), ('R', -1)):
        M = A(m, 1, 1)
        mid = (J['LowerArm'] + J['Hand']) / 2 * M
        p0 = mid + A(-m * .02, 0, -.03)                 # hangs under the forearm (bell sleeve)
        C[f'Sleeve_{s}'] = ([f'Sleeve1_{s}', f'Sleeve2_{s}'], f'LowerArm_{s}',
                            [p0, p0 + A(0, 0, -.09), p0 + A(0, 0, -.18)], A(1, 0, 0))
    for i in range(8):                                  # 1 = front left, counter-clockwise seen from above
        t = math.radians(22.5 + 45 * i)
        pts = [A(math.sin(t) * rx, -math.cos(t) * ry, z) for z, rx, ry in ((.96, .15, .12), (.68, .19, .16), (.40, .24, .21), (.12, .29, .27))]
        C[f'Skirt{i + 1}'] = ([f'Skirt{i + 1}_{k + 1}' for k in range(3)], 'Hips', pts, A(math.cos(t), math.sin(t), 0))
    for c, x in enumerate((1, 0, -1)):                  # 1 = left (+X), 2 = middle, 3 = right
        pts = [A(x * (.12 + .11 * (1.36 - z) / 1.24), y, z) for z, y in ((1.36, .125), (1.05, .15), (.74, .19), (.43, .23), (.12, .27))]
        C[f'Cape{c + 1}'] = ([f'Cape{c + 1}_{k + 1}' for k in range(4)], 'UpperChest', pts, A(1, 0, 0))
    hair = (((.092, -.050, 1.625), (.095, -.046, 1.550), (.106, -.058, 1.475), (.082, -.090, 1.410)),        # 1 front left strand
            ((-.092, -.050, 1.625), (-.095, -.046, 1.550), (-.106, -.058, 1.475), (-.082, -.090, 1.410)),    # 2 front right
            ((.096, .040, 1.565), (.102, .055, 1.490), (.110, .050, 1.420), (.128, .040, 1.360)),            # 3 left side
            ((-.096, .040, 1.565), (-.102, .055, 1.490), (-.110, .050, 1.420), (-.128, .040, 1.360)),        # 4 right side
            ((.030, .140, 1.610), (.048, .164, 1.505), (.044, .160, 1.405), (.062, .155, 1.295)),            # 5 back left
            ((-.030, .140, 1.610), (-.048, .164, 1.505), (-.044, .160, 1.405), (-.062, .155, 1.295)))        # 6 back right
    for i, p in enumerate(hair):
        C[f'Hair{i + 1}'] = ([f'Hair{i + 1}_{k + 1}' for k in range(3)], 'Head', [A(*q) for q in p], A(1, 0, 0))
    C['Beard'] = (['Beard_1', 'Beard_2', 'Beard_3'], 'Head', [A(0, -.100, 1.495), A(0, -.125, 1.40), A(0, -.135, 1.30), A(0, -.140, 1.19)], A(1, 0, 0))
    C['Hat'] = (['Hat_1', 'Hat_2', 'Hat_3'], 'Head', [A(0, .02, 1.84), A(.01, .055, 1.95), A(.045, .11, 2.03), A(.09, .18, 2.06)], A(1, 0, 0))
    return C


def bones(J, chain=None):
    """[(name, parent, head, tail, x_axis)] in hierarchy order. Bone Y = head->tail, X = hinge axis."""
    B, X = [], A(1, 0, 0)

    def add(n, p, h, t, x=X): B.append((n, p, np.array(h, float), np.array(t, float), nrm(x)))
    add('Hips', None, J['Hips'], J['Spine'])
    add('Spine', 'Hips', J['Spine'], J['Chest'])
    add('Chest', 'Spine', J['Chest'], J['UpperChest'])
    add('UpperChest', 'Chest', J['UpperChest'], J['Neck'])
    add('Neck', 'UpperChest', J['Neck'], J['Head'])
    add('Head', 'Neck', J['Head'], J['HeadTop'])
    for s, m in (('L', 1), ('R', -1)):
        P = lambda k: J[k] * A(m, 1, 1)
        d = nrm(P('LowerArm') - P('UpperArm'))
        hx = nrm(np.cross(d, FRONT))                   # +rotation about X flexes the elbow forward
        add(f'Eye_{s}', 'Head', P('Eye'), P('Eye') + .03 * FRONT)
        add(f'Shoulder_{s}', 'UpperChest', P('Shoulder'), P('UpperArm'), nrm(np.cross(nrm(P('UpperArm') - P('Shoulder')), FRONT)))
        add(f'UpperArm_{s}', f'Shoulder_{s}', P('UpperArm'), P('LowerArm'), hx)
        add(f'UpperArmTwist_{s}', f'UpperArm_{s}', (P('UpperArm') + P('LowerArm')) / 2, P('LowerArm'), hx)
        add(f'LowerArm_{s}', f'UpperArm_{s}', P('LowerArm'), P('Hand'), hx)
        add(f'LowerArmTwist_{s}', f'LowerArm_{s}', (P('LowerArm') + P('Hand')) / 2, P('Hand'), hx)
        add(f'Hand_{s}', f'LowerArm_{s}', P('Hand'), P('HandTip'), hx)
        add(f'UpperLeg_{s}', 'Hips', P('UpperLeg'), P('LowerLeg'))     # +X: knee flexes (backward), hip extends
        add(f'LowerLeg_{s}', f'UpperLeg_{s}', P('LowerLeg'), P('Foot'))
        add(f'Foot_{s}', f'LowerLeg_{s}', P('Foot'), P('Toes'))
        add(f'Toes_{s}', f'Foot_{s}', P('Toes'), P('ToeTip'))
    for names, parent, pts, x in (chain or chains(J)).values():
        for i, n in enumerate(names):
            d = nrm(pts[i + 1] - pts[i])
            xx = x - d * (x @ d)
            add(n, parent if i == 0 else names[i - 1], pts[i], pts[i + 1], xx)
    assert len(B) <= 96, len(B)
    return B


def build(variant='elder', J=None, chain=None, name='rig'):
    """Create the armature object `rig` in the current scene."""
    J = J or joints(variant)
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old)
    ad = bpy.data.armatures.new(name)
    ob = bpy.data.objects.new(name, ad)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT')
    for n, p, h, t, x in bones(J, chain):
        b = ad.edit_bones.new(n)
        b.head, b.tail = Vector(h), Vector(t)
        y = nrm(t - h)
        b.align_roll(Vector(np.cross(x, y)))
        if p: b.parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    ad.display_type = 'STICK'
    return ob


def order(ob):
    out, q = [], [b for b in ob.data.bones if b.parent is None]
    while q:
        b = q.pop(0)
        out.append(b.name)
        q += list(b.children)
    return out


# ---------- posing ----------
def rot(ax, ang):
    x, y, z = nrm(ax)
    c, s = math.cos(ang), math.sin(ang)
    C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def arc(a, b):
    a, b = nrm(a), nrm(b)
    ax = np.cross(a, b)
    s = np.linalg.norm(ax)
    if s < 1e-7:
        return np.eye(3) if a @ b > 0 else rot(np.cross(a, A(0, 0, 1) if abs(a[2]) < .9 else A(1, 0, 0)), math.pi)
    return rot(ax, math.atan2(s, a @ b))


def arm(side, u, f, twist=0.0, shrug=0.0, protract=0.0, base=None):
    """Global rotations (armature axes, relative to rest) for one arm.
    u / f = wanted upper arm / forearm direction, twist = hand roll in degrees about the forearm,
    shrug / protract = clavicle raise / forward in degrees. The twist bones take 50 % of the rolls, as the game does."""
    s, m = side, 1 if side == 'L' else -1
    base = np.eye(3) if base is None else base
    d = ARM_DIR[s]
    x = nrm(np.cross(d, FRONT))
    u, f = nrm(u), nrm(f)
    S = arc(d, u)
    h0 = S @ x
    h = np.cross(u, f)
    bend = math.degrees(math.atan2(np.linalg.norm(h), u @ f))
    phi = 0.0
    if bend > 1:
        h = nrm(h)
        t = min(1, max(0, (bend - 5) / 30))
        phi = math.atan2(u @ np.cross(h0, h), h0 @ h) * t * t * (3 - 2 * t)
    G1 = rot(u, phi) @ S
    G2 = arc(G1 @ d, f) @ G1
    G3 = rot(f, math.radians(twist)) @ G2
    return {f'Shoulder_{s}': base @ rot((0, 0, 1), -m * math.radians(protract)) @ rot((0, 1, 0), -m * math.radians(shrug)),
            f'UpperArm_{s}': base @ rot(u, phi / 2) @ S, f'UpperArmTwist_{s}': base @ G1,
            f'LowerArm_{s}': base @ G2, f'LowerArmTwist_{s}': base @ rot(f, math.radians(twist) / 2) @ G2,
            f'Hand_{s}': base @ G3}


def apply(ob, G, hips=(0, 0, 0)):
    """Pose the armature from {bone: global rotation 3x3}; bones not in G follow their parent."""
    full = {}
    for n in order(ob):
        b = ob.data.bones[n]
        par = full[b.parent.name] if b.parent else np.eye(3)
        g = G.get(n)
        full[n] = par if g is None else g
        B = np.array(b.matrix_local.to_3x3())
        pb = ob.pose.bones[n]
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Matrix((B.T @ par.T @ full[n] @ B).tolist()).to_quaternion()
        pb.location = Vector(B.T @ np.asarray(hips, float)) if not b.parent else (0, 0, 0)
    bpy.context.view_layer.update()
    return full


# name: (left u, left f, twist, shrug, protract)[, the same for the right arm, written as for the LEFT (x mirrored)]
ARMS = {
    'relaxed':  (((.26, .02, -1), (.20, -.16, -1), 0, 0, 0),),
    'overhead': (((.22, -.04, 1), (.04, -.10, 1), 0, 20, 0),),
    'tpose':    (((1, 0, 0), (1, 0, 0), 0, 5, 0),),
    'forward':  (((.04, -1, .02), (.02, -1, .03), 0, 3, 14),),
    'crossed':  (((.14, -.42, -.9), (-.93, -.34, .10), 0, 0, 10), ((.16, -.55, -.82), (-.90, -.36, .34), 0, 0, 10)),
    'behind':   (((.30, .66, -.69), (-.42, .50, -.76), 0, 0, -12),),
    'bend':     (((.36, 0, -.93), (.06, -.50, .86), 0, 0, 0),),
    'twist':    (((.55, -.35, -.76), (.38, -.82, -.42), 90, 0, 0), ((.55, -.35, -.76), (.38, -.82, -.42), 90, 0, 0)),
}
TEST_POSES = ['overhead', 'tpose', 'forward', 'crossed', 'behind', 'bend', 'twist']
ALL_POSES = ['apose', 'relaxed'] + TEST_POSES
# legs: {side: (hip flexion deg, knee flexion deg)}
LEGS = {'walk': {'L': (35, 12), 'R': (-30, 18)}, 'kneeup': {'L': (85, 100), 'R': (0, 0)}}


def pose_G(name, shrug=True):
    G = {}
    if name in ARMS:
        P = ARMS[name]
        for i, s in enumerate('LR'):
            u, f, tw, sh, pr = P[min(i, len(P) - 1)]
            M = A(1 if s == 'L' else -1, 1, 1)
            G.update(arm(s, A(*u) * M, A(*f) * M, tw, sh if shrug else 0, pr if shrug else 0))
    elif name in LEGS:
        G.update(pose_G('relaxed'))
        for s, (hip, knee) in LEGS[name].items():
            R = rot((1, 0, 0), -math.radians(hip))
            K = R @ rot((1, 0, 0), math.radians(knee))
            G.update({f'UpperLeg_{s}': R, f'LowerLeg_{s}': K, f'Foot_{s}': K})
    elif name != 'apose':
        raise KeyError(name)
    return G


def pose(name, ob=None, shrug=True):
    """Set pose `name` (see ALL_POSES, plus 'walk', 'kneeup') on the rig. Returns {bone: global rotation}."""
    return apply(ob or bpy.data.objects['rig'], pose_G(name, shrug))


def posed(ob):
    """{bone: (head, tail)} in armature space for the current pose (after view_layer update)."""
    return {p.name: (np.array(p.head), np.array(p.tail)) for p in ob.pose.bones}
