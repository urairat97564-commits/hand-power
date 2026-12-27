# แถบภาพท่า: python strips.py [ท่า...] → s_<ท่า>.png (8 เฟรม × เฉียงหน้า/ข้าง มีพื้น) และ rev.png
import sys, os, math, numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import bpy, shots as S
from PIL import Image, ImageDraw
ORDER = ['idle', 'rise', 'windup', 'slam', 'stand', 'lift', 'stomp']
FR = dict(slam=[1, 4, 6, 8, 9, 12, 17, 31], stomp=[1, 7, 13, 17, 20, 23, 28, 37], rise=[1, 12, 22, 31, 38, 43, 52, 61])
W, H = 186, 200
def main(names):
    S.load(); sc = bpy.context.scene; ob = bpy.data.objects['rig']; sc.cycles.samples = 6
    me = bpy.data.meshes.new('g'); me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [[0, 1, 2, 3]]); m = bpy.data.materials.new('g'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.09, .07, .06, 1); p.inputs['Roughness'].default_value = .9; me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('g', me))
    for n in names:
        a = bpy.data.actions[n]; ob.animation_data.action = a; ob.animation_data.action_slot = a.slots[0]; f0, f1 = map(int, a.frame_range)
        fr = FR.get(n) or [int(round(f0 + (f1 - f0) * i / (7 if n != 'idle' else 8))) for i in range(8)]
        R = Image.new('RGB', (W * 8, H * 2), S.BG); d = ImageDraw.Draw(R)
        for i, f in enumerate(fr):
            sc.frame_set(f)
            for j, (az, el) in enumerate(((58, 10), (2, 6))): R.paste(S.shot(az, el, (0, .25, 1.85), 4.9, W, H), (i * W, j * H))
            d.text((i * W + 4, 3), f'{n} {f}', fill=(255, 230, 160))
        R.save(f'{S.OUT}/s_{n}.png')
    have = [n for n in ORDER if os.path.exists(f'{S.OUT}/s_{n}.png')]; Q = Image.new('RGB', (W * 8, H * 2 * len(have) + 4 * len(have)), (120, 100, 60))
    for i, n in enumerate(have): Q.paste(Image.open(f'{S.OUT}/s_{n}.png'), (0, i * (H * 2 + 4)))
    Q.save(S.OUT + '/rev.png')
if __name__ == '__main__': main(sys.argv[1:] or ORDER)
