# ประกอบ index.html = รุ่น b255950 + มังกรใหม่ (รันซ้ำได้)
import subprocess, sys
R = '/home/user/hand-power/'; J = '/tmp/claude-0/s/788251548947/scratchpad/dr/js/'
s = subprocess.check_output(['git', '-C', R, 'show', 'b255950:index.html']).decode()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:120]); s = s.replace(a, b)
# --- เอนจิน ---
rep("gl, ST, frame, prog, grid, sculptAll, mkGeo, world: null,", "gl, ST, frame, prog, done, skin: null, grid, sculptAll, mkGeo, world: null,")
rep("    gl.disable(gl.POLYGON_OFFSET_FILL); gl.bindVertexArray(null); return CSH;\n", "    if (R.skin && R.skin.n) R.skin.shadow(CSH.rows);\n    gl.disable(gl.POLYGON_OFFSET_FILL); gl.bindVertexArray(null); return CSH;\n")
rep("      if (AR.on && R.world) { gl.disable(gl.BLEND); gl.depthMask(true); try { dc += R.world(proj4, dep, Lk, nl, LP, LC, SC, nw); } catch (e) { R.oops('world', e); } }\n", "      if (AR.on && R.world) { gl.disable(gl.BLEND); gl.depthMask(true); try { dc += R.world(proj4, dep, Lk, nl, LP, LC, SC, nw); } catch (e) { R.oops('world', e); } }\n      if (R.skin && R.skin.n) { gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(true); if (stn) gl.stencilFunc(gl.ALWAYS, 0, 255); try { dc += R.skin.draw(setP, SC); } catch (e) { R.oops('dragon', e); R.skin.off(); } cur = null; }      // มังกรเพลิง (โมเดลมีกระดูก)\n")
rep("      for (const st of ORDER) { if (st === 1) { try { sfz", "      for (const st of ORDER) { if (st === 11 && R.skin && R.skin.n) { try { dc += R.skin.late(setP); } catch (e) { R.oops('dragon fire', e); R.skin.off(); } cur = null; } if (st === 1) { try { sfz")
rep("      if (!lost) boost();\n    },\n", "      if (!lost) boost(); if (R.skin) R.skin.begin();\n    },\n")
rep("    if (KEEP.at) R.atlas(KEEP.at);", "    if (R.skin) R.skin.boot(); if (KEEP.at) R.atlas(KEEP.at);")
# --- ตัวโหลด ตัววาด ท่าทาง ---
b = open(J + 'build.js').read().split("if (typeof module")[0]; g = open(J + 'gpu.js').read(); p = open(J + 'pose.js').read()
rep("// ไฟ: มังกรเพลิง 3 มิติ — เกล็ดคมทีละแผ่น", b + g + "// ไฟ: มังกรเพลิง 3 มิติ — เกล็ดคมทีละแผ่น")
rep("// น้ำ: กำแพงคลื่นยักษ์ 3 มิติ (ผืนน้ำโค้ง สันม้วนไปข้างหน้า ฟองขาวตามสัน) ซัดเข้าหาจอ\n", p + "// น้ำ: กำแพงคลื่นยักษ์ 3 มิติ (ผืนน้ำโค้ง สันม้วนไปข้างหน้า ฟองขาวตามสัน) ซัดเข้าหาจอ\n")
rep("      R.chest = L(0.22, -0.12, 0); if (R3.ok) this.rig4(s, R);\n", "      R.chest = L(0.22, -0.12, 0); if (R3.ok) { if (DRG.ready()) this.rig5(s, R); else this.rig4(s, R); }\n")
rep("    if (t > K.out - 0.1 && t < K.fly) this.body3(s);\n", "    if (t > K.out - 0.1 && t < K.fly) { if (R.B5) this.body5(s); else this.body3(s); }\n")
rep("    this.body3(s); if (s.br > 0.05 && s.aim", "    if (s.R3.B5) this.body5(s); else this.body3(s); if (s.br > 0.05 && s.aim")
rep("  const on = arenaWant(), b = players[0].body; if (on && !VILLAGE.ready) buildVillage();", "  const on = arenaWant(), b = players[0].body; if (on && !VILLAGE.ready) buildVillage(); if (DRG && on) DRG.want(players[0].el === 1 || (DUEL.on && DUEL.foeEl === 1));")
exec(open(J + 'extra.py').read()) if len(sys.argv) < 2 else None
open(R + 'index.html', 'w').write(s); print('ok', len(s), s.count('\n'))
