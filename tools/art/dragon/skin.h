// ผิวละเอียด: ลายเกล็ด ความสูง สี (ใช้ทั้งพรีวิวและตอนอบภาพ)
#pragma once
#include "shape.h"
typedef struct { v3 n, c, em; float cav, ro, h; } Skin;
typedef struct { float h, cav, id, keel, t, e; } Pat;       // h = สูง (หน่วยช่อง) cav = ร่อง 0 มืด 1 โล่ง
#define NCB 11.f
#define NCF 6.f
#define NCH 7.f
#define NCW 6.f
static Prof P_v, P_rm; static float V_fore[TM], V_hind[TM], V_wing[TM];
static void limbV(const Tube *T, float *v, float nc, float ro) { v[0] = 0; for (int i = 1; i < T->n; i++) v[i] = v[i - 1] + len(sub(T->p[i], T->p[i - 1])) / (3.1416f * .5f * (T->r[i] + T->r[i - 1]) / nc * ro); }
static void initSkin(void) {
  static float x[62], y[62], r[62]; float v = 0; for (int i = 0; i < 62; i++) { float s = -.14f + (SEND + .14f) * i / 61; r[i] = fmaxf((prof(&P_nu, s) + prof(&P_nd, s) + 2 * prof(&P_nw, s)) * .25f, .012f); if (i) v += (s - x[i - 1]) / (3.1416f * .5f * (r[i] + r[i - 1]) / NCB * .80f); x[i] = s; y[i] = v; }
  P_v = mkProf(62, x, y); P_rm = mkProf(62, x, r); limbV(&L_fore, V_fore, NCF, .82f); limbV(&L_hind, V_hind, NCH, .82f); limbV(&L_wing, V_wing, NCW, .82f);
}
// เกล็ดซ้อนแบบกระเบื้อง ปลายชี้ไปทาง +Y · sharp 1 = ปลายแหลมมีสันคม 0 = มน
static inline float hwid(float t, float sharp) { float q = clampf((t - .32f) / .68f, 0, 1); return .55f * powf(fmaxf(1 - powf(q, mixf(2.6f, 1.55f, sharp)), 0), mixf(.50f, .80f, sharp)) * (t < 0 ? 0 : 1); }
static Pat scales(float X, float Y, float sharp, float keel) {
  const float LEN = 1.92f; Pat P = { 0, 1, 0, 0, 0, 0 }; int r0 = (int)floorf(Y); float up = 9; int got = 0;
  for (int k = 1; k >= 0; k--) { int r = r0 - k; float t = (Y - r) / LEN, off = .5f * (r & 1); int c = (int)floorf(X - off); 
    for (int j = 0; j < 2; j++) { float x = X - off - (c + j), w = hwid(t, sharp), ax = fabsf(x); if (t <= 1 && ax < w && !got) { got = 1; float e = w - ax, z = .22f + .78f * t; P.e = e; P.t = t; P.id = hi3(abs(c + j), r, 5, 9); P.keel = expf(-x * x / .010f) * sstep(.05f, .22f, e) * keel; float dome = sqrtf(clampf(e / .30f, 0, 1)); P.h = z * (.50f + .50f * dome) + .34f * P.keel * sstep(.1f, .5f, t) + .10f * (P.id - .5f); }
      else if (!got || k) { float dd = t <= 1 ? ax - w : sqrtf(ax * ax + (t - 1) * (t - 1) * LEN * LEN); if (k && !(t <= 1 && ax < w)) up = fminf(up, dd); } } if (got && k) break; }
  P.cav = got && P.t > .53f ? sstep(-.02f, .10f, P.e) * .4f + .6f : sstep(-.02f, .20f, up); return P;
}
static Pat scute(float u, float Y) {         // แผ่นท้องกว้าง
  Pat P = { 0, 1, 0, 0, 0, 0 }; float y = Y * .40f + 1.5f * (1 - u) * (1 - u) * 4.f * .55f, t = fractf(y); P.t = t; P.id = hi3((int)floorf(y), 3, 1, 2); float ed = sstep(0, .16f, 1 - t); P.h = (.35f + .75f * t) * (.35f + .65f * sqrtf(ed)); P.h += .10f * expf(-(u - .86f) * (u - .86f) / .0006f); P.cav = sstep(0, .13f, t) * (.65f + .35f * ed); P.e = fminf(t, 1 - t); P.keel = 0; return P;
}
static Pat pebble(v3 p, float dome) { float a, b, id; cell3(p, .82f, &a, &b, &id); Pat P = { 0, 1, id, 0, 0, 0 }; float e = b - a; P.e = e; P.h = powf(clampf(e * 1.7f, 0, 1), .45f) * dome + .18f * id; P.cav = sstep(.02f, .24f, e); return P; }
static inline Pat mixP(Pat a, Pat b, float t) { return (Pat){ mixf(a.h, b.h, t), mixf(a.cav, b.cav, t), t < .5f ? a.id : b.id, mixf(a.keel, b.keel, t), t < .5f ? a.t : b.t, mixf(a.e, b.e, t) }; }
typedef struct { float w[G_N]; float s, u, v, r, lu, lv, lr; int lg; v3 h; } Chart;
static void chart(v3 p, Chart *C) {
  Dist D; v3 q = V(p.x, p.y, fabsf(p.z)); bodyD(q, &D); float m = 9, t = 0; for (int i = 0; i < G_N; i++) m = fminf(m, D.g[i]); for (int i = 0; i < G_N; i++) { float k = i == G_HEAD ? .020f : .016f; C->w[i] = expf(-(D.g[i] - m) / k); t += C->w[i]; } for (int i = 0; i < G_N; i++) C->w[i] /= t;
  float s = clampf(-q.x, -.14f, SEND - .01f); C->s = s; C->r = prof(&P_rm, s); C->v = prof(&P_v, s); float T = prof(&P_nu, s), B = prof(&P_nd, s), W = prof(&P_nw, s); C->u = atan2f(q.z / W, q.y > 0 ? q.y / T : q.y / B) / 3.14159f;
  C->h = toH(q); C->lg = -1; float b = .02f; for (int g = G_FORE; g <= G_WING; g++) if (C->w[g] > b) { b = C->w[g]; C->lg = g; }
  if (C->lg > 0) { const Tube *L = C->lg == G_FORE ? &L_fore : C->lg == G_HIND ? &L_hind : &L_wing; const float *VV = C->lg == G_FORE ? V_fore : C->lg == G_HIND ? V_hind : V_wing; v3 c, d; float r, a = tubeAt(L, q, &c, &d, &r); int i = (int)a; if (i > L->n - 2) i = L->n - 2; C->lv = mixf(VV[i], VV[i + 1], a - i); C->lr = r; v3 ref = C->lg == G_WING ? V(0, 1, 0) : V(-.35f, .1f, 1), o = norm(mad(ref, d, -dot(ref, d))), x = cross(d, o), n = sub(q, c); C->lu = fabsf(atan2f(dot(n, x), dot(n, o))) / 3.14159f; }
}
static inline float gaus(float x, float s) { return expf(-x * x / (s * s)); }
// ความสูงผิว (หน่วยจริง) ที่จุด p + ข้อมูลลาย
static float height(v3 p, const Chart *C, Pat *O) {
  Pat P = { 0, 1, .5f, 0, 0, 0 }; float amp = 0, H = 0; Pat out = { 0, 0, 0, 0, 0, 0 }; float wt = 0;
  float wb = C->w[G_BODY], wh = C->w[G_HEAD], wl = C->lg > 0 ? C->w[C->lg] : 0, W = wb + wh + wl + 1e-6f;
  if (wb > .01f) { float u = C->u, X = powf(u, .92f) * NCB, bel = sstep(.725f, .745f, u + .010f * sinf(C->v * 1.257f)); Pat a = scales(X, C->v, 1 - .75f * sstep(.25f, .65f, u), 1 - .8f * sstep(.30f, .62f, u)); if (bel > 0) { Pat b = scute(u, C->v); a.cav *= 1 - .7f * gaus(bel - .5f, .3f); a = mixP(a, b, bel); } P = a; amp = 3.1416f * C->r / NCB * mixf(.34f, .26f, bel); float k = wb / W; H += k * P.h * amp; out.h += k * P.h; out.cav += k * P.cav; out.keel += k * P.keel; out.e += k * P.e; if (k > wt) { wt = k; out.id = P.id; out.t = P.t; } }
  if (wl > .01f) { float u = C->lu; int g = C->lg; float nc = g == G_HIND ? NCH : g == G_FORE ? NCF : NCW; Pat a = scales(u * nc, C->lv, .75f * (1 - sstep(.3f, .7f, u)), .9f * (1 - sstep(.3f, .6f, u))); Pat b = pebble(mul(p, 1.f / (C->lr * 3.1416f / nc * .62f)), .7f); P = mixP(a, b, sstep(.62f, .74f, u)); amp = 3.1416f * C->lr / nc * .30f; float k = wl / W; H += k * P.h * amp; out.h += k * P.h; out.cav += k * P.cav; out.keel += k * P.keel; out.e += k * P.e; if (k > wt) { wt = k; out.id = P.id; out.t = P.t; } }
  if (wh > .01f) { v3 h = C->h; float lipU = prof(&P_bot, clampf(h.x, .1f, .99f)), top = prof(&P_top, clampf(h.x, -.1f, .97f));
    float eye = len(sub(h, V(EYE.x, EYE.y, .125f))), sz = mixf(.0215f, .0125f, sstep(.13f, .05f, eye)); Pat a = pebble(V(h.x * HX / sz * .92f, h.y / sz, h.z * HZ / sz), .8f), a2 = pebble(V(h.x * HX / .034f * .9f, h.y / .034f, h.z * HZ / .034f), .9f); a = mixP(a, a2, sstep(.05f, -.03f, h.x) * .0f + sstep(.10f, .02f, fabsf(h.x - .13f)) * sstep(.10f, .02f, fabsf(h.y - .0f)));
    float tp = sstep(.050f, .030f, top - h.y) * sstep(.075f, .055f, h.z) * sstep(.80f, .70f, h.x); Pat b = scales(h.z / .040f, -h.x / .046f, .55f, .9f); a = mixP(a, b, tp);
    float ly = (h.y - lipU) / .034f, lb = sstep(1.18f, 1.02f, ly) * sstep(-.9f, -.6f, ly) * sstep(.16f, .22f, h.x) * sstep(.98f, .95f, h.x); if (lb > 0) { float x = h.x / .0385f + .12f * sinf(h.x * 40), fx = fractf(x), ex = fminf(fx, 1 - fx), ey = 1.05f - ly; Pat c = { 0, 1, hi3((int)floorf(x), 1, 1, 1), 0, 0, 0 }; float e = fminf(ex * 1.05f, ey); c.h = powf(clampf(e * 3.2f, 0, 1), .5f); c.cav = sstep(-.01f, .10f, e); a = mixP(a, c, lb); }
    P = a; amp = HS * mixf(sz * .30f, .012f, fmaxf(tp, lb)); float k = wh / W; H += k * P.h * amp; out.h += k * P.h; out.cav += k * P.cav; out.keel += k * P.keel; out.e += k * P.e; if (k > wt) { wt = k; out.id = P.id; out.t = P.t; } }
  H += .0009f * (fbm(mul(p, 210), 2) - .5f); if (O) *O = out; return H;
}
// เปลวไฟเรืองที่วิ่งจากหัวไปหาง: s ตามแนวตัว · u 0 สันหลัง → 1 ท้อง
static float flameF(float s, float u) {
  float w = fbm(V(s * 1.3f, u * 2.6f, 1.7f), 3) - .5f, w2 = fbm(V(s * 3.8f, u * 6.f, 8.1f), 3) - .5f, y = u * 2.75f + .22f * sinf(s * 4.4f + 5.f * w) + .85f * w + .22f * w2 - .34f, r = 1 - fabsf(2 * fractf(y) - 1), br = fbm(V(s * 2.0f + 3 * w, y * 1.3f, 4.4f), 3);
  float nk = sstep(1.15f, .55f, s), e = powf(sstep(.40f, .98f, r * (.46f + 1.08f * br)), 1.15f), env = mixf(1.f, .66f, sstep(1.6f, 2.8f, s)) * sstep(4.1f, 3.3f, s) * sstep(.75f, .60f, u) * mixf(sstep(.22f, .34f, u), sstep(.07f, .20f, u), nk) * sstep(-.10f, .06f, s); return clampf(e * env * 1.08f, 0, 1);
}
static _Thread_local int KJ = 0;      // 1 = กำลังทำผิวขากรรไกร
static float mouthK(v3 h) {      // ข้างในปากแค่ไหน 0..1
  float a = clampf(h.x, .1f, .95f), e = sstep(.10f, .17f, h.x) * sstep(.955f, .925f, h.x); if (KJ) { float w = prof(&P_jw, a) - .0125f, t = prof(&P_jt, a); return e * sstep(w + .004f, w - .003f, h.z) * sstep(t + .010f, t - .002f, h.y) * sstep(t - .066f, t - .056f, h.y); }
  float w = prof(&P_w, a) - .0145f, b = prof(&P_bot, a); return e * sstep(w + .004f, w - .003f, h.z) * sstep(b - .002f, b + .008f, h.y) * sstep(b + .072f, b + .060f, h.y);
}
static void skinAt(v3 p, v3 N, int m, Skin *S) {
  S->n = N; S->cav = 1; S->ro = .5f; S->em = V(0, 0, 0); S->h = 0; v3 q = V(p.x, p.y, fabsf(p.z));
  if (m == M_EYE) { v3 h = toH(q), d = norm(sub(h, EYE)), ax = norm(V(.30f, .02f, .95f)); float r = acosf(clampf(dot(d, ax), -1, 1)); v3 X = norm(cross(V(0, 1, 0), ax)), Y = cross(ax, X); float ex = dot(d, X), ey = dot(d, Y), sl = fabsf(ex) / .10f + fabsf(ey) / .62f; float iris = sstep(.86f, .74f, r); v3 c = mix3(V(1.f, .62f, .08f), V(.95f, .16f, .01f), sstep(.12f, .72f, r)); c = mul(c, .75f + .5f * vnoise(V(atan2f(ey, ex) * 9, r * 3, 1))); c = mix3(V(.10f, .02f, .01f), c, iris); c = mul(c, sstep(.85f, 1.1f, sl)); S->c = mul(c, .6f); S->em = mul(c, .9f); S->ro = .04f; return; }
  if (m == M_HORN) { float t = fbm(V(p.x * 60, p.y * 60, p.z * 60), 3); v3 h = toH(q); float f = 1; for (int i = 0; i < nHN; i++) { float r, u = tubeAt(&HN[i], h, 0, 0, &r); if (tubed(&HN[i], h, 1) < .02f) f = u / (HN[i].n - 1); } S->c = mix3(V(.030f, .018f, .016f), V(.50f, .33f, .17f), sstep(.25f, 1.f, f)); S->c = mul(S->c, .6f + .8f * t); S->ro = .38f; return; }
  if (m == M_CLAW) { S->c = V(.05f, .035f, .03f); S->ro = .25f; return; }
  if (m == M_TONGUE) { S->c = V(.42f, .07f, .06f); S->ro = .25f; return; }
  float mk = 0; if (p.x > .04f) { v3 h = toH(q); mk = mouthK(h); if (mk > .5f) { float r = sinf(h.x * 118.f + 9.f * h.z * h.z * 40.f), g = vnoise(mul(h, 60)), k = 0; if (!KJ) k = sstep(.075f, .02f, h.z); v3 n = N; n.x += -.38f * cosf(h.x * 118.f + 360.f * h.z * h.z) * k + .5f * (vnoise(mul(h, 90)) - .5f); n.z += .5f * (vnoise(add(mul(h, 90), V(7, 3, 1))) - .5f); S->n = norm(n); float ed = fabsf(h.z) / (KJ ? prof(&P_jw, clampf(h.x, .1f, .95f)) : prof(&P_w, clampf(h.x, .1f, .95f))); S->c = mul(mix3(V(.150f, .016f, .018f), V(.36f, .085f, .070f), sstep(.55f, .9f, ed)), .7f + .5f * g + .12f * r * k); S->ro = .24f; S->cav = .55f + .45f * sstep(.3f, .95f, ed); return; } }
  Chart C; chart(q, &C); Pat P; float H0 = height(q, &C, &P); const float e = .0009f; v3 a = norm(cross(fabsf(N.x) < .8f ? V(1, 0, 0) : V(0, 1, 0), N)), b = cross(N, a); v3 Nq = V(N.x, N.y, p.z < 0 ? -N.z : N.z); a = norm(cross(fabsf(Nq.x) < .8f ? V(1, 0, 0) : V(0, 1, 0), Nq)); b = cross(Nq, a);
  Chart C1; v3 p1 = mad(q, a, e), p2 = mad(q, b, e); chart(p1, &C1); float H1 = height(p1, &C1, 0); chart(p2, &C1); float H2 = height(p2, &C1, 0); float g1 = clampf((H1 - H0) / e, -1.6f, 1.6f), g2 = clampf((H2 - H0) / e, -1.6f, 1.6f); v3 n = norm(sub(sub(Nq, mul(a, g1)), mul(b, g2))); if (p.z < 0) n.z = -n.z; S->n = n; S->h = H0;
  // ---------- สี ----------
  float wh = C.w[G_HEAD], wl = C.lg > 0 ? C.w[C.lg] : 0, u = mixf(C.u, C.lu * .62f + .14f, wl); v3 h = C.h; float nz = fbm(mul(q, 7), 3), n2 = fbm(mul(q, 26), 2);
  if (wh > 0) { float lip = prof(&P_bot, clampf(h.x, .1f, .99f)), top = prof(&P_top, clampf(h.x, -.1f, .97f)), y = clampf((top - h.y) / (top - lip), 0, 1); u = mixf(u, .02f + .62f * y, wh); }
  float uu = clampf(u + (nz - .5f) * .26f, 0, 1); v3 c0 = V(.0210f, .0120f, .0140f), c1 = V(.105f, .0080f, .0080f), c2 = V(.390f, .040f, .0100f), c3 = V(.70f, .30f, .070f);
  v3 c = uu < .32f ? mix3(c0, c1, sstep(.14f, .32f, uu)) : mix3(c1, c2, sstep(.32f, .66f, uu)); float st = sstep(.50f, .72f, .5f + .5f * sinf(C.s * 21.f + 3.2f * nz + u * 3.f)) * sstep(.62f, .25f, u) * (1 - wh); c = mix3(c, mul(c, .30f), st * .75f);
  float bel = sstep(.725f, .745f, C.u) * C.w[G_BODY]; c = mix3(c, mix3(V(.36f, .12f, .030f), c3, sstep(.1f, .9f, P.t) * (.55f + .45f * P.id)), bel);
  c = mul(c, .62f + .76f * P.id); c = mix3(c, V(.62f, .22f, .05f), (1 - bel) * clampf(P.keel * .34f + .20f * sstep(.75f, 1.f, P.t) * (1 - wh), 0, .5f)); c = mul(c, .72f + .56f * n2);
  if (wh > 0) { float ey = len(V((h.x - EYE.x) * .62f, h.y - EYE.y, h.z - .13f)); c = mix3(c, mul(c0, .7f), wh * sstep(.062f, .030f, ey) * .85f); }
  { float F = C.w[G_BODY] * flameF(C.s, C.u); c = mix3(c, V(.80f, .15f, .016f), F * .75f); S->em = V(clampf(F * (1.15f - .8f * P.cav) + .20f * F, 0, 1), 0, 0); }      // em.x = เรืองไฟ 0..1
  c = mul(c, mixf(.20f, 1.f, P.cav)); S->c = c; S->cav = mixf(.35f, 1.f, P.cav); S->ro = mixf(.62f, .34f, P.cav * sstep(.3f, .9f, P.h)); S->ro = mixf(S->ro, .55f, bel);
}
