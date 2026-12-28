# รวมภาพ dv/r0..11.png → ../out/doorview.webp (4×3 ช่องละ 192×320)
from PIL import Image
A = Image.new('RGB', (768, 960))
for i in range(12): A.paste(Image.open(f'dv/r{i}.png').convert('RGB').resize((192, 320), Image.LANCZOS), (i % 4 * 192, i // 4 * 320))
import os
for q in (90, 86, 80, 72, 64):
    A.save('../out/doorview.webp', 'WEBP', quality=q, method=6)
    if os.path.getsize('../out/doorview.webp') <= 180000: break
print(q, os.path.getsize('../out/doorview.webp')); A.save('dv/atlas.png')
