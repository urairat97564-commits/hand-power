# Wizard characters: notes for the game side

Metres, front = -Y, up = +Z, the character's left = +X, feet at z 0, A-pose (arms 45 deg down). 30 fps.

## Files
| script | makes |
|---|---|
| `rig.py`, `body.py`, `toon.py` | shared skeleton and test poses, mannequin, preview shader |
| `build_head.py` | `head3.blend`: head3, eyes3, brows3, beard3, hair3, hair3_hat |
| `fit0.py` (+ `fit*.py`), `hat1.py` | `fit0.blend`: outfit and hat, their maps (PNG next to the script) |
| `anim.py` | the 13 actions (`bake(rig, style)`; styles ELDER, CHILD, MAN, LADY) |
| `assemble.py [--fbx DIR]` | `char3.blend` (one rig, all pieces, actions, maps packed). Re-run after head3 or fit0 change |
| `animcheck.py`, `fit0test.py check`, `fit0pack.py` | checks and packed size; `animcheck.dress()` is the physics stand-in |

The game loads one file per piece (head3, hair3, fit0, hat1 ...), each with its own maps. Pieces are separate objects, `_h` PC, `_l` phone.
`hair3_hat` is worn with a hat, `hair3` without. FBX: meshes and animations are exported separately (`char3_h`, `char3_l`, `char3_anim`).

## Bones (92)
- Body (animated by the actions, Unity Humanoid names): Hips Spine Chest UpperChest Neck Head, Shoulder_ UpperArm_ LowerArm_ Hand_
  UpperLeg_ LowerLeg_ Foot_ Toes_ (`_L` / `_R`).
- Eye_L, Eye_R: never keyed (gaze is the game's).
- Twist helpers: UpperArmTwist_ takes 50 % of the upper arm roll, LowerArmTwist_ 50 % of the hand roll.
- Physics chains, never keyed: Sleeve1_ Sleeve2_ (under LowerArm), Skirt{1-8}_{1-3} (under Hips; 1 = front left, counter-clockwise
  seen from above, at 22.5 + 45*(i-1) deg), Cape{1-3}_{1-4} (UpperChest; 1 left, 2 middle, 3 right), Hair{1-6}_{1-3}, Beard_{1-3},
  Hat_{1-3} (Head).
- Max 4 weights per vertex, normalised. No scale on bones or objects.

## Physics defaults (needed: without them knees show through and sleeves stand up)
- Sleeves: the bell first rolls round the forearm to its under side (limit +-90 deg), then swings towards gravity (limit 115 deg;
  Sleeve1 takes 70 % of the swing, Sleeve2 all of it). Test: overhead pose (110 drapes well, 140 collapses on the arm), forward pose.
- Skirt (replaces a plain "60 % follow"; per chain, angle a = 22.5 + 45*(i-1) deg):
  - face = max(0, cos a) if the leg on that side swings forward, max(0, -cos a) if back; w = min(1, 1.25*face).
  - belt = 40 % from "yaw only" towards the hips rotation (the cloth does not tip with a leaning pelvis).
  - Segment 1 = slerp(belt, thigh rotation, 0.75*w): follows the thigh it faces, else hangs.
  - Segments 2 and 3 hang towards vertical (hips yaw only) and keep 45 % / 22 % of segment 1's swing;
    for a leg swung back (back chains) 85 % / 65 %, so the shin stays inside.
  - No segment may curl inward: its outward (radial) component is never negative.
  - Fast motion: back and side chains stream behind (segments 2 / 3 by 1.1 / 2.0 x (cape trail - 18 deg)).
  - Test: knee-up (hip 85, knee 100), walk, run, dash. Collide with the legs on top of this.
  - At rest the front falls straight from belt to hem (at most 3 cm before the line belt -> shin).
- Floor: skirt and cape bones lie on the ground instead of going through it (kneeling in `lose`).
- Cape: hangs by gravity, trails when moving (preview: walk 7, run 38, dash 48 deg;
  segment 1 stays near the back, segments 2-4 take 0.6 / 1.05 / 1.5 x the angle).
- Test functions: `hang_sleeves`, `follow_skirt` in `fit0test.py`; test poses `overhead+hang`, `forward+hang`, `walk+skirt`,
  `kneeup+skirt`.

## Maps
- `<piece>_color`: clean colour, no baked light. PC outfit 2048, hat 1024; phone half.
- `<piece>_ilm`: RGB only, half the colour size. R gloss / metal, G shadow bias (.5 neutral), B highlight sharpness. Linear.
- `<piece>_id`: one channel, lossless, read nearest, full colour size. 0 skin / cloth, 64 leather, 128 hair, 192 metal, 255 gem.
  A piece of one material may carry the property `mat_id` instead of a map.
- `<piece>_normal`: outfit and hat, half the colour size; not on phones.
- Phone set of fit0: `fit0_color_l / _ilm_l / _id_l.png` (cape emblem lines 1.5x bolder); packed with the `_l` mesh.
- Tint: vertex colour `Col` RGB = masks (R main, G second, B hair), black = keep the map colour; A = outline width.
  `final = colour * lerp(1, playerTint, mask)`, and NO tint where id >= 160 (gold, gem). Masked areas are painted light grey.
- Outline: smoothed normals in UV2 `outline` (octahedral, tangent space).
- Preview tints (linear): main (.035,.055,.16), second (.80,.72,.58), hair (.80,.82,.88), gem (.05,.75,.85).
- Quantised vertex (size estimate, `fit0pack.py`): 24 B = position u16x3, normal oct i8x2, uv u16x2, Col RGBA4444, outline i8x2,
  bones u8x4, weights u8x3 + pad. Sizes are counted with the mesh deflated.

## Animations
Loops have first frame == last frame. In place; the game moves the character. The only root translation is on Hips.
`speed` = ground speed the feet match: play at `actualSpeed / speed`.

| action | frames | speed m/s | ends |
|---|---|---|---|
| idle | 120 loop | - | |
| walk | 32 loop | 1.05 | |
| run | 20 loop | 3.8 | flight at frames 7-9 and 17-19 |
| back | 32 loop | 0.75 | |
| strafeL, strafeR | 28 loop | 0.6 | |
| jump | 14 | - | = frame 0 of fall |
| fall | 24 loop | - | legs tucked; the game gives the height |
| land | 18 | - | starts as fall frame 0, ends as idle frame 0 |
| dash | 16 | - | idle to idle |
| hit | 18 | - | idle to idle |
| win | 75 | - | hold the last frame (hand to beard) |
| lose | 75 | - | hold the last frame (on one knee) |

Arms in the actions are calm and simple: the game overrides them with camera tracking.
