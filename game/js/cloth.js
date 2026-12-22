// Curtains, blanket, table runner and tree skirt: one small position based cloth solver, asleep unless touched.
import * as T from '../lib/three.js';
import { LAYER, MID, lin } from './gfx.js';

const X = E => E - 2.26, Z = N => 2.2425 - N, clamp = (v, a, b) => v < a ? a : v > b ? b : v, sst = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
// along: axis the rod runs on; c: distance from the wall; the sill pushes the lower part into the room
export const CURTAINS = [
  { ax: 'E', a: .45, b: 1.115, c: 4.365, top: 2.545, rod: 2.49, bot: .24, waves: 4.5, seed: 1, lim: [.41, 1.62], sill: [.87, 2.59, .80, .078, .055] }, { ax: 'E', a: 2.04, b: 2.55, c: 4.365, top: 2.545, rod: 2.49, bot: .24, waves: 4, seed: 2, lim: [1.30, 2.62], sill: [.87, 2.59, .80, .078, .055] },
  { ax: 'N', a: 2.42, b: 2.74, c: .10, top: 2.30, rod: 2.243, bot: .05, waves: 3, seed: 3, lim: [2.32, 2.98], sill: [2.46, 3.52, .48, .030, .005] }, { ax: 'N', a: 3.21, b: 3.56, c: .10, top: 2.30, rod: 2.243, bot: .05, waves: 3, seed: 4, lim: [2.90, 3.57], sill: [2.46, 3.52, .48, .030, .005] }];
function curtainPoint(k, u, v, a, b, out) {
  const y = k.top + (k.bot - k.top) * v, L = b - a, sq = Math.min(1.5, Math.sqrt((k.b - k.a) / L)), ph = u * k.waves * 6.2832, am = (.036 + .014 * v + .010 * Math.sin(k.seed * 3 + u * 7)) * sq, s = Math.sin(ph), q = Math.sign(s) * Math.pow(Math.abs(s), .8) * am + .018 * v * Math.sin(u * 4 + k.seed), al = a + L / 2 + (u - .5) * (1 + .05 * v * v) * L + Math.cos(ph) * .010 * (1 + v) + .012 * v * Math.sin(k.seed * 5 + u * 5 + v * 2);
  const S = k.sill, on = sst(S[0] - .20, S[0], al) * sst(S[1] + .20, S[1], al), run = clamp((k.rod - y) / (k.rod - S[2]), 0, 1), near = sst(.55, 1, run); let d = q * (1 - .45 * near * on) + S[3] * run * on; const lim = S[4] + .016; if (near > 0) { const e = d - lim, m = .5 * (e + Math.sqrt(e * e + .0006)); d += (lim + m - d) * near * on; } if (k.ax === 'E') { out[0] = X(al); out[1] = y; out[2] = Z(k.c) + d; } else { out[0] = X(k.c) + d; out[1] = y; out[2] = Z(al); } return out;
}

export class Cloth {
  constructor(o) {   // nu, nv, P (positions), rest (flat positions or null for "as is"), mat, col, uv(i,j)
    Object.assign(this, { damp: .985, iter: 7, mu: .5, thick: .006, bend: .25, self: 0, g: -9.8 }, o); const { nu, nv } = this, n = this.n = nu * nv; this.Q = new Float32Array(this.P); this.W = new Float32Array(n).fill(1);
    const R = o.rest || this.P, con = []; const add = (a, b, k) => { const d = Math.hypot(R[a * 3] - R[b * 3], R[a * 3 + 1] - R[b * 3 + 1], R[a * 3 + 2] - R[b * 3 + 2]); con.push([a, b, d, k]); };
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const q = j * nu + i; if (i) add(q - 1, q, 1); if (j) add(q - nu, q, 1); if (i && j) { add(q - nu - 1, q, .5); add(q - nu, q - 1, .5); } if (i > 1) add(q - 2, q, this.bend); if (j > 1) add(q - nu * 2, q, this.bend); }
    this.cA = new Uint16Array(con.map(c => c[0])); this.cB = new Uint16Array(con.map(c => c[1])); this.cL = new Float32Array(con.map(c => c[2])); this.cK = new Float32Array(con.map(c => c[3])); this.awake = false; this.still = 0; this.held = null; this.age = 0; this.box = new T.Box3(); this.flex = o.flex ?? .02; this.P0 = new Float32Array(this.P);
    this._geo(); this.bounds();
  }
  // the drawn sheet: the solver's own points, or (fine) a smooth surface with twice as many in each direction
  _geo() {
    const { nu, nv, fine } = this, gu = this.gu = fine ? nu * 2 - 1 : nu, gv = this.gv = fine ? nv * 2 - 1 : nv, m = gu * gv, g = this.geo = new T.BufferGeometry(), C = new Uint8Array(m * 4), N = new Int8Array(m * 4), U = new Float32Array(m * 2), c = lin(this.col).map(x => Math.sqrt(x) * 255), tri = (w, h) => { const I = []; for (let j = 1; j < h; j++) for (let i = 1; i < w; i++) { const q = j * w + i; if ((i + j) & 1) I.push(q - w - 1, q, q - 1, q - w - 1, q - w, q); else I.push(q - w - 1, q - w, q - 1, q - w, q, q - 1); } return I; };
    this.F = fine ? new Float32Array(m * 3) : this.P; this.I = tri(nu, nv); if (fine) this.half = new Float32Array(gu * nv * 3);
    for (let j = 0; j < gv; j++) for (let i = 0; i < gu; i++) { const q = j * gu + i, uv = fine ? this.uv(i / 2, j / 2) : this.uv(i, j), k = this.hem ? this.hem(uv) : 1; N[q * 4 + 3] = MID[this.mat]; C.set([c[0] * k, c[1] * k, c[2] * k, 255].map(Math.round), q * 4); U[q * 2] = uv[0]; U[q * 2 + 1] = uv[1]; }
    const d = (a, k, m) => { const b = new T.BufferAttribute(a, k, m); b.setUsage(T.DynamicDrawUsage); return b; }; g.setAttribute('position', d(this.F, 3)); g.setAttribute('normal', d(N, 4, true)); g.setAttribute('uv', new T.BufferAttribute(U, 2)); g.setAttribute('color', d(C, 4, true)); g.setIndex(fine ? tri(gu, gv) : this.I); this.normals();
  }
  _refine() {   // one step of cubic b-spline subdivision, first across, then along
    const { nu, nv, gu, gv, P, F, half: R } = this; for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const p = (j * nu + i) * 3, q = (j * gu + i * 2) * 3, e = i > 0 && i < nu - 1; for (let c = 0; c < 3; c++) { R[q + c] = e ? (P[p + c - 3] + 6 * P[p + c] + P[p + c + 3]) / 8 : P[p + c]; if (i < nu - 1) R[q + c + 3] = (P[p + c] + P[p + c + 3]) / 2; } }
    const w = gu * 3; for (let j = 0; j < nv; j++) { const e = j > 0 && j < nv - 1, r = j * w, q = j * 2 * w; for (let i = 0; i < w; i++) { F[q + i] = e ? (R[r + i - w] + 6 * R[r + i] + R[r + i + w]) / 8 : R[r + i]; if (j < nv - 1) F[q + w + i] = (R[r + i] + R[r + i + w]) / 2; } }
  }
  bounds() { const b = this.box.makeEmpty(), P = this.P; for (let i = 0; i < P.length; i += 3) { b.min.x = Math.min(b.min.x, P[i]); b.max.x = Math.max(b.max.x, P[i]); b.min.y = Math.min(b.min.y, P[i + 1]); b.max.y = Math.max(b.max.y, P[i + 1]); b.min.z = Math.min(b.min.z, P[i + 2]); b.max.z = Math.max(b.max.z, P[i + 2]); } if (!this.geo.boundingSphere) this.geo.boundingSphere = new T.Sphere(); b.getBoundingSphere(this.geo.boundingSphere); }
  normals() {
    if (this.fine) this._refine(); const { gu: nu, gv: nv, F: P, fine } = this, A = this.geo.attributes, N = A.normal.array, C = A.color.array; for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
      const q = j * nu + i, a = (j * nu + (i + 1 < nu ? i + 1 : i)) * 3, b = (j * nu + (i ? i - 1 : 0)) * 3, c = ((j + 1 < nv ? j + 1 : j) * nu + i) * 3, d = ((j ? j - 1 : 0) * nu + i) * 3, ux = P[a] - P[b], uy = P[a + 1] - P[b + 1], uz = P[a + 2] - P[b + 2], vx = P[c] - P[d], vy = P[c + 1] - P[d + 1], vz = P[c + 2] - P[d + 2]; const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = 127 / (Math.hypot(x, y, z) || 1); N[q * 4] = x * l; N[q * 4 + 1] = y * l; N[q * 4 + 2] = z * l;
      const k = q * 3, lx = (P[a] + P[b] + P[c] + P[d]) / 4 - P[k], ly = (P[a + 1] + P[b + 1] + P[c + 1] + P[d + 1]) / 4 - P[k + 1], lz = (P[a + 2] + P[b + 2] + P[c + 2] + P[d + 2]) / 4 - P[k + 2], h = (lx * x + ly * y + lz * z) * l / 127;
      // valleys are darker than ridges; for hanging cloth both sides show, so there it is the crease that counts
      C[q * 4 + 3] = fine ? clamp(226 - 26000 * (y < 0 ? -h : h), 96, 255) : clamp(240 - 8200 * Math.abs(h), 84, 255); }
    A.normal.needsUpdate = A.color.needsUpdate = A.position.needsUpdate = true;
  }
  // lying cloth clings to where it lies (stick) until it is dragged further than a couple of centimetres
  wake() { if (!this.awake) { this.awake = true; this.age = 0; if (this.stick) { if (!this.An) { this.An = new Float32Array(this.P); this.St = new Uint8Array(this.n); } else this.An.set(this.P); this.St.fill(1); } } this.still = 0; }
  _cling() { const { P, An: A, St: S, n } = this, l2 = this.stick * this.stick; for (let i = 0; i < n; i++) { if (!S[i]) continue; const k = i * 3, x = A[k] - P[k], y = A[k + 1] - P[k + 1], z = A[k + 2] - P[k + 2]; if (x * x + y * y + z * z > l2) { S[i] = 0; continue; } P[k] += x * .45; P[k + 1] += y * .45; P[k + 2] += z * .45; } }
  // env.boxes: [cx,cy,cz,hx,hy,hz, xaxis(3), yaxis(3), zaxis(3), radius]; env.balls: [x,y,z,r]
  step(dt, env) {
    const { P, Q, W, n, cA, cB, cL, cK } = this, g = this.g * dt * dt, t = this.thick; this.age += dt; const hold = this.held, wd = this.wind; if (this.onStep) this.onStep(dt); const calm = hold ? 1 : clamp(1 - (this.age - 2.5) * .06, .80, 1), dm = this.damp * calm, mx = .10;
    for (let i = 0; i < n; i++) { if (!W[i]) continue; const k = i * 3; let x = (P[k] - Q[k]) * dm, y = (P[k + 1] - Q[k + 1]) * dm, z = (P[k + 2] - Q[k + 2]) * dm; const s = Math.max(Math.abs(x), Math.abs(y), Math.abs(z)); if (s > mx) { const f = mx / s; x *= f; y *= f; z *= f; } Q[k] = P[k]; Q[k + 1] = P[k + 1]; Q[k + 2] = P[k + 2]; P[k] += x; P[k + 1] += y + g; P[k + 2] += z; if (wd) { const f = dt * dt; P[k] += wd[0] * f; P[k + 2] += wd[2] * f; } }
    if (hold) for (const h of hold.pts) { const k = h.i * 3, f = .55 * h.w; for (let c = 0; c < 3; c++) { const d = clamp(hold.p[c] + h.o[c] - P[k + c], -.09, .09); P[k + c] += d * f; } }
    const B = env.boxes.filter(b => { const m = this.box, r = b[15] + .12; return b[0] > m.min.x - r && b[0] < m.max.x + r && b[1] > m.min.y - r && b[1] < m.max.y + r && b[2] > m.min.z - r && b[2] < m.max.z + r; }), M = cA.length;
    for (let it = 0; it < this.iter; it++) {
      for (let c = 0; c < M; c++) { const a = cA[c], b = cB[c], wa = W[a], wb = W[b], w = wa + wb; if (!w) continue; const i = a * 3, j = b * 3, dx = P[j] - P[i], dy = P[j + 1] - P[i + 1], dz = P[j + 2] - P[i + 2], l = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-6, L = cL[c]; let e = (l - L) / l * cK[c]; if (cK[c] < .6 && l > L * .96 && cK[c] === this.bend) e *= .4; const p = e * wa / w, q = e * wb / w; P[i] += dx * p; P[i + 1] += dy * p; P[i + 2] += dz * p; P[j] -= dx * q; P[j + 1] -= dy * q; P[j + 2] -= dz * q; }
      if (this.self && it === 2) this._self(); if (this.stick) this._cling(); if (it % 3 === 2 || it === this.iter - 1) this._collide(B, env, t);
    }
    let m = 0; for (let i = 0; i < n * 3; i += 3) { const d = Math.abs(P[i] - Q[i]) + Math.abs(P[i + 1] - Q[i + 1]) + Math.abs(P[i + 2] - Q[i + 2]); m += d; } m /= n; if (!hold && m < 8e-5) this.still += dt; else this.still = 0; if (this.still > .5 || (!hold && this.age > 9 && m < 6e-4)) { this.awake = false; Q.set(P); } if (hold) this.age = 0;
    this.bounds(); this.normals(); this.moved = m;
  }
  _collide(B, env, t) {
    const { P, Q, W, n, k: K } = this, mu = 1 - this.mu, S = K && K.sill, E = S && K.ax === 'E'; for (let i = 0; i < n; i++) {
      if (!W[i]) continue; const k = i * 3; let x = P[k], y = P[k + 1], z = P[k + 2];
      // a curtain always hangs in front of the window board, never through it
      if (S && y < S[2] + .15) { const al = E ? x + 2.26 : 2.2425 - z, on = sst(S[0] - .20, S[0], al) * sst(S[1] + .20, S[1], al); if (on > 0) { const d = E ? z - Z(K.c) : x - X(K.c), lim = S[4] + .013 - .25 * (1 - on * sst(S[2] + .15, S[2] + .02, y)); if (d < lim) { if (E) z += (lim - d) * .7; else x += (lim - d) * .7; } } }
      if (this.plane) { const pl = this.plane, d = x * pl[0] + z * pl[1] - pl[2]; if (d < 0) { x -= pl[0] * d; z -= pl[1] * d; } }
      if (y < t) { y = t; x = Q[k] + (x - Q[k]) * mu; z = Q[k + 2] + (z - Q[k + 2]) * mu; }
      for (const b of B) {
        const dx = x - b[0], dy = y - b[1], dz = z - b[2]; if (dx * dx + dy * dy + dz * dz > (b[15] + t) * (b[15] + t)) continue; let best = -1, bd = 1e9, bs = 0, hit = true, fromOut = false; for (let a = 0; a < 3; a++) { const o = 6 + a * 3, l = dx * b[o] + dy * b[o + 1] + dz * b[o + 2], h = b[3 + a] + t, pen = h - Math.abs(l); if (pen <= 0) { hit = false; break; } const ql = (Q[k] - b[0]) * b[o] + (Q[k + 1] - b[1]) * b[o + 1] + (Q[k + 2] - b[2]) * b[o + 2], out = Math.abs(ql) >= h - .004; if ((out && !fromOut) || (out === fromOut && pen < bd)) { best = o; bd = pen; bs = out ? Math.sign(ql) : Math.sign(l); fromOut = out; if (out) bd = h - l * bs; } } if (!hit || best < 0) continue;
        const px = x + b[best] * bd * bs, py = y + b[best + 1] * bd * bs, pz = z + b[best + 2] * bd * bs, nx = b[best] * bs, ny = b[best + 1] * bs, nz = b[best + 2] * bs; let vx = px - Q[k], vy = py - Q[k + 1], vz = pz - Q[k + 2]; const vn = vx * nx + vy * ny + vz * nz, f = mu; x = Q[k] + nx * vn + (vx - nx * vn) * f; y = Q[k + 1] + ny * vn + (vy - ny * vn) * f; z = Q[k + 2] + nz * vn + (vz - nz * vn) * f; }
      for (const b of env.balls) { const dx = x - b[0], dy = y - b[1], dz = z - b[2], r = b[3] + t, d2 = dx * dx + dy * dy + dz * dz; if (d2 < r * r) { const d = Math.sqrt(d2) || 1e-5, s = r / d; x = b[0] + dx * s; y = b[1] + dy * s; z = b[2] + dz * s; } }
      P[k] = x; P[k + 1] = y; P[k + 2] = z;
    }
  }
  _self() {   // keeps layers apart so that heaps look thick
    const { P, W, n, nu, self: r } = this, c = 1 / r, r2 = r * r, H = this.Hh || (this.Hh = new Int32Array(8192)), X = this.Hn || (this.Hn = new Int32Array(n)), key = (x, y, z) => ((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)) & 8191; H.fill(-1); for (let i = 0; i < n; i++) { const k = i * 3, h = key(Math.floor(P[k] * c), Math.floor(P[k + 1] * c), Math.floor(P[k + 2] * c)); X[i] = H[h]; H[h] = i; }
    for (let i = 0; i < n; i++) { const a = i * 3, cx = Math.floor(P[a] * c), cy = Math.floor(P[a + 1] * c), cz = Math.floor(P[a + 2] * c), iu = i % nu, iv = (i / nu) | 0; for (let x = -1; x < 2; x++) for (let y = -1; y < 2; y++) for (let z = -1; z < 2; z++) for (let j = H[key(cx + x, cy + y, cz + z)]; j >= 0; j = X[j]) { if (j <= i || Math.abs(j % nu - iu) < 3 && Math.abs(((j / nu) | 0) - iv) < 3) continue; const b = j * 3, dx = P[b] - P[a], dy = P[b + 1] - P[a + 1], dz = P[b + 2] - P[a + 2], d2 = dx * dx + dy * dy + dz * dz; if (d2 >= r2 || d2 < 1e-10) continue; const d = Math.sqrt(d2), f = (r - d) / d * .35; P[a] -= dx * f * W[i]; P[a + 1] -= dy * f * W[i]; P[a + 2] -= dz * f * W[i]; P[b] += dx * f * W[j]; P[b + 1] += dy * f * W[j]; P[b + 2] += dz * f * W[j]; } }
  }
  ray(o, d, far) {   // nearest hit of a ray with the sheet
    const s = this.geo.boundingSphere, r = new T.Ray(o, d); if (!r.intersectsSphere(s)) return null; const I = this.I, P = this.P, a = new T.Vector3(), b = new T.Vector3(), c = new T.Vector3(), h = new T.Vector3(); let best = far, hit = null; for (let i = 0; i < I.length; i += 3) { a.fromArray(P, I[i] * 3); b.fromArray(P, I[i + 1] * 3); c.fromArray(P, I[i + 2] * 3); if (r.intersectTriangle(a, b, c, false, h)) { const t = h.distanceTo(o); if (t < best) { best = t; hit = { t, p: h.clone(), i: I[i] }; } } } return hit;
  }
  grab(p, radius = .10) { const pts = []; for (let i = 0; i < this.n; i++) { const k = i * 3, o = [this.P[k] - p.x, this.P[k + 1] - p.y, this.P[k + 2] - p.z], d = Math.hypot(...o); if (d < radius && this.W[i]) pts.push({ i, o, w: 1 - (d / radius) ** 2 * .8 }); } if (!pts.length) return false; this.held = { p: [p.x, p.y, p.z], pts }; this.wake(); return true; }
  drag(p) { if (this.held) { this.held.p[0] = p.x; this.held.p[1] = p.y; this.held.p[2] = p.z; this.wake(); } }
  release() { this.held = null; this.age = 0; }
  reset() { this.P.set(this.P0); this.Q.set(this.P0); this.held = null; this.awake = false; if (this.k) { this.a = this.k.a; this.b = this.k.b; } this.bounds(); this.normals(); }
  touch(x, y, z, r) { const b = this.box; if (x > b.min.x - r && x < b.max.x + r && y > b.min.y - r && y < b.max.y + r && z > b.min.z - r && z < b.max.z + r) { this.wake(); return true; } return false; }
}

function curtain(k) {
  const nu = 40, nv = 24, P = new Float32Array(nu * nv * 3), o = [0, 0, 0], L = (k.b - k.a) * 1.9, H = k.top - k.bot, vs = [0, (k.top - k.rod) / H]; for (let j = 2; j < nv; j++) vs.push(vs[1] + (1 - vs[1]) * (j - 1) / (nv - 2));
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { curtainPoint(k, i / (nu - 1), vs[j], k.a, k.b, o); P.set(o, (j * nu + i) * 3); }
  const c = new Cloth({ nu, nv, P, mat: 'curtain', col: '6b0f18', uv: (i, j) => [i / (nu - 1) * L, vs[j] * H], iter: 9, bend: .18, damp: .975, thick: .010, g: -7 }); c.kind = 'curtain'; c.k = k; for (let i = 0; i < nu * 2; i++) c.W[i] = 0; c.a = k.a; c.b = k.b; c.plane = k.ax === 'E' ? [0, 1, -2.2425 + .014] : [1, 0, -2.26 + .014];
  c.onStep = () => {   // rings slide on the rod while somebody pulls
    const h = c.held; if (h) { const g = h.pts[0], u = (g.i % nu) / (nu - 1), want = k.ax === 'E' ? h.p[0] + 2.26 + g.o[0] : 2.2425 - h.p[2] - g.o[2], now = c.a + (c.b - c.a) * u, d = want - now, s = Math.abs(d) < .10 ? 0 : clamp((d - Math.sign(d) * .10) * .12, -.022, .022); if (s) { const mn = .19; let a = c.a + s * (1 - u) * (1 + u), b = c.b + s * u * (2 - u); a = clamp(a, k.lim[0], k.lim[1] - mn); b = clamp(b, a + mn, k.lim[1]); if (b - a > (k.b - k.a) * 1.75) { if (u < .5) b = Math.min(b, a + (k.b - k.a) * 1.75); else a = Math.max(a, b - (k.b - k.a) * 1.75); } c.slid = (c.slid || 0) + Math.abs(a - c.a) + Math.abs(b - c.b); c.a = a; c.b = b; } }
    for (let j = 0; j < 2; j++) for (let i = 0; i < nu; i++) { curtainPoint(k, i / (nu - 1), vs[j], c.a, c.b, o); const q = (j * nu + i) * 3; c.Q[q] = c.P[q] = o[0]; c.Q[q + 1] = c.P[q + 1] = o[1]; c.Q[q + 2] = c.P[q + 2] = o[2]; } };
  return c;
}
function runner() {   // lies along the table and hangs over its east end
  const nu = 13, nv = 46, w = .39, L = 1.235 + .155, P = new Float32Array(nu * nv * 3), rest = new Float32Array(nu * nv * 3); for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const s = j / (nv - 1) * L, q = (j * nu + i) * 3, n = i / (nu - 1) * w, d = s - 1.238, e = d > 0 ? 1.238 + Math.min(d, .006) : s; P[q] = X(1.460 + e); P[q + 1] = .5415 - Math.max(0, d) + .0006 * Math.sin(s * 23 + n * 9); P[q + 2] = Z(1.42 + n) + (d > 0 ? .004 * Math.sin(n * 26) * d * 6 : 0); rest[q] = s; rest[q + 2] = n; }
  const c = new Cloth({ nu, nv, P, rest, mat: 'runner', col: 'ffffff', uv: (i, j) => [i / (nu - 1) * w, j / (nv - 1) * L], thick: .0035, mu: .62, bend: .35 }); c.kind = 'runner'; return c;
}
export const BL = { nu: 36, nv: 46, w: 1.12, h: 1.64 };
export function blanketSheet() { const { nu, nv, w, h } = BL, r = new Float32Array(nu * nv * 3); for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const q = (j * nu + i) * 3; r[q] = i / (nu - 1) * w; r[q + 2] = j / (nv - 1) * h; } return r; }
function blanket(data) {
  const { nu, nv, w, h } = BL, P = blanketSheet(); if (data) { const s = atob(data), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); const u = new Uint16Array(a.buffer); for (let i = 0; i < u.length; i++) P[i] = u[i] / 65535 * [2.4, 1, 1.6][i % 3] + [1.2, 0, -1.4][i % 3]; }
  const c = new Cloth({ nu, nv, P, rest: blanketSheet(), fine: 1, mat: 'blanket', col: 'a43c2d', uv: (i, j) => [i / (nu - 1) * w, j / (nv - 1) * h], hem: ([x, y]) => { const d = Math.min(x, w - x, y, h - y); return d < .022 ? 1.05 : d < .036 ? .80 : 1; }, thick: .009, mu: .55, bend: .14, self: .022, stick: .022, damp: .97, iter: 7 }); c.kind = 'blanket'; return c;
}
function skirt() {
  const n = 25, R = .535, P = new Float32Array(n * n * 3), rest = new Float32Array(n * n * 3), uv = []; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = i / (n - 1) * 2 - 1, b = j / (n - 1) * 2 - 1, x = a * Math.sqrt(1 - b * b / 2), z = b * Math.sqrt(1 - a * a / 2), q = (j * n + i) * 3, r = Math.hypot(x, z), an = Math.atan2(z, x); rest[q] = x * R; rest[q + 2] = z * R; P[q] = X(.796) + x * R; P[q + 2] = Z(3.722) + z * R; P[q + 1] = .008 + .030 * sst(.42, .10, r) + (.007 + .006 * Math.sin(an * 5 + 1)) * sst(.4, 1, r) * (1 + Math.sin(an * 11)); uv.push([x * .5 + .5, z * .5 + .5]); }
  const c = new Cloth({ nu: n, nv: n, P, rest, mat: 'skirt', col: 'ffffff', uv: (i, j) => uv[j * n + i], thick: .006, mu: .6, bend: .2 }); c.kind = 'skirt'; return c;
}
export class Cloths {
  constructor(gfx) {
    this.g = gfx; this.all = [...CURTAINS.map(curtain), blanket(gfx.room.blanket), runner(), skirt()]; this.curtains = this.all.slice(0, 4);[this.blanket, this.runner, this.skirt] = this.all.slice(4);
    for (const c of this.all) { const m = c.mesh = new T.Mesh(c.geo, gfx.uberTwo); m.userData.cloth = c; m.layers.enable(LAYER.MIRROR); m.layers.enable(LAYER.LAMPSH); m.layers.enable(LAYER.TREESH); if (c.kind === 'runner' || c.kind === 'skirt') { m.layers.disable(LAYER.LAMPSH); m.layers.disable(LAYER.TREESH); } gfx.scene.add(m); }
  }
  step(dt, envOf, moving) { let n = 0; for (const c of this.all) if (c.awake) { c.step(dt, envOf(c)); n++; moving && moving(c.mesh); } return n; }
}
