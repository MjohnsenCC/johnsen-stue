// The embroidered title, the knitted hats and the thread that shows how much noise there is. No dependencies, so it is on screen first.
const L = {
  S: ['.#####.', '##...##', '##.....', '####...', '.#####.', '...####', '.....##', '##...##', '.#####.'], i: ['.##.', '.##.', '....', '###.', '.##.', '.##.', '.##.', '.##.', '####'], l: ['###.', '.##.', '.##.', '.##.', '.##.', '.##.', '.##.', '.##.', '####'],
  e: ['', '', '', '.####.', '##..##', '######', '##....', '##..##', '.####.'], n: ['', '', '', '##.###.', '###..##', '##...##', '##...##', '##...##', '##...##'], t: ['', '.##..', '.##..', '#####', '.##..', '.##..', '.##..', '.##.#', '..##.'],
  N: ['##...##', '###..##', '###..##', '####.##', '##.####', '##..###', '##..###', '##...##', '##...##'], g: ['', '', '', '.###.##', '##..###', '##...##', '##...##', '##..###', '.###.##', '.....##', '##...##', '.#####.'], h: ['##.....', '##.....', '##.....', '##.###.', '###..##', '##...##', '##...##', '##...##', '##...##'],
};
const ROSE = ['.....#.....#.....', '.....##...##.....', '.....###.###.....', '.....###.###.....', '.....###.###.....', '#####.##.##.#####', '.#####.#.#.#####.', '..#####...#####..', '.................'], TREE = ['...#...', '..###..', '...#...', '..###..', '.#####.', '..###..', '.#####.', '#######', '...#...'], HEART = ['.#.#.', '#####', '#####', '.###.', '..#..'];
const COL = { c: ['#f6ead2', '#e6d3b0', '#a48c67'], r: ['#d8323a', '#b51f2b', '#6b0d17'], g: ['#4d8a5c', '#2f6a42', '#143a22'], y: ['#f0c25a', '#cf9a35', '#7d5716'] };
const full = r => [...r, ...r.slice(0, -1).reverse()];
function put(out, rows, x, y, c) { rows.forEach((r, j) => { for (let i = 0; i < r.length; i++) if (r[i] === '#') out.push([x + i, y + j, c]); }); }
function word(out, w, x, y, c) { for (const ch of w) { const g = L[ch]; put(out, g, x, y, c); x += Math.max(...g.map(r => r.length)) + 1; } return x; }
const wide = w => [...w].reduce((s, ch) => s + Math.max(...L[ch].map(r => r.length)) + 1, -1);
export function pattern(land) {
  const o = [], a = wide('Silent'), b = wide('Night'); if (land) { const w = a + 5 + b, cx = w / 2; put(o, full(ROSE), Math.round(cx - 8.5), 0, 'r'); put(o, TREE, Math.round(cx - 8.5 - 13), 6, 'g'); put(o, TREE, Math.round(cx + 8.5 + 6), 6, 'g'); put(o, HEART, Math.round(cx - 8.5 - 22), 9, 'r'); put(o, HEART, Math.round(cx + 8.5 + 17), 9, 'r'); word(o, 'Silent', 0, 20, 'c'); word(o, 'Night', a + 5, 20, 'c'); return { o, w, h: 32 }; }
  const w = 40, cx = w / 2; put(o, full(ROSE), 12, 0, 'r'); put(o, TREE, 2, 6, 'g'); put(o, TREE, 32, 6, 'g'); word(o, 'Silent', Math.round(cx - a / 2), 20, 'c'); word(o, 'Night', Math.round(cx - b / 2), 32, 'c'); return { o, w, h: 44 };
}
const rnd = s => { const x = Math.sin(s * 127.1) * 43758.5453; return x - Math.floor(x); };
function half(g, x, y, s, c, k, seed) {   // one leg of a cross: a short thick thread with a lit side
  const j = (rnd(seed) - .5) * s * .10, q = (rnd(seed + 7) - .5) * s * .10, m = s * .10, a = k ? [x + s - m + j, y + m, x + m, y + s - m + q] : [x + m + j, y + m, x + s - m, y + s - m + q], [h, b, d] = COL[c], w = s * .34; g.lineCap = 'round';
  g.strokeStyle = d; g.lineWidth = w * 1.28; g.beginPath(); g.moveTo(a[0], a[1] + s * .04); g.lineTo(a[2], a[3] + s * .04); g.stroke(); g.strokeStyle = b; g.lineWidth = w; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(a[2], a[3]); g.stroke(); g.strokeStyle = h; g.lineWidth = w * .42; g.beginPath(); g.moveTo(a[0] - w * .12, a[1] - w * .12); g.lineTo(a[2] - w * .12, a[3] - w * .16); g.stroke();
}
export class Sampler {   // sewn row by row, first all legs one way, then all the way back
  constructor(cv, needle) { this.cv = cv; this.nd = needle; this.n = 0; this.p = 0; this.goal = 0; this.layout(); }
  layout() {
    const W = innerWidth, H = innerHeight, land = W > H * 1.05, P = pattern(land), s = Math.min((W * (land ? .66 : .86)) / P.w, (H * (land ? .46 : .44)) / P.h, 13), d = Math.min(3, devicePixelRatio || 1); this.s = s; this.d = d; this.cv.width = Math.ceil(P.w * s * d); this.cv.height = Math.ceil(P.h * s * d); this.cv.style.width = P.w * s + 'px'; this.cv.style.height = P.h * s + 'px'; const rows = {}; for (const c of P.o) { const k = (c[2] === 'c' ? 1000 : 0) + c[1]; (rows[k] = rows[k] || []).push(c); }
    const q = this.q = []; for (const k of Object.keys(rows).map(Number).sort((a, b) => a - b)) { const r = rows[k].sort((a, b) => a[0] - b[0]); for (const c of r) q.push([c, 0]); for (const c of r.slice().reverse()) q.push([c, 1]); } this.g = this.cv.getContext('2d'); this.g.setTransform(d, 0, 0, d, 0, 0); this.g.clearRect(0, 0, 1e4, 1e4); const n = this.n; this.n = 0; this.to(n);
  }
  to(n) { n = Math.min(this.q.length, Math.floor(n)); for (let i = this.n; i < n; i++) { const [c, k] = this.q[i]; half(this.g, c[0] * this.s, c[1] * this.s, this.s, c[2], k, c[0] * 31 + c[1] * 17 + k); } this.n = n; const e = this.q[Math.min(n, this.q.length - 1)]; if (this.nd) { const x = (e[0][0] + .5) * this.s, y = (e[0][1] + .5) * this.s, up = (n % 2) * 5; this.nd.style.transform = `translate(${x}px,${y - up}px)`; this.nd.style.opacity = n >= this.q.length ? 0 : 1; } }
  // sews towards the loaded share; true once everything is sewn
  step(dt, share) { const N = this.q.length, want = share * N, v = Math.max(170, (want - this.n) * 2.2); this.f = Math.min(want, (this.f ?? this.n) + v * dt); this.to(this.f); return this.n >= N; }
}
const HAT = ['...w...', '..www..', '..rrr..', '..rrr..', '.rrrrr.', '.rrrrr.', '.rrrrr.', 'wwwwwww', 'wwwwwww'];
export function drawHats(cv, n, pop = -1, k = 1) {   // seven small knitted hats
  const s = 3, gap = 7, d = Math.min(3, devicePixelRatio || 1), W = 7 * 7 * s + 6 * gap, H = 9 * s + 6; if (cv.width !== Math.ceil(W * d)) { cv.width = Math.ceil(W * d); cv.height = Math.ceil(H * d); cv.style.width = W + 'px'; cv.style.height = H + 'px'; } const g = cv.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, W, H);
  for (let i = 0; i < 7; i++) { const x0 = i * (7 * s + gap), on = i < n, z = i === pop ? 1 + .45 * Math.sin(k * Math.PI) : 1; g.save(); g.translate(x0 + 3.5 * s, H - 3); g.scale(z, z); g.translate(-3.5 * s, -9 * s);
    if (on) HAT.forEach((r, j) => { for (let a = 0; a < 7; a++) { const c = r[a]; if (c === '.') continue; const x = a * s, y = j * s; g.fillStyle = c === 'w' ? '#cdbf9f' : '#8e1721'; g.fillRect(x, y, s + .3, s + .3); g.strokeStyle = c === 'w' ? '#fbf1dc' : '#e2454c'; g.lineWidth = s * .42; g.lineCap = 'round'; g.beginPath(); g.moveTo(x + s * .16, y + s * .1); g.lineTo(x + s * .5, y + s * .78); g.lineTo(x + s * .84, y + s * .1); g.stroke(); } });
    else { g.setLineDash([2.4, 2.6]); g.lineCap = 'round'; g.lineWidth = 1.35; g.strokeStyle = 'rgba(246,234,210,.62)'; g.beginPath(); g.moveTo(1, 8.4 * s); g.lineTo(6 * s + 2, 8.4 * s); g.lineTo(5.7 * s, 6.4 * s); g.quadraticCurveTo(5.2 * s, 2.2 * s, 3.5 * s, 1.2 * s); g.quadraticCurveTo(1.8 * s, 2.2 * s, 1.3 * s, 6.4 * s); g.closePath(); g.stroke(); } g.restore(); }
}
// a running stitch that breathes; noise pulls it into spikes
export class Thread {
  constructor(cv) { this.cv = cv; this.t = 0; this.a = 0; this.h = new Float32Array(64); this.acc = 0; }
  draw(dt, level, spike) {
    const cv = this.cv, w = cv.clientWidth, h = cv.clientHeight; if (!w) return; const d = Math.min(3, devicePixelRatio || 1); if (cv.width !== Math.round(w * d)) { cv.width = Math.round(w * d); cv.height = Math.round(h * d); } this.t += dt * (1 + level * 1.6); this.acc += dt * 34; const H = this.h; while (this.acc > 1) { this.acc--; for (let i = 63; i; i--) H[i] = H[i - 1] * .985; H[0] = spike; }
    const g = this.g = this.g || cv.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h); const k = Math.min(1, level), mix = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t)), c = k < .5 ? mix([246, 234, 210], [240, 186, 82], k * 2) : mix([240, 186, 82], [226, 48, 52], k * 2 - 1); const y = x => { const u = x / w, m = Math.abs(u - .5) * 2, i = Math.min(62, m * 63), q = H[i | 0] + (H[(i | 0) + 1] - H[i | 0]) * (i % 1), e = 1 - m * m; return h * .5 + Math.sin(u * 9.4 - this.t * 1.5) * (1.6 + 1.5 * Math.sin(this.t * .9)) * e - Math.sin(u * 95) * Math.min(h * .42, (q * 46 + k * 5) * (.35 + .65 * e)); };
    g.lineCap = 'round'; for (const [dy, lw, col] of [[1.3, 3.4, 'rgba(0,0,0,.45)'], [0, 2.3, `rgb(${c})`]]) { g.strokeStyle = col; g.lineWidth = lw; g.beginPath(); for (let x = 3; x < w - 3; x += 9) for (let q = 0; q <= 5.6; q += 1.4) { const X = x + q; if (q) g.lineTo(X, y(X) + dy); else g.moveTo(X, y(X) + dy); } g.stroke(); }
  }
}
