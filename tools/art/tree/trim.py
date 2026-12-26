# ตัดก้านเปล่าที่โคนช่อ (ช่อที่ชี้เข้าหาตาจะได้ไม่เห็นก้านดำลอยอยู่บนใบ) : แก้ alpha ในไฟล์ raw
import sys, numpy as np
for k in sys.argv[1:]:
    f = f'o/l_{k}.raw'; d = np.fromfile(f, np.float32); N = int(round((d.size / 8) ** 0.5)); d = d.reshape(N, N, 8); a = d[..., 3]; w = a.sum(1); y = N - 1
    while y > 0 and w[y] < N * 0.105: y -= 1
    cut = y + int(N * 0.012); r = np.arange(N); m = np.clip((cut + N * 0.018 - r) / (N * 0.03), 0, 1); m = m * m * (3 - 2 * m); d[..., 3] = a * m[:, None]; d.tofile(f); print(k, 'cut row', cut, '/', N, 'coverage', round(float((d[..., 3] > .4).mean()), 3))
