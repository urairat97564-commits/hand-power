# แถบภาพท่า: 8 เฟรม × (หน้า 3/4, ข้าง) → s_<ท่า>.png และรวมเป็น rev.png (กว้าง 1500)   python strips.py [ท่า ...]
import sys, os
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import bpy, shots, anim
from PIL import Image, ImageDraw
W, H = 187, 270
def strip(name):
    ob = bpy.data.objects['rig']; ac = bpy.data.actions[name]; ob.animation_data.action = ac; ob.animation_data.action_slot = ac.slots[0]; n = int(ac.frame_end)
    R = Image.new('RGB', (W * 8 + 4, H * 2), shots.BG)
    for i in range(8):
        f = 1 + round((n - 1) * i / (8 if name in anim.LOOP else 7)); bpy.context.scene.frame_set(f)
        for j, az in enumerate((118, 4)): R.paste(shots.shot(az, 5, (0, .12, 1.78), 4.1, W, H), (i * W, j * H))
        ImageDraw.Draw(R).text((i * W + 4, 4), f'{name} {(f - 1) / 30:.2f}s', fill=(220, 225, 240))
    R.save(f'{shots.OUT}/s_{name}.png'); return R
if __name__ == '__main__':
    S = shots.load(); S.cycles.samples = 10
    for k in sys.argv[1:] or list(anim.LEN): strip(k)
    I = [Image.open(f'{shots.OUT}/s_{k}.png') for k in anim.LEN]; R = Image.new('RGB', (I[0].width, sum(q.height + 6 for q in I)), (90, 95, 110)); y = 0
    for q in I: R.paste(q, (0, y)); y += q.height + 6
    R.save(shots.OUT + '/rev.png')
