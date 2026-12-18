// Usage: node render.mjs stills 0.5 1.3 ... [--w=1728]   |   node render.mjs frames [--w=1728] [--out=frames-8x5]
import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright');
import http from 'http'; import fs from 'fs'; import path from 'path';
const root = path.dirname(new URL(import.meta.url).pathname);
const types = { '.html': 'text/html; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.js': 'text/javascript' };
const server = http.createServer((q, r) => {
  const f = path.join(root, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const argv = process.argv.slice(2), opt = k => (argv.find(a => a.startsWith(`--${k}=`)) || '').split('=')[1];
const W = +(opt('w') || 1350), OUT = opt('out') || 'frames';
const [mode, ...args] = argv.filter(a => !a.startsWith('--'));
const url = `http://127.0.0.1:${server.address().port}/index.html?w=${W}`;
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: W, height: 1080 }, deviceScaleFactor: 1 });
page.on('pageerror', e => console.log('PAGEERROR', e.message));
page.on('console', m => { if (m.type() === 'error') console.log('CONSOLE', m.text()); });
await page.goto(url); await page.evaluate(() => window.READY);
const { DURATION, FPS } = await page.evaluate(() => ({ DURATION: window.DURATION, FPS: window.FPS }));
const shot = async (t, file) => { await page.evaluate(t => { window.setTime(t); return new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); }, t);
  await page.screenshot({ path: file, type: 'png' }); };
if (mode === 'stills') {
  fs.mkdirSync('stills', { recursive: true });
  for (const a of args) { const t = +a; const f = `stills/${W}-t${t.toFixed(2).padStart(5, '0')}.png`; await shot(t, f); console.log(f); }
} else {
  fs.mkdirSync(OUT, { recursive: true });
  const n = Math.round(DURATION * FPS); console.log('frames', n);
  for (let i = 0; i < n; i++) { await shot(i / FPS, `${OUT}/f${String(i).padStart(4, '0')}.png`); if (i % 60 === 0) console.log(i); }
}
await browser.close(); server.close();
