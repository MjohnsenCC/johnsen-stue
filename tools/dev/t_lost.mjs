import { finger } from './lib.mjs';
// a phone takes the graphics memory back while the game is in the background, then the player returns
export default async h => {
  const f = finger(h); await h.open('scale=.3&q=0'); await f.begin('play').catch(() => 0); await h.pg.waitForTimeout(3000); const st = () => h.eval(() => ({ lost: window.__sn.gfx.r.getContext().isContextLost(), mode: window.__sn.game.mode, body: document.body.className, text: [...document.querySelectorAll('button,p,h1,h2')].filter(e => e.offsetParent && e.textContent.trim()).map(e => e.textContent.trim()).slice(0, 8).join(' / ') })).catch(e => 'page reloading: ' + String(e).slice(0, 80)); console.log('before', JSON.stringify(await st()));
  await h.eval(() => { window.__marker = 1; const e = window.__sn.gfx.r.getContext().getExtension('WEBGL_lose_context'); window.__lose = e; e.loseContext(); }); await h.pg.waitForTimeout(1500); console.log('lost', JSON.stringify(await st())); await h.pg.screenshot({ path: h.OUT + 'lost1.png' });
  await h.eval(() => window.__lose && window.__lose.restoreContext()).catch(() => 0); await h.pg.waitForTimeout(12000); console.log('back', JSON.stringify(await st()), 'same page:', await h.eval(() => !!window.__marker).catch(() => 'reloaded')); await h.pg.screenshot({ path: h.OUT + 'lost2.png' });
};
