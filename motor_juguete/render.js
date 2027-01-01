// Uso: node motor_juguete/render.js escenas.json DIR_SALIDA [--frames t1,t2,...] [--fps 24]
// Escribe DIR_SALIDA/f_00000.jpg ... (o p_<t>.jpg con --frames)
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const ROOT = __dirname; const args = process.argv.slice(2);
const spec = JSON.parse(fs.readFileSync(args[0], 'utf8')); const out = args[1]; fs.mkdirSync(out, { recursive: true });
const fi = args.indexOf('--frames'); const only = fi >= 0 ? args[fi + 1].split(',').map(Number) : null;
const fps = args.includes('--fps') ? +args[args.indexOf('--fps') + 1] : 24;
const types = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json' };
const srv = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream' }); r.end(d); }); });
srv.listen(0, async () => {
  const port = srv.address().port;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  pg.on('console', m => { if (m.type() === 'error') console.log('ERR', m.text()); }); pg.on('pageerror', e => console.log('PAGEERR', e.message));
  await pg.goto(`http://127.0.0.1:${port}/index.html`); await pg.waitForFunction('window.listo === true', null, { timeout: 60000 });
  await pg.evaluate(s => window.preparar(s), spec);
  const ts = only || Array.from({ length: Math.ceil(spec.dur * fps) }, (_, n) => n / fps);
  const t0 = Date.now();
  for (let n = 0; n < ts.length; n++) {
    const data = await pg.evaluate(t => { window.renderAt(t); return document.querySelector('canvas').toDataURL('image/jpeg', 0.93); }, ts[n]);
    const name = only ? `p_${ts[n]}.jpg` : `f_${String(n).padStart(5, '0')}.jpg`;
    fs.writeFileSync(path.join(out, name), Buffer.from(data.split(',')[1], 'base64'));
    if (n % 60 === 0) console.log('frame', n, '/', ts.length, ((Date.now() - t0) / 1000).toFixed(0) + 's');
  }
  console.log('LISTO', ts.length, 'frames'); await b.close(); srv.close();
});
