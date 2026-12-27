# แถบภาพท่า: python strips.py [ท่า ...] → s_<ท่า>.png (8 เฟรม · แถวบนหน้าเฉียง แถวล่างข้าง · มีพื้น) · python strips.py rev = ต่อรวม
import sys, os, numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import bpy
from PIL import Image, ImageDraw
import shots as S
NAMES = ['idle', 'windup', 'slam', 'rest', 'spin', 'raise']
W, H = 187, 250
def strips(names):
    S.load(); sc = bpy.context.scene; sc.cycles.samples = 8; ob = bpy.data.objects['rig']
    me = bpy.data.meshes.new('g'); me.from_pydata([(-6, -6, -.002), (6, -6, -.002), (6, 6, -.002), (-6, 6, -.002)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('ground', me); sc.collection.objects.link(g); m = bpy.data.materials.new('g'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.09, .08, .10, 1); b.inputs['Roughness'].default_value = .9; me.materials.append(m)
    for name in names:
        ac = bpy.data.actions[name]; ob.animation_data_create(); ob.animation_data.action = ac; ob.animation_data.action_slot = ac.slots[0]; f0, f1 = map(int, ac.frame_range); R = Image.new('RGB', (W * 8, H * 2), S.BG)
        fr = [int(round(x)) for x in np.linspace(f0, f1, 9 if name == 'idle' else 8)][:8]
        if name == 'slam': fr = [1, 4, 6, 8, 9, 12, 16, f1]
        for i, f in enumerate(fr):
            sc.frame_set(f)
            for j, (az, el) in enumerate(((60, 12), (0, 6))): R.paste(S.shot(az, el, (0, .45, 1.85), 5.9, W, H), (i * W, j * H))
            ImageDraw.Draw(R).text((i * W + 4, 4), f'{name} f{f}', fill=(230, 230, 230))
        R.save(f'{S.OUT}/s_{name}.png'); print('strip', name, flush=True)
def rev():
    l = [Image.open(f'{S.OUT}/s_{n}.png') for n in NAMES]; R = Image.new('RGB', (l[0].width, sum(i.height + 6 for i in l)), (90, 80, 100)); y = 0
    for i in l: R.paste(i, (0, y)); y += i.height + 6
    R.save(S.OUT + '/rev.png')
if __name__ == '__main__':
    a = sys.argv[1:] or NAMES
    if a == ['rev']: rev()
    else:
        strips(a)
        if not sys.argv[1:]: rev()
