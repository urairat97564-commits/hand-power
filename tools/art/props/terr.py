import json, math, os
_d = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/terr.json'))
def local(name, a):
    v = _d[name]; r = v['r']; g = v['g']; y0 = v['y']; c, n = math.cos(a), math.sin(a)
    def h(mx, gz):
        wx = mx * c + gz * n; wz = gz * c - mx * n; fi = max(0, min(len(g) - 1.001, (wx + r) * 4)); fj = max(0, min(len(g) - 1.001, (wz + r) * 4)); i, j = int(fi), int(fj); u, w = fi - i, fj - j
        return (g[j][i] * (1 - u) + g[j][i + 1] * u) * (1 - w) + (g[j + 1][i] * (1 - u) + g[j + 1][i + 1] * u) * w - y0
    return h
