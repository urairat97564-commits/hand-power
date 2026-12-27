# add_clips.py : three game clips on top of the model's six (lean, whirl, land), same solver as anim.py
import os, sys, math, numpy as np, bpy
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import types; _s = types.ModuleType("scipy"); _s.spatial = types.ModuleType("scipy.spatial"); _s.spatial.cKDTree = None; _s.ndimage = types.ModuleType("scipy.ndimage"); _s.sparse = types.ModuleType("scipy.sparse"); sys.modules.update({"scipy": _s, "scipy.spatial": _s.spatial, "scipy.ndimage": _s.ndimage, "scipy.sparse": _s.sparse})
import anim as AN
from anim import P, keys, A, sm, TAU
bpy.ops.wm.open_mainfile(filepath=HD + '/thundergod.blend', use_scripts=False); ob = bpy.data.objects['rig']
if ob.animation_data: ob.animation_data.action = None
for pb in ob.pose.bones: pb.matrix_basis.identity()
b = AN.Body(ob); idle0, wind, hit, slam_end, up = AN.poses(); wind, hit = b.natural(wind), b.natural(hit); slam_end = P(hit, **{k: slam_end[k] for k in ('rp', 'sp', 'hd', 'jaw')})
# lean: from the slam he drags the head back along the ground and stands up, one fist on the butt of the upright hammer
lean = P(idle0, rp=(.02, .0, -.07), hips=(0, -2, 3), sp=(-6, -3, -4), hd=(6, 2, -6), jaw=3, P=(.98, .46, 1.31), D=(.03, .06, -1), Q=(-.55, -.83, 0), N=(0, 1, 0),
         poR=(1, -.5, .2), mL=0, lw=(-1.06, .22, 1.20), poL=(-1, -.5, -.3), lc=.75, clL=(0, 2, -6), clR=(0, -2, 6), fR=(.06, -.04, 0), fL=(-.06, .16, 0))
b.action('lean', 1.6, keys(1.6, slam_end, lean,
    (.18, dict(rp=(.02, .15, -.57), sp=(40, -4, -3), hips=(17, 0, 0), hd=(-20, 0, -5), P=(.22, 1.18, .50), D=(.02, 1, -.13), N=(0, 0, -1))),
    (.45, dict(rp=(.05, .07, -.40), sp=(20, -4, -5), hips=(9, -2, -2), hd=(-8, 0, -3), P=(.52, .99, .90), D=(.03, .82, -.57), mL=.35, N=(0, .5, -.8))),
    (.75, dict(rp=(.06, .02, -.20), sp=(2, -5, -7), hips=(2, -3, -3), P=(.86, .66, 1.20), D=(.04, .43, -.90), Q=(-.45, -.85, -.3), mL=0, lw=(-.95, .45, 1.2), fL=(-.05, .26, .08), N=(0, .9, -.4))),
    (1.02, dict(rp=(.02, -.01, -.11), sp=(-9, -3, -4), hd=(9, 2, -5), P=(.98, .48, 1.31), D=(.03, .09, -1), fL=(-.06, .16, 0))),
    (1.25, dict(sp=(-4, -3, -4), rp=(.02, .0, -.06)))), smooth=1)
# whirl: deep wide stance, hammer flat and low at the end of the right arm, small alternating steps (the game turns the whole body)
mid = P(idle0, rp=(-.14, -.02, -.38), hips=(8, -8, 0), sp=(16, -17, -8), hd=(-6, 10, 10), jaw=14, P=(1.50, .28, 1.22), D=(.99, .02, -.15), Q=(-.05, -1, .05), N=(0, .1, 1), poR=(0, -.4, -1),
        clR=(0, -4, 16), mL=0, lw=(-1.36, -.05, 1.66), poL=(-.4, -1, -.5), lc=.6, clL=(0, -6, -6), fR=(.12, -.10, 0), fL=(-.12, .14, 0))
def whirl(t):
    p = dict(mid); u = t / .6
    for sd, off in (('R', 0.), ('L', .5)):
        k = max(0, math.sin(TAU * (u + off))) ** 2; p['f' + sd] = p['f' + sd] + A(0, 0, .16 * k)
    p['rp'] = p['rp'] + A(0, 0, .03 * math.cos(2 * TAU * u)); return p
b.action('whirl', .6, whirl, True, smooth=0)
# land: comes down with the hammer up and knees drawn, drives into a deep crouch, rises to guard (contact at 0.40 s)
air = P(idle0, rp=(0, 0, -.02), sp=(-10, 0, -8), hd=(16, 0, 0), jaw=8, P=(.86, .46, 2.20), D=(.30, -.30, .90), mL=0, lw=(-1.35, .35, 1.75), lc=.7, poL=(-.5, -1, -.4), fR=(.05, -.18, .42), fL=(-.05, .26, .62), ptR=18, ptL=12)
slam = P(idle0, rp=(.02, .06, -.55), hips=(14, 0, 0), sp=(30, -2, 4), hd=(8, 0, 0), jaw=16, P=(.80, .80, 1.05), D=(.66, .70, -.14), mL=0, lw=(-1.05, .65, .70), lc=.5, poL=(-1, -.4, .2), fR=(.14, -.16, 0), fL=(-.14, .24, 0))
b.action('land', 1.3, keys(1.3, air, idle0,
    (.22, dict(fR=(.09, -.17, .26), fL=(-.09, .25, .30), ptR=0, ptL=0)),
    (.40, {k: slam[k] for k in ('rp', 'hips', 'sp', 'hd', 'jaw', 'P', 'D', 'mL', 'lw', 'lc', 'poL', 'fR', 'fL')}),
    (.56, dict(rp=(.02, .05, -.58), sp=(33, -2, 4), P=(.80, .80, 1.02), fR=(.14, -.16, 0), fL=(-.14, .24, 0))),
    (.92, dict(rp=(0, 0, -.14), sp=(-2, -2, 6), hd=(-4, 0, -2), mL=.6, P=(.45, .70, 1.45), D=(.82, .42, .25)))), smooth=1)
bpy.context.scene.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=HD + '/thundergod_x.blend', compress=True); print('saved', [a.name for a in bpy.data.actions])
