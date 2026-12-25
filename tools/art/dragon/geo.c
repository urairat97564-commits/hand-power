// รวมเรขาคณิตครึ่งขวา: ผิวตัว + กราม (แนบ SDF) + ชิ้นส่วน + รายการเกล็ด → ไฟล์กลาง
#include "scales.h"
#include "wing.h"
#include <omp.h>
typedef struct { float p[3], n[3], u, v; int reg, b[4]; float w[4], ao, fx; } GV;
typedef struct { float p[3], n[3], t[3], c[3], w, L, lift, h, id; int b[4]; float bw[4], ao, hot; } GS;
static void top4(Wt W, int *b, float *w) { for (int i = 0; i < 4; i++) { int m = -1; for (int k = 0; k < W.n; k++) if (m < 0 || W.w[k] > W.w[m]) m = k; if (m < 0 || W.w[m] <= 0) { b[i] = i ? b[0] : 0; w[i] = 0; continue; } b[i] = W.b[m]; w[i] = W.w[m]; W.w[m] = -1; } float s = w[0] + w[1] + w[2] + w[3]; for (int i = 0; i < 4; i++) w[i] /= s; }
static float allD(v3 p) { v3 q = V(p.x, p.y, fabsf(p.z)); float d = bodyD(q, NULL); if (q.x > -.1f) d = fminf(d, jawS(q)); return d; }
static float aoAt(v3 p, v3 n) { float s = 0, w = 1, t = 0; for (int i = 1; i <= 6; i++) { float e = .014f * i * i; s += w * clampf((e - allD(mad(p, n, e))) / e, 0, 1); t += w; w *= .80f; } return clampf(1 - 1.25f * s / t, 0, 1); }
static v3 gradF(float (*F)(v3), v3 p, float e) { return norm(V(F(V(p.x + e, p.y, p.z)) - F(V(p.x - e, p.y, p.z)), F(V(p.x, p.y + e, p.z)) - F(V(p.x, p.y - e, p.z)), F(V(p.x, p.y, p.z + e)) - F(V(p.x, p.y, p.z - e)))); }
static float surfA(v3 p) { return bodyD(V(p.x, p.y, fabsf(p.z)), NULL); }
static GV *G; static int nG, *T, nT;
static void addMesh(const char *fn, int jw) {
  FILE *f = fopen(fn, "rb"); int nv, nt; if (!f || fread(&nv, 4, 1, f) != 1 || fread(&nt, 4, 1, f) != 1) { fprintf(stderr, "no %s\n", fn); exit(1); } float *P = malloc(nv * 12); int *F = malloc(nt * 12); if (fread(P, 12, nv, f) != (size_t)nv || fread(F, 12, nt, f) != (size_t)nt) exit(1); fclose(f);
  G = realloc(G, (nG + nv) * sizeof(GV)); T = realloc(T, (nT + nt) * 12); float (*S)(v3) = jw ? jawS : surfA; double mx = 0;
#pragma omp parallel for schedule(dynamic, 64) reduction(max : mx)
  for (int i = 0; i < nv; i++) { v3 p = V(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]), p0 = p; int mid = p.z == 0; for (int k = 0; k < 12; k++) { float d = S(p); if (fabsf(d) < 2e-5f) break; v3 g = gradF(S, p, .002f); p = mad(p, g, -d * .8f); if (mid) p.z = 0; } float mv = len(sub(p, p0)); if (mv > .02f) p = p0; if (mv > mx) mx = mv; v3 n = gradF(S, p, jw ? .004f : p.x > .02f ? .0045f : .008f); if (mid) { n.z = 0; n = norm(n); } GV *g = &G[nG + i]; g->p[0] = p.x; g->p[1] = p.y; g->p[2] = p.z; g->n[0] = n.x; g->n[1] = n.y; g->n[2] = n.z; g->u = g->v = 0; g->reg = R_SKIN; top4(jw ? one(B_JAW) : weightAt(p), g->b, g->w); g->ao = aoAt(p, n); g->fx = jw ? -1 : 0; }
  // หน้าสามเหลี่ยมหันออกให้ตรงกับแนวตั้งฉาก
  int fl = 0; for (int i = 0; i < nt; i++) { int a = F[i * 3] + nG, b = F[i * 3 + 1] + nG, c = F[i * 3 + 2] + nG; v3 A = V(G[a].p[0], G[a].p[1], G[a].p[2]), B = V(G[b].p[0], G[b].p[1], G[b].p[2]), C = V(G[c].p[0], G[c].p[1], G[c].p[2]), n = cross(sub(B, A), sub(C, A)), m = V(G[a].n[0] + G[b].n[0] + G[c].n[0], G[a].n[1] + G[b].n[1] + G[c].n[1], G[a].n[2] + G[b].n[2] + G[c].n[2]); if (dot(n, m) < 0) { int t = b; b = c; c = t; fl++; } T[(nT + i) * 3] = a; T[(nT + i) * 3 + 1] = b; T[(nT + i) * 3 + 2] = c; }
  printf("%s v %d t %d moved %.4f flip %d\n", fn, nv, nt, mx, fl); nG += nv; nT += nt; free(P); free(F);
}
typedef struct { float p[3], d[3], len, wid, seed, k; int b[4]; float bw[4]; } GF; static GF FL[200]; static int nFL = 0;
static void flame(v3 p, v3 d, float len, float wid, float k, Wt W) { if (nFL >= 200) return; GF *g = &FL[nFL]; d = norm(d); memcpy(g->p, &p, 12); memcpy(g->d, &d, 12); g->len = len; g->wid = wid; g->seed = hash1(nFL * 3.7f + 1); g->k = k; top4(W, g->b, g->bw); nFL++; }
static void flames(int lo) {      // เปลวไฟแผงคอ: สันคอ หลัง หลังแก้ม ปลายหาง ข้อปีก (ฝั่งขวา + กลางตัว อีกฝั่งกลับด้านตอนโหลด)
  int i = 0; for (float s = .04f; s < 2.45f; s += lo ? .150f : .078f, i++) { float nk = sstep(1.75f, .40f, s), h = hash1(i * 2.7f), side = (i % 3) * .060f; v3 q, n; if (!onBody(s, side, &q, &n)) continue; if (i % 3 == 0) q.z = 0; flame(mad(q, n, .012f), V(-1, .66f + .30f * h, (i % 3) * .10f), mixf(.30f, .74f, nk) * (.75f + .5f * h), mixf(.062f, .128f, nk) * (.8f + .4f * h), i % 3 == 0 ? 0 : 1, weightAt(q)); }
  for (int k = 0; k < (lo ? 3 : 6); k++) { float u = .20f + .085f * k * (lo ? 2 : 1), h = hash1(k * 5.1f + 9); v3 q, n; if (!onBody(.03f + .05f * (k & 1), u, &q, &n)) continue; flame(mad(q, n, .014f), V(-1, .30f - .55f * u, .34f), .42f * (.8f + .5f * h), .080f * (.8f + .4f * h), 1, weightAt(q)); }
  for (int k = 0; k < (lo ? 3 : 7); k++) { float s = .24f + .15f * k * (lo ? 2 : 1), u = .28f + .08f * hash1(k * 3.3f), h = hash1(k * 7.7f + 2); v3 q, n; if (!onBody(s, u, &q, &n)) continue; flame(mad(q, n, .014f), V(-1, .10f, .42f), .31f * (.8f + .5f * h), .066f, 1, weightAt(q)); }
  Wt T = { { 0 }, { 0 }, 0 }; wSpine(&T, 4.40f, 1); for (int k = 0; k < (lo ? 2 : 4); k++) flame(V(-4.50f - .10f * k, .008f, k ? .06f : 0), V(-1, .10f, .25f * k), .40f, .080f, k ? 1 : 0, T);
  { Wt W = { { W_HUM, W_FORE }, { .5f, .5f }, 2 }; flame(add(J_wing[1], V(-.08f, .06f, 0)), V(-1, .35f, .05f), .30f, .062f, 1, W); flame(add(J_wing[2], V(.02f, .06f, 0)), V(-.6f, .7f, .1f), .30f, .062f, 1, one(W_FIN)); } if (!lo) for (int f = 0; f < 5; f++) { Wt W = { { 0 }, { 0 }, 0 }; wFinger(&W, f, .97f, 1); v3 d = norm(sub(J_tip[f], J_mid[f])); flame(fPt(f, .97f), d, .24f, .048f, 1, W); }
}
int main(int c, char **a) {
  int lo = atoi(a[1]); initShape(); initSkin(); initWing(); G = 0; T = 0; addMesh(a[2], 0); addMesh(a[3], 1); buildParts(lo); buildScales(lo);
  G = realloc(G, (nG + nVX) * sizeof(GV)); T = realloc(T, (nT + nIX / 3) * 12);
#pragma omp parallel for schedule(dynamic, 64)
  for (int i = 0; i < nVX; i++) { Vx *q = &VX[i]; GV *g = &G[nG + i]; g->p[0] = q->p.x; g->p[1] = q->p.y; g->p[2] = q->p.z; g->n[0] = q->n.x; g->n[1] = q->n.y; g->n[2] = q->n.z; g->u = q->u; g->v = q->v; g->reg = q->r; top4(q->w, g->b, g->w); int m = memF(q->r) >= 0, w2 = m || q->r == R_FRILL; g->ao = w2 ? fminf(aoAt(q->p, q->n), aoAt(q->p, mul(q->n, -1))) : aoAt(q->p, q->n); if (w2) g->ao = .5f + .5f * g->ao; g->fx = m ? q->fx : 0; }
  int fl = 0; for (int i = 0; i < nIX; i += 3) { int x = IX[i], y = IX[i + 1], z = IX[i + 2]; v3 n = cross(sub(VX[y].p, VX[x].p), sub(VX[z].p, VX[x].p)), m = add(add(VX[x].n, VX[y].n), VX[z].n); if (dot(n, m) < 0) { int t = y; y = z; z = t; fl++; } T[(nT + i / 3) * 3] = x + nG; T[(nT + i / 3) * 3 + 1] = y + nG; T[(nT + i / 3) * 3 + 2] = z + nG; } nG += nVX; nT += nIX / 3;
  GS *S = calloc(nSC, sizeof(GS));
#pragma omp parallel for schedule(dynamic, 16)
  for (int i = 0; i < nSC; i++) { Sc *q = &SC[i]; GS *g = &S[i]; memcpy(g->p, &q->p, 12); memcpy(g->n, &q->n, 12); memcpy(g->t, &q->t, 12); memcpy(g->c, &q->c, 12); g->w = q->w; g->L = q->L; g->lift = q->lift; g->h = q->h; g->id = edgeGold(q); g->hot = q->hot; top4(q->W, g->b, g->bw); g->ao = aoAt(q->p, q->n); }
  FILE *f = fopen(a[4], "wb"); int H[4] = { nG, nT, nSC, (int)sizeof(GV) }; fwrite(H, 4, 4, f); fwrite(G, sizeof(GV), nG, f); fwrite(T, 12, nT, f); fwrite(S, sizeof(GS), nSC, f);
  // ข้อมูลกระดูกท่าพัก
  flames(lo); int nb = B_SIDE + NSIDE; fwrite(&nb, 4, 1, f); int q2[2] = { nFL, (int)sizeof(GF) }; fwrite(q2, 4, 2, f); fwrite(FL, sizeof(GF), nFL, f); fclose(f);
  if (!lo) { FILE *j = fopen("../m/rest.json", "w"); fprintf(j, "{\"bs\":["); for (int i = 0; i < NS; i++) fprintf(j, "%s%g", i ? "," : "", BS[i]); fprintf(j, "]");
#define JV(nm, A, n) fprintf(j, ",\"" nm "\":["); for (int i = 0; i < n; i++) fprintf(j, "%s[%g,%g,%g]", i ? "," : "", (A)[i].x, (A)[i].y, (A)[i].z); fprintf(j, "]")
    JV("fore", J_fore, 4); JV("hind", J_hind, 4); JV("wing", J_wing, 3); JV("mid", J_mid, 5); JV("tip", J_tip, 5); JV("fk", FK, 2); JV("ff", FF, 2); fprintf(j, ",\"ftl\":[%g,%g],\"bf\":[%g,%g,%g],\"hinge\":[%g,%g],\"eye\":[%g,%g,%g],\"HS\":%g,\"HY\":%g,\"HX\":%g,\"HZ\":%g}", FTL[0], FTL[1], J_bf.x, J_bf.y, J_bf.z, HINGE.x, HINGE.y, EYE.x, EYE.y, EYE.z, HS, HY, HX, HZ); fclose(j); } printf("lo %d: verts %d tris %d scales %d flip %d GV %d GS %d\n", lo, nG, nT, nSC, fl, (int)sizeof(GV), (int)sizeof(GS)); return 0;
}
