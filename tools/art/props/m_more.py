import importlib, os
from m_house import MODELS as M0
MODELS = dict(M0)
for nm, mod in [('house%d' % i, 'm_h%d' % i) for i in range(1, 8)] + [('tower', 'm_tower')]:
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), mod + '.py')): MODELS[nm] = getattr(importlib.import_module(mod), nm)
