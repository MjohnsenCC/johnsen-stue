// Rigid bodies for everything in the house. Knows nothing about rendering, so it also runs offline to find resting poses.
import R from '../lib/rapier.mjs';
export { R };
const D = Math.PI / 180, X = E => E - 2.26, Z = N => 2.2425 - N;
export const qmul = (a, b) => ({ x: a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, y: a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, z: a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w, w: a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z });
export const qaxis = (x, y, z, a) => { const s = Math.sin(a / 2); return { x: x * s, y: y * s, z: z * s, w: Math.cos(a / 2) }; };
export const qrot = (q, v) => { const tx = 2 * (q.y * v.z - q.z * v.y), ty = 2 * (q.z * v.x - q.x * v.z), tz = 2 * (q.x * v.y - q.y * v.x); return { x: v.x + q.w * tx + q.y * tz - q.z * ty, y: v.y + q.w * ty + q.z * tx - q.x * tz, z: v.z + q.w * tz + q.x * ty - q.y * tx }; };
export const qinv = q => ({ x: -q.x, y: -q.y, z: -q.z, w: q.w });
const yxz = (rx, ry, rz) => qmul(qmul(qaxis(0, 1, 0, ry * D), qaxis(1, 0, 0, rx * D)), qaxis(0, 0, 1, rz * D)), xyz = (rx, ry, rz) => qmul(qmul(qaxis(1, 0, 0, rx * D), qaxis(0, 1, 0, ry * D)), qaxis(0, 0, 1, rz * D));
export const poseOf = a => ({ p: { x: a.p[0], y: a.p[1], z: a.p[2] }, q: yxz(a.rx || 0, (a.y || 0) + (a.ry || 0), a.rz || 0) });
export const G = { STATIC: 1, DYN: 2, PLAYER: 4, HELD: 8, LIGHT: 16, SOFT: 32 }, grp = (m, f) => (m << 16 | f) >>> 0;
// twins get a number behind their name
export function nameAssets(room) { const names = {}; for (const a of room.assets) { if (a.lib) continue; a.id = names[a.n] ? a.n + names[a.n] : a.n; names[a.n] = (names[a.n] || 0) + 1; } }
const ALL = 0xffff;
const REST = { ball: .1, cushion: .04, soft: .05, sofa: .05, gift: .08, box: .08, wicker: .1, wood: .08, ceramic: .1, glass: .12, metal: .18, plastic: .22, tick: .3, rubber: .45, frame: .1, bell: .2, tv: .05 };

export class Phys {
  static async init() { await R.init(); }
  constructor(room, rest) {
    const w = this.w = new R.World({ x: 0, y: -9.81, z: 0 }); w.timestep = 1 / 60; w.numSolverIterations = 4; this.room = room; this.bodies = new Map(); this.byHandle = new Map(); this.list = []; this.statics = []; this.time = 0; this.onHit = null; this.rest = rest || {};
    this._house(); nameAssets(room); for (const a of room.assets) if (!a.lib && !a.static) this.add(a, a.id);
    this._joints();
  }
  box(E0, E1, N0, N1, h0, h1, fr = .8, tag = 'wall') { const c = R.ColliderDesc.cuboid((E1 - E0) / 2, (h1 - h0) / 2, (N1 - N0) / 2).setTranslation(X((E0 + E1) / 2), (h0 + h1) / 2, Z((N0 + N1) / 2)).setFriction(fr).setRestitution(.05).setCollisionGroups(grp(G.STATIC, ALL)); const k = this.w.createCollider(c); this.statics.push({ tag, b: [X((E0 + E1) / 2), (h0 + h1) / 2, Z((N0 + N1) / 2), (E1 - E0) / 2, (h1 - h0) / 2, (N1 - N0) / 2, 1, 0, 0, 0, 1, 0, 0, 0, 1, Math.hypot(E1 - E0, h1 - h0, N1 - N0) / 2] }); return k; }
  _house() {
    const b = (...a) => this.box(...a); this.floor = b(-.6, 9, -2.2, 6, -.6, 0, .9, 'floor');
    b(-.6, 0, -.3, 2.56, 0, 2.7); b(-.6, 0, 3.42, 5, 0, 2.7); b(-.6, 0, 2.56, 3.42, 0, .48); b(-.6, 0, 2.56, 3.42, 2.15, 2.7); b(-.6, -.065, 2.56, 3.42, .48, 2.15);       // west wall and window
    b(-.3, 1.0, 4.485, 5, 0, 2.7); b(2.46, 4.75, 4.485, 5, 0, 2.7); b(1.0, 2.46, 4.485, 5, 0, .80); b(1.0, 2.46, 4.485, 5, 2.30, 2.7); b(1.0, 2.46, 4.55, 5, .80, 2.30);   // north wall and window
    b(-.3, 3.32, -.5, 0, 0, 2.7); b(4.12, 4.75, -.12, 0, 0, 2.7); b(3.32, 4.12, -.12, 0, 2.03, 2.7);                                                                           // south wall, door hole
    b(4.52, 4.75, -.36, 1.10, 0, 2.7); b(4.52, 4.75, 3.39, 5.2, 0, 2.7); b(4.52, 4.75, 1.10, 3.39, 2.20, 2.7);                                                             // wide opening
    b(-.3, 4.75, -.2, 4.7, 2.59, 3, .5, 'ceiling'); b(4.6, 8.3, -.6, 5.4, 2.55, 3, .5, 'ceiling'); b(2.9, 4.6, -1.6, -.1, 2.4, 2.8, .5, 'ceiling');
    b(8.05, 8.6, -.6, 5.4, 0, 2.7); b(4.6, 8.3, -.9, -.35, 0, 2.7); b(4.6, 8.3, 5.15, 5.6, 0, 2.7);                                                                       // next room
    b(4.40, 4.75, -1.7, -.36, 0, 2.7); b(2.6, 3.05, -1.7, -.12, 0, 2.7); b(2.6, 4.75, -2, -1.35, 0, 2.7);                                                                 // hallway
    this.sillN = b(.87, 2.59, 4.31, 4.56, .762, .80, .5, 'sill'); this.sillW = b(-.08, .105, 2.46, 3.52, .445, .48, .5, 'sill');
  }
  add(a, id, pose) {
    const P = pose || this._rest(id) || poseOf(a), wall = !!a.wall, d = (wall || a.fixed ? R.RigidBodyDesc.fixed() : R.RigidBodyDesc.dynamic()).setTranslation(P.p.x, P.p.y, P.p.z).setRotation(P.q).setLinearDamping(a.ball ? .35 : .06).setAngularDamping(a.ball ? .5 : a.soft ? 1.4 : .35).setCanSleep(true); if (a.w < .3 && !wall) d.setCcdEnabled(true); const body = this.w.createRigidBody(d);
    const o = { id, def: a, body, w: a.w || .1, cols: [], home: poseOf(a), rest: P, wall, held: null, snd: a.snd || 'wood', r: .1, prev: null, cur: null, lv: { x: 0, y: 0, z: 0 }, av: { x: 0, y: 0, z: 0 }, light: a.w < .25 }; let V = 0; const vol = c => c[0] === 'b' ? 8 * c[4] * c[5] * c[6] : c[0] === 'c' ? 2 * Math.PI * c[4] * c[5] ** 2 : c[0] === 's' ? 4.19 * c[4] ** 3 : .05; for (const c of a.c) V += vol(c);
    const lo = [9, 9, 9], hi = [-9, -9, -9]; for (const c of a.c) {
      let k; if (c[0] === 'b') k = R.ColliderDesc.cuboid(c[4], c[5], c[6]).setRotation(xyz(c[7], c[8], c[9])); else if (c[0] === 'c') k = R.ColliderDesc.cylinder(c[4], c[5]).setRotation(xyz(c[6], 0, c[8])); else if (c[0] === 's') k = R.ColliderDesc.ball(c[4]); else k = R.ColliderDesc.convexHull(new Float32Array(c.slice(1))); if (!k) continue; if (c[0] !== 'h') k.setTranslation(c[1], c[2], c[3]);
      k.setFriction(a.fr ?? .6).setRestitution(a.bounce ?? REST[o.snd] ?? .1).setDensity(a.com ? 0 : a.w / V).setCollisionGroups(this._g(o)); if (a.id === 'tree' && c[0] === 'h') k.setSensor(false).setFriction(.2); const col = this.w.createCollider(k, body); o.cols.push(col); this.byHandle.set(col.handle, o);
      const e = c[0] === 'b' ? [c[4], c[5], c[6]] : c[0] === 'c' ? [c[5], c[4], c[5]] : c[0] === 's' ? [c[4], c[4], c[4]] : null; if (e) { const q = c[0] === 'b' ? xyz(c[7], c[8], c[9]) : c[0] === 'c' ? xyz(c[6], 0, c[8]) : { x: 0, y: 0, z: 0, w: 1 }; for (let s = 0; s < 8; s++) { const v = qrot(q, { x: s & 1 ? e[0] : -e[0], y: s & 2 ? e[1] : -e[1], z: s & 4 ? e[2] : -e[2] }), t = [v.x + c[1], v.y + c[2], v.z + c[3]]; for (let i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], t[i]); hi[i] = Math.max(hi[i], t[i]); } } } else for (let i = 1; i < c.length; i += 3) for (let j = 0; j < 3; j++) { lo[j] = Math.min(lo[j], c[i + j]); hi[j] = Math.max(hi[j], c[i + j]); }
    }
    o.lo = lo; o.hi = hi; o.r = Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) / 2; if (a.com) { const s = [0, 1, 2].map(i => hi[i] - lo[i]), m = a.w / 12, k = a.heavy || a.id === 'tree' ? 1.3 : 1; body.setAdditionalMassProperties(a.w, { x: a.com[0], y: a.com[1], z: a.com[2] }, { x: m * (s[1] ** 2 + s[2] ** 2) * k, y: m * (s[0] ** 2 + s[2] ** 2) * k, z: m * (s[0] ** 2 + s[1] ** 2) * k }, { x: 0, y: 0, z: 0, w: 1 }, true); }
    o.cur = { p: { ...P.p }, q: { ...P.q } }; o.prev = { p: { ...P.p }, q: { ...P.q } }; this.bodies.set(id, o); this.list.push(o); return o;
  }
  _g(o, held) { const a = o.def; if (held) return grp(G.HELD, G.STATIC | G.DYN | G.LIGHT); if (a.nocol) return grp(G.SOFT, G.HELD | G.STATIC); return grp(o.w < .3 && !a.wall ? G.LIGHT : G.DYN, ALL & ~(o.w < .3 ? G.PLAYER : 0)); }
  _rest(id) { const r = this.rest[id]; return r ? { p: { x: r[0], y: r[1], z: r[2] }, q: { x: r[3], y: r[4], z: r[5], w: r[6] } } : null; }
  remove(o) { for (const c of o.cols) this.byHandle.delete(c.handle); this.w.removeRigidBody(o.body); this.bodies.delete(o.id); this.list.splice(this.list.indexOf(o), 1); o.dead = true; }
  get(id) { return this.bodies.get(id); }
  // everything back to where it stood. Two weightless steps in between let the engine find out again what lies on what;
  // without them a jar now and then dropped through the table when it woke up
  reset() {
    const z = { x: 0, y: 0, z: 0 }, w = this.w, g = w.gravity, put = first => { for (const o of this.list) { const b = o.body, P = o.rest; if (first) { o.held = null; o.tween = null; o.off = false; if (o.wall && !b.isFixed()) b.setBodyType(R.RigidBodyType.Fixed, true); for (const c of o.cols) c.setCollisionGroups(this._g(o)); } b.setTranslation(P.p, true); b.setRotation(P.q, true); if (!o.wall) { b.setLinvel(z, true); b.setAngvel(z, true); b.setGravityScale(1, true); } o.prev = o.cur = { p: { ...P.p }, q: { ...P.q } }; o.moving = false; o.settle = 2; } };
    put(true); w.gravity = z; w.timestep = 1 / 240; for (let i = 0; i < 2; i++) { w.step(); put(); } w.gravity = g; w.step(); put(); this.sleepAll();
  }
  _joints() {
    const w = this.w, anchor = (x, y, z, q) => w.createRigidBody(R.RigidBodyDesc.fixed().setTranslation(x, y, z).setRotation(q || { x: 0, y: 0, z: 0, w: 1 }));
    for (const o of this.list) {
      const a = o.def, h = o.home; if (a.slide) { const b = this.get('bench'), inv = qinv(b.home.q), d = qrot(inv, { x: h.p.x - b.home.p.x, y: h.p.y - b.home.p.y, z: h.p.z - b.home.p.z }), j = R.JointData.prismatic(d, { x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: 1 }); j.limitsEnabled = true; j.limits = [0, a.slide]; o.joint = w.createImpulseJoint(j, b.body, o.body, true); o.joint.setContactsEnabled(false); o.body.setLinearDamping(4); o.jt = 'slide'; }
      if (a.hinge) { const f = anchor(h.p.x, h.p.y, h.p.z), q0 = h.q, j = R.JointData.revolute({ x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: 0 }, { x: 0, y: 1, z: 0 }); f.setRotation(q0, false); j.limitsEnabled = true; j.limits = [a.lim[0] * D, a.lim[1] * D]; o.joint = w.createImpulseJoint(j, f, o.body, true); o.body.setAngularDamping(2.2); o.jt = 'hinge'; }
      if (a.ball) { const f = anchor(h.p.x, h.p.y, h.p.z); o.joint = w.createImpulseJoint(R.JointData.spherical({ x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: 0 }), f, o.body, true); o.jt = 'ball'; }
    }
  }
  sleepAll() { for (const o of this.list) if (o.body.isDynamic()) o.body.sleep(); }
  // one fixed step; reports how hard every awake body was stopped
  step(dt = 1 / 60) {
    const w = this.w; w.timestep = dt; const act = this.active || (this.active = []); act.length = 0; for (const o of this.list) { if (!o.body.isDynamic() || o.body.isSleeping()) { if (o.moving) { o.prev = o.cur; o.moving = false; } continue; } const v = o.body.linvel(), a = o.body.angvel(); o.lv.x = v.x; o.lv.y = v.y; o.lv.z = v.z; o.av.x = a.x; o.av.y = a.y; o.av.z = a.z; act.push(o); }
    w.step(); this.time += dt; const g = -9.81 * dt; for (const o of this.list) {
      if (!o.body.isDynamic() || o.body.isSleeping()) continue; const p = o.body.translation(), q = o.body.rotation(); o.prev = o.cur; o.cur = { p: { x: p.x, y: p.y, z: p.z }, q: { x: q.x, y: q.y, z: q.z, w: q.w } }; o.moving = true;
      if (this.onHit && act.includes(o)) { const v = o.body.linvel(), a = o.body.angvel(), gs = o.body.gravityScale(), dx = v.x - o.lv.x, up = v.y - o.lv.y - g * gs, dy = up > 0 ? Math.max(0, up - .19) : up, dz = v.z - o.lv.z, dv = Math.hypot(dx, dy, dz) + Math.hypot(a.x - o.av.x, a.y - o.av.y, a.z - o.av.z) * Math.min(.3, o.r) * .35; if (dv > .14 && !o.held) this.onHit(o, dv, Math.hypot(o.lv.x, o.lv.y, o.lv.z)); }
      // small things that keep trembling in a pile are calmed so that they can fall asleep
      if (!o.held && !o.motor) { const v = o.body.linvel(), a = o.body.angvel(); if (Math.abs(v.x) + Math.abs(v.y) + Math.abs(v.z) < .09 && Math.abs(a.x) + Math.abs(a.y) + Math.abs(a.z) < 3) { if ((o.still = (o.still || 0) + dt) > .5) { o.body.setLinvel({ x: v.x * .92, y: v.y, z: v.z * .92 }, false); o.body.setAngvel({ x: a.x * .86, y: a.y * .86, z: a.z * .86 }, false); } } else o.still = 0; }
      if (p.y < -1.5 || p.y > 6 || Math.abs(p.x) > 9 || Math.abs(p.z) > 6) { o.body.setTranslation(o.rest.p, true); o.body.setRotation(o.rest.q, true); o.body.setLinvel({ x: 0, y: 0, z: 0 }, true); o.body.setAngvel({ x: 0, y: 0, z: 0 }, true); }
    }
  }
  ray(o, d, far, except, groups) { const r = new R.Ray(o, d), h = this.w.castRayAndGetNormal(r, far, true, undefined, groups, undefined, except ? except.body || except : undefined); if (!h) return null; const t = h.timeOfImpact; return { t, n: h.normal, p: { x: o.x + d.x * t, y: o.y + d.y * t, z: o.z + d.z * t }, o: this.byHandle.get(h.collider.handle) || null, c: h.collider }; }
  // oriented boxes for the cloth solver
  boxes(filter) { const out = []; for (const o of this.list) { if (filter && !filter(o)) continue; const P = o.cur.p, Q = o.cur.q; for (const c of o.def.c) { let h, q; if (c[0] === 'b') { h = [c[4], c[5], c[6]]; q = qmul(Q, xyz(c[7], c[8], c[9])); } else if (c[0] === 'c') { h = [c[5] * .88, c[4], c[5] * .88]; q = qmul(Q, xyz(c[6], 0, c[8])); } else if (c[0] === 's') { h = [c[4] * .8, c[4] * .8, c[4] * .8]; q = Q; } else continue; const t = qrot(Q, { x: c[1], y: c[2], z: c[3] }), x = qrot(q, { x: 1, y: 0, z: 0 }), y = qrot(q, { x: 0, y: 1, z: 0 }), z = qrot(q, { x: 0, y: 0, z: 1 }); out.push([P.x + t.x, P.y + t.y, P.z + t.z, ...h, x.x, x.y, x.z, y.x, y.y, y.z, z.x, z.y, z.z, Math.hypot(...h)]); } } return out; }
}
