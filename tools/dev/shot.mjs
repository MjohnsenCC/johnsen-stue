// node shot.mjs <port> <out.png> <WxH> <url-path>  : screenshot helper for the dev pages
import { createRequire } from 'module'; const require = createRequire(import.meta.url); const { chromium } = require('playwright');
import http from 'http'; import fs from 'fs'; import path from 'path'; import { REPO, WORK } from '../paths.mjs';
const [,, out, size, url] = process.argv, [w, h] = size.split('x').map(Number), ROOT = REPO, SC = WORK;
const MT = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', json: 'application/json', txt: 'text/plain', png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp' };
const srv = http.createServer((q, r) => { let p = decodeURIComponent(q.url.split('?')[0]); const f = p.startsWith('/scratch/') ? SC + p.slice(9) : ROOT + p.slice(1); fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MT[path.extname(f).slice(1)] || 'application/octet-stream' }); r.end(b); }); }).listen(0);
const port = srv.address().port, b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), pg = await b.newPage({ viewport: { width: w, height: h } });
pg.on('console', m => { if (['error', 'warning'].includes(m.type())) console.log(m.type(), m.text().slice(0, 600)); }); pg.on('pageerror', e => console.log('ERR', e.message.slice(0, 600)));
await pg.goto(`http://127.0.0.1:${port}/${url}`); await pg.waitForFunction(() => document.title === 'done', null, { timeout: 60000 }).catch(() => console.log('timeout')); await pg.screenshot({ path: out }); await b.close(); srv.close();
