// แตก art/dragon_h.bin เป็นจุด/หน้า/กระดูกดิบ ให้ to_blend.py · node dump.js <โฟลเดอร์โปรเจกต์> <โฟลเดอร์ผลลัพธ์>
const fs = require('fs'), [, , R, O] = process.argv, s = fs.readFileSync(R + '/index.html', 'utf8'), a = s.indexOf('function DRG_BUILD(buf, nx) {'), b = s.indexOf('\n}\n', a) + 2;
const F = new Function(s.slice(a, b) + '; return DRG_BUILD;')(), f = fs.readFileSync(R + '/art/dragon_h.bin'), r = F(f.buffer.slice(f.byteOffset, f.byteOffset + f.length), 5);
fs.writeFileSync(O + '/v.raw', r.v); fs.writeFileSync(O + '/i.raw', Buffer.from(r.i.buffer, 0, r.n1 * 4)); fs.writeFileSync(O + '/m.json', JSON.stringify({ n0: r.n0, n1: r.n1, nv: r.nv, rest: r.rest })); console.log(r.nv, r.n0 / 3, r.n1 / 3);
