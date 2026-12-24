// อบภาพเมฆ 3 มิติแบบมีแสง 6 ทิศ (left right top front back bottom) → raw float
// gcc -O3 -march=native -fopenmp -o clouds clouds.c -lm ; ./clouds <type> <seed> <W> <H> <out.raw>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
typedef struct { float x, y, z, r; } S4;
static uint64_t rs; static double rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (rs >> 11) * (1.0 / 9007199254740992.0); }
static float R(float a, float b) { return a + (b - a) * (float)rnd(); }
#define VN 128
static float *wv, *pv; // worley / perlin tileable
static uint32_t hs(int x, int y, int z, int s) { uint32_t h = x * 374761393u + y * 668265263u + z * 2147483647u + s * 1274126177u; h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; h *= 2246822519u; h ^= h >> 13; return h; }
static float hf(int x, int y, int z, int s) { return (hs(x, y, z, s) >> 8) * (1.0f / 16777216.0f); }
static void mkvol(void) {
  wv = malloc(sizeof(float) * VN * VN * VN); pv = malloc(sizeof(float) * VN * VN * VN); const int G = 8;
#pragma omp parallel for
  for (int k = 0; k < VN; k++) for (int j = 0; j < VN; j++) for (int i = 0; i < VN; i++) { float x = i * (float)G / VN, y = j * (float)G / VN, z = k * (float)G / VN; int X = x, Y = y, Z = z; float d = 9; 
    for (int a = -1; a < 2; a++) for (int b = -1; b < 2; b++) for (int c = -1; c < 2; c++) { int p = (X + a + G) % G, q = (Y + b + G) % G, r = (Z + c + G) % G; float dx = X + a + 0.1f + 0.8f * hf(p, q, r, 1) - x, dy = Y + b + 0.1f + 0.8f * hf(p, q, r, 2) - y, dz = Z + c + 0.1f + 0.8f * hf(p, q, r, 3) - z, e = dx * dx + dy * dy + dz * dz; if (e < d) d = e; }
    wv[(k * VN + j) * VN + i] = sqrtf(fmaxf(0, 1.0f - d * 0.92f));      // นูนแบบครึ่งทรงกลม
    float n = 0, am = 0.5f; for (int o = 0; o < 4; o++) { int g = 4 << o; float u = i * (float)g / VN, v = j * (float)g / VN, w = k * (float)g / VN; int U = u, V = v, W = w; u -= U; v -= V; w -= W; float su = u * u * (3 - 2 * u), sv = v * v * (3 - 2 * v), sw = w * w * (3 - 2 * w), t = 0;
      for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) for (int c = 0; c < 2; c++) t += hf((U + a) % g, (V + b) % g, (W + c) % g, 9 + o) * (a ? su : 1 - su) * (b ? sv : 1 - sv) * (c ? sw : 1 - sw); n += t * am; am *= 0.5f; } pv[(k * VN + j) * VN + i] = n / 0.9375f; }
}
static inline float sam(const float *v, float x, float y, float z) { x = (x - floorf(x)) * VN; y = (y - floorf(y)) * VN; z = (z - floorf(z)) * VN; int i = (int)x, j = (int)y, k = (int)z; float u = x - i, w = y - j, t = z - k; i &= VN - 1; j &= VN - 1; k &= VN - 1; int i1 = (i + 1) & (VN - 1), j1 = (j + 1) & (VN - 1), k1 = (k + 1) & (VN - 1);
#define A(a,b,c) v[((c) * VN + (b)) * VN + (a)]
  float p = A(i, j, k) * (1 - u) + A(i1, j, k) * u, q = A(i, j1, k) * (1 - u) + A(i1, j1, k) * u, r = A(i, j, k1) * (1 - u) + A(i1, j, k1) * u, s = A(i, j1, k1) * (1 - u) + A(i1, j1, k1) * u; p += (q - p) * w; r += (s - r) * w; return p + (r - p) * t; }
static inline float ss(float a, float b, float x) { x = (x - a) / (b - a); x = x < 0 ? 0 : x > 1 ? 1 : x; return x * x * (3 - 2 * x); }
static S4 sp[2048]; static int ns = 0; static void add(float x, float y, float z, float r) { sp[ns++] = (S4){x, y, z, r}; }
static void kids(int i0, int i1, int n, float a, float b, float up) { for (int i = i0; i < i1; i++) for (int k = 0; k < n; k++) { float u = R(-0.35f, 1), t = R(0, 6.2831853f), c = sqrtf(1 - u * u); S4 q = sp[i]; float r = q.r * R(a, b); add(q.x + cosf(t) * c * q.r * 0.86f, q.y + u * q.r * 0.86f * up, q.z + sinf(t) * c * q.r * 0.86f, r); } }
int main(int ac, char **av) {
  int ty = atoi(av[1]), seed = atoi(av[2]), W = atoi(av[3]), H = atoi(av[4]); rs = 88172645463325252ull ^ ((uint64_t)seed * 0x9E3779B97F4A7C15ull); for (int i = 0; i < 20; i++) rnd(); mkvol();
  float XR = 1.25f, asp = (float)W / H, YR = 2 * XR / asp, y0 = -0.12f, tilt = 0, base = 0.03f, flat = 1; int D;
  // รูปทรง
  float lean = R(-0.22f, 0.22f);
  if (ty == 0) {          // เมฆก้อนสูงแบบหอคอย: ฐานกว้าง ไหล่หลายชั้น ยอดหลายลูก
    int n = 9; for (int i = 0; i < n; i++) { float q = (i + 0.5f) / n * 2 - 1 + R(-0.07f, 0.07f); add(q * 0.90f, R(0.07f, 0.15f), R(-0.24f, 0.24f), R(0.16f, 0.25f) * (1 - 0.42f * q * q)); }
    float cx = R(-0.20f, 0.20f), hh = R(0.80f, 1.0f); int T = 3; for (int t = 0; t < T; t++) { float px = cx + (t == 0 ? 0 : (t == 1 ? -1 : 1) * R(0.26f, 0.46f)), h = hh * (t == 0 ? 1 : R(0.45f, 0.72f)); int m = t == 0 ? 7 : 4; for (int i = 0; i < m; i++) { float q = (i + 0.4f) / m; add(px + lean * q * q + R(-0.13f, 0.13f) * (1 - 0.4f * q), 0.12f + (h - 0.12f) * q, R(-0.16f, 0.16f), (0.27f - 0.13f * q) * R(0.85f, 1.15f) * (t ? 0.84f : 1)); } } }
  else if (ty == 1) {     // เมฆก้อนกว้างหลายยอด
    int n = 11; for (int i = 0; i < n; i++) { float q = (i + 0.5f) / n * 2 - 1 + R(-0.05f, 0.05f); add(q * 0.98f, R(0.05f, 0.11f), R(-0.22f, 0.22f), R(0.11f, 0.18f) * (1 - 0.42f * q * q)); }
    int m = 3 + (seed & 1); for (int k = 0; k < m; k++) { float cx = ((k + 0.5f) / m * 2 - 1) * 0.58f + R(-0.12f, 0.12f), hh = R(0.20f, 0.50f), w = R(0.8f, 1.2f); for (int i = 0; i < 5; i++) { float q = i / 4.0f; add(cx + lean * 0.4f * q + R(-0.15f, 0.15f) * w, 0.10f + hh * q * R(0.8f, 1.05f), R(-0.14f, 0.14f), (0.19f - 0.07f * q) * R(0.85f, 1.15f) * w); } } }
  else if (ty == 2) {     // ก้อนเล็กฟู
    int n = 6 + (seed % 3); float sp_ = R(0.55f, 0.85f); for (int i = 0; i < n; i++) { float q = (i + 0.5f) / n * 2 - 1 + R(-0.12f, 0.12f); add(q * sp_, R(0.10f, 0.18f), R(-0.20f, 0.20f), R(0.13f, 0.24f) * (1 - 0.45f * q * q)); } float cx = R(-0.3f, 0.3f); for (int i = 0; i < 5; i++) add(cx + R(-0.30f, 0.30f), R(0.20f, 0.46f), R(-0.14f, 0.14f), R(0.11f, 0.21f)); }
  else {                  // มองจากใต้เมฆ (ลอยเหนือหัว)
    tilt = 0.80f; y0 = -0.70f; int n = 14; float ex = R(0.62f, 0.86f); for (int i = 0; i < n; i++) { float t = R(0, 6.283f), q = sqrtf(R(0, 1)); add(cosf(t) * q * ex, R(0.08f, 0.24f), sinf(t) * q * 0.46f, R(0.14f, 0.27f) * (1 - 0.35f * q)); } }
  int n0 = ns; kids(0, n0, ty == 2 ? 9 : 11, 0.28f, 0.52f, 1.0f); int n1 = ns; if (n1 < 260) kids(n0, n1, 3, 0.30f, 0.55f, 1.0f);
  float vs = 2 * XR / W; float ZR = ty == 3 ? 0.95f : 0.72f; D = ((int)(2 * ZR / vs) + 15) & ~15; float ct = cosf(tilt), st = sinf(tilt); size_t N = (size_t)W * H * D; uint8_t *rho = malloc(N); uint16_t *wt = malloc(N * 2); 
  float ox = R(0, 1), oy = R(0, 1), oz = R(0, 1); const int B = 16; const float MD = 0.13f;
#define IX(i,j,k) (((size_t)(j) * W + (i)) * D + (k))
#pragma omp parallel for collapse(2) schedule(dynamic)
  for (int bj = 0; bj < H; bj += B) for (int bi = 0; bi < W; bi += B) { S4 ls[2048]; for (int bk = 0; bk < D; bk += B) {
    float br = B * vs * 0.87f; float px = -XR + (bi + B * 0.5f) * vs, py = y0 + YR - (bj + B * 0.5f) * vs, pz = -ZR + (bk + B * 0.5f) * vs, qy = py * ct - pz * st, qz = py * st + pz * ct; int nl = 0; float dm = 9; for (int s = 0; s < ns; s++) { float dx = px - sp[s].x, dy = qy - sp[s].y, dz = qz - sp[s].z, d = sqrtf(dx * dx + dy * dy + dz * dz) - sp[s].r; if (d < dm) dm = d; if (d < br + MD + 0.10f) ls[nl++] = sp[s]; }
    int je = bj + B < H ? bj + B : H, ie = bi + B < W ? bi + B : W;
    for (int j = bj; j < je; j++) for (int i = bi; i < ie; i++) for (int k = bk; k < bk + B; k++) { float v = 0; if (dm < br + MD) {
        float x = -XR + (i + 0.5f) * vs, yy = y0 + YR - (j + 0.5f) * vs, zz = -ZR + (k + 0.5f) * vs, y = yy * ct - zz * st, z = yy * st + zz * ct;
        float wx = (sam(pv, x * 0.5f + ox, y * 0.5f + oy, z * 0.5f) - 0.5f) * 0.10f, wy = (sam(pv, x * 0.5f + oy, y * 0.5f + oz, z * 0.5f + 0.4f) - 0.5f) * 0.08f; float X = x + wx, Y = y + wy, Z = z + wx * 0.5f;
        float d = 9; const float K = 0.045f; for (int s = 0; s < nl; s++) { float dx = X - ls[s].x, dy = Y - ls[s].y, dz = Z - ls[s].z, e = sqrtf(dx * dx + dy * dy + dz * dz) - ls[s].r, h = 0.5f + 0.5f * (d - e) / K; if (h <= 0) continue; if (h >= 1) { d = e; continue; } d = d + (e - d) * h - K * h * (1 - h); }
        float hm = ss(-0.02f, 0.30f, y);      // ยอดเป็นดอกกะหล่ำ ฐานเรียบกว่า
        float w1 = sam(wv, X * 0.62f + ox, Y * 0.62f + oy, Z * 0.62f + oz), w2 = sam(wv, X * 1.35f + oz, Y * 1.35f + ox, Z * 1.35f), w3 = sam(wv, X * 2.9f, Y * 2.9f + oy, Z * 2.9f + ox), w4 = sam(wv, X * 6.1f + oy, Y * 6.1f, Z * 6.1f), p1 = sam(pv, x * 1.9f, y * 1.9f + ox, z * 1.9f + oz), p2 = sam(pv, x * 5.2f, y * 5.2f, z * 5.2f);
        d -= ((w1 - 0.72f) * 0.125f + (w2 - 0.72f) * 0.062f + (w3 - 0.72f) * 0.022f + (w4 - 0.72f) * 0.007f) * (0.55f + 0.45f * hm); d += (p1 - 0.5f) * 0.060f + (p2 - 0.5f) * (0.010f + 0.05f * (1 - hm));
        float bd = (base + (p1 - 0.5f) * 0.13f + (w1 - 0.7f) * 0.05f + (w2 - 0.7f) * 0.04f + 0.10f * x * x - y); d = d > bd ? d : bd * 0.8f + d * 0.2f > d ? bd * 0.8f + d * 0.2f : d; if (bd > d) d = bd;
        float sw = 0.014f + 0.075f * (1 - hm) + 0.04f * ss(0.45f, 0.75f, p1); v = ss(0, sw, -d); v *= 0.55f + 0.45f * ss(0.0f, 0.10f, -d); }
      rho[IX(i, j, k)] = (uint8_t)(v * 255.0f + 0.5f); } } }
  const float SG = 46.0f; // ความทึบต่อหน่วย
  float *al = malloc(W * H * 4), LV[256]; for (int i = 0; i < 256; i++) LV[i] = 1 - expf(-i / 255.0f * SG * vs);
#pragma omp parallel for
  for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) { float T = 1; uint8_t *r = rho + IX(i, j, 0); uint16_t *w = wt + IX(i, j, 0); for (int k = D - 1; k >= 0; k--) { float a = LV[r[k]]; float q = T * a * 65535.0f * 8; w[k] = q > 65535 ? 65535 : q; T *= 1 - a; } al[j * W + i] = 1 - T; }
  float *out = calloc((size_t)W * H * 7, 4), *ws = calloc((size_t)W * H, 4); memcpy(out + (size_t)W * H * 6, al, (size_t)W * H * 4);
#pragma omp parallel for
  for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) { uint16_t *w = wt + IX(i, j, 0); double t = 0; for (int k = 0; k < D; k++) t += w[k]; ws[j * W + i] = t; }
  // แสงเดินผ่านเมฆทีละชั้น พร่าทีละนิด = กระเจิงหลายครั้ง (ตรง + ฟุ้ง)
  const float sg[3] = {SG * 0.85f, SG * 0.24f, SG * 0.065f}, wg[3] = {0.44f, 0.31f, 0.25f}; const int bl[3] = {1, 2, 4}; static float LT[3][256]; for (int f = 0; f < 3; f++) for (int i = 0; i < 256; i++) LT[f][i] = expf(-i / 255.0f * sg[f] * vs);
  const float bk = sqrtf(vs / (2.5f / 640.0f)); (void)bk;
  for (int dir = 0; dir < 6; dir++) { int ax = dir < 2 ? 0 : dir == 2 || dir == 5 ? 1 : 2, rv = dir == 1 || dir == 5 || dir == 3; int U = ax == 0 ? H : ax == 1 ? W : H, V = ax == 2 ? W : D, L = ax == 0 ? W : ax == 1 ? H : D; size_t P = (size_t)U * V; float *F[3], *G = malloc(P * 4); for (int f = 0; f < 3; f++) { F[f] = malloc(P * 4); for (size_t q = 0; q < P; q++) F[f][q] = 1; }
    float *O = out + (size_t)W * H * dir; for (int l = 0; l < L; l++) { int s = rv ? L - 1 - l : l;
#pragma omp parallel for schedule(static)
      for (int u = 0; u < U; u++) { size_t st_ = ax == 2 ? D : 1; size_t id = ax == 0 ? IX(s, u, 0) : ax == 1 ? IX(u, s, 0) : IX(0, u, s); float *f0 = F[0] + (size_t)u * V, *f1 = F[1] + (size_t)u * V, *f2 = F[2] + (size_t)u * V; 
        if (ax == 2) { for (int v = 0; v < V; v++, id += st_) { int r = rho[id]; if (!r) continue; float t0 = LT[0][r], t1 = LT[1][r], t2 = LT[2][r]; O[(size_t)u * W + v] += wt[id] * (f0[v] * (0.5f + 0.5f * t0) * wg[0] + f1[v] * (0.5f + 0.5f * t1) * wg[1] + f2[v] * (0.5f + 0.5f * t2) * wg[2]); f0[v] *= t0; f1[v] *= t1; f2[v] *= t2; } }
        else { float a = 0; for (int v = 0; v < V; v++, id++) { int r = rho[id]; if (!r) continue; float t0 = LT[0][r], t1 = LT[1][r], t2 = LT[2][r]; a += wt[id] * (f0[v] * (0.5f + 0.5f * t0) * wg[0] + f1[v] * (0.5f + 0.5f * t1) * wg[1] + f2[v] * (0.5f + 0.5f * t2) * wg[2]); f0[v] *= t0; f1[v] *= t1; f2[v] *= t2; } O[ax == 0 ? (size_t)u * W + s : (size_t)s * W + u] += a; } }
      for (int f = 0; f < 3; f++) { float *A_ = F[f]; for (int it = 0; it < bl[f]; it++) {
#pragma omp parallel for schedule(static)
          for (int v = 0; v < U; v++) { float *a = A_ + (size_t)v * V, *g = G + (size_t)v * V; g[0] = a[0]; g[V - 1] = a[V - 1]; for (int u = 1; u < V - 1; u++) g[u] = 0.25f * (a[u - 1] + a[u + 1]) + 0.5f * a[u]; }
#pragma omp parallel for schedule(static)
          for (int v = 0; v < U; v++) { float *g = G + (size_t)v * V, *p = G + (size_t)(v ? v - 1 : 0) * V, *n = G + (size_t)(v < U - 1 ? v + 1 : v) * V, *a = A_ + (size_t)v * V; for (int u = 0; u < V; u++) a[u] = 0.25f * (p[u] + n[u]) + 0.5f * g[u]; } } } }
    for (int f = 0; f < 3; f++) free(F[f]); free(G); }
  for (int c = 0; c < 6; c++) for (int i = 0; i < W * H; i++) out[(size_t)c * W * H + i] = ws[i] > 40 ? out[(size_t)c * W * H + i] / ws[i] : 0;
  FILE *f = fopen(av[5], "wb"); fwrite(out, 4, (size_t)W * H * 7, f); fclose(f); float ma = 0; for (int i = 0; i < W * H; i++) ma += al[i]; fprintf(stderr, "type %d seed %d spheres %d depth %d cover %.2f\n", ty, seed, ns, D, ma / (W * H)); return 0; }
