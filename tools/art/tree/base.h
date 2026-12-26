// คณิตพื้นฐาน + ทรงต้นแบบของงานปั้นมังกร (หน่วย 1 = ความยาวลำตัวมังกรในเกม · x หน้า y บน z ข้าง)
#pragma once
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct { float x, y, z; } v3;
#define V(a, b, c) ((v3){ (float)(a), (float)(b), (float)(c) })
static inline v3 add(v3 a, v3 b) { return V(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline v3 sub(v3 a, v3 b) { return V(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline v3 mul(v3 a, float k) { return V(a.x * k, a.y * k, a.z * k); }
static inline v3 mad(v3 a, v3 b, float k) { return V(a.x + b.x * k, a.y + b.y * k, a.z + b.z * k); }
static inline float dot(v3 a, v3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline v3 cross(v3 a, v3 b) { return V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static inline float len(v3 a) { return sqrtf(dot(a, a)); }
static inline v3 norm(v3 a) { float l = len(a); return l > 1e-12f ? mul(a, 1.f / l) : V(0, 1, 0); }
static inline v3 mix3(v3 a, v3 b, float t) { return mad(a, sub(b, a), t); }
static inline float clampf(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static inline float mixf(float a, float b, float t) { return a + (b - a) * t; }
static inline float sstep(float a, float b, float x) { float t = clampf((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
static inline float smin(float a, float b, float k) { if (k <= 0) return fminf(a, b); float h = fmaxf(k - fabsf(a - b), 0.f) / k; return fminf(a, b) - h * h * k * .25f; }
static inline float smax(float a, float b, float k) { return -smin(-a, -b, k); }
static inline float fractf(float x) { return x - floorf(x); }
static inline float hash1(float n) { return fractf(sinf(n * 127.1f + 3.17f) * 43758.547f); }
static inline uint32_t hu(uint32_t x) { x ^= x >> 16; x *= 0x7feb352du; x ^= x >> 15; x *= 0x846ca68bu; x ^= x >> 16; return x; }
static inline float hi3(int x, int y, int z, int s) { return (hu((uint32_t)x * 73856093u ^ (uint32_t)y * 19349663u ^ (uint32_t)z * 83492791u ^ (uint32_t)s * 2654435761u) & 0xffffff) / 16777216.f; }
// นอยส์นุ่ม 3 มิติ 0..1
static float vnoise(v3 p) {
  int x = (int)floorf(p.x), y = (int)floorf(p.y), z = (int)floorf(p.z); float fx = p.x - x, fy = p.y - y, fz = p.z - z; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); fz = fz * fz * (3 - 2 * fz);
  float r = 0; for (int k = 0; k < 8; k++) { int a = k & 1, b = k >> 1 & 1, c = k >> 2; r += hi3(x + a, y + b, z + c, 7) * (a ? fx : 1 - fx) * (b ? fy : 1 - fy) * (c ? fz : 1 - fz); } return r;
}
static float fbm(v3 p, int o) { float s = 0, a = .5f, w = 0; for (int i = 0; i < o; i++) { s += a * vnoise(p); w += a; a *= .5f; p = V(p.x * 2.03f + 1.7f, p.y * 2.03f + 9.2f, p.z * 2.03f + 4.1f); } return s / w; }
// เซลล์สามมิติ: F1, F2 (ระยะถึงจุดใกล้สุดสองจุด) + เลขสุ่มของเซลล์
static void cell3(v3 p, float jit, float *F1, float *F2, float *id) {
  int x = (int)floorf(p.x), y = (int)floorf(p.y), z = (int)floorf(p.z); float a = 9, b = 9, m = 0;
  for (int i = -1; i < 2; i++) for (int j = -1; j < 2; j++) for (int k = -1; k < 2; k++) { int X = x + i, Y = y + j, Z = z + k; v3 q = V(X + .5f + jit * (hi3(X, Y, Z, 1) - .5f) - p.x, Y + .5f + jit * (hi3(X, Y, Z, 2) - .5f) - p.y, Z + .5f + jit * (hi3(X, Y, Z, 3) - .5f) - p.z); float d = dot(q, q); if (d < a) { b = a; a = d; m = hi3(X, Y, Z, 4); } else if (d < b) b = d; }
  *F1 = sqrtf(a); *F2 = sqrtf(b); *id = m;
}
// ---------- ทรง ----------
static inline float sgnf(float x) { return x > 0 ? 1.f : x < 0 ? -1.f : 0.f; }
static float rcone(v3 p, v3 a, v3 b, float r1, float r2) {      // แคปซูลเรียว (ระยะจริง)
  v3 ba = sub(b, a), pa = sub(p, a); float l2 = dot(ba, ba); if (l2 < 1e-12f) return len(pa) - fmaxf(r1, r2); float rr = r1 - r2, a2 = l2 - rr * rr, il2 = 1.f / l2, y = dot(pa, ba), z = y - l2; v3 t = sub(mul(pa, l2), mul(ba, y)); float x2 = dot(t, t), y2 = y * y * l2, z2 = z * z * l2, k = sgnf(rr) * rr * rr * x2;
  if (sgnf(z) * a2 * z2 > k) return sqrtf(x2 + z2) * il2 - r2; if (sgnf(y) * a2 * y2 < k) return sqrtf(x2 + y2) * il2 - r1; return (sqrtf(x2 * a2 * il2) + y * rr) * il2 - r1;
}
static inline float ellip(v3 p, v3 c, v3 r) { v3 q = sub(p, c), a = V(q.x / r.x, q.y / r.y, q.z / r.z), b = V(a.x / r.x, a.y / r.y, a.z / r.z); float k0 = len(a), k1 = len(b); return k1 < 1e-9f ? -fminf(r.x, fminf(r.y, r.z)) : k0 * (k0 - 1.f) / k1; }
// ทรงรีที่หมุน: แกน X ของทรงรีชี้ไปทาง d, แกน Y ใกล้ทิศ up
static float ellipR(v3 p, v3 c, v3 r, v3 d, v3 up) { v3 X = norm(d), Z = norm(cross(X, up)), Y = cross(Z, X), q = sub(p, c); return ellip(V(dot(q, X), dot(q, Y), dot(q, Z)), V(0, 0, 0), r); }
// ท่อโค้ง: จุดควบคุม (Catmull-Rom) → แคปซูลเรียวต่อกัน
#define TM 48
typedef struct { int n; v3 p[TM]; float r[TM]; v3 lo, hi; } Tube;
static float cr1(float a, float b, float c, float d, float t) { return .5f * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t); }
static Tube mkTube(int n, const float (*q)[4], int sub_) {      // q = x y z r
  Tube T; T.n = 0; T.lo = V(1e9, 1e9, 1e9); T.hi = V(-1e9, -1e9, -1e9); int m = (n - 1) * sub_; if (m > TM - 1) { fprintf(stderr, "tube too long\n"); exit(1); }
  for (int i = 0; i <= m; i++) { float x = (float)i / sub_; int k = (int)x; if (k > n - 2) k = n - 2; float t = x - k, o[4]; const float *A = q[k > 0 ? k - 1 : 0], *B = q[k], *C = q[k + 1], *D = q[k + 2 < n ? k + 2 : n - 1]; for (int j = 0; j < 4; j++) o[j] = cr1(A[j], B[j], C[j], D[j], t); if (o[3] < 1e-4f) o[3] = 1e-4f; T.p[T.n] = V(o[0], o[1], o[2]); T.r[T.n++] = o[3];
    T.lo = V(fminf(T.lo.x, o[0] - o[3]), fminf(T.lo.y, o[1] - o[3]), fminf(T.lo.z, o[2] - o[3])); T.hi = V(fmaxf(T.hi.x, o[0] + o[3]), fmaxf(T.hi.y, o[1] + o[3]), fmaxf(T.hi.z, o[2] + o[3])); }
  return T;
}
static inline float boxd(v3 p, v3 lo, v3 hi) { float x = fmaxf(fmaxf(lo.x - p.x, p.x - hi.x), 0), y = fmaxf(fmaxf(lo.y - p.y, p.y - hi.y), 0), z = fmaxf(fmaxf(lo.z - p.z, p.z - hi.z), 0); return sqrtf(x * x + y * y + z * z); }
static float tubed(const Tube *T, v3 p, float far) { float b = boxd(p, T->lo, T->hi); if (b > far) return b; float d = 1e9; for (int i = 0; i + 1 < T->n; i++) d = fminf(d, rcone(p, T->p[i], T->p[i + 1], T->r[i], T->r[i + 1])); return d; }
// ตำแหน่งบนท่อ (เฉลี่ยนุ่มระหว่างท่อนใกล้ๆ ลายเกล็ดจึงไม่ยืดตรงข้อพับ): คืน 0..n-1 + จุดและทิศของแกนตรงนั้น
static float tubeAt(const Tube *T, v3 p, v3 *c, v3 *dir, float *r) {
  float ds[TM], us[TM], best = 1e9; for (int i = 0; i + 1 < T->n; i++) { v3 a = T->p[i], ab = sub(T->p[i + 1], a); float t = clampf(dot(sub(p, a), ab) / fmaxf(dot(ab, ab), 1e-12f), 0, 1); v3 q = mad(a, ab, t); ds[i] = len(sub(p, q)); us[i] = i + t; if (ds[i] < best) best = ds[i]; }
  float w = 0, u = 0, k = fmaxf(best * .16f, 1e-4f); for (int i = 0; i + 1 < T->n; i++) { float e = expf(-(ds[i] - best) / k); w += e; u += e * us[i]; } u /= w; int i = (int)u; if (i > T->n - 2) i = T->n - 2; float t = u - i; if (c) *c = mix3(T->p[i], T->p[i + 1], t);
  if (dir) { v3 d0 = sub(T->p[i + 1], T->p[i]), dp = i > 0 ? sub(T->p[i], T->p[i - 1]) : d0, dn = i + 2 < T->n ? sub(T->p[i + 2], T->p[i + 1]) : d0; *dir = norm(mix3(add(norm(dp), norm(d0)), add(norm(d0), norm(dn)), t)); } if (r) *r = mixf(T->r[i], T->r[i + 1], t); return u;
}
// ---------- เส้นโครงแบบราบ (monotone cubic) เก็บเป็นตาราง ----------
#define PN 1024
typedef struct { float lo, k, t[PN + 1]; } Prof;
static Prof mkProf(int n, const float *x, const float *y) {
  float m[64], d[64]; for (int i = 0; i < n - 1; i++) d[i] = (y[i + 1] - y[i]) / (x[i + 1] - x[i]); m[0] = d[0]; m[n - 1] = d[n - 2]; for (int i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]);
  Prof P; P.lo = x[0]; P.k = PN / (x[n - 1] - x[0]); int j = 0; for (int i = 0; i <= PN; i++) { float s = x[0] + (x[n - 1] - x[0]) * i / PN; while (j < n - 2 && s > x[j + 1]) j++; float h = x[j + 1] - x[j], t = clampf((s - x[j]) / h, 0, 1), t2 = t * t, t3 = t2 * t; P.t[i] = (2 * t3 - 3 * t2 + 1) * y[j] + (t3 - 2 * t2 + t) * h * m[j] + (-2 * t3 + 3 * t2) * y[j + 1] + (t3 - t2) * h * m[j + 1]; }
  return P;
}
static inline float prof(const Prof *P, float x) { float f = clampf((x - P->lo) * P->k, 0, PN - 1e-3f); int i = (int)f; return P->t[i] + (P->t[i + 1] - P->t[i]) * (f - i); }
#define PROF(name, ...) static Prof name
