"""Small mesh container shared by the head / hair pieces: arrays in, one Blender object out."""
import numpy as np
import bpy
import rig
from rig import A, nrm

MIR = A(-1, 1, 1)


class Piece:
    def __init__(s, V, F, uv=None, mat='skin', col=(0, 0, 0, 1), bone='Head', N=None, tag=''):
        s.V = np.asarray(V, float)
        s.F = np.asarray(F, int).reshape(-1, 3)
        s.uv = np.zeros((len(s.V), 2)) if uv is None else np.asarray(uv, float)
        s.mat = [mat] * len(s.F) if isinstance(mat, str) else list(mat)
        s.col = np.broadcast_to(np.asarray(col, float), (len(s.V), 4)).copy()
        s.W = {bone: np.ones(len(s.V))} if isinstance(bone, str) else bone
        s.N = N                                    # wanted shading normals (else from the mesh)
        s.tag = tag

    def mirrored(s):
        W = {(k[:-1] + 'R' if k.endswith('_L') else k[:-1] + 'L' if k.endswith('_R') else k): v for k, v in s.W.items()}
        p = Piece(s.V * MIR, s.F[:, ::-1], s.uv, s.mat, s.col, W, None if s.N is None else s.N * MIR, s.tag)
        return p


def grid_faces(n, m, loop=False):
    """Triangles of an n x m vertex grid (row-major); loop = close the m direction."""
    F = []
    mm = m if loop else m - 1
    for i in range(n - 1):
        for j in range(mm):
            a, b, c, d = i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j
            F += [(a, b, c), (a, c, d)]
    return np.array(F)


def normals(V, F):
    k = np.round(V * 2e4).astype(np.int64)
    _, inv = np.unique(k, axis=0, return_inverse=True)
    inv = inv.ravel()
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    r = np.zeros((inv.max() + 1, 3))
    for i in range(3): np.add.at(r, inv[F[:, i]], n)
    return r[inv] / np.maximum(np.linalg.norm(r[inv], axis=1, keepdims=True), 1e-12)


def merge(pieces):
    off = np.cumsum([0] + [len(p.V) for p in pieces])
    V = np.concatenate([p.V for p in pieces])
    F = np.concatenate([p.F + off[i] for i, p in enumerate(pieces)])
    uv = np.concatenate([p.uv for p in pieces])
    col = np.concatenate([p.col for p in pieces])
    N = np.concatenate([p.N if p.N is not None else normals(p.V, p.F) for p in pieces])
    mat = sum((p.mat for p in pieces), [])
    W = {}
    for i, p in enumerate(pieces):
        for k, w in p.W.items():
            W.setdefault(k, np.zeros(off[-1]))[off[i]:off[i + 1]] += w
    return V, F, uv, col, N, mat, W


def build(name, pieces, mats, rg=None, keys=None, custom_normals=True):
    """pieces -> object `name` (materials by name from `mats`, vertex colour 'Col', weights, armature).
    keys = {shape key name: fn(V, piece tag) -> displacement}."""
    V, F, uv, col, N, mat, W = merge(pieces)
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old)
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], F.tolist())
    me.shade_smooth()
    lay = me.uv_layers.new(name='UVMap')
    lay.data.foreach_set('uv', uv[F.ravel()].astype('f4').ravel())
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', col.astype('f4').ravel())
    names = sorted(set(mat))
    for m in names: me.materials.append(mats[m])
    me.polygons.foreach_set('material_index', np.array([names.index(m) for m in mat], 'i4'))
    if custom_normals: me.normals_split_custom_set_from_vertices(N.tolist())
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    bones = list(W)
    M = np.stack([W[b] for b in bones], 1)
    M = M / np.maximum(M.sum(1, keepdims=True), 1e-9)
    for j, b in enumerate(bones):
        g = o.vertex_groups.new(name=b)
        w = np.round(M[:, j], 3)
        for v in np.unique(w[w > 0]):
            g.add(np.nonzero(w == v)[0].tolist(), float(v), 'REPLACE')
    if rg:
        md = o.modifiers.new('rig', 'ARMATURE')
        md.object = rg
        o.parent = rg
    if keys:
        o.shape_key_add(name='Basis', from_mix=False)
        for k, fn in keys.items():
            sk = o.shape_key_add(name=k, from_mix=False)
            sk.value = 0.0
            sk.data.foreach_set('co', (V + np.concatenate([fn(p.V, p.tag) for p in pieces])).astype('f4').ravel())
    return o
