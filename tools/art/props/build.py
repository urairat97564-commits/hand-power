# python build.py ชื่อ… → o/<ชื่อ>.npz (ละเอียด+เบา) · พร้อมไฟล์ .blend
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import importlib
M = {}
for f in ('m_castle', 'm_tree', 'm_rock', 'm_misc'):
    if os.path.exists(f + '.py'): M.update(importlib.import_module(f).MODELS)
def run(k):
    fn, g = M[k]; t = time.time(); D = {}
    for hi in (True, False):
        reset(); P = Prop(k, hi); fn(P); V, I = bake(P, g); D['V' + 'lh'[hi]] = V; D['I' + 'lh'[hi]] = I
        if hasattr(P, 'ember0'): D['E' + 'lh'[hi]] = sum(len(f.verts) - 2 for q in P.parts[P.ember0:] for f in q[0].faces)
        if hi: D['J'] = json.dumps(dict(S=P.sol, L=P.L, T=P.T)); blend(P, os.path.abspath(f'o/{k}.blend'))
    np.savez(f'o/{k}.npz', **D); print(k, 'hi', len(D['Vh']), 'v', len(D['Ih']), 't · lo', len(D['Vl']), 'v', len(D['Il']), 't · solids', len(json.loads(D['J'])['S']), round(time.time() - t, 1), 's', flush=True)
if __name__ == '__main__':
    for k in sys.argv[1:] or M: run(k)
