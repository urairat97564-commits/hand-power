# ลดเหลี่ยมเนื้อไม้: lod2.py in.ply out.bin faces
import sys, numpy as np, pymeshlab as ml
ms = ml.MeshSet(); ms.load_new_mesh(sys.argv[1]); n = int(sys.argv[3])
if ms.current_mesh().face_number() > n: ms.meshing_decimation_quadric_edge_collapse(targetfacenum=n, qualitythr=0.35, preserveboundary=True, boundaryweight=2, preservenormal=True, optimalplacement=True, planarquadric=True, planarweight=0.001, qualityweight=True, autoclean=True)
m = ms.current_mesh(); v = m.vertex_matrix().astype(np.float32); f = m.face_matrix().astype(np.int32); open(sys.argv[2], 'wb').write(np.array([len(v), len(f)], np.int32).tobytes() + v.tobytes() + f.tobytes()); print(sys.argv[2], 'v', len(v), 't', len(f))
