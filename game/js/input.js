// Fingers, mouse and keys. A short touch taps, a held touch grabs, a swipe looks around, the ring in the corner walks.
import * as T from '../lib/three.js';
const V = () => new T.Vector3(), clamp = (v, a, b) => v < a ? a : v > b ? b : v, HOLD = .15, TOL = 11;
export class Input {
  constructor(el, game) {
    this.el = el; this.g = game; this.P = new Map(); this.sx = this.sy = 0; this.lx = this.ly = 0; this.keys = new Set(); this.stick = null; this.hand = null; this.o = V(); this.d = V(); this.mouse = null; this.touch = matchMedia('(pointer: coarse)').matches;
    const on = (n, f, t = el) => t.addEventListener(n, f, { passive: false }); on('pointerdown', e => this.down(e)); on('pointermove', e => this.move(e)); on('pointerup', e => this.up(e)); on('pointercancel', e => this.up(e, true)); on('contextmenu', e => e.preventDefault()); on('touchstart', e => e.preventDefault()); on('touchmove', e => e.preventDefault()); on('gesturestart', e => e.preventDefault(), window); on('dblclick', e => e.preventDefault());
    on('wheel', e => { e.preventDefault(); if (game.hands.holding) game.hands.spin += Math.sign(e.deltaY) * .22; }); on('keydown', e => this.key(e, true), window); on('keyup', e => this.key(e, false), window); on('blur', () => { this.keys.clear(); this.release(); }, window);
  }
  release() { for (const p of [...this.P.values()]) this.up({ pointerId: p.id }, true); }
  key(e, d) { if (e.metaKey || e.ctrlKey || e.altKey) return; const k = e.code; if (d && !e.repeat) { if (k === 'KeyC' || k === 'ShiftLeft') this.g.crouch(); if (k === 'KeyF') this.g.listen(); if (k === 'KeyM') this.g.ui.toggleSound(); if (k === 'Escape') this.g.menu(); } if (/^(Key[WASDQE]|Arrow)/.test(k)) { d ? this.keys.add(k) : this.keys.delete(k); if (this.g.live) e.preventDefault(); } }
  // screen point to a ray from the eye
  rayAt(x, y) { const c = this.g.cam, w = this.el.clientWidth, h = this.el.clientHeight; this.o.copy(c.position); this.d.set(x / w * 2 - 1, 1 - y / h * 2, .5).unproject(c).sub(c.position).normalize(); this.rad = 19 / h * 2 * Math.tan(c.fov * Math.PI / 360); }
  inStick(x, y) { const s = this.g.ui.stickAt; return s && Math.hypot(x - s.x, y - s.y) < s.r * 1.32; }
  down(e) {
    e.preventDefault(); const g = this.g; if (e.pointerType !== 'mouse') this.touch = true; if (!g.live) { g.ui.poked(); return; } const x = e.clientX, y = e.clientY, p = { id: e.pointerId, x, y, x0: x, y0: y, t: 0, dist: 0, role: 'look', h: [[x, y, performance.now()]], mouse: e.pointerType === 'mouse' }; try { this.el.setPointerCapture(e.pointerId); } catch (_) { /* pointer already gone */ }
    this.P.set(p.id, p); if (e.button === 2) return; if (!p.mouse && !this.stick && this.inStick(x, y)) { p.role = 'stick'; this.stick = p; g.ui.stick(0, 0, true); return; } if (this.hand) { this.rayAt(x, y); const n = g.nis.pick(this.o, this.d, this.rad); if (n) { p.role = 'done'; g.found(n); return; } p.role = g.hands.holding ? 'twist' : 'look'; return; }
    p.role = 'hand'; this.hand = p; this.rayAt(x, y); const n = g.nis.pick(this.o, this.d, this.rad); if (n) { p.role = 'done'; this.hand = null; g.found(n); return; } p.c = g.hands.pick(this.o, this.d, this.rad); p.can = g.hands.can(p.c); if (p.can) g.touchGlow(p.c);
  }
  move(e) {
    const p = this.P.get(e.pointerId); if (!p) return; const x = e.clientX, y = e.clientY, dx = x - p.x, dy = y - p.y; p.x = x; p.y = y; p.dist = Math.max(p.dist, Math.hypot(x - p.x0, y - p.y0)); const now = performance.now(); p.h.push([x, y, now]); while (p.h.length > 2 && now - p.h[0][2] > 90) p.h.shift(); const g = this.g, k = p.mouse ? .0036 : .0050 * (this.el.clientWidth < this.el.clientHeight ? 390 / this.el.clientWidth : .84);
    if (p.role === 'stick') { const s = g.ui.stickAt, R = s.r * .62; let a = (x - p.x0) / R, b = (y - p.y0) / R; const l = Math.hypot(a, b); if (l > 1) { a /= l; b /= l; } const m = Math.min(1, l), c = m < .12 ? 0 : (m - .12) / .88; this.sx = l ? a / Math.max(m, .001) * c * Math.min(1, m) : 0; this.sy = l ? -b / Math.max(m, .001) * c * Math.min(1, m) : 0; g.ui.stick(a, b, true); return; }
    if (p.role === 'twist') { g.hands.spin += dx * .013; g.hands.tilt = clamp(g.hands.tilt + dy * .010, -3.2, 3.2); g.hint('twist'); return; }
    if (p.role === 'hand') { if (g.hands.holding) { p.travel = (p.travel || 0) + Math.hypot(dx, dy); this.rayAt(x, y); g.hands.move(this.o, this.d, Math.hypot(dx, dy)); } else if (p.dist > TOL) { p.role = 'look'; this.hand = null; g.touchGlow(null); g.ui.ring(0); this.lx += (x - p.x0) * k * g.swipe; this.ly += (y - p.y0) * k * g.swipe; } return; }
    if (p.role === 'look') { this.lx += dx * k * g.swipe; this.ly += dy * k * g.swipe; }
  }
  up(e, cancel) {
    const p = this.P.get(e.pointerId); if (!p) return; this.P.delete(p.id); const g = this.g; if (p === this.stick) { this.stick = null; this.sx = this.sy = 0; g.ui.stick(0, 0, false); return; } if (p !== this.hand) return; this.hand = null; g.ui.ring(0); g.touchGlow(null);
    if (g.hands.holding) { let f = null; const a = p.h[0], b = p.h[p.h.length - 1], dt = (b[2] - a[2]) / 1000, idle = (performance.now() - b[2]) / 1000; if (!cancel && dt > .012 && idle < .07) { const H = this.el.clientHeight, vx = (b[0] - a[0]) / dt / H, vy = -(b[1] - a[1]) / dt / H, s = Math.hypot(vx, vy); if (s > .75) { const c = g.cam, R = V().set(1, 0, 0).applyQuaternion(c.quaternion), F = V().set(0, 0, -1).applyQuaternion(c.quaternion); F.y = Math.max(F.y, -.25); f = R.multiplyScalar(vx * 2.3).addScaledVector(F, Math.max(0, vy) * 2.9 + Math.abs(vx) * .5).add(new T.Vector3(0, vy * 1.35 + .35, 0)); } } g.drop(f); return; }
    if (!cancel && p.dist <= TOL && p.t < .45) g.tap(p.c, p.x, p.y);
  }
  update(dt) {
    const g = this.g, p = this.hand; if (p) { p.t += dt; if (g.hands.holding) { this.rayAt(p.x, p.y); g.hands.move(this.o, this.d, 0); const w = this.el.clientWidth, h = this.el.clientHeight, m = Math.min(64, w * .15), e = v => v * v * (3 - 2 * v), L = e(clamp((m - p.x) / m, 0, 1)), Q = e(clamp((p.x - (w - m)) / m, 0, 1)), U = e(clamp((m * .9 - p.y) / m, 0, 1)), D = e(clamp((p.y - (h - m * .8)) / m, 0, 1)); if ((p.travel || 0) > 24 || p.t > .8) { this.lx += (Q - L) * dt * 1.9; this.ly += (D - U) * dt * .9; } } else if (p.can) { const k = clamp((p.t - .03) / (HOLD - .03), 0, 1); g.ui.ring(k, p.x, p.y); if (p.t > HOLD) { this.rayAt(p.x, p.y); g.ui.ring(0); g.take(p.c, this.o, this.d, p); } } }
    // swipes keep a little momentum
    const k = 1 - Math.exp(-dt * 26), ax = this.lx * k, ay = this.ly * k; this.lx -= ax; this.ly -= ay; if (Math.abs(ax) + Math.abs(ay) > 1e-6 && g.live) { g.pl.look(ax, ay); g.turned = (g.turned || 0) + Math.abs(ax) + Math.abs(ay); } let x = this.sx, y = this.sy; const K = this.keys; if (K.size) { x += (K.has('KeyD') || K.has('ArrowRight') ? 1 : 0) - (K.has('KeyA') || K.has('ArrowLeft') ? 1 : 0); y += (K.has('KeyW') || K.has('ArrowUp') ? 1 : 0) - (K.has('KeyS') || K.has('ArrowDown') ? 1 : 0); if (g.hands.holding) g.hands.spin += ((K.has('KeyQ') ? 1 : 0) - (K.has('KeyE') ? 1 : 0)) * dt * 2.4; } return [clamp(x, -1, 1), clamp(y, -1, 1)];
  }
}
