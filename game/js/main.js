// Start-up: first the needle and thread, then the libraries, then the room.
import { UI, store } from './ui.js';
const ui = new UI(), $ = id => document.getElementById(id), q = new URLSearchParams(location.search); let share = .02, sewn = false, last = performance.now();
const sew = () => { const n = performance.now(), dt = Math.min(.05, (n - last) / 1000); last = n; sewn = ui.sampler.step(dt * (done ? 2.4 : 1), share); if (!sewn) requestAnimationFrame(sew); }; let done = false; requestAnimationFrame(sew);
const sleep = ms => new Promise(r => setTimeout(r, ms)), TOTAL = 6.7e6;

async function boot() {
  const cv = $('view'), probe = document.createElement('canvas').getContext('webgl2'); if (!probe) { ui.fail('This game needs WebGL 2, which this browser does not offer.'); return; } const ex = probe.getExtension('EXT_color_buffer_float') || probe.getExtension('EXT_color_buffer_half_float'); if (!ex) { ui.fail('This graphics chip cannot draw the room, sorry.'); return; } const maxTex = probe.getParameter(probe.MAX_TEXTURE_SIZE); probe.getExtension('WEBGL_lose_context')?.loseContext();
  const rap = import('./phys.js'); const [{ Gfx }, { World3 }, { Game }, { Sound }] = await Promise.all([import('./gfx.js'), import('./scene.js'), import('./game.js'), import('./audio.js')]); share = .16;
  const weak = (navigator.deviceMemory && navigator.deviceMemory <= 3) || (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 3) || maxTex < 8192, quality = q.has('q') ? +q.get('q') : store.get('q', weak ? 0 : 1);
  const gfx = new Gfx(cv, { quality, maxDpr: quality ? 2 : 1.5, keep: q.has('keep') }); let got = 0; const rest = fetch('data/rest.json').then(r => r.json()); await gfx.load('', b => { got += b; share = .16 + .66 * Math.min(1, got / TOTAL); }); const { Phys } = await rap; await Phys.init(); share = .86; await sleep(0);
  const w3 = new World3(gfx); w3.build(); share = .90; await sleep(0); const ph = new Phys(gfx.room, await rest); ph.reset(); w3.setLights({}); w3.attach(ph); w3.syncLights(); w3.updateFlames(0); share = .93; await sleep(0); const sound = new Sound(), game = new Game(gfx, w3, ph, ui, sound); game.attach(cv);
  const size = () => { gfx.resize(innerWidth, innerHeight, devicePixelRatio || 1); }; size(); addEventListener('resize', size); addEventListener('orientationchange', () => setTimeout(size, 250));
  // start sharp enough for the screen without asking for more pixels than a phone can shade
  const px = innerWidth * innerHeight * gfx.dpr ** 2, k0 = q.has('scale') ? +q.get('scale') : Math.min(1, Math.sqrt((quality ? 1.15e6 : .62e6) / px)), STEPS = [[1.38, 0], [1.17, 0], [1, 0], [.86, 0], [.80, 1], [.70, 1], [.66, 2], [.57, 2], [.47, 3]], S = { i: 2, min: k0 > .97 ? 2 : 0, n: [], sum: 0, cool: 1.5, up: 0, fails: 0, goal: 1 / 47, was: 0, top: 0, wait: 7, rose: false };
  const step = i => { S.i = i; gfx.setEco(STEPS[i][1]); gfx.setScale(S.k = Math.min(1, k0 * STEPS[i][0])); }; step(2);
  gfx.gi.fast = true; w3.giBoxes(); game.frame(1 / 60); gfx.render(1 / 60); share = .97; await sleep(0); for (let i = 0; i < 3; i++) { gfx.render(1 / 60); await sleep(0); } gfx.gi.fast = false; share = 1; done = true; while (!sewn) await sleep(30);
  await sleep(220); ui.ready(store.get('best', 0)); window.__sn = { game, gfx, w3, ph, ui, sound, S }; if (q.has('auto')) { game.runs = 1; game.start(q.get('auto') || 'play'); }
  // frame pacing: trade sharpness for smoothness, and notice when the phone itself caps the frame rate
  const adapt = S.adapt = dt => {
    if (q.has('scale')) return; if (dt > 1) { S.n = []; S.sum = 0; return; } S.n.push(dt); S.sum += dt; S.cool -= dt; if (S.n.length < 40 && (S.sum < 1.6 || S.n.length < 8)) return;
    const m = S.n.sort((a, b) => a - b)[Math.floor(S.n.length * .55)]; S.n = []; S.sum = 0; if (S.cool > 0) return; if (m < 1 / 50) S.goal = 1 / 47;
    const goal = game.mode === 'title' ? Math.max(S.goal, 1 / 27) : S.goal; /* an embedded page may be held at 30 until it is touched */ if (m > goal) { S.up = 0; S.fails = S.was && m > S.was * .94 ? S.fails + 1 : 0; if (S.fails > 1) { step(Math.max(S.min, S.i - 2)); S.fails = 0; S.was = 0; S.goal = Math.max(1 / 27, m * 1.12); S.cool = 4; return; } S.was = m; if (S.i < STEPS.length - 1) { step(S.i + (m > goal * 1.7 ? Math.min(2, STEPS.length - 1 - S.i) : 1)); S.top = S.i; S.cool = .7; if (S.rose) S.wait = Math.min(400, S.wait * 5); S.rose = false; } }
    else { S.was = 0; S.fails = 0; if (m < 1 / 56 && S.i > Math.max(S.min, S.top - 1) && ++S.up > S.wait) { S.up = 0; step(S.i - 1); S.cool = 1.5; S.rose = true; } }
  };
  const coarse = matchMedia('(pointer: coarse)').matches; let t = performance.now(), hidden = false; const loop = n => { requestAnimationFrame(loop); const dt = (n - t) / 1000; if (dt < .0102 && coarse) return; /* 60 is plenty on a 120 Hz phone */ t = n; if (hidden) return; adapt(dt); const s = Math.min(.05, Math.max(.001, dt)); game.frame(s); gfx.render(s); }; if (!q.has('manual')) requestAnimationFrame(loop);
  document.addEventListener('visibilitychange', () => { hidden = document.hidden; t = performance.now(); if (hidden) { game.input.release(); sound.ctx && sound.ctx.suspend(); } else sound.ctx && sound.ctx.resume(); });
  cv.addEventListener('webglcontextlost', e => { e.preventDefault(); store.set('q', 0); ui.panel({ title: 'The lights went out', lines: ['The phone took back its graphics memory.'], buttons: [['Turn them on again', () => location.reload(), true]] }); });
}
boot().catch(e => { console.error(e); ui.fail('The thread broke while loading. Reload to try again.'); });
