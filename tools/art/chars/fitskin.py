"""Skin weights for fit0 / hat1 from the per-vertex garment tags. Max 4, normalised."""
import math
import numpy as np
import rig, body
from rig import A

ss = body.ss
CY = .004
SKIRT_Z = (.96, .70, .44, .20)
CAPE_Z = (1.34, 1.06, .78, .50, .22)


def segments(z, zs, names, put, mult, soft=.07):
    """Chain weights along height: zs = joint heights top -> down (len = bones + 1)."""
    rem = mult.copy()
    for k in range(len(names) - 1):
        t = ss(zs[k + 1] + soft, zs[k + 1] - soft, z)
        put(names[k], rem * (1 - t))
        rem = rem * t
    put(names[-1], rem)


class Skin:
    def __init__(s, B, chains, names):
        s.B, s.C, s.names = B, chains, names
        s.ix = {n: i for i, n in enumerate(names)}

    def put_fn(s, W):
        def put(n, w): W[:, s.ix[n]] += w
        return put

    def torso(s, P):
        return s.B.weights(P, region='torso', names=s.names, limit=False)

    def skirt(s, P, hips_only=False):
        x, y, z = P.T
        W = np.zeros((len(P), len(s.names)))
        put = s.put_fn(W)
        k = ss(1.05, .86, z)
        W += s.torso(P) * (1 - k)[:, None]
        th = np.degrees(np.arctan2(x, -(y - CY))) % 360
        front = np.cos(np.radians(th))
        Lmax = .34 + .42 * ss(-.35, .75, front)
        leg = k * Lmax * ss(1.04, .66, z)                       # eases in from the hip down to the knee
        sl = ss(-.085, .085, x)
        leg = leg * (1 - .75 * ss(.60, .34, z))                 # below the knee the cloth hangs from the chains, not the shin
        shin = ss(.55, .30, z) * .25
        for side, w in (('L', sl), ('R', 1 - sl)):
            put('UpperLeg_' + side, leg * w * (1 - shin))
            put('LowerLeg_' + side, leg * w * shin)
        rest = k - leg
        kk = ss(.99, .78, z) * .94
        put('Hips', rest * (1 - kk))
        a = ((th - 22.5) / 45) % 8
        i0 = np.floor(a).astype(int)
        f = a - i0
        for i in range(8):
            m = rest * kk * (np.where(i0 == i, 1 - f, 0) + np.where((i0 + 1) % 8 == i, f, 0))
            if m.any(): segments(z, SKIRT_Z, [f'Skirt{i + 1}_{j}' for j in (1, 2, 3)], put, m)
        return W

    def cape(s, P):
        x, y, z = P.T
        W = np.zeros((len(P), len(s.names)))
        put = s.put_fn(W)
        top = ss(1.22, 1.34, z)
        put('UpperChest', top)
        u = np.clip(x / (.10 + .10 * ss(1.3, .3, z)), -1, 1)
        for c, w in ((1, np.clip(u, 0, 1)), (2, 1 - np.abs(u)), (3, np.clip(-u, 0, 1))):
            segments(z, CAPE_Z, [f'Cape{c}_{j}' for j in (1, 2, 3, 4)], put, (1 - top) * w, soft=.09)
        return W

    def mantle(s, P):
        W = s.torso(P)
        J = s.B.J
        for m, side in ((1, 'L'), (-1, 'R')):
            S = J['UpperArm'] * A(m, 1, 1)
            t = (P - S) @ rig.ARM_DIR[side]
            out = ss(.11, .22, P[:, 0] * m)
            # a raised arm must not drag the mantle up into horns: little UpperArm (least on its top), the rest rides the clavicle
            a = .34 * ss(-.04, .11, t) * out * (1 - .45 * ss(1.33, 1.42, P[:, 2]))
            c = .30 * ss(-.10, .04, t) * ss(.07, .19, P[:, 0] * m)
            W *= (1 - a - c)[:, None]
            W[:, s.ix['UpperArm_' + side]] += a
            W[:, s.ix['Shoulder_' + side]] += c
        return W

    def sleeve(s, P, side, under=False):
        m = 1 if side == 'L' else -1
        W = s.B.weights(P, region='arm' + side, names=s.names, limit=False)
        S = s.B.J['UpperArm'] * A(m, 1, 1)
        d = rig.ARM_DIR[side]
        t = (P - S) @ d
        hand, tw, lo = s.ix['Hand_' + side], s.ix['LowerArmTwist_' + side], s.ix['LowerArm_' + side]
        # a wide, soft elbow (cloth folds instead of pinching)
        up = s.ix['UpperArmTwist_' + side]
        U = rig.UPPER
        near = ss(U - .13, U - .085, t) * (1 - ss(U + .085, U + .13, t))
        tot = W[:, up] + W[:, lo]
        new = tot * ss(U - .09, U + .09, t)
        W[:, lo] += (new - W[:, lo]) * near
        W[:, up] += (tot - new - W[:, up]) * near
        if under:
            W[:, tw] += W[:, hand]; W[:, hand] = 0
            return W
        # the bell: hangs from the forearm (no hand / little wrist twist), its lower side on the Sleeve chain
        W[:, lo] += W[:, hand]; W[:, hand] = 0
        b = ss(.34, .46, t)
        W[:, lo] += W[:, tw] * b * .65; W[:, tw] *= 1 - b * .65
        hang = A(-.36 * m, 0, -1); hang /= np.linalg.norm(hang)
        h = (P - (S + t[:, None] * d)) @ hang
        k = ss(.27, .47, t) * ss(.02, .17, h) * .88
        W *= (1 - k)[:, None]
        low = ss(.11, .22, h)
        W[:, s.ix['Sleeve1_' + side]] += k * (1 - low)
        W[:, s.ix['Sleeve2_' + side]] += k * low
        return W

    def one(s, tag, P):
        if tag == 'torso': return s.torso(P)
        if tag in ('skirt', 'tail'): return s.skirt(P)
        if tag == 'cape': return s.cape(P)
        if tag in ('mantle', 'chain'): return s.mantle(P)
        if tag == 'collar':
            W = s.B.weights(P, region='head', names=s.names, limit=False)
            W[:, s.ix['Neck']] += W[:, s.ix['Head']]; W[:, s.ix['Head']] = 0
            return W
        if tag.startswith('sleeve_'): return s.sleeve(P, tag[-1])
        if tag.startswith('under_'): return s.sleeve(P, tag[-1], True)
        if tag.startswith('leg_'): return s.B.weights(P, region='leg' + tag[-1], names=s.names, limit=False)
        W = np.zeros((len(P), len(s.names)))
        put = s.put_fn(W)
        if tag == 'hip':
            put('Hips', np.ones(len(P)))
        elif tag == 'hat':
            pts = s.C['Hat'][2]
            a, b = pts[0], pts[-1]
            up = P[:, 2] - pts[0][2]                                    # height above the first hat joint
            t = ss(-.02, .03, up) * (P[:, 1] < .25)
            t = t * (np.hypot(P[:, 0], P[:, 1] - .02) < .14 + .10 * ss(.0, .08, up))
            put('Head', 1 - t)
            segs = [(pts[i] + pts[i + 1]) / 2 for i in range(3)]
            D = np.stack([np.linalg.norm(P - c, axis=1) for c in segs], 1)
            w = np.exp(-D / .025)
            w /= w.sum(1, keepdims=True)
            for i in range(3): put(f'Hat_{i + 1}', t * w[:, i])
        elif tag.startswith('rigid|'):
            _, kind, x, y, z = tag.split('|')
            W[:] = s.one(kind, A(float(x), float(y), float(z))[None])[0]
        else:
            raise KeyError(tag)
        return W


def apply(o, rg, B, chains, part):
    names = [b[0] for b in rig.bones(B.J, chains)]
    S = Skin(B, chains, names)
    V = part.verts()
    T = np.array(part.T)
    W = np.zeros((len(V), len(names)))
    for tag in np.unique(T):
        i = np.nonzero(T == tag)[0]
        W[i] = S.one(str(tag), V[i])
    W = body.limit4(W / np.maximum(W.sum(1, keepdims=True), 1e-9))
    W = np.round(W, 3)
    W /= W.sum(1, keepdims=True)
    for j, n in enumerate(names):
        idx = np.nonzero(W[:, j] > 0)[0]
        if not len(idx): continue
        g = o.vertex_groups.new(name=n)
        for v in np.unique(W[idx, j]):
            g.add(idx[W[idx, j] == v].tolist(), float(v), 'REPLACE')
    md = o.modifiers.new('rig', 'ARMATURE')
    md.object = rg
    o.parent = rg
    # garment tag per vertex, for the tests
    kinds = sorted(set(t.split('|')[0] for t in part.T))
    o.data.attributes.new('tag', 'INT', 'POINT').data.foreach_set('value', np.array([kinds.index(t.split('|')[0]) for t in part.T], 'i4'))
    o['tags'] = ','.join(kinds)
