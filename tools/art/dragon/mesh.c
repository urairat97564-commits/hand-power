// SDF → ตาข่าย (surface nets แบบกระจายเฉพาะบล็อกใกล้ผิว) ครึ่งขวา z >= 0 ขอบอยู่บน z = 0 พอดี · ออกไฟล์ ply แบบไบนารี
#include "skin.h"
#include <omp.h>
static int WHICH = 0;
static float F(v3 p) { if (WHICH == 0) return bodyD(p, NULL); return jaw(toH(V(p.x, p.y, fabsf(p.z)))) * HD; }
int main(int c, char **a) {      // mesh out.ply body|jaw h x0 x1 y0 y1 z1
  WHICH = !strcmp(a[2], "jaw"); float h = atof(a[3]), x0 = atof(a[4]), x1 = atof(a[5]), y0 = atof(a[6]), y1 = atof(a[7]), z1 = atof(a[8]); (void)c; initShape(); initSkin(); JA = 0;
  const int B = 8; int nx = (int)((x1 - x0) / h / B) + 1, ny = (int)((y1 - y0) / h / B) + 1, nz = (int)((z1 + h) / h / B) + 1; size_t nb = (size_t)nx * ny * nz; int *id = malloc(nb * sizeof(int)); int na = 0; float R = h * B * .5f * 1.7321f;
#pragma omp parallel for schedule(dynamic, 64)
  for (size_t k = 0; k < nb; k++) { int i = k % nx, j = k / nx % ny, l = k / nx / ny; v3 q = V(x0 + (i * B + B * .5f) * h, y0 + (j * B + B * .5f) * h, -.5f * h + (l * B + B * .5f) * h); id[k] = fabsf(F(q)) < R * (WHICH ? 6.f : 3.f) + .004f ? 1 : -1; }
  int *bk = malloc(nb * sizeof(int)); for (size_t k = 0; k < nb; k++) if (id[k] > 0) { bk[na] = k; id[k] = na++; }
  const int S = B + 1; float *D = malloc((size_t)na * S * S * S * sizeof(float));      // จุดกริดของบล็อก (รวมขอบ)
#pragma omp parallel for schedule(dynamic, 16)
  for (int b = 0; b < na; b++) { int k = bk[b], i = k % nx, j = k / nx % ny, l = k / nx / ny; float *d = D + (size_t)b * S * S * S; for (int z = 0; z < S; z++) for (int y = 0; y < S; y++) for (int x = 0; x < S; x++) d[(z * S + y) * S + x] = F(V(x0 + (i * B + x) * h, y0 + (j * B + y) * h, ((l * B + z) - .5f) * h)); }
  int *vi = malloc((size_t)na * B * B * B * sizeof(int)); v3 *P = NULL; int nv = 0, cv = 0;
  for (int b = 0; b < na; b++) { int k = bk[b], i = k % nx, j = k / nx % ny, l = k / nx / ny; float *d = D + (size_t)b * S * S * S; for (int z = 0; z < B; z++) for (int y = 0; y < B; y++) for (int x = 0; x < B; x++) {
        float q[8]; int m = 0; for (int e = 0; e < 8; e++) { q[e] = d[((z + (e >> 2)) * S + y + (e >> 1 & 1)) * S + x + (e & 1)]; if (q[e] < 0) m |= 1 << e; } int *o = &vi[(((size_t)b * B + z) * B + y) * B + x]; *o = -1; if (m == 0 || m == 255) continue;
        float sx = 0, sy = 0, sz = 0; int n = 0; static const int E[12][2] = { { 0, 1 }, { 2, 3 }, { 4, 5 }, { 6, 7 }, { 0, 2 }, { 1, 3 }, { 4, 6 }, { 5, 7 }, { 0, 4 }, { 1, 5 }, { 2, 6 }, { 3, 7 } }; for (int e = 0; e < 12; e++) { int A = E[e][0], C = E[e][1]; if ((q[A] < 0) == (q[C] < 0)) continue; float t = q[A] / (q[A] - q[C]); sx += (A & 1) + t * ((C & 1) - (A & 1)); sy += (A >> 1 & 1) + t * ((C >> 1 & 1) - (A >> 1 & 1)); sz += (A >> 2) + t * ((C >> 2) - (A >> 2)); n++; }
        if (nv == cv) { cv = cv ? cv * 2 : 65536; P = realloc(P, cv * sizeof(v3)); } v3 p = V(x0 + (i * B + x + sx / n) * h, y0 + (j * B + y + sy / n) * h, ((l * B + z) + sz / n - .5f) * h); if (l == 0 && z == 0) p.z = 0; P[nv] = p; *o = nv++; } }
  int *T = NULL, nt = 0, ct = 0;
#define VI(X, Y, Z) ({ int X_ = (X), Y_ = (Y), Z_ = (Z), r_ = -1; if (X_ >= 0 && Y_ >= 0 && Z_ >= 0) { int bi = X_ / B, bj = Y_ / B, bl = Z_ / B; if (bi < nx && bj < ny && bl < nz) { int g = id[((size_t)bl * ny + bj) * nx + bi]; if (g >= 0) r_ = vi[(((size_t)g * B + Z_ % B) * B + Y_ % B) * B + X_ % B]; } } r_; })
  for (int b = 0; b < na; b++) { int k = bk[b], i = k % nx, j = k / nx % ny, l = k / nx / ny; float *d = D + (size_t)b * S * S * S; for (int z = 0; z < B; z++) for (int y = 0; y < B; y++) for (int x = 0; x < B; x++) { float q0 = d[(z * S + y) * S + x]; int X = i * B + x, Y = j * B + y, Z = l * B + z; for (int ax = 0; ax < 3; ax++) { float q1 = ax == 0 ? d[(z * S + y) * S + x + 1] : ax == 1 ? d[(z * S + y + 1) * S + x] : d[((z + 1) * S + y) * S + x]; if ((q0 < 0) == (q1 < 0)) continue; if (Z == 0 && ax < 2) continue; if (Z == 0 && ax == 2) continue;
            int A, C, G, H; if (ax == 0) { A = VI(X, Y - 1, Z - 1); C = VI(X, Y, Z - 1); G = VI(X, Y, Z); H = VI(X, Y - 1, Z); } else if (ax == 1) { A = VI(X - 1, Y, Z - 1); C = VI(X - 1, Y, Z); G = VI(X, Y, Z); H = VI(X, Y, Z - 1); } else { A = VI(X - 1, Y - 1, Z); C = VI(X, Y - 1, Z); G = VI(X, Y, Z); H = VI(X - 1, Y, Z); } if (A < 0 || C < 0 || G < 0 || H < 0) continue; if (nt + 6 > ct) { ct = ct ? ct * 2 : 1 << 18; T = realloc(T, ct * sizeof(int)); } int f = q0 < 0; int Q[4] = { A, C, G, H }; float d1 = len(sub(P[A], P[G])), d2 = len(sub(P[C], P[H])); int s = d1 <= d2 ? 0 : 1; int t0 = Q[s], t1 = Q[(s + 1) % 4], t2 = Q[(s + 2) % 4], t3 = Q[(s + 3) % 4];
            if (f) { T[nt++] = t0; T[nt++] = t1; T[nt++] = t2; T[nt++] = t0; T[nt++] = t2; T[nt++] = t3; } else { T[nt++] = t0; T[nt++] = t2; T[nt++] = t1; T[nt++] = t0; T[nt++] = t3; T[nt++] = t2; } } } }
  // เก็บเฉพาะก้อนใหญ่สุด (ทิ้งเศษลอยข้างใน)
  int *u = malloc(nv * sizeof(int)); for (int i = 0; i < nv; i++) u[i] = i;
#define FN(x) ({ int r = x; while (u[r] != r) { u[r] = u[u[r]]; r = u[r]; } r; })
  for (int t = 0; t < nt; t += 3) { int A = FN(T[t]), C = FN(T[t + 1]), G = FN(T[t + 2]); u[C] = A; u[FN(G)] = FN(A); } int *cn = calloc(nv, sizeof(int)); for (int t = 0; t < nt; t += 3) cn[FN(T[t])]++; int best = 0; for (int i = 0; i < nv; i++) if (cn[i] > cn[best]) best = i; int parts = 0; for (int i = 0; i < nv; i++) if (cn[i]) parts++;
  int *mp = malloc(nv * sizeof(int)), n2 = 0, t2 = 0; for (int i = 0; i < nv; i++) mp[i] = FN(i) == best ? n2++ : -1; for (int t = 0; t < nt; t += 3) if (mp[T[t]] >= 0) t2++;
  FILE *f = fopen(a[1], "wb"); fprintf(f, "ply\nformat binary_little_endian 1.0\nelement vertex %d\nproperty float x\nproperty float y\nproperty float z\nproperty float quality\nelement face %d\nproperty list uchar int vertex_indices\nend_header\n", n2, t2);
  for (int i = 0; i < nv; i++) if (mp[i] >= 0) { v3 p = P[i]; float q = 1; if (WHICH == 0) { float s = -p.x; q = 1 + 2.6f * sstep(.10f, -.12f, s) + 1.0f * sstep(-.57f, -.66f, p.y) + .5f * sstep(.8f, .3f, s) - .35f * sstep(2.8f, 3.8f, s); if (p.x > .1f && p.x < .30f && p.y > .0f && p.y < .10f && p.z > .06f) q += 2.f; } float o[4] = { p.x, p.y, p.z, q }; fwrite(o, 4, 4, f); }
  for (int t = 0; t < nt; t += 3) if (mp[T[t]] >= 0) { unsigned char n = 3; int o[3] = { mp[T[t]], mp[T[t + 1]], mp[T[t + 2]] }; fwrite(&n, 1, 1, f); fwrite(o, 4, 3, f); } fclose(f); printf("blocks %d/%zu  v %d t %d  (parts %d, all v %d)\n", na, nb, n2, t2, parts, nv); return 0;
}
