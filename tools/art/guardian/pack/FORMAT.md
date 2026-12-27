# GRD1: guardian files (version 1)

## Files of one guardian
| file | PC | phone |
|---|---|---|
| mesh | `<n>_h.bin` | `<n>_l.bin` |
| clips (shared) | `<n>_a.bin` | same |
| colour, sRGB | `<n>_c.webp` 2048 | `<n>_c_s.webp` 1024 |
| R,G = tangent normal X,Y (OpenGL, +Y), B = roughness. Linear, lossless WebP | `<n>_n.webp` 2048 | `<n>_n_s.webp` 1024 |
| R = glow amount, linear (if the source has a `_metal` image: G = metal) | `<n>_g.webp` 1024 | `<n>_g_s.webp` 512 |

Upload textures without flipping, premultiply or colour conversion. Normal Z = `sqrt(1 - x*x - y*y)`.
XY are rounded to steps of 2 (phone 4) and roughness to 8, out of 255, to make the files small.
Emission (linear) = linear colour × glow × `range.emissive`.

## Axes
Game x = forward (Blender +Y), y = **up**, positive (Blender +Z), z = side (Blender +X). Right-handed, metres,
front faces counter-clockwise. Note that `beast.bin` uses y down: flip in the view matrix, not in the data
(negating y in the data would also reverse winding and the bitangent sign).

## Container (all files, little-endian, not compressed)
| bytes | content |
|---|---|
| 0..3 | `GRD1` |
| 4..7 | u32 `n` = JSON length (a multiple of 4, padded with spaces) |
| 8..8+n | UTF-8 JSON header |
| 8+n.. | binary sections, each starting on a multiple of 4. Offsets in the header count from 8+n |

## Mesh header
`kind:"mesh"`, `bones` (names), `parents` (-1 = root, a parent always precedes its child), `rest` (per bone, 12
numbers: global rest matrix 3×4, row-major), `posScale[3]`, `posOffset[3]`, `uvScale[2]`, `uvOffset[2]`, `stride` (28),
`vertexCount`, `vertexOffset`, `indexCount`, `indexOffset`, `indexType` (`u16` or `u32`), `ranges`:
`[{name, first, count, thin, alpha, emissive}]` (`first`, `count` in indices). Draw opaque ranges first, then
`thin` ranges two-sided, alpha-blended, without depth write.

Vertex, 28 bytes:
| offset | type | content |
|---|---|---|
| 0 | i16×3 | position = value × posScale + posOffset |
| 6 | i16 | bitangent sign, +1 or -1 |
| 8 | i8×4 | normal xyz / 127, 4th byte 0 |
| 12 | i8×4 | tangent xyz / 127 (MikkTSpace), 4th byte 0 |
| 16 | u16×2 | uv = value × uvScale + uvOffset; v = 0 is the top row of the image |
| 20 | u8×4 | bone indices |
| 24 | u8×4 | weights, sum exactly 255 |

Bitangent = `cross(normal, tangent) * sign`. It is the direction of the normal map's +Y, which points towards
**smaller** stored v. Mirrored UV halves differ only in `sign`.

## Clip header
`kind:"clips"`, `bones`, `parents`, `rest`, `t0` (per bone, local rest translation), `clips`:
`[{name, seconds, fps, loop, frames, keys, offset, rot, trs, trn}]`
- `fps`: ticks per second (30, or very close to it). `keys[frames]`: tick number of each stored pose, first 0,
  last = round(seconds × fps). Keys are every 2nd tick (15 fps), plus the ticks in between wherever 15 fps would move
  a vertex by more than 1.2 cm. So the gaps are 1 or 2 ticks: **find the key by tick, do not assume even spacing**.
- `loop`: the first and last pose are identical; wrap time with `sec % seconds`.
- `rot`: bones with an animated rotation. `trs`: bones with a constant translation that differs from `t0`.
  `trn`: bones with an animated translation. A bone in neither `trs` nor `trn` uses `t0`.

Section at `offset`, four arrays in this order, each padded to 4 bytes:
1. i16 `[(bones - rot.length) × 4]`: quaternions of the bones **not** in `rot`, in bone order
2. i16 `[frames × rot.length × 4]`: animated quaternions, frame by frame
3. f32 `[trs.length × 3]`
4. f32 `[frames × trn.length × 3]`

Quaternions are x,y,z,w / 32767, the full **local** rotation relative to the parent (rest pose included, not removed),
sign-continuous from key to key: blend linearly and normalise. There is no scale.

Pose: `G[b] = G[parent] * T(t) * R(q)` (root: `T(t) * R(q)`), skin matrix `G[b] * inverse(rest[b])`,
vertex = Σ weight × skin matrix × position. Normals and tangents use the 3×3 part.

Dragon bone order (90): `spine00`..`spine23`, `head`, `jaw`, then the 32 `.R` bones, then the 32 `.L` bones.

## JS reader (view.html has the matrix code and shader)
```js
function grd(buf) {
  const d = new DataView(buf); if (d.getUint32(0, true) !== 0x31445247) throw Error('not GRD1');
  const n = d.getUint32(4, true);
  return {h: JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, n))), buf, base: 8 + n};
}
function mesh(m) {                                 // ready for bufferData
  const h = m.h, I = h.indexType === 'u16' ? Uint16Array : Uint32Array;
  return {v: new Uint8Array(m.buf, m.base + h.vertexOffset, h.vertexCount * h.stride),
          i: new I(m.buf, m.base + h.indexOffset, h.indexCount)};
}
function local(a, c, sec) {                        // [{q:[x,y,z,w], t:[x,y,z]}] per bone
  const nb = a.h.bones.length; let o = a.base + c.offset;
  const take = (T, n) => { const r = new T(a.buf, o, n); o += r.byteLength + (-r.byteLength & 3); return r; };
  const still = take(Int16Array, (nb - c.rot.length) * 4), q = take(Int16Array, c.frames * c.rot.length * 4);
  const ts = take(Float32Array, c.trs.length * 3), tn = take(Float32Array, c.frames * c.trn.length * 3);
  const x = Math.min((c.loop ? sec % c.seconds : sec) * c.fps, c.keys[c.frames - 1]);
  let k = 0; while (k < c.frames - 2 && c.keys[k + 1] <= x) k++;
  const f = (x - c.keys[k]) / (c.keys[k + 1] - c.keys[k]);
  const mix = (A, i, step, len) => Array.from({length: len}, (_, e) => A[i + e] * (1 - f) + A[i + step + e] * f);
  let s = 0; const p = a.h.t0.map((t, b) => ({t, q: c.rot.includes(b) ? null : still.slice(s, s += 4)}));
  c.rot.forEach((b, j) => p[b].q = mix(q, (k * c.rot.length + j) * 4, c.rot.length * 4, 4));
  c.trs.forEach((b, j) => p[b].t = ts.slice(j * 3, j * 3 + 3));
  c.trn.forEach((b, j) => p[b].t = mix(tn, (k * c.trn.length + j) * 3, c.trn.length * 3, 3));
  for (const e of p) { const l = Math.hypot(...e.q); e.q = Array.from(e.q, v => v / l); }
  return p;
}
```
`sec` must be ≥ 0.

## Tools (bpy's Python, `-I`)
- `pack.py <blend> <name> <outdir>`; clips only: `pack.py --clips <blend> <name> [outdir]`
- `check.py <blend> <name> [outdir]`; `check.py --clips <blend> <name> [outdir]`
- `node view.js [outdir] [name] [h|l]`: screenshots in `<outdir>/shots` (camera list at the top of view.js)
