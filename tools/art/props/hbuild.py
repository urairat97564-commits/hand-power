# บ้าน: python hbuild.py ชื่อ… → h/<ชื่อ>.npz (h, l + ใบไม้) + blend/<ชื่อ>.blend
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import m_house, m_more, zfix
os.makedirs('h', exist_ok=True); os.makedirs('blend', exist_ok=True)
def run(k):
    fn = m_more.MODELS[k]; t = time.time(); D = {}
    for hi in (True, False):
        reset(); P = Prop(k, hi); P.aoq = 20; H = fn(P); V, I = bake(P, 0.0); l = 'lh'[hi]; V, I = zfix.fix(V, I, .0147 if hi else .04)
        if not hi: V, I = zfix.cull(V, I)
        D['V' + l] = V; D['I' + l] = I
        D['B' + l] = np.array(H.bl, np.float64).reshape(-1, 12); D['BI' + l] = np.array(H.bli, np.int64).reshape(-1, 3)
        D['F' + l] = np.array(H.fo, np.float64).reshape(-1, 12); D['G' + l] = np.array(H.foi, np.int64).reshape(-1, 3)
        if hi:
            r = lambda L: [[round(float(x), 3) for x in v] for v in L]
            D['J'] = json.dumps(dict(S=P.sol, W=r(H.W), L=r(H.L), M=r(H.M), tip=r([H.tip])[0] if H.tip else None)); me = blend(P, os.path.abspath(f'blend/{k}.blend'))
    np.savez(f'h/{k}.npz', **D); print(k, 'hi', len(D['Ih']), '+', len(D['Gh']), 't · lo', len(D['Il']), '+', len(D['Gl']), 't · solids', len(json.loads(D['J'])['S']), 'W L M', *[len(json.loads(D['J'])[x]) for x in 'WLM'], round(time.time() - t, 1), 's', flush=True)
for k in sys.argv[1:] or m_more.MODELS: run(k)
