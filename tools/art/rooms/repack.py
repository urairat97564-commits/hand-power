# บรรจุห้องใหม่จาก npz (ไม่ต้องปั้น/อบแสงใหม่) : python repack.py ปลายทาง ห้อง…
import sys, json, gzip, struct, numpy as np
sys.path.insert(0, '.'); args = sys.argv[1:]; sys.argv = sys.argv[:1]
import rx
for i in map(int, args[1:]):
    Z = np.load(f'npz/room{i}.npz')
    r = gzip.open(f'../out/room{i}.bin').read(); n = struct.unpack('<I', r[4:8])[0]; head = json.loads(r[8:8 + n])[0]
    for k in ('s', 'G', 'F'): head.pop(k)
    ns = len(head.get('spin', []))
    D = {True: (Z['Vh'], Z['Ih']), False: (Z['Vl'], Z['Il']), **{('spin', h): [(Z[f'S{k}{l}V'], Z[f'S{k}{l}I']) for k in range(ns)] for h, l in ((True, 'h'), (False, 'l'))}}
    rx.pack_room(i, head, D, args[0])
