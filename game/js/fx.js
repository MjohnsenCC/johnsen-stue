// Sparkles, the soft highlight on whatever the finger touches, and the ring around the finger.
import * as T from '../lib/three.js';
import * as S from './shaders.js';
import { LAYER } from './gfx.js';
const rnd = Math.random;

export class Fx {
  constructor(gfx, n = 220) {
    this.g = gfx; this.n = n; this.i = 0; this.live = 0; this.v = new Float32Array(n * 3); this.life = new Float32Array(n); this.max = new Float32Array(n).fill(1); this.sz = new Float32Array(n);
    const b = new T.BufferGeometry(), A = k => { const a = new T.BufferAttribute(new Float32Array(n * k), k); a.setUsage(T.DynamicDrawUsage); return a; }; b.setAttribute('position', new T.BufferAttribute(new Float32Array(n * 3), 3)); b.setAttribute('aP', this.P = A(4)); b.setAttribute('aC', this.C = A(4)); this.uH = { value: 900 };
    const m = this.mesh = new T.Points(b, gfx.raw(S.SPARK_V, S.SPARK_F, { uH: this.uH }, { ...gfx.add })); m.frustumCulled = false; m.layers.set(LAYER.FX); m.renderOrder = 31; m.visible = false; gfx.scene.add(m);
    this.hi = gfx.hilite; this.hm = null; this.hk = 0; this.hw = 0;
  }
  emit(x, y, z, vx, vy, vz, life, size, r, g, b) { const i = this.i; this.i = (i + 1) % this.n; const P = this.P.array, C = this.C.array; P[i * 4] = x; P[i * 4 + 1] = y; P[i * 4 + 2] = z; P[i * 4 + 3] = size; C[i * 4] = r; C[i * 4 + 1] = g; C[i * 4 + 2] = b; this.v[i * 3] = vx; this.v[i * 3 + 1] = vy; this.v[i * 3 + 2] = vz; this.life[i] = this.max[i] = life; this.sz[i] = size; this.live = Math.max(this.live, life); this.mesh.visible = true; }
  burst(p, n = 20, k = 1) { for (let i = 0; i < n; i++) { const a = rnd() * 6.283, u = rnd() * 1.6 - .5, s = (.25 + .75 * rnd()) * k * .9, c = Math.sqrt(Math.max(0, 1 - u * u)), w = rnd(); this.emit(p.x, p.y + .05, p.z, Math.cos(a) * c * s, u * s + .35 * k, Math.sin(a) * c * s, .45 + rnd() * .75, .007 + rnd() * .009, 7, w < .3 ? 2.2 : 4.6, w < .3 ? 1.4 : 1.7); } }
  trail(p) { this.emit(p.x + (rnd() - .5) * .03, p.y + .05 + (rnd() - .5) * .05, p.z + (rnd() - .5) * .03, (rnd() - .5) * .12, .05 - rnd() * .12, (rnd() - .5) * .12, .5 + rnd() * .5, .006 + rnd() * .007, 6, 4, 1.7); }
  update(dt, cam) {
    if (this.live > 0) { this.live -= dt; const P = this.P.array, C = this.C.array; for (let i = 0; i < this.n; i++) { if (this.life[i] <= 0) { C[i * 4 + 3] = 0; continue; } this.life[i] -= dt; const k = Math.max(0, this.life[i] / this.max[i]), d = Math.exp(-dt * 2.6), v = i * 3; this.v[v] *= d; this.v[v + 1] = this.v[v + 1] * d - dt * .55; this.v[v + 2] *= d; P[i * 4] += this.v[v] * dt; P[i * 4 + 1] += this.v[v + 1] * dt; P[i * 4 + 2] += this.v[v + 2] * dt; C[i * 4 + 3] = k * (.65 + .35 * Math.sin(this.life[i] * 34 + i)); } this.P.needsUpdate = this.C.needsUpdate = true; if (this.live <= 0) this.mesh.visible = false; }
    this.uH.value = this.g.rtH / (2 * Math.tan(cam.fov * Math.PI / 360)); this.hk += (this.hw - this.hk) * Math.min(1, dt * (this.hw > this.hk ? 26 : 11)); this.hi.uniforms.uHi.value.w = this.hk; if (this.hm) { this.hm.visible = this.hk > .01; const s = this.hs; if (s && this.hm.visible) { this.hm.position.copy(s.position); this.hm.quaternion.copy(s.quaternion); this.hm.scale.copy(s.scale); } }
  }
  // glow along the edges of a mesh; k 0 lets go
  glow(mesh, k = 1) {
    if (!mesh) { this.hw = 0; return; } if (this.hs !== mesh) { if (this.hm) this.g.scene.remove(this.hm); const n = Array.isArray(mesh.material) ? mesh.material.length : 0, h = this.hm = new T.Mesh(mesh.geometry, n ? new Array(n).fill(this.hi) : this.hi); h.layers.set(LAYER.FX); h.renderOrder = 18; h.frustumCulled = false; this.hs = mesh; this.g.scene.add(h); this.hk = 0; } this.hw = k;
  }
}
