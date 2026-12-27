# ภาพตัวอย่างหลายมุม: view.py ชื่อ ออก.png [ชุดสี] "az el dist tz [clip t]" ; ...
import sys, warnings; warnings.simplefilter('ignore'); from akit import *
name, out, coat = sys.argv[1], sys.argv[2], int(sys.argv[3]); Z = np.load(f'o/{name}.npz', allow_pickle=True); lod = os.environ.get('LOD', '0'); CL = np.load(f'o/{name}_clips.npz') if os.path.exists(f'o/{name}_clips.npz') else None; reset(); S = bpy.context.scene
def pose(q, rt, fly=None):
    par, H = Z['par'], Z['head']; n = len(par); Q = [None] * n; T = np.zeros((n, 3)); NM = [str(x) for x in Z['names']]
    for i in range(n):
        l = Quaternion(q[i]).to_matrix(); l = np.array(l)
        if par[i] < 0: Q[i] = l; T[i] = H[i] + rt
        else: p = par[i]; Q[i] = Q[p] @ l; T[i] = T[p] + Q[p] @ (H[i] - H[p])
    v, g, w = Z['v' + lod], Z['g' + lod], Z['w' + lod]; P = np.zeros((len(v), 3)); N = np.zeros((len(v), 3)); QQ = np.array([Q[i] * (1e-3 if fly is not None and ((NM[i][0] == 'w' and not fly) or (NM[i] == 'fold' and fly)) else 1) for i in range(n)])
    for k in range(4): b = g[:, k]; P += w[:, k:k + 1] * (np.einsum('nij,nj->ni', QQ[b], v[:, :3] - H[b]) + T[b]); N += w[:, k:k + 1] * np.einsum('nij,nj->ni', QQ[b], v[:, 3:6])
    return P, N / np.linalg.norm(N, axis=1, keepdims=True)
tex = Z['tex'][coat]; img = bpy.data.images.new('t', tex.shape[1], tex.shape[0]); img.pixels.foreach_set(np.concatenate([tex / 255, np.ones((*tex.shape[:2], 1))], 2).astype(np.float32).ravel()); mt = bpy.data.materials.new('m'); mt.use_nodes = True; ti = mt.node_tree.nodes.new('ShaderNodeTexImage'); ti.image = img; pb = mt.node_tree.nodes['Principled BSDF']; mt.node_tree.links.new(ti.outputs[0], pb.inputs[0]); pb.inputs['Roughness'].default_value = .75
V = [v.split() for v in sys.argv[4].split(';')]; n = len(V); W = int(os.environ.get('W', 420)); F = Z['f' + lod]; off = 40.
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .72, .9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9; l = bpy.data.lights.new('s', 'SUN'); l.energy = 3; l.angle = .05; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (math.radians(40), 0, math.radians(35)); S.collection.objects.link(lo); S.render.engine = 'CYCLES'; S.cycles.samples = 8; S.cycles.use_denoising = True; S.render.resolution_x = S.render.resolution_y = W; S.view_settings.view_transform = 'Standard'; import tempfile; tmp = tempfile.mkdtemp(); IM = []
g = obj('g', A((-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)), [(0, 1, 2, 3)]); gm = bpy.data.materials.new('g'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.2, .33, .1, 1); g.data.materials.append(gm); c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); S.collection.objects.link(co); c.lens = 50; S.camera = co
for i, v in enumerate(V):
    if len(v) > 4 and CL is not None: q = CL[v[4]]; fr = float(v[5]) * (len(q) - 1); k = int(fr); P, N = pose(q[k], CL[v[4] + '_r'][k], v[4] in ('fly', 'glide') if 'wL1' in list(map(str, Z['names'])) else None)
    else: P, N = pose(np.tile(A(1, 0, 0, 0), (len(Z['par']), 1)), A(0, 0, 0))
    o = obj('m', P, F); u = o.data.uv_layers.new(); u.data.foreach_set('uv', Z['v' + lod][F.ravel(), 6:8].ravel()); o.data.materials.append(mt); o.data.normals_split_custom_set_from_vertices(N.tolist()); a, e, di, tz = map(float, v[:4]); a, e = math.radians(a), math.radians(e); t = Vector((0, float(os.environ.get('TY', 0)) if di < 1.2 else 0, tz)); co.location = t + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * di; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = f'{tmp}/{i}.png'; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o); IM.append(f'{tmp}/{i}.png')
from PIL import Image; cols = int(os.environ.get('COLS', min(n, 4))); R = Image.new('RGB', (W * cols, W * math.ceil(n / cols)))
for i, f in enumerate(IM): R.paste(Image.open(f).convert('RGB'), (i % cols * W, i // cols * W))
R.save(out)
