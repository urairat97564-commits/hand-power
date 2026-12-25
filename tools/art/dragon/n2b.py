import sys, numpy as np
d = np.load(sys.argv[1]); v, f = d['v'], d['f']; open(sys.argv[2], 'wb').write(np.array([len(v), len(f)], np.int32).tobytes() + v.astype(np.float32).tobytes() + f.astype(np.int32).tobytes())
