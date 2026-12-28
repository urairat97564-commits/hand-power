# python hbuild2.py ชื่อ… → h/<ชื่อ>.npz + h/doorleaf<i>.npz (บานแยก)
import bpy, sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils.bvhtree import BVHTree
from kit import *; import kit, m_house, m_more, zfix, hdoor
os.makedirs('h', exist_ok=True)
class Rec:      # จำรูปบังแสงของบ้านไว้ใช้อบเงาบานประตู
    last = None; extra = None
    @staticmethod
    def FromPolygons(V, F, *a, **k):
        if Rec.extra:
            EV, EF = Rec.extra; n = len(V); return BVHTree.FromPolygons(list(V) + EV, list(F) + [[i + n for i in f] for f in EF])
        Rec.last = (list(V), [list(f) for f in F]); return BVHTree.FromPolygons(V, F, *a, **k)
kit.BVHTree = Rec
def run(k):
    fn = m_more.MODELS[k]; t = time.time(); D = {}; E = {}; at = None; idx = 8 if k == 'tower' else int(k[5:])
    for hi in (True, False):
        reset(); hdoor.CUR.clear(); P = Prop(k, hi); P.aoq = 20; Rec.extra = None; H = fn(P); V, I = bake(P, 0.0); l = 'lh'[hi]; occ = Rec.last
        V, I = zfix.fix(V, I, .0147 if hi else .04)
        if not hi: V, I = zfix.cull(V, I)
        D['V' + l] = V; D['I' + l] = I
        D['B' + l] = np.array(H.bl, np.float64).reshape(-1, 12); D['BI' + l] = np.array(H.bli, np.int64).reshape(-1, 3)
        D['F' + l] = np.array(H.fo, np.float64).reshape(-1, 12); D['G' + l] = np.array(H.foi, np.int64).reshape(-1, 3)
        if hi:
            r = lambda L: [[round(float(x), 3) for x in v] for v in L]
            sol = P.sol; D['J'] = json.dumps(dict(S=sol, W=r(H.W), L=r(H.L), M=r(H.M), tip=r([H.tip])[0] if H.tip else None))
        L = hdoor.CUR["leaf"]; L.flush(); at = [round(float(x), 4) for x in hdoor.CUR['at']]
        Rec.extra = occ; LV, LI = bake(L.P, None); Rec.extra = None
        LV, LI = zfix.fix(LV, LI, .0147 if hi else .024)
        for A in (LV,): A[:, :3] -= at
        E['V' + l] = LV; E['I' + l] = LI; E['B' + l] = np.zeros((0, 12)); E['BI' + l] = np.zeros((0, 3), np.int64)
        F = np.array(L.fo, np.float64).reshape(-1, 12)
        if len(F): F[:, :3] -= at
        E['F' + l] = F; E['G' + l] = np.array(L.foi, np.int64).reshape(-1, 3)
    E['J'] = json.dumps(dict(S=[], W=[], L=[], M=[], at=at))
    np.savez(f'h/{k}.npz', **D); np.savez(f'h/doorleaf{idx}.npz', **E)
    print(k, 'hi', len(D['Ih']), '+', len(D['Gh']), 't · lo', len(D['Il']), '· leaf', len(E['Ih']), len(E['Il']), 'at', at, round(time.time() - t, 1), 's', flush=True)
for k in sys.argv[1:] or m_more.MODELS: run(k)
