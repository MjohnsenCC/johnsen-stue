// WebKit, the page exactly as a visitor gets it: real loop, a real press on Play, sound started by that press
export default async h => {
  await h.open(process.env.Q || ''); const s = () => h.eval(() => { const s = window.__sn, c = s.sound.ctx; return { mode: s.game.mode, live: s.game.live, t: +s.game.t.toFixed(1), k: +s.S.k.toFixed(2), rt: s.gfx.rtW + 'x' + s.gfx.rtH, frame: s.gfx.r.info.render.frame, draws: s.gfx.draws, audio: c ? c.state + ' ' + c.currentTime.toFixed(1) : 'none', left: s.game.nis.left }; });
  console.log('title', JSON.stringify(await s())); const b = await h.eval(() => { const r = document.getElementById('play').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2].map(Math.round); });
  const kind = process.env.KIND || 'mouse'; try { await h.act([{ type: 'pointer', id: 'f1', parameters: { pointerType: kind }, actions: [{ type: 'pointerMove', duration: 0, x: b[0], y: b[1] }, { type: 'pointerDown', button: 0 }, { type: 'pause', duration: 80 }, { type: 'pointerUp', button: 0 }] }]); } catch (e) { console.log(kind, 'press refused:', e.message.slice(0, 200)); }
  for (let i = 0; i < 6; i++) { await h.wait(3000); console.log(JSON.stringify(await s())); } const snapN = process.env.TAG || 'live'; await h.shot(snapN, 1);
};
