// Puts every modelled thing where it stands in the real room.
import * as T from '../lib/three.js';
import * as S from './shaders.js';
import { LAYER, MID, lin } from './gfx.js';
import { buildTree } from './tree.js';
import { Cloths } from './cloth.js';
import { qrot, nameAssets } from './phys.js';

const D2R = Math.PI / 180, V = (x, y, z) => new T.Vector3(x, y, z);
const BIG = new Set(['shell', 'sofa3', 'sofa2', 'seat', 'chair', 'ctable', 'stable', 'bench', 'drawer', 'tv', 'ac', 'dogs', 'painting', 'collage', 'plant', 'lamp', 'cushround', 'cushlinen', 'cushblue', 'cushwhite', 'gift1', 'gift2', 'sack', 'basket', 'tree', 'door', 'vase', 'ship1', 'ship2', 'ship3', 'ship4', 'ledge', 'pillar1', 'pillar2', 'cabinet', 'goldframe', 'whitebox', 'sconce', 'jar1', 'jar2', 'jar3', 'jar4', 'led1', 'led2', 'led3']);
const NOCAST = new Set(['shell', 'glass', 'lamp', 'lampcord', 'hook', 'cateye', 'jar1', 'jar2', 'jar3', 'jar4']);
export const W = (E, N, h) => V(E - 2.26, h, 2.2425 - N);

export class World3 {
  constructor(gfx) { this.g = gfx; this.objs = []; this.by = {}; this.flames = []; this.lib = {}; }
  build() {
    const g = this.g, sc = g.scene, U = g.U;
    // windows and television get their mirrors here
    const night = { tNight: U.tNight, uNight: U.uNight, uSnow: U.uSnow, uRain: { value: new T.Vector2() } }, wm = k => { const u = g.mirrorUniforms(); return [u, g.raw(S.VERT, S.WINDOW_F, { ...night, ...u })]; };
    const [uN, mN] = wm(), [uW, mW] = wm(); this.tvU = { ...g.mirrorUniforms(), uOn: { value: 0 } }; this.tvMat = g.raw(S.VERT, S.TV_F, this.tvU); const sp = { glassN: mN, glassW: mW, screen: this.tvMat };
    g.addMirror('N', () => ({ n: V(0, 0, 1), p: W(1.73, 4.55, 1.55), w: 1.0 }), uN, g.q > 0 ? 640 : 320); g.addMirror('W', () => ({ n: V(1, 0, 0), p: W(-.065, 2.99, 1.3), w: .9 }), uW, g.q > 0 ? 448 : 256);
    nameAssets(g.room); for (const a of g.room.assets) { if (a.lib) { this.lib[a.n] = a; continue; } this.add(a, sp); }
    const tv = this.by.tv.mesh; g.addMirror('T', () => { const n = V(0, 0, 1).applyQuaternion(tv.quaternion); return { n, p: V(0, .008, .0156).applyQuaternion(tv.quaternion).add(tv.position), w: .7 }; }, this.tvU, g.q > 0 ? 512 : 256); g.mirrors.T.hide = tv;
    this.sway = {}; for (const n of ['plant', 'vines']) { const o = this.by[n].mesh, m = g.swayMaterial(); this.sway[n] = m.uniforms.uSway.value; if (n === 'vines') m.uniforms.uSway.value.w = 9; o.material = o.material.map(q => q === g.uberTwo ? m : q); }
    this._occluders(); this._tree(); this._cat(); this._flames(); this._dust(); this.cloth = new Cloths(g); return this;
  }
  mesh(type, sp = {}) { const m = this.g.mesh[type], o = new T.Mesh(m.geo, m.materials.map(q => typeof q === 'string' ? sp[q] || this.g.uber : q)); return o; }
  add(a, sp) {
    const m = this.mesh(a.m, sp), o = { name: a.id || a.n, type: a.m, def: a, mesh: m }; m.position.set(...a.p); m.quaternion.setFromEuler(new T.Euler((a.rx || 0) * D2R, ((a.y || 0) + (a.ry || 0)) * D2R, (a.rz || 0) * D2R, 'YXZ')); m.userData.o = o; this.g.scene.add(m);
    if (BIG.has(a.m) || BIG.has(a.n)) m.layers.enable(LAYER.MIRROR); if (!NOCAST.has(a.m)) { m.layers.enable(LAYER.LAMPSH); if (a.m !== 'tree' && !a.m.startsWith('o_') && a.w > .2) m.layers.enable(LAYER.TREESH); } if (a.m === 'glass') { m.layers.enable(LAYER.MIRROR); m.renderOrder = -1; }
    this.objs.push(o); this.by[o.name] = o; return o;
  }
  spawn(type, name) { const a = { ...this.lib[type], n: name || type }; const m = this.mesh(type), o = { name: a.n, type, def: a, mesh: m }; m.userData.o = o; m.layers.enable(LAYER.LAMPSH); this.objs.push(o); this.by[a.n] = o; return o; }
  _occluders() {   // plain boxes stand in for the walls in the lamp's shadow map
    const M = new T.MeshBasicMaterial(), bx = (E0, E1, N0, N1, h0, h1) => { const m = new T.Mesh(new T.BoxGeometry(E1 - E0, h1 - h0, N1 - N0), M); m.position.copy(W((E0 + E1) / 2, (N0 + N1) / 2, (h0 + h1) / 2)); m.layers.set(LAYER.LAMPSH); this.g.scene.add(m); };
    bx(4.54, 4.74, 0, 1.09, 0, 2.6); bx(4.54, 4.74, 3.40, 4.6, 0, 2.6); bx(4.54, 4.74, 0, 4.6, 2.21, 2.6); bx(0, 3.31, -.10, -.02, 0, 2.6); bx(4.13, 4.6, -.10, -.02, 0, 2.6); bx(3.2, 4.2, -.10, -.02, 2.04, 2.6);
  }
  _tree() {
    const t = this.by.tree, grp = this.treeGroup = new T.Group(); grp.position.copy(t.mesh.position); this.g.scene.add(grp); this.tree = buildTree(this.g, grp); this.g.U.uTree.value.set(grp.position.x, 0, grp.position.z, 1);
    this.orn = this.tree.hooks.map((h, i) => { const o = this.spawn('o_' + h.type, 'orn' + i); o.hook = h; o.mesh.rotation.y = h.az + (h.type === 'flag' ? .9 : 0) + Math.sin(i * 5.3) * .5; o.mesh.position.copy(h.p).add(grp.position); o.mesh.layers.disable(LAYER.LAMPSH); this.g.scene.add(o.mesh); return o; });
    const s = this.star = this.spawn('star', 'star'); s.mesh.position.set(grp.position.x, 2.035, grp.position.z); s.mesh.rotation.y = Math.atan2(3.36, 1.7); this.g.scene.add(s.mesh); s.mesh.layers.enable(LAYER.MIRROR);
    this.train = ['engine', 'tender', 'wagonw', 'wagong', 'wagons'].map(n => { const o = this.spawn(n); this.g.scene.add(o.mesh); o.mesh.layers.enable(LAYER.MIRROR); return o; }); this.placeTrain(-1.05);
  }
  placeTrain(a) {   // a: angle of the engine on the ring of track
    const P = this.treeGroup.position, q = this.treeGroup.quaternion, r = .4265, off = [0, .128, .240, .360, .480]; this.trainA = a; this.train.forEach((o, i) => { if (o.free) return; const b = a - off[i] / r; o.mesh.position.set(Math.sin(b) * r, 1.4705, Math.cos(b) * r).applyQuaternion(q).add(P); o.mesh.rotation.set(0, b + Math.PI / 2, 0); if (q.w < .9999) o.mesh.quaternion.premultiply(q); });
  }
  _cat() {
    const c = this.by.cat, h = this.catHead = this.mesh('cathead'), e = [-1, 1].map(s => { const m = this.mesh('cateye'); m.position.set(s * .0254, .0446, .0515); m.rotation.set(-.08, s * .30, 0); h.add(m); return m; }), t = this.catTail = this.mesh('cattail'); this.catEyes = e; h.position.set(0, .295, .052); t.position.set(.037, .022, -.124); t.rotation.set(0, .9, 0); c.mesh.add(h, t); for (const m of [h, t]) m.layers.enable(LAYER.LAMPSH);
  }
  _flames() {
    const L = this.g.lights = []; const P = [];
    for (const o of this.objs) if (o.def.flame) { const f = { o, off: V(...o.def.flame), led: !!o.def.led, c: o.def.li, seed: P.length * 7.7, on: 1 }; o.flame = f; P.push(f); }
    // the shared slots: ten flames, wall sconce, television
    P.forEach((f, i) => { const k = f.led ? .030 : f.o.type.startsWith('jar') ? .018 : .016; f.l = { p: V(0, 0, 0), c: f.c.map(v => v * k), on: 1, range: f.led ? 2.1 : 1.6, power: k, r2: -(f.led ? .0014 : .0042) }; L.push(f.l); });
    this.sconceL = { p: V(0, 0, 0), c: [1, .74, .46].map(v => v * .10), on: 0, range: 3.2, power: .10, r2: .004 }; L.push(this.sconceL); this.tvL = { p: V(0, 0, 0), c: [1, .42, .12].map(v => v * .55), on: 0, range: 5.5, power: .5, r2: .10 }; L.push(this.tvL);
    const q = new T.InstancedBufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); q.setAttribute('uv', new T.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2)); q.setIndex([0, 1, 2, 0, 2, 3]); this.fP = new T.InstancedBufferAttribute(new Float32Array(P.length * 4), 4); this.fC = new T.InstancedBufferAttribute(new Float32Array(P.length * 4), 4); this.fP.setUsage(T.DynamicDrawUsage); this.fC.setUsage(T.DynamicDrawUsage); q.setAttribute('aP', this.fP); q.setAttribute('aC', this.fC); q.instanceCount = P.length;
    const m = this.flameMesh = new T.Mesh(q, this.g.raw(S.FLAME_V, S.FLAME_F, {}, { ...this.g.add })); m.frustumCulled = false; m.layers.set(LAYER.FX); m.renderOrder = 22; this.g.scene.add(m); this.flames = P;
  }
  _dust() {
    const n = 240, a = new Float32Array(n * 4); for (let i = 0; i < n * 4; i++) a[i] = (Math.sin(i * 91.7) * 43758.5) % 1 < 0 ? 1 + (Math.sin(i * 91.7) * 43758.5) % 1 : (Math.sin(i * 91.7) * 43758.5) % 1; const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('aP', new T.BufferAttribute(a, 4)); this.dustU = { uH: { value: 800 } };
    const m = new T.Points(g, this.g.raw(S.DUST_V, S.DUST_F, this.dustU, { ...this.g.add })); m.frustumCulled = false; m.layers.set(LAYER.FX); m.renderOrder = 30; this.g.scene.add(m);
  }
  updateFlames(t) {
    const p = this.fP.array, c = this.fC.array, v = V(0, 0, 0); let moved = false;
    this.flames.forEach((f, i) => {
      const m = f.o.mesh; v.copy(f.off).applyQuaternion(m.quaternion).add(m.position); if (v.distanceToSquared(f.l.p) > 4e-6) moved = true; f.l.p.copy(v); f.l.p.y += .010; const s = f.seed, fl = 1 + (f.led ? .07 : .16) * (Math.sin(t * 7.1 + s) * .5 + Math.sin(t * 12.7 + s * 2.1) * .3 + Math.sin(t * 3.3 + s * 1.3) * .4); f.l.fl = fl; f.l.on = f.on;
      p[i * 4] = v.x; p[i * 4 + 1] = v.y; p[i * 4 + 2] = v.z; p[i * 4 + 3] = (f.led ? .0125 : .0135) * (.96 + .08 * fl) * (f.on > .02 ? 1 : 0); const k = (f.led ? 9 : 11) * f.on * fl; c[i * 4] = k; c[i * 4 + 1] = k; c[i * 4 + 2] = k; c[i * 4 + 3] = s % 1;
    }); this.fP.needsUpdate = this.fC.needsUpdate = true; if (moved) this.g.clusterDirty = true;
  }
  // light levels of the whole room; k are 0..1 switches
  setLights({ lamp = 1, tree = 1, tv = 0, sconce = 0, violet = 1, hall = .0, candles = 1 }) {
    const g = this.g, U = g.U, c = [1, .82, .70], L = 6.2 * lamp; U.uLc.value.set(c[0] * L, c[1] * L, c[2] * L); g.setGI('lamp', c[0] * L * .40, c[1] * L * .40, c[2] * L * .40); U.uLampE.value.w = lamp * 1.0; U.uEm.value[1] = 60 * lamp;
    const tc = [1, .66, .31], K = 1.25 * tree; U.uTc.value.set(tc[0] * K, tc[1] * K, tc[2] * K); g.setGI('tree', tc[0] * K * .8, tc[1] * K * .8, tc[2] * K * .8); U.uFairy.value = 1.5 * tree; this.tree.glow.visible = tree > .01; if (this.tree.glow.material.uniforms.uGlowK) U.uGlowK.value = tree;
    const cd = (n, k, a) => g.setGI(n, k * a[0] * candles, k * a[1] * candles, k * a[2] * candles); cd('table', .13, [1, .55, .42]); cd('sill', .10, [1, .70, .36]); cd('pillar', .07, [1, .70, .36]); g.setGI('violet', .62 * violet, .38 * violet, 1.15 * violet); U.uEm.value[3] = 9 * violet; const hk = .52 + hall; g.setGI('hall', 1.5 * hk, 1.2 * hk, 1.05 * hk); U.uEm.value[2] = .25 + 7 * hall;
    g.setGI('sconce', .10 * sconce, .074 * sconce, .046 * sconce); this.sconceL.on = sconce; g.crystal2.uniforms.uLampE.value.w = sconce; U.uEm.value[4] = 26 * sconce + .12; g.setGI('tv', .55 * tv, .23 * tv, .066 * tv); this.tvL.on = tv; this.tvU.uOn.value = tv; g.setGI('sky', .010, .012, .020); this.state = { lamp, tree, tv, sconce, violet, hall, candles };
  }
  syncLights() {   // lights that hang on moving things
    const U = this.g.U, m = this.by.lamp.mesh, q = V(0, -.300, 0).applyQuaternion(m.quaternion).add(m.position); if (q.distanceToSquared(U.uLp.value) > 1e-7) { U.uLp.value.copy(q); this.g.shadowDirty = this.g.shadowStale = true; } U.uLampE.value.x = q.x; U.uLampE.value.y = q.y; U.uLampE.value.z = q.z;
    const s = this.by.sconce.mesh; q.set(0, 0, .04).applyQuaternion(s.quaternion).add(s.position); const u = this.g.crystal2.uniforms.uLampE.value; u.x = q.x; u.y = q.y; u.z = q.z; this.sconceL.p.copy(q).add(V(0, 0, .03).applyQuaternion(s.quaternion)); const tv = this.by.tv.mesh; this.tvL.p.set(0, -.05, .16).applyQuaternion(tv.quaternion).add(tv.position);
    const P = this.treeGroup.position, T3 = U.uTL.value, tq = this.treeGroup.quaternion; [[.55, .45], [1.05, .33], [1.68, .22]].forEach(([h, w], i) => { q.set(0, h, 0).applyQuaternion(tq).add(P); T3[i].set(q.x, q.y, q.z, w); }); if (Math.abs(U.uTree.value.x - P.x) + Math.abs(U.uTree.value.z - P.z) > .002) { U.uTree.value.x = P.x; U.uTree.value.z = P.z; this.g.treeShadowDirty = this.g.treeStale = this.g.shadowStale = true; }
  }
  // boxes that block bounced light
  giBoxes() {
    const out = [], m = new T.Matrix4(), l = new T.Matrix4(), e = new T.Euler(), q = new T.Quaternion(), p = V(0, 0, 0), one = V(1, 1, 1); for (const o of this.objs) { if (o.def.static || !o.def.c || o.type === 'lamp' || o.type.startsWith('o_') || o.gone) continue; for (const c of o.def.c) { let h; if (c[0] === 'b') h = [c[4], c[5], c[6]]; else if (c[0] === 'c') h = [c[5] * .85, c[4], c[5] * .85]; else continue; if (h[0] * h[1] * h[2] < .00035 || Math.max(...h) < .10) continue; const r = c[0] === 'b' ? [c[7], c[8], c[9]] : [c[6], 0, c[8]]; e.set(r[0] * D2R, r[1] * D2R, r[2] * D2R, 'XYZ'); l.compose(p.set(c[1], c[2], c[3]), q.setFromEuler(e), one); o.mesh.updateMatrixWorld(); m.multiplyMatrices(o.mesh.matrixWorld, l); const a = m.elements; out.push([a[12], a[13], a[14], ...h, a[0], a[1], a[2], a[4], a[5], a[6], a[8], a[9], a[10], Math.hypot(...h)]); } } this.g.giBoxes(out);
  }
  // ---------------------------------------------------------------- life: physics poses, loose things on the tree, the train
  attach(ph) { this.ph = ph; for (const o of this.objs) { const b = ph.get(o.name); if (b) { o.b = b; b.w3 = o; this._pose(o, b.cur); } } this.target = { ...this.state }; this.swayV = { x: 0, z: 0 }; this.trainV = 0; this.trainGo = .30; this.riders = []; this.syncTree(true); }
  _pose(o, c) { o.mesh.position.set(c.p.x, c.p.y, c.p.z); o.mesh.quaternion.set(c.q.x, c.q.y, c.q.z, c.q.w); }
  sync(al) {
    let big = 0, any = 0; for (const b of this.ph.list) { const o = b.w3; if (!o || (!b.moving && !b.settle)) continue; if (b.settle) b.settle--; const p = b.prev, c = b.moving ? b.cur : (b.prev = b.cur), m = o.mesh; if (p === c) this._pose(o, c); else { const s = p.q.x * c.q.x + p.q.y * c.q.y + p.q.z * c.q.z + p.q.w * c.q.w < 0 ? -1 : 1, i = 1 - al; m.position.set(p.p.x * i + c.p.x * al, p.p.y * i + c.p.y * al, p.p.z * i + c.p.z * al); m.quaternion.set(p.q.x * i * s + c.q.x * al, p.q.y * i * s + c.q.y * al, p.q.z * i * s + c.q.z * al, p.q.w * i * s + c.q.w * al).normalize(); } any++; if (b.moving) b.settle = 2; this.moving(m); if (b.r > .16 && !b.jt) big++; }
    if (any) this.g.shadowDirty = this.g.treeShadowDirty = true; this._calm(any); if (big) { this.giT = .25; } else if (this.giT > 0 && (this.giT -= .016) <= 0) { this.giBoxes(); this.g.envDirty = true; } return any;
  }
  // the whole room as it was on the photographs
  reset() {
    for (const o of [...this.orn, ...this.train, this.star]) if (o.free) { if (o.b) this.ph.remove(o.b); o.b = null; o.free = false; if (o.hook) o.mesh.layers.disable(LAYER.LAMPSH); } for (const o of this.orn) { if (o.hook0) { o.hook = o.hook0; o.ry = o.ry0; } o.wob = 0; } this.ph.reset(); for (const f of this.flames) f.want = 1; for (const c of this.cloth.all) c.reset(); for (const o of this.objs) if (o.gone) { o.gone = false; o.mesh.visible = true; o.mesh.scale.setScalar(1); }
    this.trainGo = .30; this.syncTree(true); this.giBoxes(); this.g.shadowStale = this.g.treeStale = this.g.envDirty = true; Object.assign(this.target, { lamp: 1, tree: 1, tv: 0, sconce: 0, violet: 1, hall: 0, candles: 1 });
  }
  moving(m) { const S = this.mv || (this.mv = new Map()); if (!S.has(m)) this.g.mover(m, true); S.set(m, this.now = performance.now()); this.g.shadowDirty = this.g.treeShadowDirty = true; }
  _calm() { const S = this.mv; if (!S || !S.size) return; const n = performance.now(); let old = 0; for (const t of S.values()) if (n - t > 600) old++; if (old && (old === S.size || old > 6)) for (const [m, t] of [...S]) if (n - t > 600) { S.delete(m); this.g.mover(m, false); } }
  syncTree(force) { const t = this.by.tree.mesh, G = this.treeGroup; if (!force && !this.by.tree.b.moving && !this.by.tree.b.settle && G.position.equals(t.position)) return; G.position.copy(t.position); G.quaternion.copy(t.quaternion); for (const o of this.orn) if (!o.free) this._hang(o); this._hang(this.star); }
  _hang(o) { if (o.free) return; const G = this.treeGroup; if (o === this.star) { o.mesh.position.set(0, 2.035, 0).applyQuaternion(G.quaternion).add(G.position); o.mesh.quaternion.setFromAxisAngle(V(0, 1, 0), o.ry ?? (o.ry = o.mesh.rotation.y)).premultiply(G.quaternion); return; } const h = o.hook, w = this.g.U.uSway.value, k = h.p.y * h.p.y * .42 + (h.p.x * h.p.x + h.p.z * h.p.z) * .4; o.mesh.position.set(h.p.x + w.x * k, h.p.y, h.p.z + w.z * k).applyQuaternion(G.quaternion).add(G.position); o.mesh.quaternion.setFromAxisAngle(V(0, 1, 0), o.ry ?? (o.ry = o.mesh.rotation.y)); if (o.wob) { const q = new T.Quaternion().setFromEuler(new T.Euler(o.wob * Math.sin(o.wt * 9), 0, o.wob * Math.cos(o.wt * 7.3))); o.mesh.quaternion.premultiply(q); } }
  jolt(x, z, k = 1) { const s = this.swayV; s.x += x; s.z += z; for (const o of this.orn) if (!o.free) { o.wob = Math.min(.5, (o.wob || 0) + k * (.10 + .12 * Math.random())); o.wt = Math.random() * 6; } }
  loose() {
    const L = this._loose || (this._loose = []); L.length = 0; const P = this.treeGroup.position; for (const o of this.orn) if (!o.free) L.push(this._e(o, o.type === 'o_flag' ? .022 : .030, -.030)); if (!this.star.free) L.push(this._e(this.star, .07, 0)); for (const o of this.train) if (!o.free) L.push(this._e(o, .05, .025)); return L;
  }
  _e(o, r, dy) { const e = o._e || (o._e = { o, c: V(0, 0, 0), r }); e.r = r; e.c.copy(o.mesh.position); e.c.y += dy; return e; }
  free(o, vel) {   // takes something off the tree or the rails and hands it to the physics
    if (o.free || !o.def) return o.b; const m = o.mesh, p = m.position, q = m.quaternion; o.free = true; o.wob = 0; const d = { ...o.def, id: o.name, lib: 0, p: [p.x, p.y, p.z] }, b = this.ph.add(d, o.name, { p: { x: p.x, y: p.y, z: p.z }, q: { x: q.x, y: q.y, z: q.z, w: q.w } }); b.home = { p: { ...b.cur.p }, q: { x: 0, y: 0, z: 0, w: 1 } }; b.rest = { p: { x: .2, y: .1, z: .2 }, q: { x: 0, y: 0, z: 0, w: 1 } }; b.w3 = o; o.b = b; m.layers.enable(LAYER.LAMPSH); if (o.hook) { this.jolt((Math.random() - .5) * .12, (Math.random() - .5) * .12, .5); this.onPluck && this.onPluck(o); } if (vel) b.body.setLinvel(vel, true); return b;
  }
  catchLoose(b) {   // let go close to the tree or the track: goes back where it belongs
    const o = b.w3; if (!o || !o.free) return false; const G = this.treeGroup, up = qrot(G.quaternion, { x: 0, y: 1, z: 0 }).y; if (up < .94) return false; const p = V(b.cur.p.x, b.cur.p.y, b.cur.p.z).sub(G.position), r = Math.hypot(p.x, p.z), a = Math.atan2(p.x, p.z), gone = () => { this.ph.remove(b); o.b = null; o.free = false; o.def.w = b.w; };
    if (o === this.star) { if (r > .22 || Math.abs(p.y - 2.03) > .28) return false; gone(); this._hang(o); this.onHang && this.onHang(o); return true; }
    if (this.train.includes(o)) { if (Math.abs(r - .4265) > .20 || Math.abs(p.y - 1.50) > .20) return false; gone(); this.onHang && this.onHang(o); return true; }
    if (o.hook) { const f = this.tree.prof(p.y); if (p.y < .34 || p.y > 1.93 || r > f + .20 || r < f - .34) return false; gone(); const R = f + .02; if (!o.hook0) { o.hook0 = o.hook; o.ry0 = o.ry; } o.hook = { ...o.hook, p: V(Math.sin(a) * R, p.y + .02, Math.cos(a) * R), az: a }; o.ry = a; o.wob = .4; o.wt = 0; this._hang(o); o.mesh.layers.disable(LAYER.LAMPSH); this.onHang && this.onHang(o); return true; } return false;
  }
  life(dt, t) {
    const U = this.g.U, w = U.uSway.value, s = this.swayV; s.x += (-w.x * 95 - s.x * 3.2) * dt; s.z += (-w.z * 95 - s.z * 3.2) * dt; w.x += s.x * dt; w.z += s.z * dt; const mv = Math.abs(w.x) + Math.abs(w.z) + Math.abs(s.x) * .1 + Math.abs(s.z) * .1; let wob = false; for (const o of this.orn) if (!o.free) { if (o.wob > .004) { o.wt += dt; o.wob *= Math.exp(-dt * 1.7); wob = true; } else o.wob = 0; } if (mv > .0006 || wob) for (const o of this.orn) this._hang(o);
    this.syncTree(); const up = qrot(this.treeGroup.quaternion, { x: 0, y: 1, z: 0 }).y; this.trainV += ((up > .97 && this.train.filter(o => o.free).length === 0 ? this.trainGo : 0) - this.trainV) * Math.min(1, dt * 1.6); this.placeTrain(this.trainA + this.trainV * dt); for (const r of this.riders) this.seat(r, t);
    const S = this.state, X = this.target; let ch = false; const n = { ...S }; for (const k in S) { const d = X[k] - S[k]; if (Math.abs(d) > .002) { n[k] = S[k] + d * Math.min(1, dt * (k === 'hall' ? 5 : 11)); if (Math.abs(X[k] - n[k]) < .004) n[k] = X[k]; ch = true; } } if (ch) { this.setLights(n); this.g.clusterDirty = true; this.g.envDirty = true; } this.updateFlames(t); for (const f of this.flames) { const q = f.want ?? 1; if (Math.abs(f.on - q) > .01) { f.on += (q - f.on) * Math.min(1, dt * 12); this.g.clusterDirty = true; } else f.on = q; } this.syncLights();
  }
  static SEATS = [[0, .058, .012], [1, .047, 0], [2, .050, -.026], [2, .050, .026], [3, .054, -.028], [3, .054, .028], [4, .026, .004]];
  seat(r, t) { const [i, y, z] = World3.SEATS[r.slot], c = this.train[i], m = r.mesh; m.position.set(0, y, z).applyQuaternion(c.mesh.quaternion).add(c.mesh.position); m.quaternion.copy(c.mesh.quaternion); if (r.off) m.quaternion.multiply(new T.Quaternion().setFromAxisAngle(V(0, 1, 0), r.off)); const b = Math.sin(t * 5.2 + r.slot * 1.3); m.position.y += .0018 * b; m.scale.setScalar(.62); m.quaternion.multiply(new T.Quaternion().setFromAxisAngle(V(0, 0, 1), .07 * Math.sin(t * 2.6 + r.slot))); }
}
