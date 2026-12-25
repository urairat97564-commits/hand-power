// ================= มังกรเพลิง: โมเดลปั้นล่วงหน้า (tools/art/dragon) ผิวผืนเดียว + เกล็ด 3 มิติทีละแผ่น ขยับด้วยกระดูก 90 ชิ้น =================
// ไฟล์: dragon_h.* (คอม) dragon_l.* (มือถือ ระดับลื่น) · ยังโหลดไม่เสร็จหรือโหลดไม่ได้ = ใช้มังกรชุดเดิม (SPI.fire.body3)
const DRG = R3.ok ? (() => {
  const gl = R3.gl, NB = 90, STR = 28; let key = '', gen = 0, D = null, G = null, P = null, PS = null, PC = null, PM = null, PJ = null, t0 = 0, bad = false, rdy = false, warm = 0; const J = [], Q = [], JT = [], U_ = new Float32Array(NB * 12);
  const VH = `#version 300 es
precision highp float; layout(std140) uniform Bn { vec4 B[270]; };
layout(location=0) in vec4 aP; layout(location=1) in vec4 aN; layout(location=2) in vec2 aT; layout(location=3) in uvec4 aB; layout(location=4) in vec4 aW; layout(location=5) in vec4 aC;
uniform vec4 uBw; vec4 X, Y, Z; float mt, bl;      // uBw = พังผืด: พอง แรงพลิ้ว จังหวะ
vec3 skin(){ float q = floor(aP.w*32767.0 + 0.5); mt = floor(q/256.0); bl = q/256.0 - mt; vec3 p = aP.xyz*5.4; if (mt == 2.0) p += aN.xyz*bl*(uBw.x + uBw.y*sin(p.x*3.4 + p.z*2.1 + uBw.z));
  ivec4 i = ivec4(aB)*3; X = B[i.x]*aW.x + B[i.y]*aW.y + B[i.z]*aW.z + B[i.w]*aW.w; Y = B[i.x+1]*aW.x + B[i.y+1]*aW.y + B[i.z+1]*aW.z + B[i.w+1]*aW.w; Z = B[i.x+2]*aW.x + B[i.y+2]*aW.y + B[i.z+2]*aW.z + B[i.w+2]*aW.w;
  vec4 h = vec4(p, 1.0); return vec3(dot(X, h), dot(Y, h), dot(Z, h)); }
`;
  const VS = VH + `uniform mat3 uV; uniform vec4 uProj; uniform vec2 uDep; out vec3 vW, vN, vR, vK; out vec2 vT; out vec4 vC;
void main(){ vW = skin(); vN = vec3(dot(X.xyz, aN.xyz), dot(Y.xyz, aN.xyz), dot(Z.xyz, aN.xyz)); vR = aP.xyz*5.4; vK = vec3(aN.w, bl, mt); vT = aT; vC = aC;
  vec3 v_ = uV*vW; gl_Position = vec4(v_.x*uProj.x + uProj.z*v_.z, -v_.y*uProj.y - uProj.w*v_.z, v_.z*uDep.x + uDep.y, v_.z); }`;
  const VSH = VH + 'uniform vec4 uSm[3]; void main(){ vec4 s = vec4(skin(), 1.0); gl_Position = vec4(dot(uSm[0], s)*2.0 - 1.0, dot(uSm[1], s)*2.0 - 1.0, clamp(dot(uSm[2], s)*2.0 - 1.0, -1.0, 1.0), 1.0); }';
  // แสงคิดแบบเชิงเส้นแล้วค่อยปรับโทน (เหมือนภาพตัวอย่างตอนปั้น) · uHt = ไฟวิ่งใต้เกล็ด: ตำแหน่ง แรง ไฟในตัว ปาก · uFx = สลายเป็นเถ้า, แสงขอบไฟ, ตา, เงาบนตัวเอง
  const FS = `#version 300 es
precision highp float; precision highp sampler2DShadow;
in vec3 vW, vN, vR, vK; in vec2 vT; in vec4 vC; out vec4 o;
uniform sampler2D uTA, uTB; uniform sampler2DShadow uSw, uSc; uniform vec4 uSm[3], uSn[3]; uniform vec2 uSq; uniform vec3 uL, uAmb, uKc; uniform float uEv, uRf, uTm; uniform int uNL; uniform vec4 uLP[4]; uniform vec3 uLC[4]; uniform vec4 uHt, uFx, uBw;
float h3(vec3 p){ p = fract(p*vec3(0.1031, 0.1130, 0.1370)); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y)*p.z); }
float vn(vec3 p){ vec3 i = floor(p), f = p - i; f = f*f*(3.0 - 2.0*f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
vec3 ramp(float e){ return e < 0.5 ? mix(vec3(0.62, 0.040, 0.004), vec3(1.9, 0.42, 0.035), e*2.0) : mix(vec3(1.9, 0.42, 0.035), vec3(3.0, 1.65, 0.42), e*2.0 - 1.0); }
vec3 lin(vec3 c){ return c*c*(0.35 + 0.65*c); }
void main(){
  float nf = smoothstep(0.14, 0.34, 1.0/gl_FragCoord.w); if (nf < 0.999 && nf < fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233)))*43758.5453)) discard;
  vec3 em = vec3(0.0), V = normalize(-vW), N = normalize(vN), d1 = dFdx(vW), d2 = dFdy(vW); vec2 t1 = dFdx(vT), t2 = dFdy(vT); vec4 A = texture(uTA, vT), T = texture(uTB, vT); float m = floor(vK.z + 0.5), ao = vK.x, cav = T.z, e = A.a;
  if (uFx.x > 0.001) { float n = 0.62*vn(vR*4.5) + 0.38*vn(vR*13.0), k = uFx.x*1.15 - 0.08; if (n < k) discard; em += vec3(3.2, 0.95, 0.14)*smoothstep(k + 0.10, k, n); }
  // แนวตั้งฉากละเอียดจากภาพ (แกนลายหาจากจอ ใช้ได้ทั้งสองซีก)
  bool web = m == 2.0 || m == 9.0; float sg = 1.0; if (dot(N, V) < 0.0) { if (web) { N = -N; sg = -1.0; } else if (m == 5.0) { N = -N; ao *= 0.35; sg = 0.0; } }
  vec3 c1 = cross(d2, N), c2 = cross(N, d1); float dt = dot(d1, c1); vec3 tu = c1*t1.x + c2*t2.x, tv = c1*t1.y + c2*t2.y; float im = inversesqrt(max(max(dot(tu, tu), dot(tv, tv)), 1e-24))*sign(dt); vec2 ab = (T.xy*255.0/127.0 - 1.0)*sg; ab *= 1.0/max(1.0, length(ab)*1.02);
  vec3 n = normalize(tu*(im*ab.x) + tv*(im*ab.y) + N*sqrt(max(1.0 - dot(ab, ab), 0.02))); float nv = dot(n, V); if (nv < 0.04) n = normalize(n + V*(0.04 - nv)); nv = max(dot(n, V), 0.04);
  // ผิว
  vec3 c = A.rgb*A.rgb; float ro = 0.42, tr = 0.0;
  if (m == 5.0) { float g = vC.a, h = vK.y, rt = 1.0 - smoothstep(0.26, 0.62, cav); c = vC.rgb*vC.rgb*c.r*1.75; float w = e; c = mix(c, mix(vec3(0.92, 0.165, 0.015), vec3(1.0, 0.50, 0.080), h), min(w*g*1.25, 0.88)); c = mix(c, vec3(0.16, 0.145, 0.155), min(w*(1.0 - g)*0.60, 0.8)); em += vec3(1.5, 0.26, 0.02)*(rt*(0.10 + 0.30*uHt.z) + w*g*0.13) + vec3(1.9, 0.52, 0.06)*h*h*(0.14 + 0.42*w)*(0.7 + 0.8*uHt.z); ro = 0.36; }
  else if (m == 2.0) { float g = smoothstep(0.0, 0.30, e)*(0.35 + 0.65*e); em += ramp(e)*g*(0.52 + 0.55*uHt.z); tr = 0.85; ro = 0.62; }
  else if (m == 9.0) { em += ramp(e)*e*(0.6 + 0.6*uHt.z); tr = 0.6; ro = 0.5; }
  else if (m == 3.0) { em += vec3(3.0, 1.10, 0.10)*e*(0.75 + uFx.z); ro = 0.07; }
  else { em += vec3(1.9, 0.42, 0.045)*e*(0.62 + 0.55*uHt.z); if (m == 1.0) ro = 0.30; else if (m == 7.0) ro = 0.24; else if (m == 4.0) { ro = 0.16; c = mix(c, vec3(0.36, 0.040, 0.030), 0.62)*0.80; } else if (m == 6.0) ro = 0.40; }
  if (m == 0.0) { vec3 r1 = dFdx(vR)*300.0, r2 = dFdy(vR)*300.0, w1 = d1*300.0, w2 = d2*300.0; float a1 = dot(r1, r1), a2 = dot(r1, r2), a3 = dot(r2, r2), st = smoothstep(1.55, 3.0, (a3*dot(w1, w1) - 2.0*a2*dot(w1, w2) + a1*dot(w2, w2))/(max(a1*a3 - a2*a2, 1e-12)*2.0*uBw.w)); c = mix(c, vec3(0.120, 0.021, 0.010) + 0.10*c, st); ao *= 1.0 - 0.35*st; ro = mix(ro, 0.75, st); }      // หนังที่ยืดตรงรักแร้: เป็นหนังแดงคล้ำด้านๆ ไม่ใช่เกล็ดเงาถูกดึงยาว
  // ไฟวิ่งขึ้นตามคอก่อนพ่น: ลอดออกมาตามร่องเกล็ดด้านท้อง
  if (uHt.y > 0.01 && m < 7.5 && m != 2.0 && m != 3.0) { float b = (vR.x - uHt.x)/0.34, q = uHt.y*exp(-b*b)*smoothstep(0.16, -0.10, vR.y)*step(-1.75, vR.x); q = max(q, uHt.y*0.75*smoothstep(-0.95, -0.15, vR.x - 0.1)*smoothstep(0.05, -0.12, vR.y)*step(vR.x, 0.02)); em += vec3(2.6, 0.62, 0.06)*q*(0.10 + 1.5*(1.0 - smoothstep(0.22, 0.86, cav))); }
  if (m == 4.0 || (vR.x > 0.02 && m == 7.0)) em += vec3(2.6, 0.72, 0.10)*uHt.w*(m == 4.0 ? 0.03 + 0.95*exp(-max(vR.x - 0.02, 0.0)*7.5) : 0.10)*(0.45 + 0.55*cav);
  // แสง
  float SD = 1.0; if (uSq.x > 0.5) { vec4 q = vec4(vW, 1.0); vec3 h = vec3(dot(uSm[0], q), dot(uSm[1], q), dot(uSm[2], q) - 0.0006); if (all(lessThan(abs(h.xy - 0.5), vec2(0.495)))) SD = mix(1.0, 0.5*(texture(uSw, h) + texture(uSw, h + vec3(0.0005, 0.0004, 0.0))), uSq.y); }
  if (uFx.w > 0.5) { vec4 q = vec4(vW + N*0.07, 1.0); vec3 h = vec3(dot(uSn[0], q), dot(uSn[1], q), dot(uSn[2], q) - 0.0022); if (all(lessThan(abs(h.xy - 0.5), vec2(0.495)))) SD *= 0.25 + 0.75*0.25*(texture(uSc, h + vec3(0.0007, 0.0003, 0.0)) + texture(uSc, h + vec3(-0.0003, 0.0007, 0.0)) + texture(uSc, h - vec3(0.0007, 0.0003, 0.0)) + texture(uSc, h - vec3(-0.0003, 0.0007, 0.0))); }
  vec3 K = vec3(2.15, 1.98, 1.78)*lin(uKc)*SD, M = lin(uAmb)*vec3(1.35, 1.18, 1.02); float nl = max(dot(n, uL), 0.0), up = 0.5 - 0.5*n.y, oc = ao*mix(0.30, 1.0, cav); vec3 am = mix(M*vec3(0.62, 0.40, 0.36), M, up);
  vec3 D = am*oc + K*nl*mix(1.0, oc, 0.45), S = vec3(0.0); float ex = mix(120.0, 9.0, ro), sn = (ex + 8.0)/60.0; { vec3 H = normalize(uL + V); S += K*pow(max(dot(n, H), 0.0), ex)*sn*0.15*nl; }
  { vec3 L2 = normalize(vec3(-uL.x, 0.35, -uL.z)); float l = max(dot(n, L2), 0.0); D += vec3(1.05, 0.44, 0.20)*l*uFx.y*mix(1.0, oc, 0.6); S += vec3(1.05, 0.46, 0.22)*uFx.y*pow(max(dot(n, normalize(L2 + V)), 0.0), ex)*sn*0.12*l; }
  if (tr > 0.0) { float bk = max(dot(-n, uL), 0.0); D += K*vec3(1.0, 0.42, 0.20)*bk*tr; }
  for (int i = 0; i < 4; i++) { if (i >= uNL) break; vec3 q = uLP[i].xyz - vW; float d = length(q), at = 1.0/(1.0 + d*d/(uLP[i].w*uLP[i].w)); q /= d; vec3 C = uLC[i]*(0.45 + 0.55*uLC[i]/max(max(uLC[i].x, uLC[i].y), max(uLC[i].z, 1e-3)))*at*1.35; float l = dot(n, q); D += C*(max(l, 0.0) + tr*0.5*max(-l, 0.0))*mix(1.0, oc, 0.5); vec3 H = normalize(q + V); S += C*pow(max(dot(n, H), 0.0), ex)*sn*0.12*max(l, 0.0); }
  float fr = 1.0 - nv; fr *= fr; fr *= fr; vec3 R = reflect(-V, n), E = mix(vec3(0.10, 0.05, 0.035), vec3(0.50, 0.55, 0.64)*(0.35 + 0.65*uEv), smoothstep(-0.35, 0.75, -R.y));
  vec3 C = c*D + E*(0.18 + M*1.6)*(0.05 + 0.5*fr)*oc*(1.0 - 0.75*ro)*uRf + S*oc*(0.4 + 0.6*uRf) + em; C += vec3(1.0, 0.42, 0.16)*uFx.y*fr*0.55*(0.4 + 0.6*max(n.y, 0.0))*ao;
  vec3 q = C*(1.0 + 0.16*C)/(1.0 + 0.85*C)*1.18; o = vec4(pow(q, vec3(0.4545)) + max(em - 0.9, 0.0)*0.28, 1.0); }`;
  // เปลวไฟแผงคอ (เส้นเปลวพลิ้วจากสันคอ แก้ม หลัง ปลายหาง) และลำไฟที่พ่นจากปาก: ใช้หน้าตาเปลวชุดเดียวกัน · vF = ขวาง ยาว เมล็ดสุ่ม ทึบ · vH = ร้อนขาว
  const FF = `#version 300 es
precision highp float; in vec4 vF; in vec3 vH; in vec3 vW, vN; out vec4 o; uniform sampler2D uR; uniform float uTm; uniform vec4 uJp;
vec3 fr(float I){ vec3 c = mix(vec3(0.46, 0.022, 0.004), vec3(1.12, 0.21, 0.016), smoothstep(0.10, 0.50, I)); c = mix(c, vec3(1.45, 0.62, 0.10), smoothstep(0.50, 0.95, I)); return mix(c, vec3(1.75, 1.34, 0.66), smoothstep(0.98, 1.55, I)); }
void main(){ float v = vF.y, s = vF.z, I, k;
#ifdef JET
  vec3 V = normalize(-vW), N = normalize(vN); float d = dot(N, V), e = abs(d), L = vH.y, T = uTm*3.1; float n0 = texture(uR, vec2(vF.x*2.0 + s, v*L*0.16 - T*0.30)).b - 0.5, n1 = texture(uR, vec2(vF.x*3.0 + n0*0.30 + s*1.7, v*L*0.30 - T*0.52)).b, n2 = texture(uR, vec2(vF.x*6.0 - n0*0.55 + s, v*L*0.72 - T*0.98)).b, f = n1*0.62 + n2*0.38 - 0.49;
  float b = 1.0 - v; I = e*1.02 - 0.24 + f*(2.0 + 4.2*v) + 0.46*b*b - 0.62*smoothstep(0.60, 1.0, v); k = smoothstep(0.06, 0.36, I)*(1.0 - smoothstep(uJp.y - 0.16, uJp.y, v + f*0.5))*smoothstep(0.0, 0.03, v); I = I*(1.18 - 0.62*v) + vH.x*(0.30 + 0.55*b*b); if (d < 0.0) k *= 0.5;
#else
  float e = 1.0 - abs(vF.x), n = texture(uR, vec2(s*7.3 + vF.x*0.13, v*0.30 - uTm*(0.55 + 0.2*s))).b - 0.5; I = e*1.45 + n*(1.5 + 2.4*v) - 0.14 - 0.80*v*v; k = smoothstep(0.16, 0.44, I)*(1.0 - 0.35*v)*(0.16 + 0.84*smoothstep(0.02, 0.36, v)); I = I*(1.02 - 0.44*v) + vH.x;
#endif
  k *= vF.w*smoothstep(0.5, 1.7, 1.0/gl_FragCoord.w); if (k < 0.004) discard; o = vec4(fr(I)*k, k*(0.80 - 0.34*smoothstep(0.75, 1.5, I))); }`;
  const VM = `#version 300 es
precision highp float; layout(std140) uniform Bn { vec4 B[270]; }; layout(location=0) in vec4 aA; layout(location=1) in vec4 aD; layout(location=2) in float aS; layout(location=3) in uvec4 aB; layout(location=4) in vec4 aW;
uniform mat3 uV; uniform vec4 uProj, uWi, uJp; uniform vec2 uDep; uniform float uTm; out vec4 vF; out vec3 vH, vW, vN; vec3 p0, d0, sd, wi; float L;
vec3 cv(float v){ float t = uTm, a = aS*6.2832, q = v*v; return p0 + d0*(L*v*(1.0 - 0.25*v)) + wi*(L*q) + sd*(L*(0.20*sin(v*4.6 - t*6.3 + a) + 0.09*sin(v*9.5 - t*10.7 + a*2.3))*v) + cross(d0, sd)*(L*0.12*sin(v*5.0 - t*5.1 + a*1.7)*v); }
void main(){ float v = float(gl_VertexID >> 1)/9.0, u = float(gl_VertexID & 1)*2.0 - 1.0; ivec4 i = ivec4(aB)*3; vec4 X = B[i.x]*aW.x + B[i.y]*aW.y + B[i.z]*aW.z + B[i.w]*aW.w, Y = B[i.x+1]*aW.x + B[i.y+1]*aW.y + B[i.z+1]*aW.z + B[i.w+1]*aW.w, Z = B[i.x+2]*aW.x + B[i.y+2]*aW.y + B[i.z+2]*aW.z + B[i.w+2]*aW.w;
  vec4 h = vec4(aA.xyz, 1.0); p0 = vec3(dot(X, h), dot(Y, h), dot(Z, h)); d0 = vec3(dot(X.xyz, aD.xyz), dot(Y.xyz, aD.xyz), dot(Z.xyz, aD.xyz)); float sc = max(length(d0), 1e-5); d0 /= sc; wi = uWi.xyz; L = aA.w*sc*uJp.x*(0.86 + 0.22*sin(uTm*(5.0 + 3.0*aS) + aS*40.0)); sd = normalize(cross(d0, p0) + vec3(1e-5, 0.0, 0.0));
  vec3 c = cv(v), t = cv(v + 0.03) - c, s = normalize(cross(t, c) + vec3(0.0, 1e-6, 0.0)); float w = pow(1.0 - v, 0.75)*(0.42 + 1.75*v)*aD.w*sc*uJp.y; vW = c + s*(u*w); vN = s; vF = vec4(u, v, aS, uJp.z); vH = vec3(uJp.w, 0.0, 0.0);
  vec3 v_ = uV*vW; gl_Position = vec4(v_.x*uProj.x + uProj.z*v_.z, -v_.y*uProj.y - uProj.w*v_.z, v_.z*uDep.x + uDep.y, v_.z); }`;
  // ลำไฟ: ท่อบานตามเส้นโค้ง 3 จุด (uJa uJb uJc · w = รัศมีโคน รัศมีปลาย เมล็ด) uJr = แกนอ้างอิง · uJp = ทึบ หัวลำไปถึงไหน ร้อน ชั้น
  const VJ = `#version 300 es
precision highp float; uniform mat3 uV; uniform vec4 uProj, uJa, uJb, uJc, uJr, uJp; uniform vec2 uDep; uniform float uTm; out vec4 vF; out vec3 vH, vW, vN;
void main(){ float v = (float(gl_InstanceID) + float(gl_VertexID & 1))/18.0, u = float(gl_VertexID >> 1)/20.0, a = u*6.2831853, b = 1.0 - v, t = uTm; vec3 c = uJa.xyz*(b*b) + uJb.xyz*(2.0*b*v) + uJc.xyz*(v*v), d = normalize((uJb.xyz - uJa.xyz)*b + (uJc.xyz - uJb.xyz)*v), x = normalize(uJr.xyz - d*dot(uJr.xyz, d)), y = cross(d, x);
  float r = mix(uJa.w, uJb.w, pow(v, 0.78))*(1.0 + v*(0.20*sin(a*2.0 + v*9.0 - t*17.0 + uJc.w*9.0) + 0.13*sin(a*3.0 - v*15.0 + t*23.0) + 0.10*sin(v*21.0 - t*31.0))); vec3 n = x*cos(a) + y*sin(a); vW = c + n*r + (x*sin(v*7.0 - t*13.0) + y*sin(v*6.0 - t*11.0 + 2.0))*(0.05*v*uJb.w*2.0); vN = n - d*(uJb.w - uJa.w)*0.5; vF = vec4(u, v, uJc.w, uJp.x); vH = vec3(uJp.z, uJr.w, uJp.w);
  vec3 v_ = uV*vW; gl_Position = vec4(v_.x*uProj.x + uProj.z*v_.z, -v_.y*uProj.y - uProj.w*v_.z, v_.z*uDep.x + uDep.y, v_.z); }`;
  const set = () => (PHONE ? GFX.lv >= 3 : GFX.lv >= 1) ? 'h' : 'l', nx = () => set() === 'l' ? 0 : GFX.lv >= 2 && !PHONE ? 5 : 3, want = () => set() + nx();
  const run = (b, n) => new Promise((ok, no) => { try { const u = URL.createObjectURL(new Blob(['onmessage = e => { try { const r = (' + DRG_BUILD + ')(...e.data); postMessage(r, [r.v.buffer, r.i.buffer]); } catch (x) { postMessage({ err: String(x) }); } };'], { type: 'text/javascript' })), w = new Worker(u); w.onmessage = e => { w.terminate(); URL.revokeObjectURL(u); e.data.err ? no(new Error(e.data.err)) : ok(e.data); }; w.onerror = e => { w.terminate(); no(new Error(e.message || 'worker')); }; w.postMessage([b, n]); } catch (e) { no(e); } }).catch(() => DRG_BUILD(b, n));
  // โหลดในเบื้องหลัง: ข้อมูลรูปทรง → ตัวช่วยแตกจุด → ส่งขึ้นการ์ดจอเฟรมละชิ้น
  async function load() {
    const k = want(); if (k === key) return; key = k; const g = ++gen, x = k[0]; try { const fs = ['bin', 'c.webp', 'x.webp', 'y.webp', 'e.webp', 'k.webp'].map(e => R3.art('dragon_' + x + (e === 'bin' ? '.bin' : e))), bl = await Promise.all(fs); if (g !== gen) return; if (bl.some(b => !b)) throw new Error('missing'); const d = await run(await bl[0].arrayBuffer(), +k.slice(1)); if (g !== gen) return; D = { ...d, im: bl.slice(1), R: x === 'h' ? 2048 : 1024 }; up(); } catch (e) { console.warn('dragon', String(e)); }
  }
  const free = g => { if (!g) return; for (const b of [g.vb, g.ib, g.fb]) gl.deleteBuffer(b); gl.deleteVertexArray(g.va); gl.deleteVertexArray(g.fa); gl.deleteVertexArray(g.ev); for (const t of g.T) gl.deleteTexture(t); };
  function up() {      // งานส่งขึ้นการ์ดจอ (ทำทีละขั้นต่อเฟรม) · ของเก่าใช้ไปก่อนจนของใหม่พร้อม
    const d = D, g = { T: [], n0: d.n0, n1: d.n1, rest: d.rest, F: d.F }, k = gen, MB = 1 << 20; J.length = 0; J.push(() => {
      if (!P) { PM = R3.prog(VM, FF); PJ = R3.prog(VJ, FF.replace('precision highp float;', '#define JET\nprecision highp float;')); P = R3.prog(VS, FS); PS = R3.prog(VSH, '#version 300 es\nprecision mediump float; void main(){}'); PC = R3.prog('#version 300 es\nvoid main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p*2.0 - 1.0, 0.0, 1.0); }', '#version 300 es\nprecision highp float; uniform sampler2D uT; out vec4 o; void main(){ vec4 c = texelFetch(uT, ivec2(gl_FragCoord.xy), 0); o = vec4(c.rgb, c.r); }'); }
      g.ev = gl.createVertexArray(); g.va = gl.createVertexArray(); g.vb = gl.createBuffer(); g.ib = gl.createBuffer(); gl.bindVertexArray(g.va); gl.bindBuffer(gl.ARRAY_BUFFER, g.vb); gl.bufferData(gl.ARRAY_BUFFER, d.v.byteLength, gl.STATIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, g.ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, d.i.byteLength, gl.STATIC_DRAW);
      for (const [i, n, t, nm, of] of [[0, 4, gl.SHORT, true, 0], [1, 4, gl.BYTE, true, 8], [2, 2, gl.UNSIGNED_SHORT, true, 12], [4, 4, gl.UNSIGNED_BYTE, true, 20], [5, 4, gl.UNSIGNED_BYTE, true, 24]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, t, nm, STR, of); } gl.enableVertexAttribArray(3); gl.vertexAttribIPointer(3, 4, gl.UNSIGNED_BYTE, STR, 16); gl.bindVertexArray(null);
      const F = d.F, L = []; for (let i = 0; i < F.n; i++) for (let k = 0; k < (F.A[i * 10 + 9] ? 2 : 1); k++) L.push([i, k]); const f = new Float32Array(L.length * 11), u = new Uint8Array(f.buffer); L.forEach(([i, k], j) => { const o = j * 11, a = F.A; f.set([a[i * 10], a[i * 10 + 1], k ? -a[i * 10 + 2] : a[i * 10 + 2], a[i * 10 + 6], a[i * 10 + 3], a[i * 10 + 4], k ? -a[i * 10 + 5] : a[i * 10 + 5], a[i * 10 + 7], (a[i * 10 + 8] + k * 0.37) % 1], o); for (let q = 0; q < 4; q++) { const b = F.B[i * 4 + q]; u[(o + 9) * 4 + q] = k && b >= 26 ? b + 32 : b; u[(o + 10) * 4 + q] = F.W[i * 4 + q]; } });
      g.fn = L.length; g.fa = gl.createVertexArray(); g.fb = gl.createBuffer(); gl.bindVertexArray(g.fa); gl.bindBuffer(gl.ARRAY_BUFFER, g.fb); gl.bufferData(gl.ARRAY_BUFFER, f, gl.STATIC_DRAW); for (const [i, n, of] of [[0, 4, 0], [1, 4, 16], [2, 1, 32]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 44, of); gl.vertexAttribDivisor(i, 1); } gl.enableVertexAttribArray(3); gl.vertexAttribIPointer(3, 4, gl.UNSIGNED_BYTE, 44, 36); gl.vertexAttribDivisor(3, 1); gl.enableVertexAttribArray(4); gl.vertexAttribPointer(4, 4, gl.UNSIGNED_BYTE, true, 44, 40); gl.vertexAttribDivisor(4, 1); gl.bindVertexArray(null); });
    for (let a = 0; a < d.v.byteLength; a += MB) J.push(() => { gl.bindBuffer(gl.ARRAY_BUFFER, g.vb); gl.bufferSubData(gl.ARRAY_BUFFER, a, d.v, a, Math.min(MB, d.v.byteLength - a)); });
    for (let a = 0; a < d.i.length; a += MB / 4) J.push(() => { gl.bindVertexArray(null); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, g.ib); gl.bufferSubData(gl.ELEMENT_ARRAY_BUFFER, a * 4, d.i, a, Math.min(MB / 4, d.i.length - a)); });
    const tx = (n, bm) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); if (bm) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, bm); else gl.texStorage2D(gl.TEXTURE_2D, Math.log2(n) + 1, gl.RGBA8, n, n); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, bm ? gl.NEAREST : gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, bm ? gl.NEAREST : gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b); return t; };
    J.push(() => { g.T = [tx(d.R), tx(d.R)]; });
    // ห้าภาพรวมเป็นสองผืน (สี+เรืองไฟ · แนวตั้งฉาก+ร่อง) ด้วยการ์ดจอ
    const BM = [], put = (i, w, mk) => { let b = null; J.push(() => { if (!BM[i]) return false; b = tx(d.R, BM[i]); BM[i].close && BM[i].close(); }, () => { if (!R3.done(PC)) return false; const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, g.T[w], 0); gl.viewport(0, 0, d.R, d.R); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.colorMask(...mk); gl.useProgram(PC.p); gl.uniform1i(PC.u.uT, 0); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, b); gl.bindVertexArray(null); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.colorMask(true, true, true, true); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(f); gl.bindTexture(gl.TEXTURE_2D, null); gl.deleteTexture(b); }); createImageBitmap(d.im[i], { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }).then(m => { if (k === gen && D === d) BM[i] = m; }, e => { console.warn('dragon image', String(e)); J.length = 0; key = ''; }); };
    put(0, 0, [true, true, true, false]); put(3, 0, [false, false, false, true]); put(1, 1, [true, false, false, false]); put(2, 1, [false, true, false, false]); put(4, 1, [false, false, true, false]);
    const an = gl.getExtension('EXT_texture_filter_anisotropic'); for (const w of [0, 1]) J.push(() => { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, g.T[w]); gl.generateMipmap(gl.TEXTURE_2D); if (an && !LO) gl.texParameteri(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, 4); gl.bindTexture(gl.TEXTURE_2D, null); });
    J.push(() => { if (!R3.done(P) || !R3.done(PS) || !R3.done(PM) || !R3.done(PJ)) return false; for (const p of [P, PS, PM]) { p.u; gl.uniformBlockBinding(p.p, gl.getUniformBlockIndex(p.p, 'Bn'), 0); } free(G); G = g; rdy = true; warm = 2; });
  }
  let ub = []; const S0 = { ready: () => rdy && !!G, get rest() { return G.rest; }, get F() { return G.F; }, load, NB,
    // ท่าหนึ่งตัวต่อเฟรม: M = กระดูก 90 ชิ้น (3x4 แถวละ 4 ค่า) ในพิกัดกล้องแล้ว · o = { bw, ht, fx }
    put(M, o) { if (S0.ready()) Q.push([M, o]); }, get n() { return warm || Q.length; }, jet(j) { if (S0.ready()) JT.push(j); }, off() { rdy = false; warm = 0; bad = true; },
    // ธาตุไฟอยู่ในสนาม = โหลดทันที · ไม่มี = รอสักพักค่อยโหลดเผื่อเปลี่ยนธาตุ
    want(now) { if (bad || want() === key) return; const t = performance.now(); if (!t0) t0 = t; if (now || t - t0 > 20000) load(); },
    begin() { Q.length = JT.length = 0; if (R3.isLost()) return; const t = performance.now(); while (J.length) { let r; try { r = J[0](); } catch (e) { console.warn('dragon gpu', String(e)); J.length = 0; return; } if (r === false) return; J.shift(); if (performance.now() - t > 2.5) return; } },
    boot() { P = PS = PC = PM = PJ = G = null; ub = []; rdy = bad = false; J.length = 0; if (D) up(); },
    sync(i) { if (!ub[i]) ub[i] = gl.createBuffer(); gl.bindBufferBase(gl.UNIFORM_BUFFER, 0, ub[i]); const q = Q[i]; if (!q) { gl.bufferData(gl.UNIFORM_BUFFER, U_.byteLength, gl.STREAM_DRAW); return null; } if (!q.up) { gl.bufferData(gl.UNIFORM_BUFFER, q[0], gl.STREAM_DRAW); q.up = true; } return q[1]; },
    shadow(rows) { if (!S0.ready()) return; gl.useProgram(PS.p); gl.uniform4fv(PS.u.uSm, rows); gl.bindVertexArray(G.va); for (let i = 0; i < Math.max(1, Q.length); i++) { const o = S0.sync(i); gl.uniform4f(PS.u.uBw, ...(o ? o.bw : [0, 0, 0, 1])); gl.drawElements(gl.TRIANGLES, G.n0, gl.UNSIGNED_INT, 0); } },
    draw(setP, SC) {
      if (!S0.ready()) return 0; const U = P.u; gl.useProgram(P.p); setP(P); for (const [i, t, n] of [[16, G.T[0], 'uTA'], [17, G.T[1], 'uTB'], [11, SC ? SC.t : R3.noShade(), 'uSc']]) { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(U[n], i); } gl.activeTexture(gl.TEXTURE0); if (SC) gl.uniform4fv(U.uSn, SC.rows); gl.bindVertexArray(G.va); let n = 0;
      for (let i = 0; i < Math.max(1, Q.length); i++) { const o = S0.sync(i); if (!o && !warm) break; gl.uniform4f(U.uBw, ...(o ? o.bw : [0, 0, 0, 1])); gl.uniform4f(U.uHt, ...(o ? o.ht : [0, 0, 0, 0])); gl.uniform4f(U.uFx, ...(o ? o.fx : [0, 0, 0]), SC ? 1 : 0); gl.drawElements(gl.TRIANGLES, G.n1, gl.UNSIGNED_INT, 0); n++; } if (warm) warm--; gl.bindVertexArray(null); return n; },
    // ชั้นโปร่ง (หลังวาดของทึบหมดแล้ว): เปลวแผงคอ แล้วลำไฟ
    late(setP) {
      if (!S0.ready() || (!Q.length && !JT.length && !warm)) return 0; let n = 0; gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
      if (Q.length || warm) { const U = PM.u; gl.useProgram(PM.p); setP(PM); gl.bindVertexArray(G.fa); for (let i = 0; i < Math.max(1, Q.length); i++) { const o = S0.sync(i), m = o ? o.mn : [0, 0, 0, 0, 0, 0, 0]; if (o && m[5] < 0.01) continue; gl.uniform4f(U.uWi, m[0], m[1], m[2], 0); gl.uniform4f(U.uJp, m[3], m[4], m[5], m[6]); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 20, G.fn); n++; } }
      if (JT.length || warm) { const U = PJ.u; gl.useProgram(PJ.p); setP(PJ); gl.bindVertexArray(G.ev); for (const j of JT.length ? JT : [null]) { const z = [0, 0, 0, 0]; gl.uniform4f(U.uJa, ...(j ? j.a : z)); gl.uniform4f(U.uJb, ...(j ? j.b : z)); gl.uniform4f(U.uJc, ...(j ? j.c : z)); gl.uniform4f(U.uJr, ...(j ? j.r : z)); gl.uniform4f(U.uJp, ...(j ? j.p : z)); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 42, 18); n++; } }
      gl.bindVertexArray(null); return n; } };
  return R3.skin = S0;
})() : null;
