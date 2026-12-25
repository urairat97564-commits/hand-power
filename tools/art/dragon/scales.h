// เกล็ด 3 มิติ: แผ่นมีสันกลาง ปลายแหลมเชิด งอกจากผิว เรียงสลับเป็นแถวตามตัว (ครึ่งขวา อีกครึ่งกลับด้านตอนโหลด)
#pragma once
#include "parts.h"
typedef struct { v3 p, n, t, c; float w, L, lift, h, id, hot; Wt W; } Sc;      // p โคน n ชี้ออก t ไปทางปลาย · w กว้าง L ยาว lift เชิด h หนา
static Sc *SC; static int nSC = 0, cSC = 0;
static v3 tintAt(v3 p, float u, float s, float id, float head);
static void scPush(v3 p, v3 n, v3 t, float w, float L, float lift, float h, float u, float s, float id, float head) {
  if (nSC == cSC) { cSC = cSC ? cSC * 2 : 1024; SC = realloc(SC, cSC * sizeof(Sc)); } t = norm(mad(t, n, -dot(t, n))); float hot = head ? 0 : flameF(s, u); Sc S = { p, n, t, tintAt(p, u, s, id, head), w, L, lift, h, id, hot, weightAt(mad(p, t, L * .35f)) }; if (hot > 0) S.c = mix3(S.c, mix3(mix3(V(.44f, .026f, .0070f), V(.86f, .125f, .014f), sstep(.28f, .72f, hot)), V(1.0f, .34f, .040f), sstep(.74f, 1.f, hot)), sstep(.03f, .42f, hot) * .94f); SC[nSC++] = S;
}
static float bodyS(v3 p) { return bodyD(p, NULL); }
static v3 gradB(v3 p, float e) { return norm(V(bodyS(V(p.x + e, p.y, p.z)) - bodyS(V(p.x - e, p.y, p.z)), bodyS(V(p.x, p.y + e, p.z)) - bodyS(V(p.x, p.y - e, p.z)), bodyS(V(p.x, p.y, p.z + e)) - bodyS(V(p.x, p.y, p.z - e)))); }
// ยิงจากข้างนอกเข้าหาแกน หาจุดบนผิว
static int ontoSurf(v3 c, v3 d, float far, v3 *h, v3 *n) { float t = 0; v3 o = mad(c, d, far); for (int i = 0; i < 300; i++) { float q = bodyS(mad(o, d, -t)); if (q < .0003f) { *h = mad(o, d, -t); *n = gradB(*h, .007f); return 1; } t += fmaxf(q * .55f, .0004f); if (t > far) return 0; } return 0; }
static float nzs(v3 p, float f) { return fbm(mul(p, f), 3); }
// สีเกล็ดตามตำแหน่ง: 0 = กลางหลัง (ดำแดง) → ข้าง (แดงเพลิง) → ใกล้ท้อง (ส้มอำพัน)
static v3 tintAt(v3 p, float u, float s, float id, float head) {
  v3 q = V(p.x, p.y, fabsf(p.z)); float nz = nzs(q, 6), uu = clampf(u + (nz - .5f) * .22f + (id - .5f) * .10f, 0, 1); v3 c0 = V(.0300f, .0225f, .0255f), c1 = V(.105f, .0085f, .0085f), c2 = V(.360f, .0290f, .0095f), c3 = V(.62f, .125f, .0170f), c4 = V(.78f, .30f, .050f);
  v3 c = uu < .30f ? mix3(c0, c1, sstep(.17f, .30f, uu)) : uu < .47f ? mix3(c1, c2, sstep(.30f, .47f, uu)) : uu < .64f ? mix3(c2, c3, sstep(.47f, .64f, uu)) : mix3(c3, c4, sstep(.64f, .82f, uu)); float st = sstep(.52f, .76f, .5f + .5f * sinf(s * 15.f + 4.2f * nz + u * 3.f)) * sstep(.66f, .34f, u) * sstep(.22f, .32f, u) * (1 - head); c = mix3(c, mul(c, .34f), st * .75f); return mul(c, .62f + .76f * id);
}
static float ncBody(float s, float K) { return K * (s < 1.0f ? mixf(.86f, 1.f, sstep(0, .9f, s)) : s < 2.3f ? 1.f : mixf(1.f, .52f, sstep(2.3f, 3.9f, s))); }
// แผ่นเกราะใหญ่: เรียงเป็นแนวข้างสันหลังกับข้างคอ ขนาดไม่เท่ากัน เกล็ดเล็กเว้นที่ให้
static v3 HP_[160]; static float HR_[160]; static int nHP = 0;
static int onBody(float s, float u, v3 *h, v3 *n) { float r = prof(&P_rm, s), a = 3.14159f * u, cy = cosf(a), sz = sinf(a), T = prof(&P_nu, s), B = prof(&P_nd, s), W = prof(&P_nw, s); v3 d = norm(V(0, cy * (cy > 0 ? T : B), sz * W)); if (!ontoSurf(V(-s, 0, 0), d, r * 2.3f + .03f, h, n)) return 0; Dist D; bodyD(*h, &D); float o = fminf(D.g[G_FORE], fminf(D.g[G_HIND], D.g[G_WING])); return o > D.g[G_BODY] - .004f; }
static void heroPlates(int lo) {
  nHP = 0; const float RU[3][5] = { { .400f, .24f, 2.60f, .78f, .5f }, { .540f, .20f, 2.10f, .58f, .25f }, { .660f, .30f, 1.9f, .44f, .1f } };      // u, s เริ่ม, s จบ, ขนาด, เหลื่อม
  for (int k = 0; k < (lo ? 1 : 2); k++) { float s = RU[k][1]; int i = 0; while (s < RU[k][2]) { float r = prof(&P_rm, s), hh = hash1(i * 5.3f + k * 17.1f), big = (i % 3 == 0 ? 1.25f : i % 3 == 1 ? .80f : 1.02f) * (.88f + .24f * hh), w = clampf(r * .44f, .020f, .125f) * RU[k][3] * big, L = w * (1.62f + .35f * hash1(i * 2.1f + k)), u = RU[k][0] + .035f * (hash1(i * 9.7f + k * 3) - .5f) + .020f * sinf(s * 7 + k * 2); v3 h, n; if (onBody(s, u, &h, &n) && nHP < 150) { float nk = expf(-(s - .8f) * (s - .8f) / .5f), id = hi3(i, k, 77, 3); v3 t = V(-1, k == 0 ? .10f : -.05f, .10f * (k - 1)); scPush(mad(h, n, -.10f * w), n, t, w, L, (k == 0 ? .50f : k == 1 ? .38f : .28f) * (.75f + .5f * nk) + .12f * (hh - .5f), w * .34f, u, s, id, 0); HP_[nHP] = mad(h, norm(mad(t, n, -dot(t, n))), L * .30f); HR_[nHP++] = w * .50f; } s += L * (k == 0 ? .86f : k == 1 ? 1.15f : 1.35f); i++; } }
}
static void bodyScales(float K, float s1) {
  float s = -.02f; int row = 0; while (s < s1) {
    float r = prof(&P_rm, s), vz = 1 + .22f * sinf(s * 9.1f) * sinf(s * 3.7f + 1), nc = ncBody(s, K) * (1 - .10f * sinf(s * 5.3f + 2)), cw = 3.14159f * r / nc, st = cw * .84f * (.90f + .20f * vz * .9f);
    for (int j = 0; j < 30; j++) { float j1 = hi3(row, j, 51, 1) - .5f, j2 = hi3(row, j, 52, 2) - .5f, X = j + (row & 1 ? .5f : 0) + .16f * j1; if (X < .3f) continue; float u = powf(X / nc, 1.f / .90f); if (u > .735f) break; float ss = s + st * .24f * j2 + st * .55f * sinf(u * 4.5f + s * 2.1f); v3 h, n; if (!onBody(ss, u, &h, &n)) continue; if (h.z < cw * .30f) continue; { float uf = prof(&P_fr, ss); if (fabsf(u - uf) * 3.14159f * r < cw * .36f) continue; } Dist D; bodyD(h, &D); if (D.g[G_HEAD] < D.g[G_BODY] - .002f && ss < .02f) continue;
      float id = hi3(row, j, 11, 3), top = 1 - sstep(.10f, .55f, u), nk = expf(-(s - .75f) * (s - .75f) / .60f), cl = fbm(V(ss * 6.f, u * 7.f, 2.2f), 2), big = (1 + .22f * top * nk + .34f * (id - .5f) + .70f * (cl - .5f)); int skip = 0; for (int q = 0; q < nHP; q++) if (len(sub(h, HP_[q])) < HR_[q] * .92f) { skip = 1; break; } if (skip) continue;
      float bk = 1 - sstep(-.02f, .02f, u - prof(&P_fr, ss)); if (bk > .5f) big = 1 + .18f * (big - 1); float w = cw * mixf(1.18f, 1.26f, bk) * big, L = st * mixf(mixf(2.05f, 2.60f, top), 2.30f, bk) * big * (1 + .20f * j1 * (1 - .6f * bk)), lift = mixf((.13f + .24f * top * (.45f + .55f * nk) + .20f * (hash1(row * 3.1f + j * 7.7f) - .4f)) * mixf(1, .55f, sstep(.50f, .73f, u)), .15f + .08f * nk + .08f * (id - .5f), bk);
      v3 t = V(-1, ((-.10f * sinf(3.14159f * u) * top) + .26f * j2) * (1 - .8f * bk), .22f * j1 * (1 - .8f * bk)); scPush(h, n, t, w, L, lift, w * mixf(.20f, .30f, top), u, ss, id, 0); }
    s += st; row++; }
}
static void limbScales(const Tube *T, int g, float nc, float a0, float a1, float umax, v3 ref) {
  float x = a0; int row = 0, n = T->n; while (x < a1) { int i = (int)x; if (i > n - 2) i = n - 2; float t = x - i, r = mixf(T->r[i], T->r[i + 1], t), seg = len(sub(T->p[i + 1], T->p[i])), cw = 3.14159f * r / nc, st = cw * .86f; v3 c = mix3(T->p[i], T->p[i + 1], t), d0 = norm(sub(T->p[i + 1], T->p[i])), dp = i > 0 ? norm(sub(T->p[i], T->p[i - 1])) : d0, dn = i + 2 < n ? norm(sub(T->p[i + 2], T->p[i + 1])) : d0, d = norm(mix3(add(dp, d0), add(d0, dn), t)), o = norm(mad(ref, d, -dot(ref, d))), X = cross(d, o);
    for (int j = -12; j <= 12; j++) { float q = j + (row & 1 ? .5f : 0), u = q / nc; if (fabsf(u) > umax) continue; float a = u * 3.14159f; v3 dr = add(mul(o, cosf(a)), mul(X, sinf(a))), h, nn; if (!ontoSurf(c, dr, r * 1.9f + .03f, &h, &nn)) continue; if (h.z < .004f) continue; Dist D; bodyD(h, &D); int ok = 1; for (int k = 0; k < G_N; k++) if (k != g && D.g[k] < D.g[g] - (k == G_BODY ? -.002f : 0)) ok = 0; if (!ok) continue; float id = hi3(row, j + 40, g, 5), e = fabsf(u), top = 1 - sstep(.15f, .6f, e); float uc = g == G_WING ? (u > 0 ? .05f + 1.45f * fmaxf(u - .10f, 0) : .05f - .55f * u) : .20f + .66f * e; scPush(h, nn, d, cw * 1.16f, st * mixf(2.0f, 2.5f, top), (.10f + .22f * top + .10f * (id - .4f)), cw * .26f, uc, .9f + x * .1f, id, 1); }
    x += st / fmaxf(seg, 1e-4f); row++; }
}
// แถวเกล็ดบนหัว: ลากตามเส้นโค้งบนกะโหลก
static float skullS(v3 p) { return skull(toH(V(p.x, p.y, fabsf(p.z)))) * HD; }
static void headRow(int n, const float (*q)[3], int m, float w0, float w1, float lift0, float lift1, float u, float len_, int jw) {
  v3 P[8]; for (int i = 0; i < n; i++) P[i] = HU(q[i][0], q[i][1], q[i][2]); for (int k = 0; k < m; k++) { float f = (k + .5f) / m, x = f * (n - 1); v3 p = crp(P, n, x), t = norm(sub(crp(P, n, fminf(x + .05f, n - 1)), crp(P, n, fmaxf(x - .05f, 0)))); float (*F)(v3) = jw ? jawS : skullS; v3 nn = V(0, 1, 0); for (int i = 0; i < 14; i++) { float d = F(p), e = .003f; nn = norm(V(F(V(p.x + e, p.y, p.z)) - F(V(p.x - e, p.y, p.z)), F(V(p.x, p.y + e, p.z)) - F(V(p.x, p.y - e, p.z)), F(V(p.x, p.y, p.z + e)) - F(V(p.x, p.y, p.z - e)))); p = mad(p, nn, -d * .8f); } { float e = .008f; nn = norm(V(F(V(p.x + e, p.y, p.z)) - F(V(p.x - e, p.y, p.z)), F(V(p.x, p.y + e, p.z)) - F(V(p.x, p.y - e, p.z)), F(V(p.x, p.y, p.z + e)) - F(V(p.x, p.y, p.z - e)))); }
    float w = mixf(w0, w1, f) * HS, id = hi3(k, n, m, (int)(u * 100)); if (p.z < w * .28f) p.z = w * .5f; int b = nSC; scPush(p, nn, t, w, w * len_, mixf(lift0, lift1, f), w * .28f, u, 0, id, 1); SC[b].W = one(jw ? B_JAW : B_HEAD); }
}
#define HR(m, w0, w1, l0, l1, u, ln, jw, ...) do { const float q_[][3] = { __VA_ARGS__ }; headRow(sizeof q_ / sizeof q_[0], q_, m, w0, w1, l0, l1, u, ln, jw); } while (0)
static void headScales(int lo) {
  int k = lo ? 2 : 3;
  HR(4 * k, .026f, .050f, .10f, .22f, .06f, 1.9f, 0, { .84f, .128f, .020f }, { .66f, .130f, .024f }, { .50f, .150f, .028f }, { .34f, .205f, .034f }, { .16f, .22f, .036f }, { .02f, .18f, .036f });      // สันกลางจมูก → หน้าผาก → ท้ายทอย
  if (!lo) HR(10, .022f, .046f, .10f, .24f, .10f, 1.9f, 0, { .80f, .115f, .044f }, { .62f, .118f, .052f }, { .46f, .150f, .060f }, { .30f, .200f, .078f }, { .13f, .21f, .076f });
  HR(3 * k, .024f, .040f, .16f, .34f, .14f, 2.1f, 0, { .60f, .120f, .070f }, { .48f, .140f, .092f }, { .36f, .165f, .140f }, { .24f, .205f, .165f }, { .12f, .235f, .180f });      // สันคิ้ว
  HR(3 * k, .026f, .050f, .10f, .30f, .40f, 2.0f, 0, { .46f, .012f, .125f }, { .34f, .020f, .165f }, { .20f, .040f, .19f }, { .06f, .050f, .17f }, { -.04f, .050f, .15f });      // โหนกแก้ม
  HR(2 * k + 1, .028f, .050f, .10f, .28f, .50f, 2.0f, 0, { .34f, -.022f, .165f }, { .22f, -.010f, .185f }, { .10f, .0f, .175f }, { -.04f, .0f, .15f });
  if (!lo) HR(6, .030f, .046f, .10f, .26f, .58f, 2.0f, 0, { .24f, -.050f, .17f }, { .14f, -.050f, .175f }, { .0f, -.050f, .15f });
  HR(3 * k, .022f, .046f, .10f, .30f, .62f, 2.0f, 1, { .56f, -.115f, .080f }, { .42f, -.125f, .100f }, { .28f, -.140f, .125f }, { .14f, -.150f, .135f }, { .02f, -.135f, .125f });      // ข้างกราม
  if (!lo) HR(8, .022f, .040f, .10f, .26f, .54f, 2.0f, 1, { .46f, -.090f, .095f }, { .32f, -.105f, .125f }, { .18f, -.115f, .135f }, { .06f, -.105f, .125f });
  HR(k + 1, .040f, .052f, .16f, .30f, .28f, 2.0f, 0, { .24f, .085f, .175f }, { .14f, .105f, .165f }, { .04f, .110f, .145f });      // ขมับ
}
static void wingScales(int lo) {
#define FRONT_ -2      // ก้านแรก: ฝั่งหน้าไม่มีใบปีก จึงไม่มีเกล็ดทองริมก้าน
  for (int f = 0; f < 5; f++) { float v = f == 4 ? .05f : .025f; int k = 0; float LF = 0; for (int i = 0; i < 20; i++) LF += len(sub(fPt(f, (i + 1) / 20.f), fPt(f, i / 20.f))); while (v < .985f) { v3 p = fPt(f, v), d = norm(sub(fPt(f, v + .01f), p)), X = norm(cross(d, V(0, 1, 0))), Y = cross(X, d); float r = fRad(f, v), L = r * (lo ? 3.3f : 2.55f), hw = r * 1.50f; Wt W = { { 0 }, { 0 }, 0 }; wFinger(&W, f, v, 1);
      for (int q = -2; q <= 2; q++) { if (lo && q) continue; int ed = q == 2 || q == -2; float a = q * .92f + (k & 1 ? .0f : .0f), id = hi3(k, f, q + 5, 8); v3 n = norm(add(mul(Y, cosf(a)), mul(X, sinf(a)))), t = d, o = mad(p, n, r * (lo ? .62f : .80f)); if (ed) { float sg = q > 0 ? 1 : -1; if (v < .10f || (f == 0 && q == FRONT_)) continue; n = norm(add(mul(Y, .92f), mul(X, sg * .40f))); o = add(p, add(mul(X, sg * r * 1.00f), mul(Y, r * .16f))); t = norm(add(d, mul(X, sg * .62f))); } int b = nSC;
        scPush(o, n, t, ed ? hw * .95f : q ? hw * 1.02f : hw * (lo ? 1.9f : 1.24f), L * (ed ? .92f : q ? .95f : 1.14f), (ed ? .05f : q ? .09f : .15f) + .06f * id, r * (ed ? .26f : .40f), ed ? .74f : .06f + .09f * abs(q), 2, id, 1); SC[b].W = W; if (ed) { SC[b].c = mul(mix3(V(.80f, .165f, .018f), V(1.f, .46f, .060f), sstep(.2f, .8f, id)), .70f + .4f * id); SC[b].hot = .30f + .25f * id; } }
      v += L * .60f / LF; k++; } }
  const Tube *T = &L_wing; float x = 1.6f; int k = 0; while (x < T->n - 1.4f) { int i = (int)x; float t = x - i, r = mixf(T->r[i], T->r[i + 1], t); v3 c = mix3(T->p[i], T->p[i + 1], t), d = norm(sub(T->p[i + 1], T->p[i])), h, n; if (0 && ontoSurf(c, norm(V(.55f, .85f, 0)), r * 1.8f + .03f, &h, &n)) { float L = r * (1.55f + .5f * hash1(k * 3.3f)); scPush(h, n, add(d, V(.0f, .10f, 0)), r * 1.05f, L, .52f, r * .30f, .05f, 2, hash1(k * 7.1f), 1); } x += (lo ? .62f : .38f); k++; }      // สันคมบนแขนปีก
}
static void hornCollar(int lo) {      // เกล็ดหุ้มเขาตั้งแต่โคนขึ้นไปครึ่งเขา เล็กลงเรื่อยๆ
  for (int k = 0; k < (lo ? 1 : 3); k++) { v3 P[7]; float R[7]; for (int i = 0; i < 7; i++) { P[i] = HU(HQ[k][i][0], HQ[k][i][1], HQ[k][i][2]); R[i] = HQ[k][i][3] * HS; } float x = .10f, end = k == 0 ? 4.5f : 3.7f; int row = 0; while (x < end) { int i = (int)x; float t = x - i, r = mixf(R[i], R[i + 1], t); v3 c = crp(P, 7, x), d = norm(sub(crp(P, 7, x + .05f), crp(P, 7, x - .05f))), X = norm(cross(d, V(0, 0, 1))), Y = cross(d, X); float seg = len(sub(P[i + 1], P[i])); int m = k == 0 ? (lo ? 5 : 8) : 6; float w = 6.28318f * r / m * 1.42f, L = w * (1.55f + .35f * x / end), fd = 1 - .30f * x / end, th = mixf(1.f, .30f, sstep(.35f, 1.f, x / end)); for (int j = 0; j < m; j++) { float a = 6.28318f * (j + .5f * (row & 1)) / m, id = hi3(j, k, row, 21); v3 o = add(mul(X, cosf(a)), mul(Y, sinf(a))), p = mad(c, o, r * .96f); if (p.z < .004f || skullS(p) < -.012f) continue; int s = nSC; scPush(mad(p, o, -r * .10f * (1 - th)), o, d, w * (.90f + .2f * id), L * fd * (.9f + .25f * id), (.16f + .14f * id) * th, w * .24f * th, .06f + .10f * k + .03f * x, 0, id, 1); SC[s].W = one(B_HEAD); { float g = sstep(.52f, 1.f, x / end); SC[s].c = mix3(SC[s].c, mix3(V(.40f, .050f, .010f), V(.92f, .34f, .052f), g), g * .92f); SC[s].hot = .25f * g; } } x += L * fd * .50f / seg; row++; } }
}
static void buildScales(int lo) {
  nSC = 0; float K = lo ? 7.4f : 12.5f; heroPlates(lo); bodyScales(K, lo ? 3.7f : 4.12f); headScales(lo); int f = lo ? 0 : 1;
  limbScales(&L_fore, G_FORE, lo ? 4 : 6, .4f, L_fore.n - 2.6f, .60f, V(-.35f, .1f, 1)); limbScales(&L_hind, G_HIND, lo ? 4.5f : 7, .4f, L_hind.n - 3.2f, .62f, V(-.35f, .1f, 1)); limbScales(&L_wing, G_WING, lo ? 4 : 6, 1.0f, L_wing.n - 1.8f, .66f, V(.25f, 1, 0)); (void)f;
  wingScales(lo); hornCollar(lo);
  for (int k = 0; k < 2; k++) for (int i = 0; i < 4; i++) for (int j = 0; j < (lo ? 2 : 4); j++) {      // เกล็ดหลังนิ้วเท้า
    const Tube *T = &TOE[k][i]; float x = 1.5f + j * (T->n - 4.f) / (lo ? 2 : 4); int a = (int)x; v3 c = mix3(T->p[a], T->p[a + 1], x - a), d = norm(sub(T->p[a + 1], T->p[a])), h, n, U = V(-FF[k].y, FF[k].x, 0); if (!ontoSurf(c, norm(mad(U, d, -dot(U, d))), .06f, &h, &n)) continue; float w = T->r[a] * 1.35f; int b = nSC; scPush(h, n, d, w, w * 1.35f, .22f, w * .26f, .22f, 1, hash1(k * 9 + i * 3 + j), 1); SC[b].W = one((k ? H_FOOT : F_FOOT) + (i < 3)); }
}
// ขอบทองคุของเกล็ด 0..1: เป็นกลุ่มๆ ตามสายไฟ ไม่เหมือนกันทุกแผ่น
static float edgeGold(const Sc *S) { v3 q = V(S->p.x, S->p.y, fabsf(S->p.z)); float n = fbm(mul(q, 5.5f), 3); return clampf(.16f + 1.05f * sstep(.42f, .68f, n + .22f * (S->id - .5f)) + .8f * S->hot, 0, 1); }
// ---------- แผ่นเกล็ด (หน่วยของตัวเอง x -1..1 · y 0 โคน → 1 ปลาย · z ชี้ออก) ----------
static inline float scHW(float y) { return y < .36f ? mixf(.70f, 1.f, sstep(-.1f, .36f, y)) : powf(fmaxf(1 - powf((y - .36f) / .64f, 1.55f), 0), .80f); }
static v3 scPt(const Sc *S, float x, float y, int rim) {      // x = -1..1 ของครึ่งกว้าง ณ y
  float hw = scHW(y) * .5f * S->w, ax = fabsf(x), dome = sqrtf(fmaxf(1 - ax * ax * .92f, 0)), al = mixf(.35f, 1.f, sstep(0, .30f, y)) * mixf(1.f, .30f, sstep(.55f, 1.f, y)), keel = fmaxf(1 - ax * 2.6f, 0) * sstep(.06f, .35f, y) * .55f; float z = S->h * (dome * al + keel * mixf(1, .55f, sstep(.6f, 1, y))) - S->h * .75f * (1 - sstep(0, .22f, y)); float Y = y * S->L; z += S->L * (S->lift * y * (.55f + .45f * y) + .05f * y * y); if (rim) z -= S->h * .55f + S->L * S->lift * .28f * y;
  v3 sd = cross(S->t, S->n); return add(S->p, add(add(mul(sd, x * hw), mul(S->t, Y - .10f * S->L)), mul(S->n, z)));
}
