// โครงต้นไม้: ลำต้น กิ่งใหญ่ (กำหนดเอง) + กิ่งย่อยโตหาแสงเอง (space colonization) + ราก + ก้อนพุ่ม + ช่อใบ
// หน่วยเมตร · y ขึ้น · โคนต้นอยู่ที่ (0,0,0)
#pragma once
#include "base.h"
static uint64_t RS = 1; static float R01(void) { RS ^= RS << 13; RS ^= RS >> 7; RS ^= RS << 17; return (RS >> 40) * (1.f / 16777216.f); }
static float rrf(float a, float b) { return a + (b - a) * R01(); }
static v3 rdir3(void) { float z = rrf(-1, 1), a = R01() * 6.2831853f, q = sqrtf(fmaxf(0, 1 - z * z)); return V(cosf(a) * q, z, sinf(a) * q); }
typedef struct { v3 p; int par; float r; int ch; float v; char fix; } Nd;
#define NN 24000
static Nd N[NN]; static int nN;
typedef struct { v3 c, r; } Lobe; static Lobe Lb[160]; static int nL;
typedef struct { v3 p, n, g; float s, ao, hue; int cell, lobe; } Card; static Card Cd[12000]; static int nC;
typedef struct { int a, n; float r0, k; char root; } Chain; static Chain Ch[9000]; static int nCh; static int CI[NN * 2]; static int nCI;      // ลำดับโหนดของแต่ละสาย
typedef struct { int kind; float r0, hf, sig, bark; v3 col, moss; int mat; } Spec; static Spec SP;      // ชนิดต้น
static void seedR(int s) { RS = 0x9E3779B97F4A7C15ull * (uint64_t)(s + 11) ^ 0x2545F4914F6CDD1Dull; for (int i = 0; i < 16; i++) R01(); }
static int node(v3 p, int par, float r, int fix) { N[nN] = (Nd){ p, par, r, -1, 0, (char)fix }; return nN++; }
static void lobe(float x, float y, float z, float r, float sy) { Lb[nL++] = (Lobe){ V(x, y, z), V(r, r * sy, r) }; }
// เส้นโค้งผ่านจุดควบคุม {x y z r} → โหนดห่างกันราว st · คืนโหนดสุดท้าย
static int path(int par, int n, const float (*q)[4], float st, float wob, int fix) {
  int last = par; v3 prev = par >= 0 ? N[par].p : V(q[0][0], q[0][1], q[0][2]); if (par < 0) last = node(prev, -1, q[0][3], fix); float sd = R01() * 50;
  for (int k = 0; k + 1 < n; k++) { const float *A = q[k ? k - 1 : 0], *B = q[k], *C = q[k + 1], *D = q[k + 2 < n ? k + 2 : n - 1]; float L = sqrtf((C[0] - B[0]) * (C[0] - B[0]) + (C[1] - B[1]) * (C[1] - B[1]) + (C[2] - B[2]) * (C[2] - B[2])); int m = (int)(L / st) + 1;
    for (int i = 1; i <= m; i++) { float t = (float)i / m, o[4]; for (int j = 0; j < 4; j++) o[j] = cr1(A[j], B[j], C[j], D[j], t); float e = (k + t) / (n - 1), w = wob * sinf(3.14159f * fminf(1, e * 1.2f)); v3 p = V(o[0] + w * (vnoise(V(sd + e * 5, 1, 0)) - .5f), o[1], o[2] + w * (vnoise(V(sd + e * 5, 7, 3)) - .5f)); last = node(p, last, fmaxf(.004f, o[3]), fix); } }
  return last;
}
static int nearN(v3 p, int a, int b) { int m = a; float d = 1e9; for (int i = a; i < b; i++) { float e = len(sub(N[i].p, p)); if (e < d) { d = e; m = i; } } return m; }
// กิ่งใหญ่: ออกจากโหนด at ไปถึงจุด e โค้งขึ้นก่อนแล้วแผ่ออก
static int limb(int at, v3 e, float r0, float r1, float rise, float wob) { v3 a = N[at].p, d = sub(e, a); float h = d.y, L = len(d); v3 m1 = V(a.x + d.x * .22f, a.y + h * .22f + L * .10f * rise, a.z + d.z * .22f), m2 = V(a.x + d.x * .60f, a.y + h * .62f + L * .12f * rise, a.z + d.z * .60f); v3 s = cross(d, V(0, 1, 0)); float w = rrf(-1, 1) * .10f; m1 = mad(m1, s, w); m2 = mad(m2, s, -w * .8f); float q[4][4] = { { a.x, a.y, a.z, r0 }, { m1.x, m1.y, m1.z, mixf(r0, r1, .28f) }, { m2.x, m2.y, m2.z, mixf(r0, r1, .64f) }, { e.x, e.y, e.z, r1 } }; return path(at, 4, q, .11f, wob, 1); }
// กิ่งย่อยโตเข้าหาจุดแสงในก้อนพุ่ม
static void colonize(int from, float D, float dk, float dens, float up, float rn, int itmax) {
  static v3 A[9000]; static char al[9000]; int nA = 0; for (int l = 0; l < nL; l++) { int n = dens * (Lb[l].r.x * Lb[l].r.x + .1f) + 6; for (int i = 0; i < n && nA < 9000; i++) { v3 d = rdir3(); float q = powf(rrf(.05f, 1), .45f) * .80f; A[nA] = V(Lb[l].c.x + d.x * Lb[l].r.x * q, Lb[l].c.y + d.y * Lb[l].r.y * q, Lb[l].c.z + d.z * Lb[l].r.z * q); al[nA++] = 1; } }
  static v3 G[NN]; static int gn[NN]; static int nr[9000]; for (int i = 0; i < nA; i++) nr[i] = -1; int seen = from;
  static float nd[9000]; for (int i = 0; i < nA; i++) nd[i] = 1e9;
  for (int it = 0; it < itmax && nN < NN - 2000; it++) {
    for (int i = seen; i < nN; i++) for (int k = 0; k < nA; k++) if (al[k]) { float e = len(sub(N[i].p, A[k])); if (e < nd[k]) { nd[k] = e; nr[k] = i; if (e < dk) al[k] = 0; } }
    seen = nN; int any = 0; for (int i = 0; i < nN; i++) { G[i] = V(0, 0, 0); gn[i] = 0; } for (int k = 0; k < nA; k++) if (al[k] && nr[k] >= 0) { int i = nr[k]; G[i] = add(G[i], norm(sub(A[k], N[i].p))); gn[i]++; any = 1; } if (!any) break;
    int e = nN; for (int i = from; i < e; i++) if (gn[i]) { v3 pd = N[i].par >= 0 ? norm(sub(N[i].p, N[N[i].par].p)) : V(0, 1, 0); v3 d = norm(add(add(norm(G[i]), mul(pd, .55f)), add(V(0, up, 0), mul(rdir3(), rn)))); v3 p = mad(N[i].p, d, D); int dup = 0; for (int j = e; j < nN; j++) if (len(sub(N[j].p, p)) < D * .3f) dup = 1; if (!dup) node(p, i, 0, 0); }
    if (nN == e) break; }
}
// รัศมีตามกฎท่อ แล้วแยกเป็นสาย (ลูกที่ใหญ่สุดเป็นสายเดียวกับแม่)
static void finishNodes(float tip, float ex, float mx) {
  static float s[NN]; static int big[NN]; for (int i = 0; i < nN; i++) { s[i] = 0; big[i] = -1; }
  for (int k = 0; k < 3; k++) { static v3 q[NN]; static int c[NN]; for (int i = 0; i < nN; i++) { q[i] = V(0, 0, 0); c[i] = 0; } for (int i = 0; i < nN; i++) if (N[i].par >= 0) { q[N[i].par] = add(q[N[i].par], N[i].p); c[N[i].par]++; } for (int i = 0; i < nN; i++) if (!N[i].fix && N[i].par >= 0 && c[i]) { v3 m = mul(add(mul(q[i], 1.f / c[i]), N[N[i].par].p), .5f); N[i].p = mix3(N[i].p, m, .45f); } }
  for (int i = nN - 1; i >= 0; i--) { float r = s[i] > 0 ? powf(s[i], 1 / ex) : tip; if (!N[i].fix) N[i].r = fminf(r, mx); if (N[i].par >= 0) { s[N[i].par] += powf(N[i].r, ex); int b = big[N[i].par]; if (b < 0 || N[i].r > N[b].r || (N[i].r == N[b].r && N[i].fix)) big[N[i].par] = i; } }
  // รัศมีลูกไม่โตกว่าแม่
  for (int i = 0; i < nN; i++) if (N[i].par >= 0 && !N[i].fix) N[i].r = fminf(N[i].r, N[N[i].par].r * .985f);
  nCh = nCI = 0; for (int i = 0; i < nN; i++) { int p = N[i].par; if (p >= 0 && big[p] == i) continue; int c = nCh++; Ch[c].a = nCI; Ch[c].root = 0; if (p >= 0) CI[nCI++] = p; N[i].v = p >= 0 ? N[p].v + len(sub(N[i].p, N[p].p)) : 0; Ch[c].r0 = N[i].r; for (int j = i, q = p; j >= 0; q = j, j = big[j]) { N[j].ch = c; if (q >= 0) N[j].v = N[q].v + len(sub(N[j].p, N[q].p)); CI[nCI++] = j; } Ch[c].n = nCI - Ch[c].a; Ch[c].root = p < 0 && N[i].p.y > .05f && N[i].p.y < 1.f; Ch[c].k = Ch[c].root ? 1.75f * N[i].r + .06f : clampf(.95f * Ch[c].r0, .008f, .15f); }
}
// ราก: เริ่มจากข้างลำต้นสูงราว h ไหลลงออกนอก คดเคี้ยว แตกแขนง แล้วมุดดินลึก (พื้นเอียงก็ยังไม่เห็นปลาย)
static int R0n; static void roots(int n, float rT, float h, float len0, float r0, float sd) {
  R0n = nN; for (int i = 0; i < n; i++) { float a = sd + (i + rrf(-.22f, .22f)) / n * 6.2831853f, big = rrf(0, 1), L = len0 * (.58f + .80f * big), c = cosf(a), s = sinf(a), b = rrf(-.60f, .60f), hh = h * (.70f + .60f * big), r = r0 * (.62f + .62f * big); int at = nearN(V(0, hh, 0), 0, R0n); float cx = N[at].p.x, cz = N[at].p.z;
#define RP(f, y, w, q) { cx * (1 - (f) * .7f) + (c * (f) - s * (w)) * L, y, cz * (1 - (f) * .7f) + (s * (f) + c * (w)) * L, r * (q) }
    float q[7][4] = { RP(rT * .40f / L, hh * 1.25f, 0, .55f), RP(rT * .86f / L, hh * .58f, 0, .95f), RP(rT * 1.35f / L + .06f, hh * .22f + .01f, b * .05f, .92f), RP(.46f, .012f, b * .20f, .66f), RP(.70f, -.030f, b * .26f, .46f), RP(.92f, -.16f, b * .16f, .32f), RP(1.06f, -.50f, b * .10f, .20f) };
    int f = nN; path(-1, 7, q, .07f, .05f, 1); int e = nN; if (R01() < .75f) { int j = f + (e - f) * rrf(.36f, .50f); v3 p = N[j].p, d = norm(sub(N[j + 1].p, N[j].p)); float o = (R01() < .5f ? -1 : 1) * rrf(.55f, .95f), cc = cosf(o), ss = sinf(o); d = V(d.x * cc - d.z * ss, 0, d.x * ss + d.z * cc); d = norm(d); float l = L * rrf(.38f, .55f), rr_ = N[j].r * .72f; float w[4][4] = { { p.x, p.y, p.z, rr_ }, { p.x + d.x * l * .4f, p.y * .35f - .01f, p.z + d.z * l * .4f, rr_ * .85f }, { p.x + d.x * l * .78f, -.10f, p.z + d.z * l * .78f, rr_ * .62f }, { p.x + d.x * l * 1.05f, -.50f, p.z + d.z * l * 1.05f, rr_ * .40f } }; path(-1, 4, w, .07f, .03f, 1); } }
}
// ---------- ผิวเนื้อไม้ (SDF): แต่ละสาย = แคปซูลเรียวต่อกัน แล้วหลอมรอยต่อระหว่างสายให้มน ----------
static float barkH(int kind, float u, float v, float r) {      // รอยเปลือกหยาบที่ปั้นจริง (ละเอียดกว่านี้ให้เชดเดอร์ทำ)
  float a = u / fmaxf(r, .02f); if (kind == 1) return .5f + .5f * sinf(a * 3 + 1.4f * sinf(v * 2.1f)); return .5f + .5f * sinf(a * 5 + 1.6f * sinf(v * 1.7f + a) + .6f * sinf(v * 5.3f)); }
typedef struct { int ch; float d, u, v, r; v3 c, dir; } HitW;
static float RMIN = .016f;      // สายที่โคนเล็กกว่านี้ทำเป็นท่อแยก ไม่เข้า SDF
#define GX 40
static int *GL_[GX * GX * GX]; static int gN[GX * GX * GX]; static v3 gLo, gHi; static float gS; static int *cAll; static int nAll;
static void buildGrid(void) { gLo = V(1e9, 1e9, 1e9); gHi = V(-1e9, -1e9, -1e9); for (int i = 0; i < nN; i++) { gLo = V(fminf(gLo.x, N[i].p.x), fminf(gLo.y, N[i].p.y), fminf(gLo.z, N[i].p.z)); gHi = V(fmaxf(gHi.x, N[i].p.x), fmaxf(gHi.y, N[i].p.y), fmaxf(gHi.z, N[i].p.z)); } gLo = sub(gLo, V(.5f, .5f, .5f)); gHi = add(gHi, V(.5f, .5f, .5f)); gS = fmaxf(gHi.x - gLo.x, fmaxf(gHi.y - gLo.y, gHi.z - gLo.z)) / GX;
  for (int pass = 0; pass < 2; pass++) { for (int g = 0; g < GX * GX * GX; g++) { if (pass) GL_[g] = malloc((gN[g] + 1) * sizeof(int)); gN[g] = 0; }
    for (int c = 0; c < nCh; c++) if (Ch[c].r0 >= RMIN) for (int i = 0; i + 1 < Ch[c].n; i++) { v3 a = N[CI[Ch[c].a + i]].p, b = N[CI[Ch[c].a + i + 1]].p; float m = N[CI[Ch[c].a + i]].r + .22f; int x0 = (fminf(a.x, b.x) - m - gLo.x) / gS, x1 = (fmaxf(a.x, b.x) + m - gLo.x) / gS, y0 = (fminf(a.y, b.y) - m - gLo.y) / gS, y1 = (fmaxf(a.y, b.y) + m - gLo.y) / gS, z0 = (fminf(a.z, b.z) - m - gLo.z) / gS, z1 = (fmaxf(a.z, b.z) + m - gLo.z) / gS; for (int z = z0 < 0 ? 0 : z0; z <= z1 && z < GX; z++) for (int y = y0 < 0 ? 0 : y0; y <= y1 && y < GX; y++) for (int x = x0 < 0 ? 0 : x0; x <= x1 && x < GX; x++) { int g = (z * GX + y) * GX + x; if (pass) GL_[g][gN[g]] = c << 10 | i; gN[g]++; } } } }
static float woodD(v3 p, HitW *H) {
  int x = (p.x - gLo.x) / gS, y = (p.y - gLo.y) / gS, z = (p.z - gLo.z) / gS; if (x < 0 || y < 0 || z < 0 || x >= GX || y >= GX || z >= GX) return .5f; int g = (z * GX + y) * GX + x, n = gN[g]; if (!n) return .2f; const int *L = GL_[g];
  float cd[128]; int cc[128], ci[128], m = 0; for (int k = 0; k < n; k++) { int c = L[k] >> 10, i = L[k] & 1023; const Nd *a = &N[CI[Ch[c].a + i]], *b = &N[CI[Ch[c].a + i + 1]]; float ra = i == 0 && a->ch != c ? fminf(a->r, Ch[c].r0 * 1.12f) : a->r; float d = rcone(p, a->p, b->p, ra, b->r); if (m && cc[m - 1] == c) { if (d < cd[m - 1]) { cd[m - 1] = d; ci[m - 1] = i; } } else if (m < 128) { cc[m] = c; cd[m] = d; ci[m++] = i; } }
  float d = 1e9, best = 1e9; int bi = -1; for (int k = 0; k < m; k++) { if (cd[k] < best) { best = cd[k]; bi = k; } } for (int k = 0; k < m; k++) d = d > 1e8f ? cd[k] : smin(d, cd[k], Ch[cc[k]].k);
  if (bi >= 0 && (H || SP.bark > 0) && best < .25f) { int c = cc[bi], i = ci[bi]; const Nd *a = &N[CI[Ch[c].a + i]], *b = &N[CI[Ch[c].a + i + 1]]; v3 ab = sub(b->p, a->p); float t = clampf(dot(sub(p, a->p), ab) / fmaxf(dot(ab, ab), 1e-9f), 0, 1); v3 q = mad(a->p, ab, t); v3 dr = norm(ab); v3 pr = i > 0 ? norm(sub(a->p, N[CI[Ch[c].a + i - 1]].p)) : dr, nx = i + 2 < Ch[c].n ? norm(sub(N[CI[Ch[c].a + i + 2]].p, b->p)) : dr; dr = norm(mix3(add(pr, dr), add(dr, nx), t)); v3 ref = fabsf(dr.y) > .92f ? V(0, 0, 1) : V(0, 1, 0); if (fabsf(dr.y) > .55f) ref = V(0, 0, 1); v3 X = norm(cross(ref, dr)), Y = cross(dr, X), w = sub(p, q); float r = mixf(a->r, b->r, t), an = atan2f(dot(w, Y), dot(w, X)), v = mixf(a->v, b->v, t); if (i == 0 && a->ch != c) v = b->v - len(ab) * (1 - t);
    if (SP.bark > 0 && r > .05f) d -= SP.bark * fminf(r, .25f) * (barkH(SP.kind, an * r, v, r) - .5f) * clampf((r - .05f) / .06f, 0, 1); if (H) { H->ch = c; H->d = best; H->u = an; H->v = v; H->r = r; H->c = q; H->dir = dr; } }
  return d;
}
static v3 woodN(v3 p, float e) { return norm(V(woodD(V(p.x + e, p.y, p.z), NULL) - woodD(V(p.x - e, p.y, p.z), NULL), woodD(V(p.x, p.y + e, p.z), NULL) - woodD(V(p.x, p.y - e, p.z), NULL), woodD(V(p.x, p.y, p.z + e), NULL) - woodD(V(p.x, p.y, p.z - e), NULL))); }
// ---------- แสงในพุ่ม ----------
static float chord(const Lobe *L, v3 p, v3 d) { v3 q = sub(p, L->c); v3 a = V(q.x / L->r.x, q.y / L->r.y, q.z / L->r.z), b = V(d.x / L->r.x, d.y / L->r.y, d.z / L->r.z); float A = dot(b, b), B = dot(a, b), C = dot(a, a) - 1, D = B * B - A * C; if (D <= 0) return 0; D = sqrtf(D); float t0 = (-B - D) / A, t1 = (-B + D) / A; if (t1 <= 0) return 0; return t1 - fmaxf(t0, 0); }
static float skyVis(v3 p, float sig, v3 *bent, float skip) { float s = 0, w = 0; v3 b = V(0, 0, 0); const int K = 96; for (int i = 0; i < K; i++) { float y = 1 - 1.55f * (i + .5f) / K, a = i * 2.39996f, q = sqrtf(fmaxf(0, 1 - y * y)); v3 d = V(cosf(a) * q, y, sinf(a) * q); float o = 0; for (int l = 0; l < nL; l++) o += chord(&Lb[l], p, d); float T = expf(-sig * fmaxf(0, o - skip)), g = y > 0 ? .35f + .65f * y : .35f * (1 + y * 1.5f); if (y < 0) T *= .45f; s += T * g; w += g; b = mad(b, d, T * g); } if (bent) *bent = norm(b); return s / w; }
