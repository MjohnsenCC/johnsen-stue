import { finger } from './lib.mjs';
export default async h => { const f = finger(h); await h.open('manual&keep&scale=.7'); await f.begin('free');
  // pick up a jar from the coffee table and carry it
  await f.face(.75, .1, [-.29, .6, .70]); let p = await f.obj('jar2', .04); console.log('jar at', p.map(v => Math.round(v))); await f.hold(p[0], p[1]); console.log('hold', (await f.st()).hold); await f.drag(p[0], p[1], 200, 330, .6); await h.shot('ob1'); console.log('jar pose', await h.eval(() => { const b = window.__sn.ph.get('jar2'); return [b.cur.p.x, b.cur.p.y, b.cur.p.z].map(v => +v.toFixed(3)); })); await f.up(200, 330); await h.run(1.2);
  // open a drawer by pulling it
  await f.face(.45, -.25, [1.2, .2, -1.25]); p = await f.at([1.2655 + .012, .187, -1.3257 + .03]); await f.hold(p[0], p[1]); console.log('hold', (await f.st()).hold); await f.drag(p[0], p[1], p[0] - 40, p[1] + 150, .8); await h.shot('ob2'); await f.up(p[0] - 40, p[1] + 150); await h.run(.5);
  // drag the sofa
  await f.face(.2, .2, [-1.4, .4, .45]); p = await f.at([-1.45, .3, .45]); await f.hold(p[0], p[1]); console.log('hold', (await f.st()).hold); const s0 = await h.eval(() => window.__sn.ph.get('sofa2').cur.p.x); await f.drag(p[0], p[1], p[0] + 40, p[1] + 170, 1.4); console.log('sofa moved', (await h.eval(() => window.__sn.ph.get('sofa2').cur.p.x)) - s0); await h.shot('ob3'); await f.up(p[0] + 40, p[1] + 170); };
