# Wizard characters: notes for the game side

Metres, front = -Y, up = +Z, the character's left = +X, feet at z 0, A-pose (arms 45 deg down). 30 fps.

## Rebuild
Blender 5.3 as a Python module (`bpy`, numpy, Pillow), run from this folder, in this order:
1. `python build_head.py save` -> `head3.blend`
2. `python fit0.py` -> `fit0.blend` and the outfit / hat maps (PNG here, git-ignored)
3. `python assemble.py [--fbx DIR]` -> `char3.blend` (+ FBX and a re-import check)
4. checks: `python animcheck.py`, `python fit0test.py check`, `python fit0pack.py`, `python headpack.py`
5. `python step1.py` only for the skeleton test picture (writes `base.blend`, not needed).

`assemble.py` also TUCKS the mantle: it presses it up to 35 mm down under the resting hair and beard. So the shipped
`fit0` meshes are the ones in `char3.blend` / its FBX, not those in `fit0.blend`; a new hair shape needs a new assemble.

## Objects in `char3.blend`
`rig`; `head3 eyes3 brows3 beard3 hair3 hair3_hat fit0 hat1`, each `_h` and `_l` (`_l` and `hair3_h` hidden);
13 actions; all maps packed. Hands are not part of it: the game's hands (`tools/art/hand`, cm, origin at the wrist,
scale .01) go on `Hand_L` / `Hand_R`; the gold bracers cover the wrist join.

## Size (dressed, with head and hair)
| | tris with hat | tris without | packed, mesh deflated | raw mesh |
|---|---|---|---|---|
| PC | 34.1k | 32.2k | 0.74 MB (head side .26, outfit + hat .48) | 1.17 MB |
| phone | 7.8k | 7.2k | 0.20 MB (head side .07, outfit + hat .13) | 0.32 MB |

Without the hands. Budgets (PC 1.1 MB / 35k, phone 0.25 MB / 8k) hold with deflated meshes, not with raw ones.

## Open flaws
- Head turns / nods need the beard rule above; without it the beard goes into the collar and mantle.
- Long hair locks and the beard still dip into the mantle or collar in places (most with the head turned 40 deg); hair
  chains have no collision in the preview.
- Cloth motion is a scripted stand-in: the cape looks stiff from the side, the dash reads partly as a lunge (back panels
  on the floor), and in knee-up the leg comes out through the open front of the robe.
- FBX has been re-imported in Blender only, not opened in Unity.

## Version 2 of the outfit and hat (in review)
`python fit0v2.py` (+ `hat1v2.py`) -> `fit0_v2.blend`, maps `fit0v2_*` / `hat1v2_*`; same object names, bones, tools and
map formats. `fit0.blend` / `char3.blend` still hold version 1. Sized for the slim head (.142 wide, chin 1.512, top 1.747).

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
- Beard: must keep lying on the chest when the head moves, or it goes into the collar and mantle: rotate `Beard_1..3`
  back 60 % of the head's yaw (against UpperChest) and forward 1.2 x the nod, plus 10 deg when turned (max 40)
  (`follow_beard` in `animcheck.py`).
- Floor: skirt and cape bones lie on the ground instead of going through it (kneeling in `lose`).
- Cape: hangs by gravity, trails when moving (preview: walk 7, run 38, dash 48 deg;
  segment 1 stays near the back, segments 2-4 take 0.6 / 1.05 / 1.5 x the angle).
- Test functions: `hang_sleeves`, `follow_skirt` in `fit0test.py`; test poses `overhead+hang`, `forward+hang`, `walk+skirt`,
  `kneeup+skirt`.

## Maps
- `<piece>_color`: clean colour, no baked light. PC outfit 2048, hat 1024; phone half. RGB = sRGB colour with gold
  painted in it (soft 1.5 texel edge). **A = tint weight** (linear, filtered like the colour): 1 takes the player tint,
  0 none (gold). Stored values are never below 4/255. Load it as data alpha: NOT premultiplied, not used as
  transparency; WebP with `exact` on and lossless alpha, PNG as is.
- `<piece>_ilm`: RGB only, half the colour size. R gloss / metal, G shadow bias (.5 neutral), B highlight sharpness. Linear.
- `<piece>_id`: one channel, lossless, read nearest, full colour size. 0 skin / cloth, 64 leather, 128 hair, 192 metal, 255 gem.
  A piece of one material may carry the property `mat_id` instead of a map.
- `<piece>_normal`: outfit and hat, half the colour size; not on phones.
- Phone set of fit0: `fit0_color_l / _ilm_l / _id_l.png` (cape emblem lines 1.5x bolder); packed with the `_l` mesh.
- Tint: vertex colour `Col` RGB = masks (R main, G second, B hair), black = keep the map colour; A = outline width.
  `final = colour * lerp(1, playerTint, mask * colorMap.a)`. Masked areas are painted light grey.
- Metal shading: `metal = (id == 192) * (1 - colorMap.a)`. The id map (nearest) is drawn about one texel wider than the
  gold, so it only says which shading applies; the soft alpha gives the edge. (Head / hair maps: see Head, unchanged.)
- Outline: smoothed normals in UV2 `outline` (octahedral, tangent space).
  The outline hull must get the same shape key values as the piece, or old brows / moustache stay visible behind it.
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

## Head
`head3.blend` (build: `build_head.py save`): `head3`, `eyes3`, `brows3`, `beard3`, `hair3` and, under the hat, `hair3_hat`
instead of `hair3`; each `_h` (PC) and `_l` (phone), skinned to `rig`. Faces that are never seen are removed (`cull.py`:
all expressions, chains bent 25 deg sideways / back / forward and 40 forward), so keep physics inside the limits below.

Physics chain limits (degrees from rest, whole chain):
- Beard (`Beard_1..3`): back (into the chest) 0, forward 40, sideways 30.
- Hair (`Hair1..6_1..3`; 1 front left, 2 front right, 3 / 4 sides, 5 / 6 back): sideways 30, back 30, forward 10.
  (Back locks towards the body and front strands into the face are the forward / inward directions.)

Gaze (`Eye_L`, `Eye_R`): yaw +-12, pitch +-9.

Shape keys (same names on every piece that has them): `blink`, `smile_eyes`, `angry`, `surprise`, `pain`, `mouth_A`,
`mouth_O`, `mouth_smile`, `mouth_teeth`. `head3`, `brows3`, `beard3` have all nine; `eyes3` only `surprise` (smaller iris):
set a key by name on all pieces together.

Materials and maps (`_ilm` RGB at half size: R gloss, G shadow bias, B highlight sharpness):
- `head3`: `head3_face_color`, `head3_face_sdf`, `head3_ilm` (face UV = front projection); `head3_skin_color`,
  `head3_skin_ilm`, `head3_skin_id` (cylinder UV; the earring is the gold cell). Face material is id 0.
  Mouth and lashes use `eyes3_color`.
- `eyes3`: `eyes3_color`, `eyes3_ilm`; `mat_id` 0; unlit.
- `brows3`, `beard3`: `hair3_color` / `hair3_ilm`; `mat_id` 128.
- `hair3`, `hair3_hat`: `hair3_color`, `hair3_ilm`, `hair3_id` (hair 128, clasp gold 192, gem 255), `hair3_ring`.

`hair3_ring`: grey mask in hair UV = the painted angel-ring highlight. Where view facing is high, lerp the hair colour
towards a brighter one (preview: `colour * 1.35 + (.12, .13, .17)`, faded in with smoothstep(.35, .8, |N.V|)).

Face shadow map (`head3_face_sdf`, face UV): threshold for light from the character's LEFT. With the light's horizontal
angle from the face's front `a` in 0..180 deg, a texel is lit when `sdf > a / 180` (smoothstep +-.015). For light from the
right, sample with `u` mirrored (`1 - u`). Do not use N.L on the face material.

## A new head (character = data + own hair function)
`python build_head.py <n> [save pass1 ...]` sets env `CHAR=<n>`; head.py imports `char<n>.py` as `head.CF`, and
hair.py / paint.py / build_head.py read everything personal from it. So two people can work on two char files at once.
`char3.py` is the example (version 2 of the elder, saved as head3_v2.blend until approved). Copy it, then set:
1. `N`, `BLEND`, `HEAD_C`.
2. Shape: `POLE`, `CAGE` (7 meridians x 13 rows, left half), `features()` (nose, lips, sockets), `SKIN`.
3. Eyes: `EYE`, `ER`, `EYE_IN/OUT`, `UPPER_C`, `LOWER_C`, `IRIS`, `LASH`, `paint_iris()`. Keep z of EYE near 1.608
   (the rig's eye bones are fixed). `MOUTH_Z`, `MOUTH_W`, `EAR`.
4. Paint: `paint_face()`, `SDF` (face shadow map), `ILM_SHADOWS`, `RING` (hair shine).
5. Hair: `HAIRLINE`, `hair_pieces(h, lod)`, `beard_pieces(h, lod)` (return [] for none), `brows(h, lod)`, `CROWN`,
   `CHAINS_OF` (lock column -> Hair chain). `h` is the hair module: `h.clump`, `h.lock`, `h.cap_piece`, `h.sc(az, el, off)`
   (on the scalp), `h.P_(side, ('s',az,el,off), ('f',x,z,off), (x,y,z))`, `h.root_el`, `h.beard_shell`, `h.soften_lines`.
   Every lock needs its own atlas column 0..21 (mirrored locks share).
6. Fast round: `LODS=h NOCULL=1 SPP=4 python build_head.py <n> pass1` (about 40 s). Final: no env vars.
Not yet per character: the nose point rows in head.tessellate(), the lid and mouth amounts in keys.py.

## Emotes (emotes.py)
`emotes.bake(rig, style)` (also run by assemble.py) adds 15 actions, 30 fps, body bones only (no chains, no eyes):
em_wave 72, em_bow 66, em_think 84, em_laugh 75, em_clap 60, em_cheer 66, em_sad 90, em_angry 75, em_point 54,
em_sit_in 60 / em_sit_loop 90 / em_sit_out 60, em_dance_in 45 / em_dance_loop 72 / em_dance_out 45 (frame count = last frame).
One-shots, sit_in and dance_in start on idle frame 0; one-shots, sit_out and dance_out end on it. style['beard']=False: em_think holds the chin.
em_sit: hips 0.145 m above the floor. The action holds only the body; the spread robe and cape on the floor are the game's
cloth physics (needs a floor collider). The pictures use a stand-in for it.
`char3.blend` in the repo does not hold the emotes until assemble.py is run again.

## Character 0: Magic Girl head and hair (branch chars/magic-girl-hair, in review)
`python build_head.py 0 save` -> `head0.blend` (head0 eyes0 brows0 hair0 hair0_hat, `_h` / `_l`, no beard), then
`python hat0.py [DIR]` -> `DIR/magic_girl.blend` (+ the beret `hat0_h` / `_l` and the outfit `fit2_h` / `_l`), `magic_girl.glb` (child rig +
the `_h` set: head, hair with the beret, outfit; vertex colour `Col` as COLOR_0, shape keys) and `magic_girl.png` (whole, front, side, back, face).
- `char0.py` (round 2): the elder's cage made a child's: skull 13 % bigger and 15 % taller above the fixed eye bones, face below them
  x0.84, round cheeks, small chin and nose, big violet eyes, thin brows; fuller hair volume (cap 1.2-2.8 cm), clumps 1.5x thicker,
  honey-blonde hair in 11 clumps per side set: 4 bang locks + a longer centre lock to the brows, temple locks, big S-curved
  front locks to the chest (Hair1/2), side and back falls to the waist (Hair3..6), nape locks under. Colours: `HAIR_COLORS`.
- `hat0.py`: beret on `char0.HAT` (band plane z 1.688, tilted back 12 deg); the band follows the pressed hair all round (measured
  from `hair0_hat_h`), puffy pouf overhanging at the back, gold diamond frame + gem at the front, all on `Head`.
  Checks it prints: band-to-hair distance, no hair through the beret, skin distance under it.
- Shared changes: `build_head.py` names the objects after the character (`head<n>` ...) and skips empty sets (no beard);
  `paint.py` takes a character's own hair colours (`HAIR_COLORS`, defaults = the elder's); `hair.flatten_for_hat` takes optional
  `HAT['press']` / `HAT['squeeze']` ranges (defaults = the old ones). Character 3 builds as before.
- Round 3: big S-waves along the side and back locks (wave 1.6-2.2 cm, about 2 waves per lock), front locks over the chest.
- Her own skeleton (hat0.py): the body below the neck is the elder's x0.72 tall, x0.80 wide (`rig.build(J=...)`, Body(elder=False));
  the head set is built at the elder's height and moved down 0.435 m with Head / Eye / HeadTop, what hangs below the chin follows
  the smaller body (`follow`). 1.335 m tall, eye bones at z 1.170, neck bone 0.055 m; the rig's custom property `variant` says so.
  The actions and outfits made for the adult skeleton do not fit it: bake her actions on this rig (anim.py CHILD style).
- Round 4: `C(..., subs=...)` lays smaller locks over the big ones (same column and chain, shorter, own wave; PC set only),
  split tips on the side / back falls, 6 stray strands (column 9, PC only), 3 thin strands between the bangs; hanging hair
  5-7 % wider; taller beret. PC set 17.1k tris (hair 12.4k), phone 3.1k.
- Round 5, outfit `fit2.py` (built by hat0.py on her skeleton): the body itself as white tights, dark purple bodice with gold
  belt and neckline, blue brooch, white skirt with a ruffled lilac hem (Skirt chains), open purple over-skirt, two layers, gold
  trim, pointed tips at the front corners and sides (Skirt chains), lilac puffed shoulders, purple bell sleeves (ends on
  Sleeve1/2) with white cuffs, golden fur collar (UpperChest / Neck), back bow with gem and tails, purple boots with gold cuffs
  and gems. Flat colours per material (`fit_*`), no UV or texture maps yet. Hair points inside the outfit are pushed out (hat0.py).
- Round 6: gold four-pointed stars on the over-skirt, gold cuff bands on the boots, collar fuller at the front, smoother back
  hair (fewer sub-locks, softer waves), rounder beret, the staff `staff0` (prop, 952 tris, grip at z .50, stands beside her;
  put it on Hand_R in the game). Tights are only the visible legs (the body under the clothes is not shipped).
- Round 7: the collar is two rows of round fur tufts (one row on the phone), bigger brighter stars (`fit_star`), soft folds
  in the skirt, over-skirt and sleeve bells (geometry, so the toon shading shows them), hair pushed 7 mm off the outfit and
  smoothed over its neighbours (no more dark outline specks), phone set picture `magic_girl_phone.png`.
  Triangles: PC set 35.0k (fit2_h 16.6k, head + hair 16.7k, beret 1.6k), phone 7.9k (fit2_l 4.1k): inside 35k / 8k.
- Round 8: face shorter and rounder (lower face and neck x0.66), bigger eyes, tiny nose, small open smile; slim neck; the head
  set 25 % bigger about the chin (`HS`) on the child skeleton for the sheet's chibi proportions (1.37 m); hair strand lines,
  darker lock sides and highlights in the hair map (`HAIR_COLORS` lines / edge / light, paint.py); hanging hair wider and
  blended softly into the body's scale; painted cloth atlas `fit2_color_*` (one cell per fabric, cylinder UVs, material
  `fit2_cloth_*`); vest with a white front panel and gold edges; over-skirt front edges to the knee, pointed side tails near
  the ankles; bigger fur collar and shoulder puffs; at most 4 bones per point on the outfit.
- Unity files (hat0.py): `magic_girl.glb` (PC) and `magic_girl_phone.glb` (phone) for glTFast, `magic_girl.fbx` (PC, textures
  embedded) for a Humanoid avatar. Export materials are plain PBR with the colour maps; `Col` is not exported (glTFast would
  multiply it in). Khronos glTF validator: 0 errors, 0 warnings on both .glb. Triangles: PC 34.9k + staff 0.95k,
  phone 7.9k + staff 0.95k.
  Unity: glb -> install package com.unity.cloud.gltfast, drop the .glb in Assets. Humanoid -> drop the .fbx, Rig: Humanoid,
  Avatar: Create From This Model, check the mapping (Hips, Spine, Chest, UpperChest, Neck, Head, Shoulder_/UpperArm_/LowerArm_/
  Hand_/UpperLeg_/LowerLeg_/Foot_/Toes_ L/R; hair, skirt, sleeve, cape bones stay generic for physics); Materials: Extract
  Textures, set them to the URP toon or Lit shader you use. LOD Group: LOD0 the PC meshes, LOD1 the phone meshes.

### Character 0, round 9
- Eyes taller and rounder (big white highlights, violet gradient iris); bangs end above the eyes; brows raised; beret sits higher (HAT z 1.704, tilt 15).
- Hair locks rounder and thicker (C wrapper th x2.1) with two strand lines per lock.
- Collar is now a smooth thick round scarf (torus with soft bumps); new off-shoulder lilac capelet (bell shape, puff, scalloped gold hem); blue gem brooch sits on the scarf front; shoulder puffs removed.
- Triangles: PC 34,824 + staff 952; phone 7,990 + staff 952. glTF validator: 0 errors, 0 warnings on both files.

## Design sheet of four (branch chars/design-sheet-four, in review)
Four characters from one design sheet: Genius Mage Girl (character 4), Elderly Witch, Princess, Knight. The sheet picture itself
is not in the repo; `vs_sheet.py SHEET box RENDER n OUT` makes the side-by-side check picture from a copy kept outside it.
`unity.py` is hat0.py's export made shared (`export(path, names, rig, FLAT, METAL, fbx)`).

### Character 4: Genius Mage Girl
`python build_head.py 4 save` (~6 min; `LODS=h NOCULL=1` ~40 s) -> `head4.blend`, then `python mage.py [DIR]` -> `DIR/genius_mage_girl.blend`,
`.glb`, `_phone.glb`, `.fbx`, `.png`, `_phone.png`.
- `char4.py`: character 0's child head (face, eyes) with blue eyes and chestnut hair cut as a jaw-length bob (`bob()` pulls every
  hanging point up towards the jaw and flares the ends), pointed bangs with a strand between the eyes, messy strays.
- `mage.py`: the wizard hat `hat4` (band fitted to the pressed hair as in hat0.py, wide flat brim with a gold rim, a cone that bends
  back and flops, gold band with a big eight-pointed star and gem); hair under the brim pressed below it; round brown glasses
  `glasses4` (rings, bridge, arms into the hair; on Head); child skeleton as hat0.py but the head set only x1.10 (the sheet's girl
  is about 5 heads tall, character 0 is x1.25); the outfit `fit4`; the staff `staff4` (character 0's).
- `fit4.py`: black tights, pale dress with a navy pleated underskirt, royal-blue coat (gold piping, gold buttons, opening in an
  upside-down V below the belt, navy band with gold dots above the hem), short shoulder cape with gold edge, sleeves with folded
  cuffs, chunky two-roll striped scarf with one long fringed tail (laid on the clothes by ray casting), brown belt with a gold
  buckle and gem, pouch on her right hip, brown knee boots with folded cuffs and two buckled straps. One painted atlas
  `fit4_color_*` (4 x 2 cells); `split_by_cell` gives each fabric its own points so no face spans two cells.
- Triangles: PC 33.8k + staff 0.95k; phone 7.9k + staff 0.95k. glTF validator 0 errors, 0 warnings; FBX re-imported in Blender (92 bones).

### Elderly Witch (character 3, version 2, made older and fuller)
`python build_head.py 5 save` -> `head3_witch.blend` (`char5.py`: char3 v2 with thick bushy brows dipping to the nose and painted
lines: frown, forehead, crow's feet, under the eyes, beside the nose; same object names head3 ...), then `python elder.py [DIR]`:
builds `fit0_witch.blend` (fit0v2 with `LONG` .14 m and `ROBE_R` .42: robe and cream petals nearly to the floor, A-line hem;
fit0v2.py defaults unchanged), assembles as assemble.py (tuck, 13 actions + 15 emotes; hair / beard chain bones taken from the
v2 head's rig: `assemble(..., adopt=('Hair', 'Beard'))`), writes `elderly_witch.blend`, `.glb`, `_phone.glb`, `.fbx`, `_anim.fbx`
(28 actions), `.png`, `_phone.png`. Triangles PC 31.5k, phone 6.8k. Validator 0 / 0.

### Character 6: Princess
`python build_head.py 6 save` (~8 min) -> `head6.blend`, then `python princess.py [DIR]` -> `princess.blend`, `.glb`, `_phone.glb`,
`.fbx`, `.png`, `_phone.png`.
- `char6.py`: character 0's head and hair, pale gold; everything hanging below z 1.50 1.5x as long and fuller (`long()`), every
  lock wavier and 12 % wider (`_Fuller` wraps the hair module for character 0's hair function); blue-violet eyes; no hat.
- `princess.py`: tiara `tiara6` (blue hairband ear to ear laid on the hair by rays, gold band with five leaf points, diamond gems);
  her teen skeleton (the elder's x0.86 tall, x0.82 wide, head set not scaled, moved down with the neck: 1.54 m); outfit `fit6`;
  scepter `scepter6` (character 0's staff shortened).
- `fit6.py`: skin where it shows (legs, shoulders), white bodice with a blue front panel and gold edges rising into a yoke to a
  high collar with a blue bow and gem, blue sash with a gold buckle and a big back bow with long tails, short pleated skirt in
  two tiers, long sheer overskirt in two layers (open front, pointed petals, floor-long at the back), puffs on the upper arms,
  long flowing sleeves with blue cuffs, white heeled shoes with blue frills. Atlas `fit6_color_*` (4 x 2).
- Triangles: PC 32.6k + scepter 0.95k; phone 7.2k + 0.95k. Validator 0 / 0.

### Character 7: Knight
`python build_head.py 7 save` (~5 min) -> `head7.blend`, then `python knight.py [DIR]` -> `knight.blend`, `.glb`, `_phone.glb`, `.fbx`,
`.png`, `_phone.png`.
- `char7.py`: character 3 version 2's slim adult head without the beard, blue eyes, straight dark brows, short messy black hair
  (pointed bangs to the eyes, spikes round the crown and back flicking out, locks over the ears, two tufts at the crown).
- `knight.py`: his skeleton (the elder's x0.95 tall, x0.98 wide, head set moved down with the neck: 1.69 m); outfit `fit7`;
  sword `sword7` (prop, grip at its origin along +Z; stands point down beside him in the pictures).
- `fit7.py`: navy tunic (the body offset) with a high gold-edged collar, navy trousers, a silver breastplate on the upper chest
  with gold rim and blue gem, three layered silver shoulder caps per side, silver vambraces, brown belt with a gold buckle,
  knee-long navy tabard panels with gold trim and a red middle panel, silver knee guards, dark brown boots with cuffs, a long red
  cape with folds, a gold hem and a gold cross (on the Cape1..3 chains, `wcape`). Atlas `fit7_color_*` (3 x 2).
- Triangles: PC 27.0k + sword 0.2k; phone 6.5k + 0.2k. Validator 0 / 0.
