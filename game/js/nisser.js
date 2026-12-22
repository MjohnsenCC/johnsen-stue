// The seven little nisser: where they hide, how they peek out and how they get back on the train.
import * as T from '../lib/three.js';
import { LAYER } from './gfx.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), clamp = (v, a, b) => v < a ? a : v > b ? b : v, UP = V(0, 1, 0), rnd = Math.random, ease = t => t * t * (3 - 2 * t);
export const NAMES = ['Tass', 'Pjokk', 'Snorre', 'Fnugg', 'Nøff', 'Lillebror', 'Pepper'];

// k: kind (one of each per game), on: the thing it belongs to, p: place in the room when everything stands as it was, lp: place inside the thing,
// cover: [thing, how far it has to move], perch: where it hops up to once it has been uncovered, far: in the next room
const SPOTS = [
  { id: 'seatA', k: 'seat', on: 'sofa3', p: [.27, .287, 1.60], cover: ['seat', .10], lie: 1 }, { id: 'seatB', k: 'seat', on: 'sofa3', p: [-.35, .287, 1.60], cover: ['seat1', .10], lie: 1 }, { id: 'seatC', k: 'seat', on: 'sofa3', p: [-.97, .287, 1.58], cover: ['seat2', .10], lie: 1 },
  { id: 'seatD', k: 'seat', on: 'sofa2', p: [-1.62, .287, .77], cover: ['seat3', .10], lie: 1 }, { id: 'seatE', k: 'seat', on: 'sofa2', p: [-1.62, .287, .15], cover: ['seat4', .10], lie: 1 },
  { id: 'blue', k: 'cushion', on: 'sofa2', p: [-1.86, .458, .255], cover: ['cushblue', .13], y: 90 }, { id: 'round', k: 'cushion', on: 'sofa3', p: [-1.0, .458, 1.68], cover: ['cushround', .13], y: 180 }, { id: 'linen', k: 'cushion', on: 'sofa3', p: [-1.17, .458, 1.82], cover: ['cushlinen', .13], y: 180 },
  { id: 'dr1', k: 'drawer', on: 'drawer1', lp: [.02, -.050, -.10], slide: .085 }, { id: 'dr2', k: 'drawer', on: 'drawer2', lp: [-.05, -.050, -.10], slide: .085 }, { id: 'dr3', k: 'drawer', on: 'drawer3', lp: [.04, -.050, -.10], slide: .085 },
  { id: 'tvback', k: 'tvback', on: 'bench', lp: [.36, .513, -.135] }, { id: 'back2', k: 'sofaback', on: null, p: [-2.17, .004, .46], cover: ['sofa2', .09], perch: ['sofa2', [.05, .972, .075]], y: 90 }, { id: 'back3', k: 'sofaback', on: null, p: [-.70, .004, 2.15], cover: ['sofa3', .09], perch: ['sofa3', [.30, .972, .075]], y: 180 },
  { id: 'curA', k: 'curtain', on: null, p: [-1.275, .801, -2.185], y: 0, cur: 0 }, { id: 'curB', k: 'curtain', on: null, p: [.115, .801, -2.185], y: 0, cur: 1 }, { id: 'curC', k: 'curtain', on: null, p: [-2.262, .481, -.365], y: 90, cur: 2 }, { id: 'curD', k: 'curtain', on: null, p: [-2.262, .481, -1.12], y: 90, cur: 3 },
  { id: 'basket', k: 'basket', on: 'basket', lp: [.015, .142, .0], easy: 1 }, { id: 'sack', k: 'sack', on: null, p: [-.60, .004, -1.86], cover: ['sack', .15] }, { id: 'plant', k: 'plant', on: 'stable', p: [-2.08, .601, 2.10], y: 140 },
  { id: 'shelf', k: 'shelf', on: 'ctable', lp: [.30, .115, .03], easy: 1 }, { id: 'ac', k: 'ac', on: 'ac', lp: [.24, .314, .125], easy: 1 }, { id: 'blanket', k: 'blanket', on: null, p: [2.36, .004, -.36], sheet: 1, lie: 1 },
  { id: 'vase', k: 'vase', on: null, p: [2.215, .003, -1.225], y: -60, easy: 1 }, { id: 'bowl', k: 'bowl', on: 'bowl', lp: [-.03, .013, .01], cover: ['plush', .10], lie: 1, far: 1 }, { id: 'vines', k: 'vines', on: 'vines', lp: [-.03, -.505, .02], y: -90, far: 1, easy: 1 },
  { id: 'globe', k: 'globe', on: 'cabinet', p: [4.31, 1.802, -2.03], y: -90, far: 1 }, { id: 'gift1', k: 'gift', on: null, p: [-1.10, .004, -1.455], cover: ['gift1', .12] }, { id: 'gift2', k: 'gift', on: null, p: [-.80, .004, -1.56], cover: ['gift2', .12] },
  { id: 'board', k: 'board', on: null, p: [2.84, .003, -2.86], y: 0, far: 1 }, { id: 'dvds', k: 'dvds', on: 'bench', lp: [-.52, .306, -.115], easy: 1 }, { id: 'cat', k: 'cat', on: null, p: [-2.215, .481, -.572], cover: ['cat', .13], perch: ['chairB', [0, .463, .10]], y: 90 },
  { id: 'hall', k: 'hall', on: null, p: [1.55, .003, 2.72], y: 180, far: 1 }, { id: 'tree', k: 'tree', on: 'tree', tree: [.98, .70], easy: 1 },
];
const FIRST = ['basket', 'seatD', 'dr2', 'curA', 'blanket', 'cat', 'tree'];
// open places where a quick one may hop to
const HOPS = [['ctable', [.40, .5385, -.18]], ['ctable', [-.52, .5385, .20]], ['bench', [.60, .513, .06]], ['bench', [-.60, .513, .10]], ['sofa2', [-.30, .972, .075]], ['sofa3', [-.55, .972, .075]], ['sofa3', [.95, .655, .55]], ['stable', [.16, .601, -.20]]];

export class Nisser {
  constructor(game) {
    this.g = game; this.all = []; this.poke = []; this.tick = 0; this.idleT = 9; const W = game.w3;
    for (let i = 0; i < 7; i++) { const m = W.mesh('nisse' + i % 3); m.visible = false; m.layers.enable(LAYER.LAMPSH); m.layers.enable(LAYER.MIRROR); W.g.scene.add(m); W.g.mover(m, true); this.all.push({ i, name: NAMES[i], mesh: m, state: 'none', p: V(), q: new T.Quaternion(), look: 0, pop: 1, seenT: 0, slot: i, sp: null, hopT: rnd() * 6 }); }
  }
  get left() { return this.all.filter(n => n.state !== 'ride' && n.state !== 'fly').length; }
  get home() { return 7 - this.left; }
  // everybody sits on the train
  board() { const W = this.g.w3; W.riders = this.all.map(n => ({ slot: n.slot, mesh: n.mesh, off: 0 })); for (const n of this.all) { n.state = 'ride'; n.mesh.visible = true; n.anim = null; } }
  choose(first) {
    const by = Object.fromEntries(SPOTS.map(s => [s.id, s])); let out; if (first) out = FIRST.map(i => by[i]); else { const pool = SPOTS.slice().sort(() => rnd() - .5); out = []; let far = 0, easy = 0; for (const s of pool) { if (out.length === 7) break; if (out.some(o => o.k === s.k) || (s.far && far >= 2) || (s.easy && easy >= 3)) continue; out.push(s); far += s.far ? 1 : 0; easy += s.easy ? 1 : 0; } }
    this.all.forEach((n, i) => { n.sp = out[i]; this._bind(n, out[i]); n.runner = false; }); if (!first) this.all[Math.floor(rnd() * 7)].runner = true; return out;
  }
  _bind(n, s) {
    const W = this.g.w3; n.sp = s; n.on = s.on ? W.by[s.on] : null; n.yaw = (s.y || 0) * Math.PI / 180; if (s.lp) n.lp = V(...s.lp); else if (s.tree) { const [h, a] = s.tree, r = W.tree.prof(h) - .035; n.lp = V(Math.sin(a) * r, h - .06, Math.cos(a) * r); n.yaw = a; } else { n.lp = V(...s.p); if (n.on) { const b = n.on.b, P = b.rest; n.lp.sub(V(P.p.x, P.p.y, P.p.z)).applyQuaternion(new T.Quaternion(P.q.x, P.q.y, P.q.z, P.q.w).invert()); } }
    n.ly = n.on && !s.lp ? 0 : 0; n.lie = s.lie ? 1 : 0; n.perched = false; n.seenT = 0; n.pop = 1; if (s.cover) { const c = W.by[s.cover[0]]; n.cov = { o: c, d: s.cover[1], ...this._rel(n, c, true) }; } else n.cov = null;
  }
  _rel(n, c, rest) {   // pose of the cover as seen from the thing the nisse belongs to
    const f = b => { const P = rest ? b.rest : b.cur; return [V(P.p.x, P.p.y, P.p.z), new T.Quaternion(P.q.x, P.q.y, P.q.z, P.q.w)]; }, [p, q] = f(c.b); if (n.on) { const [a, r] = f(n.on.b), i = r.clone().invert(); p.sub(a).applyQuaternion(i); q.premultiply(i); } return { p, q };
  }
  covered(n) {
    const s = n.sp, g = this.g; if (n.perched) return false; if (n.cov) { const r = this._rel(n, n.cov.o); return r.p.distanceTo(n.cov.p) < n.cov.d && r.q.angleTo(n.cov.q) < .42; }
    if (s.slide) { const b = g.ph.get(s.on), a = g.ph.get('bench'), p = V(b.cur.p.x - a.cur.p.x, b.cur.p.y - a.cur.p.y, b.cur.p.z - a.cur.p.z).applyQuaternion(new T.Quaternion(a.cur.q.x, a.cur.q.y, a.cur.q.z, a.cur.q.w).invert()), h = b.home.p, k = a.home, q = V(h.x - k.p.x, h.y - k.p.y, h.z - k.p.z).applyQuaternion(new T.Quaternion(k.q.x, k.q.y, k.q.z, k.q.w).invert()); return p.z - q.z < s.slide; }
    if (s.sheet) { const P = g.w3.cloth.blanket.P; for (let i = 0; i < P.length; i += 3) { const dx = P[i] - n.p.x, dz = P[i + 2] - n.p.z; if (dx * dx + dz * dz < .0030 && P[i + 1] > n.p.y - .02) return true; } return false; } return false;
  }
  place(n) { if (n.on) { const m = n.on.mesh; n.p.copy(n.lp).applyQuaternion(m.quaternion).add(m.position); } else n.p.copy(n.lp); return n.p; }
  // ---- hiding: straight away, or flying off the train when it bumps
  hide() { this.g.w3.riders = []; for (const n of this.all) { n.state = 'hid'; n.anim = null; n.mesh.scale.setScalar(1); this.place(n); n.look = n.yaw; } this.idleT = 14; }
  scatter() {
    const W = this.g.w3; W.riders = []; this.all.forEach((n, i) => { this.place(n); const from = n.mesh.position.clone(), to = n.p.clone(), dir = to.clone().sub(from), k = .62; const end = from.clone().addScaledVector(dir, k); end.y = Math.max(end.y, .25) + .15; n.state = 'scatter'; n.anim = { t: -i * .09, d: .85 + rnd() * .3, a: from, b: () => end, h: .45, s0: .62, s1: .9, tum: 2 + rnd() * 2, done: () => { n.state = 'hid'; this.g.fx.burst(end, 14, .5); this.place(n); n.look = n.yaw; n.mesh.scale.setScalar(1); } }; });
  }
  // ---- found
  pick(o, d, rad) {
    let best = null; const c = V(), e = V(), g = this.g; for (const n of this.all) { if ((n.state !== 'hid' && n.state !== 'seen') || !n.mesh.visible) continue; c.copy(n.mesh.position); if (!(n.lie && n.state === 'hid')) c.y += .055; e.copy(c).sub(o); const t = e.dot(d); if (t < .1 || t > 3.6) continue; const off = Math.sqrt(Math.max(0, e.lengthSq() - t * t)); if (off > .06 + rad * t * 1.3) continue; const L = e.length(); e.multiplyScalar(1 / L); if (!this._free(o, e, L - .085, n)) continue; if (!best || off / t < best.k) best = { n, t, k: off / t }; } return best && best.n;
  }
  _free(o, d, L, n) { const g = this.g, h = g.ph.ray(o, d, L, n.sp.k === 'tree' ? n.on.b : null, 0x000a0000 | (0xffff & ~12)); if (h && !(h.o && h.o.def.nocol)) return false; for (const c of g.w3.cloth.all) { if (c.kind === 'skirt') continue; if (c.ray(o, d, L)) return false; } return true; }
  catch(n) {
    const g = this.g, W = g.w3; if (n.runner && g.live) { n.runner = false; if (this.dodge(n)) return false; } n.state = 'fly'; const from = n.mesh.position.clone(), D = from.distanceTo(W.treeGroup.position); g.sound.giggle(from, n.i * .5, 1); g.sound.jingle(from, .8, 7); g.fx.burst(from, 26, 1);
    n.anim = { t: 0, d: 1.0 + D * .16, a: from, b: () => { this._seat(n, n.tmp || (n.tmp = V())); return n.tmp; }, h: .30 + D * .12, s0: n.mesh.scale.x, s1: .62, tum: 1, trail: 1, done: () => { n.state = 'ride'; W.riders.push({ slot: n.slot, mesh: n.mesh, off: 0 }); W.jolt(.03, .02, .6); g.fx.burst(n.mesh.position, 18, .7); g.landed(n); } }; return true;
  }
  _seat(n, out) { const [i, y, z] = this.g.w3.constructor.SEATS[n.slot], c = this.g.w3.train[i]; return out.set(0, y, z).applyQuaternion(c.mesh.quaternion).add(c.mesh.position); }
  dodge(n) {
    const g = this.g, c = g.w3.g.cam.position; let best = null; for (const [on, lp] of HOPS) { const o = g.w3.by[on], q = V(...lp).applyQuaternion(o.mesh.quaternion).add(o.mesh.position); if (V(0, 1, 0).applyQuaternion(o.mesh.quaternion).y < .95) continue; const a = q.distanceTo(n.p); if (a < .7) continue; const s = Math.abs(q.distanceTo(c) - 2.1) + rnd() * .8; if (!best || s < best.s) best = { s, on: o, lp: V(...lp) }; } if (!best) return false; const from = n.mesh.position.clone(); n.on = best.on; n.lp = best.lp; n.cov = null; n.lie = 0; n.perched = true; n.state = 'fly'; g.sound.giggle(from, 3, 1); g.dodged(n);
    n.anim = { t: 0, d: .8, a: from, b: () => this.place(n), h: .55, s0: 1, s1: 1, tum: 1, done: () => { n.state = 'seen'; n.seenT = 0; g.sound.hit('soft', .3, n.p); } }; return true;
  }
  // ---- helpers for the listen button and the hints
  nearest(p) { let b = null, bd = 99; for (const n of this.all) { if (n.state !== 'hid' && n.state !== 'seen') continue; const d = n.p.distanceTo(p); if (d < bd) { bd = d; b = n; } } return b; }
  wiggle(n, k = 1) {   // something stirs under there
    const g = this.g, s = n.sp, b = s.slide ? g.ph.get(s.on) : n.cov ? n.cov.o.b : null; if (n.state === 'hid' && b && !b.held && b.w < 12 && b.body.isDynamic()) { b.body.wakeUp(); const w = b.w * k; b.body.applyImpulse({ x: (rnd() - .5) * .22 * w, y: (s.slide ? 0 : .55) * w, z: (rnd() - .5) * .22 * w }, true); if (s.slide) { const f = V(0, 0, .35 * w).applyQuaternion(n.on.mesh.quaternion); b.body.applyImpulse(f, true); } b.shy = .9; } else if (n.state === 'hid' && (s.cur !== undefined || s.sheet)) { this.poke.push({ x: n.p.x + (s.cur < 2 ? 0 : s.sheet ? 0 : .05), y: n.p.y + (s.sheet ? .035 : .06), z: n.p.z + (s.cur < 2 ? .09 : 0), r: s.sheet ? .055 : .06, t: .5 }); const c = s.sheet ? g.w3.cloth.blanket : g.w3.cloth.curtains[s.cur]; c.wake(); } else n.hopT = 0;
  }
  _visible(n) { const g = this.g, c = g.w3.g.cam, e = V().copy(n.p); e.y += .08; const d = e.clone().sub(c.position), L = d.length(); if (L > 2.8) return false; const q = e.clone().project(c); if (Math.abs(q.x) > .92 || Math.abs(q.y) > .92 || q.z > 1) return false; return this._free(c.position, d.multiplyScalar(1 / L), L - .09, n); }
  // ---- every frame
  update(dt, t) {
    const g = this.g, W = g.w3, cam = W.g.cam.position; this.tick++; for (let i = this.poke.length; i--;) if ((this.poke[i].t -= dt) < 0) this.poke.splice(i, 1); let moved = false;
    for (const n of this.all) {
      const m = n.mesh; if (n.state === 'ride' || n.state === 'none') continue; if (n.anim) { moved = true; const a = n.anim; a.t += dt; if (a.t < 0) { this._seat(n, m.position); continue; } const k = Math.min(1, a.t / a.d), b = a.b(), e = ease(k) * .55 + k * .45; m.visible = true; m.position.lerpVectors(a.a, b, e); m.position.y = Math.min(2.45, m.position.y + 4 * a.h * k * (1 - k)); const s = a.s0 + (a.s1 - a.s0) * k; m.scale.setScalar(s); m.quaternion.setFromAxisAngle(UP, n.look + k * 7).multiply(new T.Quaternion().setFromAxisAngle(V(1, 0, 0), a.tum * 6.2832 * ease(k))); if (a.trail && this.tick % 2 === 0) g.fx.trail(m.position); if (k >= 1) { n.anim = null; a.done(); } continue; }
      this.place(n); const cov = this.covered(n), s = n.sp; if (n.state === 'hid') {
        m.visible = !cov; if (n.cov || s.slide || s.sheet) { if (!cov) this._reveal(n); } else if ((this.tick + n.i) % 7 === 0) { if (this._visible(n)) { n.seenT += dt * 7; if (n.seenT > .32) this._reveal(n); } else n.seenT = 0; }
      } else if (cov) { n.state = 'hid'; m.visible = false; n.lie = s.lie ? 1 : 0; n.pop = 1; continue; }
      if (!m.visible) continue; if (n.pop < 1) { n.pop = Math.min(1, n.pop + dt * 2.6); moved = true; } const want = n.state === 'seen' ? Math.atan2(cam.x - n.p.x, cam.z - n.p.z) : n.yaw + (n.on ? Math.atan2(2 * (m.parent ? n.on.mesh.quaternion.y * n.on.mesh.quaternion.w : 0), 1 - 2 * n.on.mesh.quaternion.y ** 2) : 0) * (s.lp ? 1 : 0); let dy = want - n.look; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); n.look += dy * Math.min(1, dt * 7);
      n.hopT -= dt; if (n.hopT < -.45) n.hopT = 2.5 + rnd() * 4; const j = n.hopT < 0 ? Math.sin(-n.hopT / .45 * Math.PI) : 0, el = n.pop < 1 ? 1 + .35 * Math.sin(n.pop * Math.PI * 2.5) * (1 - n.pop) : 1, stand = n.lie ? (n.state === 'seen' ? ease(n.pop) : 0) : 1; m.position.copy(n.p); m.position.y += (n.state === 'seen' ? .035 : .010) * j + (1 - stand) * .028 + (n.pop < 1 ? .10 * Math.sin(n.pop * Math.PI) : 0);
      m.quaternion.setFromAxisAngle(UP, n.look); if (stand < 1) m.quaternion.multiply(new T.Quaternion().setFromAxisAngle(V(1, 0, 0), -(1 - stand) * 1.5)); m.quaternion.multiply(new T.Quaternion().setFromAxisAngle(V(0, 0, 1), .06 * Math.sin(t * 2.3 + n.i) + j * .10)); m.scale.set(1 / Math.sqrt(el), el, 1 / Math.sqrt(el)); if (j) moved = true;
    }
    if (moved) W.g.shadowDirty = true; if (g.mode === 'play' && g.live) { this.idleT -= dt; if (this.idleT < 0) { this.idleT = 11 + rnd() * 9; const L = this.all.filter(n => n.state === 'hid' || n.state === 'seen'); if (L.length) { L.sort((a, b) => a.p.distanceTo(cam) - b.p.distanceTo(cam)); const n = L[Math.min(L.length - 1, Math.floor(rnd() * 2))]; g.sound.giggle(n.p, n.i * .5, .55); this.wiggle(n, .8); } } }
  }
  _reveal(n) {
    const g = this.g, s = n.sp; n.state = 'seen'; n.pop = 0; n.seenT = 0; n.hopT = 1.2; this.place(n); g.sound.giggle(n.p, n.i * .5, .9); g.fx.burst(n.p.clone().setY(n.p.y + .08), 8, .5); g.spotted(n);
    if (s.perch && !n.perched) { const o = g.w3.by[s.perch[0]], from = n.p.clone(); n.on = o; n.lp = V(...s.perch[1]); n.perched = true; n.cov = null; n.state = 'fly'; n.pop = 1; n.anim = { t: 0, d: .7, a: from, b: () => this.place(n), h: .35, s0: .8, s1: 1, tum: 1, done: () => { n.state = 'seen'; n.pop = 0; } }; }
  }
}
export { SPOTS };
