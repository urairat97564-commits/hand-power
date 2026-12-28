# ตรวจ energy.blend: python check.py
import sys, os
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import models as M
from fxkit import check
B = {n: f().budget for n, f in M.ALL.items()}
check(HD + '/energy.blend', B)
