// node view.js [outdir] [name] [h|l]  -> screenshots of the packed model in <outdir>/shots
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const [out = path.join(__dirname, 'out'), name = 'leviathan', lod = 'h'] = process.argv.slice(2);
// [file, clip, Blender frame (30 fps, first = 1), "az el dist x y z" as in sheet.py]
const SHOTS = [
  ['swim_front', 'swim', 19, '70 15 9 0 -1 0'], ['swim_side', 'swim', 19, '0 8 17 0 -5 0'],
  ['roar_front', 'roar', 25, '75 5 13 0 0.5 2'], ['roar_side', 'roar', 25, '0 5 15 0 -0.5 1.2'],
  ['strike_front', 'strike', 19, '60 12 8 0 5 0.6'], ['strike_side', 'strike', 19, '0 5 17 0 1 0'],
  ['coil_head', 'coil', 1, '50 8 4.5 0 1.3 2.7']];
const url = (f, type) => `data:${type};base64,` + fs.readFileSync(path.join(out, f)).toString('base64');
(async () => {
  const s = lod === 'l' ? '_s' : '', dir = path.join(out, 'shots'); fs.mkdirSync(dir, { recursive: true });
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 900, height: 560 } }), errors = [];
  page.on('pageerror', e => errors.push(e.message)); page.on('console', m => { if (!m.text().includes('GPU stall')) errors.push(m.text()); });
  await page.setContent(fs.readFileSync(path.join(__dirname, 'view.html'), 'utf8'));
  await page.evaluate(d => window.load(d), {
    mesh: url(`${name}_${lod}.bin`, 'application/octet-stream'), anim: url(`${name}_a.bin`, 'application/octet-stream'),
    c: url(`${name}_c${s}.webp`, 'image/webp'), n: url(`${name}_n${s}.webp`, 'image/webp'), g: url(`${name}_g${s}.webp`, 'image/webp') });
  for (const [file, clip, frame, view] of SHOTS) {
    const err = await page.evaluate(a => window.show(...a), [clip, (frame - 1) / 30, view]);
    if (err) errors.push(`${file}: GL error ${err}`);
    await page.screenshot({ path: path.join(dir, `${lod}_${file}.png`) });
  }
  await browser.close();
  console.log(errors.length ? errors.join('\n') : `${SHOTS.length} shots in ${dir}, no errors`);
  process.exit(errors.length ? 1 : 0);
})();
