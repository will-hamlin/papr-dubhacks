import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright');
import fs from 'fs';
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1350, height: 1080 } });
p.on('console', m => { if (m.type()==='error') console.log('ERR', m.text()); });
await p.goto('http://127.0.0.1:3100/');
await p.waitForTimeout(1500);
await p.screenshot({ path: 'shots/01-overview.png' });
console.log('btn disabled?', await p.$eval('#request-order', e => e.disabled), await p.$eval('#header-name', e=>e.textContent));
await p.click('#request-order');
await p.waitForTimeout(500);
await p.screenshot({ path: 'shots/02-dialog.png' });
await p.click('[data-example-request^="65W"]');
await p.waitForTimeout(300);
await p.screenshot({ path: 'shots/03-filled.png' });
fs.writeFileSync('dom-request-dialog.html', await p.$eval('#request-dialog', e => e.outerHTML));
await p.click('#send-request');
await p.waitForTimeout(1200);
await p.screenshot({ path: 'shots/04-sent.png' });
fs.writeFileSync('dom-details-early.html', await p.$eval('#details-dialog', e => e.outerHTML));
for (let i=0;i<12;i++){ await p.waitForTimeout(2500); const t = await p.$eval('#verification-summary', e=>e.innerText); if (/Proven/i.test(t) && !/processing|queued/i.test(t.slice(0,200))) break; }
await p.waitForTimeout(6000);
await p.screenshot({ path: 'shots/05-result.png' });
fs.writeFileSync('dom-details-final.html', await p.$eval('#details-dialog', e => e.outerHTML));
console.log(await p.$eval('#details-dialog', e=>e.innerText));
// scroll the dialog through
const h = await p.$eval('#details-dialog', e => e.scrollHeight);
console.log('dialog scrollHeight', h);
for (let y=0, i=0; y<h; y+=800, i++){ await p.$eval('#details-dialog', (e,y)=>e.scrollTo(0,y), y); await p.waitForTimeout(200); await p.screenshot({ path: `shots/06-result-scroll${i}.png` }); }
await b.close();
