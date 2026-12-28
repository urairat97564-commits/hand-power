// ภาพในบ้านมองจากธรณีประตู 12 ห้อง → dv/r<i>.png (ตาสูง 1.5 ม. มองตรงเข้าไป กว้าง 3.25 สูง 5.4 ที่ระยะ 3 ม.)
const S = require('./sim');
(async () => { const list = process.argv[2].split(',').map(Number);
  const { b, p, errs } = await S.open({ w: 800, h: 640, gfx: 2, file: __dirname + '/out.html', cfg: { lock: false }, expose: 'ROOM,FC,VILLAGE,AR,EYE,vwSet,toLocal' });
  await p.evaluate(async () => { const l = __l; l.DUM.want = true; l.enter('free'); if (!l.DUM.on) document.querySelector('#tDum').click(); l.S.loading = ''; l.S.busy = false; window.__vt = window.__rp(); await new Promise(r => setTimeout(r, 80)); window.__draw = false; window.__roomSync = 1; window.K = l.WK; window.R = __x.ROOM; window.T0 = R.tick; window.C0 = R.cam;
    window.run = (ms, dt = 33) => { for (let i = 0; i < ms / dt; i++) __step(dt); }; run(2000); });
  await p.addStyleTag({ content: 'body * { visibility: hidden !important } canvas { visibility: visible !important }' });
  for (const i of list) {
    const r = await p.evaluate(async i => { for (let k = 0; k < 200 && !R.door(i); k++) { run(100); await new Promise(r => setTimeout(r, 30)); } R.reset(); const d = R.door(i); Object.assign(K, { x: d.x - Math.sin(d.a) * 3, z: d.z - Math.cos(d.a) * 3, yaw: d.a, vx: 0, vz: 0, key: {}, c: null }); K.gy = __x.VILLAGE.HT(K.x, K.z);
      for (let k = 0; k < 80; k++) { run(100); if (R.C.get(i)?.st >= 2) break; await new Promise(r => setTimeout(r, 30)); }
      R.go(i); for (let k = 0; k < 40 && (!R.in || R.tr); k++) run(100); if (!R.in) return ['not in', R.C.get(i)?.st];
      const J = R.R.J, [x, z, a] = J.door, sx = Math.sin(a), cz = Math.cos(a), X = R.X(i); R.tick = () => { }; R.au = null;
      R.cam = function () { this.cz = [0, 0]; const A = __x.AR, q = __x.toLocal(X + x + sx * 0.12, z + cz * 0.12); A.ex = q.x; A.ez = q.z; A.ey = -1.5; A.shy = 0; __x.EYE.y = 0; __x.vwSet(0, 0, 0); return 0.5556 / 0.86; };
      Object.assign(K, { x: X + x - sx * 1.6, z: z - cz * 1.6, yaw: a, vx: 0, vz: 0, key: {}, gy: 0 }); __x.FC.y = __x.FC.ty = a; run(4000); K.x = X + x - sx * 1.6; K.z = z - cz * 1.6; return [R.in, R.i, +K.gy.toFixed(2), +__x.AR.F.toFixed(1)]; }, i);
    console.log(i, JSON.stringify(r)); await p.evaluate(() => { window.__draw = true; __step(33); __step(33); }); await p.screenshot({ path: `dv/r${i}.png`, clip: { x: 400 - 193, y: 0, width: 386, height: 640 } }); await p.evaluate(() => { window.__draw = false; R.tick = window.T0; R.cam = window.C0; R.reset(); }); }
  console.log('errors', JSON.stringify(errs.slice(0, 4))); await b.close();
})();
