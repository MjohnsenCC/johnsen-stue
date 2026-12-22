// Picking things up, dragging furniture, pulling cloth, throwing and putting back.
import * as T from '../lib/three.js';
import { R, G, qmul, qaxis, qrot, qinv } from './phys.js';
const grp = (m, f) => (m << 16 | f) >>> 0, RAY = grp(G.HELD | G.DYN, 0xffff & ~G.PLAYER), clamp = (v, a, b) => v < a ? a : v > b ? b : v, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), len = v => Math.hypot(v.x, v.y, v.z);
const yawOf = q => 2 * Math.atan2(q.y, q.w);

export class Hands {
  constructor(g) { this.g = g; this.h = null; this.cool = []; this.ray = { o: V(), d: V(0, 0, -1) }; this.spin = 0; this.tilt = 0; this.moved = 0; this.push = 0; }
  // ---- what is under the finger? rad: finger radius as an angle
  pick(o, d, rad = .02, far = 3.4) {
    const ph = this.g.ph, W = this.g.w3, hit = ph.ray(o, d, far, null, RAY); let best = null; const small = h => h && h.o && h.o.r < .20 && h.o.w < 2;
    if (hit) best = { kind: hit.o ? 'obj' : 'room', b: hit.o, o: hit.o && hit.o.w3, t: hit.t, p: hit.p, n: hit.n, c: hit.c };
    if (!small(hit)) { const r = V(d.z, 0, -d.x).normalize(), u = V().crossVectors(r, d), q = V(); for (const k of [.5, 1]) { let bb = null; for (let i = 0; i < 8; i++) { const a = i * .7854; q.copy(d).addScaledVector(r, Math.cos(a) * rad * k).addScaledVector(u, Math.sin(a) * rad * k).normalize(); const h = ph.ray(o, q, far, null, RAY); if (small(h) && h.t < (hit ? hit.t + .25 : far) && (!bb || h.o.r < bb.o.r)) bb = h; } if (bb) { best = { kind: 'obj', b: bb.o, o: bb.o.w3, t: bb.t, p: bb.p, n: bb.n, near: 1 }; break; } } }
    const lim = best ? best.t : far, tree = best && best.b && best.b.id === 'tree'; const v = V(); let bo = null; for (const e of W.loose()) { v.copy(e.c).sub(o); const t = v.dot(d); if (t < .15 || t > far || t > lim + (tree ? .30 : .02)) continue; const off = Math.sqrt(Math.max(0, v.lengthSq() - t * t)), R0 = e.r + rad * t; if (off > R0) continue; const s = off / R0 + t * .25; if (!bo || s < bo.s) bo = { s, kind: 'loose', o: e.o, e, t, p: V().copy(o).addScaledVector(d, t) }; } if (bo) best = bo;
    let ct = best ? best.t - (best.kind === 'loose' ? .02 : .004) : far; for (const c of W.cloth.all) { const h = c.ray(o, d, ct); if (h) { if (best && best.near && h.t > best.t - .12) continue; ct = h.t; best = { kind: 'cloth', cloth: c, t: h.t, p: h.p, i: h.i }; } } return best;
  }
  get holding() { return !!this.h; }
  can(c) { return !!c && (c.kind === 'cloth' || c.kind === 'loose' || (c.kind === 'obj' && !c.b.def.static)); }
  // ---- begin
  grab(c, o, d) {
    if (this.h) this.release(null); const g = this.g; this.ray.o.copy(o); this.ray.d.copy(d); this.spin = this.tilt = 0; this.moved = 0; let b = c.b;
    if (c.kind === 'cloth') { if (!c.cloth.grab(c.p, c.cloth.kind === 'curtain' ? .16 : .11)) return false; this.h = { kind: 'cloth', cloth: c.cloth, A: V().copy(c.p), T: V().copy(c.p), t0: c.t, n: null }; if (c.cloth.kind === 'curtain') this.h.plane = c.cloth.k.ax === 'E' ? V(0, 0, 1) : V(1, 0, 0); g.sound.whoosh(c.p, .14); return true; }
    if (c.kind === 'loose') { b = g.w3.free(c.o); if (!b) return false; }
    const a = b.def, body = b.body; if (b.wall && body.isFixed()) { body.setBodyType(R.RigidBodyType.Dynamic, true); g.sound.click(b.cur.p, .5); b.off = true; }
    body.wakeUp(); const heavy = a.heavy || b.w > 12.5 || a.id === 'tree', mode = b.jt ? 'joint' : heavy ? 'drag' : 'carry', q = body.rotation(), p = body.translation(), at = c.kind === 'loose' ? p : c.p, A = qrot(qinv(q), { x: at.x - p.x, y: at.y - p.y, z: at.z - p.z });
    const up = qrot(q, { x: 0, y: 1, z: 0 }).y, h0 = b.home.q, upright = Math.abs(qrot(h0, { x: 0, y: 1, z: 0 }).y) > .98, qt = upright && !a.wall && up < .97 && b.snd !== 'cushion' && b.snd !== 'rubber' ? qaxis(0, 1, 0, yawOf(q)) : { x: q.x, y: q.y, z: q.z, w: q.w };
    this.h = { kind: 'obj', b, o: b.w3, mode, A, q: qt, yaw: g.pl.yaw, T: V(at.x, at.y, at.z), off: null, t: 0, vel: V(), shake: 0, air: 0, idle: 0, lastV: V(), at: V(at.x, at.y, at.z) }; b.held = mode; for (const k of b.cols) k.setCollisionGroups(g.ph._g(b, true));
    if (mode === 'carry') { body.setGravityScale(0, true); body.setAngularDamping(1); if (b.r < .16) body.enableCcd(true); g.sound.hit(b.snd, .10, at); } else if (mode === 'drag') { for (const k of b.cols) { k._f = k._f ?? k.friction(); k.setFriction(.10); k.setFrictionCombineRule(R.CoefficientCombineRule.Min); } g.sound.hit(b.snd, .14, at); } else g.sound.click(at, .25);
    if (a.id === 'cat') g.sound.meow(at, 1); this.aim(); const h = this.h; h.off = V(at.x, at.y, at.z).sub(h.goal); h.T.copy(at); return true;
  }
  // a moving hand lifts things off the surface and a little closer, a resting hand puts them down softly
  move(o, d, px) { this.ray.o.copy(o); this.ray.d.copy(d); this.moved += px; const h = this.h; if (h && h.mode === 'carry' && px > .4) { h.air = Math.min(1, h.air + px / 70); h.idle = 0; } }
  // ---- where should the held thing be?
  aim() {
    const h = this.h, { o, d } = this.ray, ph = this.g.ph; if (!h) return;
    if (h.kind === 'cloth') { if (h.plane) { const n = h.plane, dn = d.dot(n); let t = Math.abs(dn) > .05 ? V().copy(h.A).sub(o).dot(n) / dn : h.t0; if (t < .1 || t > 5) t = h.t0; h.T.copy(o).addScaledVector(d, t); h.T.addScaledVector(n, clamp(this.moved / 160, 0, 1) * .05); } else { const hit = ph.ray(o, d, 2.9, null, RAY); if (hit) h.T.set(hit.p.x + hit.n.x * .05, hit.p.y + .07 + hit.n.y * .03, hit.p.z + hit.n.z * .05); else h.T.copy(o).addScaledVector(d, Math.min(2.1, h.t0 + .3)); } h.goal = h.T; return; }
    const b = h.b, reach = h.mode === 'carry' ? 1.75 + b.r * .7 : 2.7, q = this._want(h), hit = ph.ray(o, d, 5, b, RAY); let G0;
    if (h.mode === 'joint') { const D = h.at.distanceTo(o); G0 = V().copy(o).addScaledVector(d, D); if (b.jt === 'slide') { const ax = qrot(b.home.q, { x: 0, y: 0, z: 1 }), den = d.x * ax.x + d.z * ax.z; if (Math.abs(d.y) > .12) { const t = (h.at.y - o.y) / d.y; if (t > 0 && t < 4) G0.copy(o).addScaledVector(d, t); } } h.goal = G0; return; }
    let dn = 9; const e = [0, 1, 2, 3, 4, 5, 6, 7].map(i => qrot(q, { x: (i & 1 ? b.hi[0] : b.lo[0]) - h.A.x, y: (i & 2 ? b.hi[1] : b.lo[1]) - h.A.y, z: (i & 4 ? b.hi[2] : b.lo[2]) - h.A.z })); for (const c of e) dn = Math.min(dn, c.y);
    if (h.mode === 'drag') { // furniture follows the finger across the floor at the height where it was touched
      const y = h.at.y, t = Math.abs(d.y) > .02 ? (y - o.y) / d.y : -1; if (t > .2 && t < 4.2) G0 = V().copy(o).addScaledVector(d, t); else G0 = V(o.x + d.x * 2.6, y, o.z + d.z * 2.6); const dx = G0.x - o.x, dz = G0.z - o.z, l = Math.hypot(dx, dz), m = Math.min(l, 3.2); G0.x = o.x + dx / l * m; G0.z = o.z + dz / l * m; if (d.y > .02 && b.w < 30) G0.y = Math.min(y + .5, y + (d.y - .02) * 1.4); h.goal = G0; return; }
    if (hit && hit.t < reach + .9) { let m = 9; const n = hit.n; for (const c of e) m = Math.min(m, c.x * n.x + c.y * n.y + c.z * n.z); const k = -m + .006; G0 = V(hit.p.x + n.x * k, hit.p.y + n.y * k, hit.p.z + n.z * k); const l = G0.distanceTo(o); if (l > reach + .5) G0.sub(o).multiplyScalar((reach + .5) / l).add(o); } else G0 = V().copy(o).addScaledVector(d, reach);
    const l = G0.distanceTo(o), mn = .34 + b.r * .55; if (l < mn) G0.sub(o).multiplyScalar(mn / Math.max(.05, l)).add(o); G0.y = Math.max(G0.y, .006 - dn); h.goal = G0;
  }
  _want(h) { const y = this.g.pl.yaw - h.yaw + this.spin; let q = qmul(qaxis(0, 1, 0, y), h.q); if (this.tilt) { const c = Math.cos(this.g.pl.yaw), s = Math.sin(this.g.pl.yaw); q = qmul(qaxis(c, 0, -s, this.tilt), q); } return q; }
  // ---- before every physics step
  step(dt) {
    for (let i = this.cool.length; i--;) { const c = this.cool[i]; if ((c.t -= dt) < 0) { if (!c.b.dead && !c.b.held) { for (const k of c.b.cols) k.setCollisionGroups(this.g.ph._g(c.b)); c.b.body.enableCcd(c.b.w < .3); } this.cool.splice(i, 1); } }
    const h = this.h; if (!h) return; if (h.kind === 'cloth') { h.cloth.drag(h.T); return; } const b = h.b, body = b.body; if (b.dead) { this.h = null; return; } h.t += dt; if (body.isSleeping()) body.wakeUp();
    const w = Math.exp(-this.moved / 85), goal = V().copy(h.goal); if (h.off) goal.addScaledVector(h.off, w); if (h.mode === 'carry') { goal.y += .035 * Math.min(1, h.t * 5) * w; h.idle += dt; if (h.idle > .16) h.air *= Math.exp(-dt / .22); if (h.air > .002) { const k = h.air * (.07 + Math.min(.6, b.r) * .42), d = this.ray.d; goal.x -= d.x * k; goal.y += -d.y * k * .8 + h.air * .035; goal.z -= d.z * k; } } h.T.lerp(goal, 1 - Math.exp(-dt * 22));
    const p = body.translation(), q = body.rotation(), r = qrot(q, h.A), v = body.linvel();
    if (h.mode === 'carry') {
      const W = this._want(h), rw = qrot(W, h.A), k = 15, mx = 6.5 / (1 + b.w * .16); let vx = (h.T.x - rw.x - p.x) * k, vy = (h.T.y - rw.y - p.y) * k, vz = (h.T.z - rw.z - p.z) * k, l = Math.hypot(vx, vy, vz); if (l > mx) { const s = mx / l; vx *= s; vy *= s; vz *= s; } const acc = 170 / (1 + b.w * .5) * dt; let dx = vx - v.x, dy = vy - v.y, dz = vz - v.z; l = Math.hypot(dx, dy, dz); if (l > acc) { const s = acc / l; dx *= s; dy *= s; dz *= s; } body.setLinvel({ x: v.x + dx, y: v.y + dy, z: v.z + dz }, true);
      let e = qmul(W, qinv(q)); if (e.w < 0) e = { x: -e.x, y: -e.y, z: -e.z, w: -e.w }; const an = 2 * Math.acos(Math.min(1, e.w)), s = Math.sqrt(Math.max(1e-9, 1 - e.w * e.w)), sp = Math.min(an * 13, 11 / (1 + b.w * .12)) / s, cur = body.angvel(), f = .55; body.setAngvel({ x: cur.x + (e.x * sp - cur.x) * f, y: cur.y + (e.y * sp - cur.y) * f, z: cur.z + (e.z * sp - cur.z) * f }, true);
      if (b.def.rattle) { const ac = Math.hypot(v.x - h.lastV.x, v.y - h.lastV.y, v.z - h.lastV.z); h.shake = h.shake * .92 + ac; if (h.shake > 4.2) { h.shake = 0; this.g.sound.hit('box', .25, p, { pitch: 1.5 }); this.g.sound.hit('tick', .14, p, { pitch: .5 }); } } h.lastV.set(v.x, v.y, v.z);
    } else {
      const av = body.angvel(), vx = v.x + av.y * r.z - av.z * r.y, vy = v.y + av.z * r.x - av.x * r.z, vz = v.z + av.x * r.y - av.y * r.x, ax = p.x + r.x, ay = p.y + r.y, az = p.z + r.z, F = b.jt === 'ball' ? 14 : b.jt ? 95 : b.def.id === 'tree' ? 150 : 420, mx = b.jt ? 2.2 : 1.9 / (1 + b.w * .012), k = b.jt ? 9 : 7; let wx = (h.T.x - ax) * k, wy = (h.T.y - ay) * k, wz = (h.T.z - az) * k; let l = Math.hypot(wx, wy, wz); if (l > mx) { const s = mx / l; wx *= s; wy *= s; wz *= s; } if (!b.jt && b.w > 30) wy = Math.min(wy, 0) * 0; const me = b.jt ? b.w * .5 : b.w * .75; let jx = (wx - vx) * me, jy = b.jt === 'ball' ? (wy - vy) * me : !b.jt && b.w < 30 && wy > .1 ? Math.min(b.w * 6 * dt, (wy - vy) * me * .3) : 0, jz = (wz - vz) * me; l = Math.hypot(jx, jy, jz); const mxj = F * dt; if (l > mxj) { const s = mxj / l; jx *= s; jy *= s; jz *= s; }
      const py = b.jt ? ay : Math.min(ay, p.y + (b.lo[1] + b.hi[1]) * .5 * .35); body.applyImpulseAtPoint({ x: jx, y: 0, z: jz }, { x: ax, y: py, z: az }, true); if (jy) body.applyImpulseAtPoint({ x: 0, y: jy, z: 0 }, { x: ax, y: ay, z: az }, true);
      if (!b.jt) { body.setAngvel({ x: av.x * .96, y: av.y * .985, z: av.z * .96 }, true); const s = Math.hypot(v.x, v.z) + Math.abs(av.y) * .4; if (s > .05 && p.y + b.lo[1] < .12) { const n = clamp(s * .30 * Math.min(1.5, .35 + b.w / 45), 0, .55); this.g.sound.scrape(b.id, b.snd === 'sofa' ? 'sofa' : 'wood', n * .9, { x: ax, y: .1, z: az }); this.g.noise(n * dt * 1.15, 'drag'); this.dragging = s; } } else if (b.jt === 'slide') { const s = Math.hypot(v.x, v.z); if (s > .06) { this.g.sound.scrape(b.id, 'wood', Math.min(.35, s * .28), { x: ax, y: ay, z: az }); this.g.noise(s * dt * .10, 'drag'); } } else if (b.jt === 'hinge' && Math.abs(av.y) > .25) { b.cr = (b.cr || 0) - dt; if (b.cr < 0) { b.cr = .75; this.g.sound.creak(p, Math.min(.6, Math.abs(av.y) * .3)); this.g.noise(.025, 'drag'); } }
    }
  }
  // ---- let go; f: flick velocity in the world or null
  release(f) {
    const h = this.h; if (!h) return null; this.h = null; if (h.kind === 'cloth') { h.cloth.release(); return h; } const b = h.b, body = b.body, g = this.g; b.held = null; if (b.dead) return h;
    if (h.mode === 'carry') { body.setGravityScale(1, true); body.setAngularDamping(b.def.soft ? 1.4 : .35); const v = body.linvel(); if (f) { const l = f.length(), k = Math.min(l, 7.5 / (1 + b.w * .22)) / (l || 1); body.setLinvel({ x: f.x * k, y: f.y * k, z: f.z * k }, true); body.setAngvel({ x: f.z * k * .5, y: (Math.random() - .5) * 3, z: -f.x * k * .5 }, true); if (l * k > 2.2) g.sound.whoosh(body.translation(), Math.min(.5, l * k * .07)); } else body.setLinvel({ x: v.x * .35, y: Math.min(0, v.y * .3), z: v.z * .35 }, true); b.thrown = f && f.length() > 2 ? 1 : 0; }
    else if (h.mode === 'drag') for (const k of b.cols) { k.setFriction(k._f); k.setFrictionCombineRule(R.CoefficientCombineRule.Average); }
    if (b.wall && this._rehang(b)) return h; if (g.w3.catchLoose(b)) return h; this.cool.push({ b, t: .45 }); return h;
  }
  _rehang(b) { const p = b.body.translation(), q = b.body.rotation(), H = b.home, d = Math.hypot(p.x - H.p.x, p.y - H.p.y, p.z - H.p.z), a = Math.abs(q.x * H.q.x + q.y * H.q.y + q.z * H.q.z + q.w * H.q.w); if (d > .24 || a < .80) return false; b.body.setBodyType(R.RigidBodyType.Fixed, true); for (const k of b.cols) k.setCollisionGroups(this.g.ph._g(b)); b.tween = { t: 0, p0: { x: p.x, y: p.y, z: p.z }, q0: { x: q.x, y: q.y, z: q.z, w: q.w } }; b.off = false; this.g.sound.click(H.p, .45, .8); return true; }
  // things gliding back to their hook
  glide(dt) { for (const b of this.g.ph.list) { const w = b.tween; if (!w) continue; w.t = Math.min(1, w.t + dt * 5); const k = w.t * w.t * (3 - 2 * w.t), H = b.home, p = { x: w.p0.x + (H.p.x - w.p0.x) * k, y: w.p0.y + (H.p.y - w.p0.y) * k, z: w.p0.z + (H.p.z - w.p0.z) * k }, s = w.q0.x * H.q.x + w.q0.y * H.q.y + w.q0.z * H.q.z + w.q0.w * H.q.w < 0 ? -1 : 1, q = { x: w.q0.x + (H.q.x * s - w.q0.x) * k, y: w.q0.y + (H.q.y * s - w.q0.y) * k, z: w.q0.z + (H.q.z * s - w.q0.z) * k, w: w.q0.w + (H.q.w * s - w.q0.w) * k }, l = Math.hypot(q.x, q.y, q.z, q.w); q.x /= l; q.y /= l; q.z /= l; q.w /= l; b.body.setTranslation(p, false); b.body.setRotation(q, false); b.prev = b.cur; b.cur = { p, q }; b.moving = true; if (w.t >= 1) { b.tween = null; b.settle = 2; } } }
}
