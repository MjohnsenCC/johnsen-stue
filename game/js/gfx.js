// Renderer: one forward pass into a multisampled HDR target, a few cached shadow maps and mirrors, then glow and grading.
import * as T from '../lib/three.js';
import * as S from './shaders.js';
import { fetchWithProgress, b64bytes, inflate, decodeMeshes } from './data.js';

const lin = h => { const c = [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) / 255); return c.map(v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); };
const COL = ['wall', 'prints', 'prints', 'dogs', 'painting', 'ships', 'cushblue', 'tapestry', 'pine', 'runner', 'skirt', 'atlas'];
const NRM = ['carpet', 'leather', 'wood', 'old', 'weave', 'boucle', 'wicker', 'herring', 'knit', 'runner', 'noise', 'fleece'], MAC = ['back', 'seat'];
// c colour layer, s uv scale, m mode, n slope map, k slope strength, u extra uv scale; r roughness, v its variation, d darkening in the cracks, f reflectance, h sheen, t light passing through, e light group, p per vertex surface, x tint
const MD = {
  wallpaper: { c: 0, r: .80 }, paintw: { n: 'noise', k: 1.3, r: .52, v: .12, d: .94 }, carpet: { n: 'carpet', k: .9, r: .96, d: .30, h: .5, f: .02, x: '1a1715' },
  wood: { n: 'wood', r: .43, v: -.22, d: .60 }, old: { n: 'old', k: .9, r: .80, v: -.2, d: .42 }, pine: { c: 8, s: 1 / .35, n: 'wood', k: .45, r: .46, d: .92 },
  leather: { n: 'leather', k: .8, r: .37, v: .22, d: .72, f: .045, x: '3c251c' }, leatherback: { n: 'back', r: .42, v: .25, d: .55, f: .045, x: '3c251c' }, leatherseat: { n: 'seat', r: .42, v: .25, d: .55, f: .045, x: '3c251c' },
  tapestry: { c: 7, s: 1 / .6, n: 'weave', k: .8, r: .93, h: .35, d: .72 }, linen: { n: 'weave', r: .95, h: .35, d: .62 }, boucle: { n: 'boucle', k: .55, r: .95, h: .4, d: .45 }, velvet: { n: 'weave', k: .25, u: 2.4, r: .85, h: 1.3, d: .95 },
  cushblue: { c: 6, n: 'weave', k: .6, u: .44, r: .92, h: .3, d: .8 }, curtain: { n: 'weave', k: .7, r: .90, h: .45, d: .70, t: .22 }, blanket: { n: 'fleece', k: 1, r: .94, h: .55, d: .72 }, knit: { n: 'knit', k: .8, r: .95, h: .4, d: .45 },
  runner: { c: 9, s: 1 / .16, n: 'runner', k: .8, r: .92, h: .35, d: .7 }, wicker: { n: 'wicker', k: .6, r: .62, d: .30 }, herring: { n: 'herring', k: .9, r: .74, d: .86 }, paint: { p: 1 }, print: { c: 1, m: 2, r: .48 }, ships: { c: 5, r: .30 }, dogs: { c: 3, r: .33 }, painting: { c: 4, r: .28 },
  skirt: { c: 10, n: 'knit', k: .35, u: 1, r: .95, h: .4 }, globe: { c: 11, m: 4, r: .30 }, leaf: { c: 11, m: 3, r: .36, t: .35, f: .05 }, bulb: { e: 1 }, hall: { e: 2 }, violet: { e: 3 }, bulb2: { e: 4 }, glass: { p: 1 }, jar: { p: 1, t: 1 }, crystal: { p: 1 },
};
const MID = Object.fromEntries(Object.keys(MD).map((k, i) => [k, i])), SPECIAL = new Set(['crystal', 'jar', 'glass', 'screen', 'glassN', 'glassW']);
export const LAYER = { MAIN: 0, MIRROR: 1, LAMPSH: 2, TREESH: 3, TWIGSH: 4, FX: 5, LAMPDYN: 6, TREEDYN: 7 };
const TWOSIDED = new Set(['plant', 'vines', 'vase', 'piranha', 'o_flag', 'sack']);
const v3 = (x, y, z) => new T.Vector3(x, y, z);

export class Gfx {
  constructor(canvas, opt = {}) {
    this.canvas = canvas; this.q = opt.quality ?? 1; this.scale = 1; this.maxDpr = opt.maxDpr ?? 2;
    const r = this.r = new T.WebGLRenderer({ canvas, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: !!opt.keep });
    r.outputColorSpace = T.LinearSRGBColorSpace; r.toneMapping = T.NoToneMapping; r.autoClear = false; r.info.autoReset = false;
    T.ColorManagement.enabled = false;
    this.scene = new T.Scene(); this.scene.matrixWorldAutoUpdate = false; this.cam = new T.PerspectiveCamera(70, 1, .035, 24); this.scene.add(this.cam);
    const n4 = n => Array.from({ length: n }, () => new T.Vector4());
    this.U = {
      uCam: { value: v3() }, uTime: { value: 0 }, uLp: { value: v3(-1.812, 2.2, 1.84) }, uLc: { value: v3() }, tSh: { value: null }, uShM: { value: new T.Matrix4() }, uShK: { value: new T.Vector4(1 / 2048, .010, .00014, 0) }, tGobo: { value: null }, uGoboR: { value: 0 },
      uTL: { value: n4(3) }, uTc: { value: v3() }, tTs: { value: null }, uTsM: { value: new T.Matrix4() }, uTree: { value: new T.Vector4(0, 0, 0, 1) }, uSL: { value: n4(32) }, tCl: { value: null }, uClO: { value: v3(-2.4, -.05, -2.95) }, uClS: { value: v3(1 / 8.4, 1 / 2.7, 1 / 5.9) },
      tGr: { value: null }, tGg: { value: null }, tGb: { value: null }, uGiK: { value: 1 }, tEnv: { value: null }, uEnvP: { value: v3(.15, 1.25, .1) }, uEnvL: { value: .15 }, uEnvK: { value: 1 }, tM: { value: null }, tC: { value: null }, tN: { value: null }, tNb: { value: null }, uEm: { value: [1, 1, 0, 1, 1, 0] },
      tNeedle: { value: null }, uFairy: { value: 1 }, uSway: { value: new T.Vector4() }, uLampE: { value: new T.Vector4() }, uGlow: { value: v3(1, .80, .56) }, uGlowK: { value: 1 }, uSizeK: { value: 1 }, uPxK: { value: .002 }, tNight: { value: null }, uNight: { value: 2.1 }, uSnow: { value: 0 },
    };
    this.lights = []; this.shadowDirty = this.treeShadowDirty = this.clusterDirty = this.giDirty = true; this.mirrors = {}; this.time = 0; this.exposure = 1; this.fade = 1; this.alarm = new T.Vector4(0, 0, 0, 0);
    this._mats(); this._post(); this._targets();
  }
  // ---------------------------------------------------------------- materials
  raw(v, f, uniforms, o = {}, defines = {}) {
    const u = {}; for (const k of [...Object.keys(uniforms), ...(o.share || Object.keys(this.U))]) u[k] = uniforms[k] || this.U[k]; delete o.share;
    if (this.q < 1) defines = { ...defines, LOWQ: 1 };
    return new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: v, fragmentShader: f, uniforms: u, defines, ...o });
  }
  _mats() {
    const names = Object.keys(MD), F = S.FRAG(names.length), U = this.U;
    this.uber = this.raw(S.VERT, F, {}); this.uberMacro = this.raw(S.VERT, F, {}, {}, { MACRO: 1 }); this.uberTwo = this.raw(S.VERT, F, {}, { side: T.DoubleSide }, { TWOSIDE: 1 }); this.uberInst = this.raw(S.VERT, F, {}, {}, { INST: 1 });
    const bl = { transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.OneFactor };
    this.glass = this.raw(S.VERT, F, {}, { ...bl }, { BLEND: 1 }); this.jar = this.raw(S.VERT, F, {}, { ...bl, side: T.DoubleSide }, { BLEND: 1, TWOSIDE: 1 });
    this.crystal = this.raw(S.VERT, S.CRYSTAL_F, {}); this.crystal2 = this.raw(S.VERT, S.CRYSTAL_F, { uLampE: { value: new T.Vector4() } });
    this.add = { transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.OneFactor };
    this.depthMat = new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: S.DEPTH_V, fragmentShader: S.DEPTH_F, side: T.DoubleSide, colorWrite: false }); this.depthTwig = new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: S.DEPTH_V, fragmentShader: S.DEPTH_F, side: T.DoubleSide, colorWrite: false, defines: { INST: 1 }, uniforms: { tNeedle: U.tNeedle } });
    this.hilite = this.raw(S.VERT, S.HILITE_F, { uHi: { value: new T.Vector4(1, .78, .45, 0) } }, { ...this.add, depthFunc: T.LessEqualDepth, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4 });
  }
  swayMaterial() { return this.raw(S.VERT, S.FRAG(Object.keys(MD).length), { uSway: { value: new T.Vector4(0, 0, 0, .27) } }, { side: T.DoubleSide }, { TWOSIDE: 1, SWAY: 1 }); }
  mirrorUniforms() { return { tMir: { value: null }, uMirM: { value: new T.Matrix4() }, uMirOn: { value: 0 } }; }
  prepare(name, g) {   // tints, material ids, draw groups
    const geo = g.geo, C = geo.attributes.color.array, N = geo.attributes.normal.array, I = geo.index.array, groups = geo.groups.slice(), mats = []; let uberCount = 0;
    groups.forEach((gr, i) => {
      const m = name === 'sconce' && g.mats[i] === 'bulb' ? 'bulb2' : g.mats[i], d = MD[m], id = MID[m] ?? MID.paint, t = d && d.x ? lin(d.x).map(Math.sqrt) : null, seen = new Uint8Array(geo.attributes.position.count);
      for (let k = gr.start; k < gr.start + gr.count; k++) { const v = I[k]; if (seen[v]) continue; seen[v] = 1; N[v * 4 + 3] = id; if (t) for (let c = 0; c < 3; c++) C[v * 4 + c] = Math.round(C[v * 4 + c] * t[c]); }
      if (!SPECIAL.has(m)) uberCount += gr.count;
    });
    geo.clearGroups(); if (uberCount) { geo.addGroup(0, uberCount, 0); mats.push(g.mats.some(m => m.startsWith('leather') && m !== 'leather') ? this.uberMacro : TWOSIDED.has(name) ? this.uberTwo : this.uber); }
    groups.forEach((gr, i) => { const m = g.mats[i]; if (!SPECIAL.has(m)) return; geo.addGroup(gr.start, gr.count, mats.length); mats.push(m === 'crystal' ? (name === 'sconce' ? this.crystal2 : this.crystal) : m === 'jar' ? this.jar : m === 'glass' ? this.glass : m); });
    g.materials = mats; return g;
  }
  // ---------------------------------------------------------------- download
  async load(base, progress) {
    const J = async (n, t) => fetchWithProgress(base + n, b => progress(b), t), img = async n => {
      const b = await J('tex/' + n + '.webp', 'arrayBuffer'), blob = new Blob([b], { type: 'image/webp' }); let im;
      if (typeof createImageBitmap === 'function') { try { im = await createImageBitmap(blob, { premultiplyAlpha: 'none' }); } catch (e) { im = await createImageBitmap(blob); } } else { im = new Image(); im.src = URL.createObjectURL(blob); await im.decode(); }
      const t = new T.Texture(im); t.flipY = false; t.generateMipmaps = false; t.minFilter = T.LinearFilter; t.colorSpace = T.NoColorSpace; t.needsUpdate = true; return t;
    };
    const files = [...new Set(COL)], [room, bl, raw, gj, gr, tj, needle, night, ...im] = await Promise.all([J('data/room.json', 'json'), J('data/blanket.json', 'json'), J('data/room.txt', 'text'), J('data/gi.json', 'json'), J('data/gi.txt', 'text'), J('data/tex.json', 'json'), img('needles'), img('night'), ...files.map(img), ...NRM.map(n => img('n_' + n)), ...MAC.map(n => img('n_' + n))]);
    this.room = room; room.blanket = bl.blanket; this.texInfo = tj; const M = decodeMeshes(room, await inflate(b64bytes(raw), room.size)); this.mesh = {}; for (const k in M) this.mesh[k] = this.prepare(k, M[k]);
    const by = Object.fromEntries([...files, ...NRM.map(n => 'n_' + n), ...MAC.map(n => 'n_' + n)].map((n, i) => [n, im[i]]));
    this._arrays(by, needle, night); this._table(); this._giLoad(gj, await inflate(b64bytes(gr), gj.size)); this._gobo();
  }
  _arrays(by, needle, night) {
    const r = this.r, big = this.q > 0 ? 1024 : 512, pass = this.raw(S.QUAD_V, S.PACKN_F, { tA: { value: null }, uMode: { value: 0 } }, { depthTest: false, depthWrite: false, share: [] }), an = Math.min(this.q > 0 ? 8 : 4, r.capabilities.getMaxAnisotropy());
    const arr = (n, s, srgb) => { const t = new T.WebGLArrayRenderTarget(s, s, n, { depthBuffer: false, generateMipmaps: false, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, anisotropy: an, colorSpace: srgb ? T.SRGBColorSpace : T.NoColorSpace }); t.texture.wrapS = t.texture.wrapT = T.RepeatWrapping; return t; };
    const draw = (rt, layer, tex, mode, last) => { rt.texture.generateMipmaps = last; tex.wrapS = tex.wrapT = T.ClampToEdgeWrapping; pass.uniforms.tA.value = tex; pass.uniforms.uMode.value = mode; r.setRenderTarget(rt, layer); this.quad(pass); };
    // colours are decoded to linear by the shader after sampling an sRGB target: write them through a linear conversion
    const C = arr(COL.length, big, false); C.texture.colorSpace = T.NoColorSpace; let seenPr = 0;
    COL.forEach((n, i) => draw(C, i, by[n], n === 'prints' ? 2 + seenPr++ : 0, i === COL.length - 1));
    const N = arr(NRM.length, 512, false); NRM.forEach((n, i) => draw(N, i, by['n_' + n], 1, i === NRM.length - 1)); const B = arr(2, 1024, false); MAC.forEach((n, i) => draw(B, i, by['n_' + n], 1, i === 1));
    const Nd = new T.WebGLRenderTarget(512, 512, { depthBuffer: false, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter }); draw(Nd, 0, needle, 4, true); Nd.texture.anisotropy = an; r.setRenderTarget(null);
    this.U.tC.value = C.texture; this.U.tN.value = N.texture; this.U.tNb.value = B.texture; this.U.tNeedle.value = Nd.texture; const Ng = new T.WebGLRenderTarget(night.image.width, night.image.height, { depthBuffer: false, minFilter: T.LinearFilter }); draw(Ng, 0, night, 4, false); this.U.tNight.value = Ng.texture;
    r.setRenderTarget(null); Object.values(by).concat([needle, night]).forEach(t => { t.dispose(); if (t.image.close) t.image.close(); });
  }
  _table() {
    const N = Object.keys(MD).length, u = Array.from({ length: N * 4 }, () => new T.Vector4()), info = this.texInfo.nrm;   // material table: a small texture, because phones have few uniforms
    Object.values(MD).forEach((d, i) => {
      const n = d.n && info[d.n], mac = MAC.indexOf(d.n), s = d.s || 1; u[i * 4].set(d.c ?? 0, s, s, d.c === undefined ? 0 : d.m || 1);
      if (!n) u[i * 4 + 1].set(-1, 1, 1, 0); else if (mac >= 0) u[i * 4 + 1].set(50 + mac, 1, 1, 2 * n.s * (d.k || 1)); else { const x = (d.u || 1) / n.t[0]; u[i * 4 + 1].set(NRM.indexOf(d.n), x, x, 2 * n.s * (d.k || 1)); }
      u[i * 4 + 2].set(d.r ?? .5, d.v || 0, d.d ?? 1, d.f ?? .04); u[i * 4 + 3].set(d.h || 0, d.t || 0, d.e || 0, d.p || 0);
    });
    const t = this.U.tM.value = new T.DataTexture(new Float32Array(u.flatMap(v => v.toArray())), 4, N, T.RGBAFormat, T.FloatType); t.needsUpdate = true;
  }
  _gobo() {   // what the strings of glass do to the lamp light: rays fanning over ceiling and walls
    const W = 1024, H = 64, a = new Uint8Array(W * H * 4), rnd = i => { const x = Math.sin(i * 127.1) * 43758.5453; return x - Math.floor(x); };
    const n1 = (x, k, s) => { const p = x * k, i = Math.floor(p), f = p - i, t = f * f * (3 - 2 * f); return rnd((i % k + k) % k + s * 97) * (1 - t) + rnd(((i + 1) % k + k) % k + s * 97) * t; };
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const u = x / W, e = y / (H - 1) - .5, up = e, k = Math.max(0, 1 - Math.abs(up - .10) / .42), w = u + .006 * Math.sin(e * 22 + u * 40);
      for (let c = 0; c < 3; c++) { const v = w + (c - 1) * .0011, ray = Math.pow(n1(v, 90, 1), 1.6) * .55 + Math.pow(n1(v, 41, 2), 1.3) * .5 + n1(v, 210, 3) * .25; a[(y * W + x) * 4 + c] = Math.round(127 * (1 + (ray - .52) * 1.5 * k)); } a[(y * W + x) * 4 + 3] = 255;
    }
    const t = new T.DataTexture(a, W, H, T.RGBAFormat); t.wrapS = T.RepeatWrapping; t.wrapT = T.ClampToEdgeWrapping; t.magFilter = T.LinearFilter; t.minFilter = T.LinearFilter; t.needsUpdate = true; this.U.tGobo.value = t;
  }
  // ---------------------------------------------------------------- bounce light volume
  _giLoad(j, raw) {
    const n = 30 * 18 * 11, G = j.groups.length; this.gi = { j, n, G, base: new Float32Array(G * n * 12), mix: new Float32Array(n * 12), vis: new Float32Array(n * 4).fill(0), w: j.groups.map(() => [0, 0, 0]), pos: new Float32Array(n * 3), cursor: 0, boxes: [], pending: true }; let o = 0;
    for (let g = 0; g < G; g++) { const s = j.s[g], a0 = o, a1 = o + n * 3; for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) { const q = raw[a0 + c * n + i] / 255, v = q * q * s, b = g * n * 12 + i * 12 + c * 4; this.gi.base[b] = v; for (let k = 0; k < 3; k++) this.gi.base[b + 1 + k] = (raw[a1 + (k * 3 + c) * n + i] - 128) / 127 * 3 * v; } o += n * 12; }
    for (let i = 0; i < n; i++) this.gi.vis[i * 4] = 1;
    const at = (a, i) => a[0] + (a[1] - a[0]) * i / (a[2] - 1); let p = 0; for (let h = 0; h < 11; h++) for (let v = 0; v < 18; v++) for (let e = 0; e < 30; e++) { this.gi.pos[p++] = j.E[e] - 2.26; this.gi.pos[p++] = at(j.H, h); this.gi.pos[p++] = 2.2425 - at(e < 18 ? j.NL : j.NN, v); }
    const mk = k => { const t = new T.Data3DTexture(new Uint16Array(n * 4), 30, 18, 11); t.format = T.RGBAFormat; t.type = T.HalfFloatType; t.minFilter = t.magFilter = T.LinearFilter; t.unpackAlignment = 1; this.U[k].value = t; return t; }; this.gi.tex = [mk('tGr'), mk('tGg'), mk('tGb')];
    const c = new T.Data3DTexture(new Uint8Array(28 * 9 * 20 * 4), 28, 9, 20); c.format = T.RGBAFormat; c.type = T.UnsignedByteType; c.minFilter = c.magFilter = T.NearestFilter; this.U.tCl.value = c; this.cl = c;
  }
  setGI(name, r, g, b) { const w = this.gi.w[this.gi.j.groups.indexOf(name)]; if (Math.abs(w[0] - r) + Math.abs(w[1] - g) + Math.abs(w[2] - b) > .004 * (r + w[0] + .02)) { w[0] = r; w[1] = g; w[2] = b; this.giDirty = true; } }
  giBoxes(list) { this.gi.boxes = list; this.gi.pending = true; this.gi.cursor = 0; }   // [cx,cy,cz, hx,hy,hz, 9 rotation terms (world to box)]
  _giVis(budget) {
    const g = this.gi; if (!g.pending) return; const D = Gfx.DIRS, B = g.boxes, end = Math.min(g.n, g.cursor + budget), R = 1.5;
    for (let i = g.cursor; i < end; i++) {
      const x = g.pos[i * 3], y = g.pos[i * 3 + 1], z = g.pos[i * 3 + 2], near = []; for (const b of B) { const dx = b[0] - x, dy = b[1] - y, dz = b[2] - z, r = R + b[15]; if (dx * dx + dy * dy + dz * dz < r * r) near.push(b); }
      let s = 0, vx = 0, vy = 0, vz = 0, ins = false;
      for (let k = 0; k < D.length; k += 3) {
        let tm = R; for (const b of near) {
          const px = x - b[0], py = y - b[1], pz = z - b[2]; let t0 = 0, t1 = tm;
          for (let a = 0; a < 3; a++) { const o = b[6 + a * 3] * px + b[7 + a * 3] * py + b[8 + a * 3] * pz, d = b[6 + a * 3] * D[k] + b[7 + a * 3] * D[k + 1] + b[8 + a * 3] * D[k + 2] || 1e-6, h = b[3 + a]; let u = (-h - o) / d, v = (h - o) / d; if (u > v) { const w = u; u = v; v = w; } if (u > t0) t0 = u; if (v < t1) t1 = v; if (t0 > t1) break; }
          if (t0 <= t1 && t0 < tm) { tm = t0; if (t0 === 0) ins = true; }
        }
        const v = ins ? .25 : Math.min(1, tm / R); s += v; vx += D[k] * v; vy += D[k + 1] * v; vz += D[k + 2] * v; ins = false;
      }
      const m = D.length / 3; g.vis[i * 4] = Math.max(.06, s / m); g.vis[i * 4 + 1] = vx / m; g.vis[i * 4 + 2] = vy / m; g.vis[i * 4 + 3] = vz / m;
    }
    g.cursor = end; if (end >= g.n) { g.pending = false; this.giDirty = true; }
  }
  _giMix() {
    const g = this.gi, n12 = g.n * 12, m = g.mix; m.fill(0); for (let k = 0; k < g.G; k++) { const w = g.w[k]; if (w[0] + w[1] + w[2] <= 0) continue; const o = k * n12, b = g.base; for (let i = 0; i < n12; i += 12) { for (let c = 0; c < 3; c++) { const q = w[c], j = i + c * 4; m[j] += b[o + j] * q; m[j + 1] += b[o + j + 1] * q; m[j + 2] += b[o + j + 2] * q; m[j + 3] += b[o + j + 3] * q; } } }
    const H = T.DataUtils.toHalfFloat, A = g.tex.map(t => t.image.data), v = g.vis; for (let i = 0; i < g.n; i++) { const s = v[i * 4], x = v[i * 4 + 1], y = v[i * 4 + 2], z = v[i * 4 + 3]; for (let c = 0; c < 3; c++) { const j = i * 12 + c * 4, a = m[j], d = A[c]; d[i * 4] = H(a * s); d[i * 4 + 1] = H(m[j + 1] * s + a * x * 1.1); d[i * 4 + 2] = H(m[j + 2] * s + a * y * 1.1); d[i * 4 + 3] = H(m[j + 3] * s + a * z * 1.1); } }
    for (const t of g.tex) t.needsUpdate = true; this.giDirty = false;
  }
  _clusters() {
    const d = this.cl.image.data, O = this.U.uClO.value, L = this.lights, sx = 8.4 / 28, sy = 2.7 / 9, sz = 5.9 / 20; let o = 0; const act = []; L.forEach((l, i) => { if (l.on > 0 && i < 16) act.push([l, i + 1]); });
    for (let z = 0; z < 20; z++) for (let y = 0; y < 9; y++) for (let x = 0; x < 28; x++) {
      const px = O.x + (x + .5) * sx, py = O.y + (y + .5) * sy, pz = O.z + (z + .5) * sz, best = [0, 0, 0, 0], sc = [0, 0, 0, 0];
      for (const [l, i] of act) { const a = Math.max(0, Math.abs(l.p.x - px) - sx / 2), b = Math.max(0, Math.abs(l.p.y - py) - sy / 2), c = Math.max(0, Math.abs(l.p.z - pz) - sz / 2), d2 = a * a + b * b + c * c; if (d2 > l.range * l.range) continue; let s = l.power / (d2 + .02), q = i; for (let k = 0; k < 4; k++) if (s > sc[k]) { const ts = sc[k], tb = best[k]; sc[k] = s; best[k] = q; s = ts; q = tb; } }
      d[o++] = best[0]; d[o++] = best[1]; d[o++] = best[2]; d[o++] = best[3];
    }
    this.cl.needsUpdate = true; this.clusterDirty = false;
  }
  _lights() {
    const u = this.U.uSL.value; this.lights.forEach((l, i) => { if (i > 15) return; u[i * 2].set(l.p.x, l.p.y, l.p.z, 1 / l.range ** 4); const k = l.on * (l.fl ?? 1); u[i * 2 + 1].set(l.c[0] * k, l.c[1] * k, l.c[2] * k, l.r2 ?? .0012); });
  }
  // ---------------------------------------------------------------- targets
  _targets() {
    const hf = { type: T.HalfFloatType, depthBuffer: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter }; const sh = s => { const d = new T.DepthTexture(s, s, T.UnsignedIntType); d.compareFunction = T.LessEqualCompare; d.minFilter = d.magFilter = T.LinearFilter; return new T.WebGLRenderTarget(s, s, { format: T.RedFormat, type: T.UnsignedByteType, minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthTexture: d }); };
    const n = this.q > 0 ? 2048 : 1024; this.shRT = sh(n); this.shStat = sh(n); this.U.tSh.value = this.shRT.depthTexture; this.U.uShK.value.set(1 / n, this.q > 0 ? .010 : .018, .00014, 0); this.tsRT = sh(512); this.tsStat = sh(512); this.U.tTs.value = this.tsRT.depthTexture; this.movers = new Set(); this.shadowStale = this.treeStale = true; this.shCam = new T.PerspectiveCamera(146, 1, .14, 9); this.shCam.layers.set(LAYER.LAMPSH); this.twigCam = this.shCam.clone(); this.twigCam.layers.set(LAYER.TWIGSH); this.tsCam = new T.PerspectiveCamera(112, 1, .5, 8); this.tsCam.layers.set(LAYER.TREESH);
    this.envRTs = [0, 1].map(() => new T.WebGLCubeRenderTarget(this.q > 0 ? 128 : 64, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter })); this.envFirst = true; this.envAge = 9; const z = new T.WebGLCubeRenderTarget(4, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter }); this.envNone = z; this.U.tEnv.value = z.texture; this.envDirty = true; this.envCam = new T.CubeCamera(.05, 14, this.envRTs[0]); this.envCam.children.forEach(c => { c.layers.set(LAYER.MIRROR); });
    this.hf = hf; this.r.setRenderTarget(null);
  }
  resize(w, h, dpr) {
    this.css = [w, h]; const d = Math.min(dpr, this.maxDpr); this.dpr = d; this.r.setPixelRatio(d); this.r.setSize(w, h, false); this.cam.aspect = w / h; this._rt();
  }
  // what a slow phone gives up first: 1 mirrors every other frame, 2 also soft contact shadows and half of the edge smoothing, 3 also mirrors
  setEco(n) { const o = this.eco || 0; if (n === o) return; this.eco = n; if (n > 2 !== o > 2) for (const m of Object.values(this.mirrors)) { m.u.uMirOn.value = 0; m.seen = 0; } if (n > 1 !== o > 1 && this.css) { this.rtW = 0; this._rt(); } }
  setScale(s) { if (Math.abs(s - this.scale) < .02) return; this.scale = s; this._rt(); }
  _rt() {
    const [w, h] = this.css, k = this.dpr * this.scale, W = Math.max(16, Math.round(w * k)), H = Math.max(16, Math.round(h * k)); if (this.rtW === W && this.rtH === H) return; this.rtW = W; this.rtH = H; for (const t of [this.main, this.ao, this.ao2, ...(this.bl || []), ...(this.up || []), ...(this.lm || []), ...(this.lu || [])]) if (t) t.dispose();
    const d = new T.DepthTexture(W, H, T.UnsignedIntType); d.minFilter = d.magFilter = T.NearestFilter; this.main = new T.WebGLRenderTarget(W, H, { ...this.hf, depthBuffer: true, samples: this.q > 0 && !(this.eco > 1) ? 4 : 2, depthTexture: d });
    const a = Math.ceil(W / 2), b = Math.ceil(H / 2), ao = { ...this.hf, format: T.RGBAFormat }; this.ao = new T.WebGLRenderTarget(a, b, ao); this.ao2 = new T.WebGLRenderTarget(a, b, ao); this.bl = []; this.up = []; let x = W, y = H; for (let i = 0; i < 6; i++) { x = Math.max(2, x >> 1); y = Math.max(2, y >> 1); this.bl.push(new T.WebGLRenderTarget(x, y, this.hf)); if (i < 5) this.up.push(new T.WebGLRenderTarget(x, y, this.hf)); }
    const L = { ...this.hf, format: T.RedFormat }; this.lm = [8, 16, 32, 64].map(k => new T.WebGLRenderTarget(Math.max(2, Math.ceil(W / k)), Math.max(2, Math.ceil(H / k)), L)); this.lu = [8, 16, 32].map(k => new T.WebGLRenderTarget(Math.max(2, Math.ceil(W / k)), Math.max(2, Math.ceil(H / k)), L)); if (!this.ad) { this.ad = [0, 1].map(() => new T.WebGLRenderTarget(1, 1, { ...L, minFilter: T.NearestFilter, magFilter: T.NearestFilter })); this.adNew = true; }
  }
  // ---------------------------------------------------------------- post
  _post() {
    this.qs = new T.Scene(); this.qs.matrixWorldAutoUpdate = false; const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); this.qm = new T.Mesh(g); this.qm.frustumCulled = false; this.qs.add(this.qm); this.qc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const m = (f, u) => this.raw(S.QUAD_V, f, u, { depthTest: false, depthWrite: false, share: [] }), v = x => ({ value: x }), px = () => v(new T.Vector2()); this.P = { ao: m(S.AO_F, { tD: v(null), uP: v(new T.Vector4()), uNF: v(new T.Vector2()), uPx: px() }), aob: m(S.AOB_F, { tA: v(null), uDir: px() }), down: m(S.DOWN_F, { tA: v(null), uPx: px(), uFirst: v(0) }), up: m(S.UP_F, { tA: v(null), tB: v(null), uPx: px(), uK: v(1) }), lum: m(S.LUM_F, { tA: v(null), uPx: px(), uFirst: v(0) }), lup: m(S.LUP_F, { tA: v(null), tB: v(null), uPx: px(), uK: v(.5) }), adapt: m(S.ADAPT_F, { tA: v(null), tB: v(null), uK: v(1) }), fin: m(S.FINAL_F, { tD: v(null), uNF: v(new T.Vector2()), tL: v(null), tAd: v(null), uLocal: v(new T.Vector2(.28, .50)), uAuto: v(.80), tA: v(null), tB: v(null), tO: v(null), uPx: px(), uTime: v(0), uExp: v(1), uAoK: v(1), uVig: v(.55), uFade: v(1), uBloom: v(.07), uSharp: v(.35), uTint: v(v3(1.03, 1.0, 1.24)), uAlarm: v(this.alarm) }) };
  }
  quad(m) { this.qm.material = m; this.r.render(this.qs, this.qc); }
  // ---------------------------------------------------------------- mirrors (television and the two dark windows)
  addMirror(name, plane, uniforms, size) { this.mirrors[name] = { plane, u: uniforms, rt: new T.WebGLRenderTarget(size, size, { ...this.hf, depthBuffer: true }), cam: new T.PerspectiveCamera(), seen: 0 }; this.mirrors[name].cam.layers.set(LAYER.MIRROR); this.mirrors[name].cam.layers.enable(LAYER.FX); }
  _mirror(m) {
    const { n, p, w } = m.plane(), c = this.cam, e = c.position, d = (e.x - p.x) * n.x + (e.y - p.y) * n.y + (e.z - p.z) * n.z; if (d <= .02) return false;
    const v = m.cam, refl = (q, isDir) => { const k = 2 * (isDir ? q.dot(n) : (q.x - p.x) * n.x + (q.y - p.y) * n.y + (q.z - p.z) * n.z); return q.clone().addScaledVector(n, -k); };
    const f = v3(0, 0, -1).applyQuaternion(c.quaternion), up = v3(0, 1, 0).applyQuaternion(c.quaternion), pos = refl(e, false), to = refl(e.clone().add(f), false); v.position.copy(pos); v.up.copy(refl(up, true)); v.lookAt(to); v.near = c.near; v.far = 14; v.updateMatrixWorld(); v.projectionMatrix.copy(c.projectionMatrix); v.matrixWorldInverse.copy(v.matrixWorld).invert();
    const M = m.u.uMirM.value; M.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(v.projectionMatrix).multiply(v.matrixWorldInverse);
    const pl = new T.Plane().setFromNormalAndCoplanarPoint(n, p).applyMatrix4(v.matrixWorldInverse), cp = new T.Vector4(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant), P = v.projectionMatrix, q = new T.Vector4((Math.sign(cp.x) + P.elements[8]) / P.elements[0], (Math.sign(cp.y) + P.elements[9]) / P.elements[5], -1, (1 + P.elements[10]) / P.elements[14]); cp.multiplyScalar(2 / cp.dot(q)); P.elements[2] = cp.x; P.elements[6] = cp.y; P.elements[10] = cp.z + 1; P.elements[14] = cp.w; v.projectionMatrixInverse.copy(P).invert();
    const on = m.u.uMirOn.value; m.u.uMirOn.value = 0; m.u.tMir.value = null; if (m.hide) m.hide.visible = false; this.U.uCam.value.copy(pos); this.r.setRenderTarget(m.rt); this.r.setClearColor(0, 0); this.r.clear(); this.r.render(this.scene, v); if (m.hide) m.hide.visible = true; m.u.tMir.value = m.rt.texture; m.u.uMirOn.value = 1; return true;
  }
  // ---------------------------------------------------------------- frame
  // Things that stand still live in a stored shadow map; only what moves is drawn again, on top of a copy.
  mover(m, on) {
    if (on === this.movers.has(m)) return; if (on) this.movers.add(m); else this.movers.delete(m); const A = 1 << LAYER.LAMPSH, B = 1 << LAYER.TREESH, C = 1 << LAYER.LAMPDYN, D = 1 << LAYER.TREEDYN; let hit = 0;
    m.traverse(o => { const l = o.layers; if (on) { if (l.mask & A) l.mask = l.mask & ~A | C; if (l.mask & B) l.mask = l.mask & ~B | D; } else { if (l.mask & C) l.mask = l.mask & ~C | A; if (l.mask & D) l.mask = l.mask & ~D | B; } hit |= l.mask; }); if (hit & (A | C)) this.shadowStale = true; if (hit & (B | D)) this.treeStale = true;
  }
  _copyDepth(a, b, n) {
    const r = this.r, gl = r.getContext(), P = r.properties, f = P.get(a).__webglFramebuffer, h = P.get(b).__webglFramebuffer; if (!f || !h || this.noBlit) return false;
    r.state.bindFramebuffer(gl.READ_FRAMEBUFFER, f); r.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, h); gl.blitFramebuffer(0, 0, n, n, 0, 0, n, n, gl.DEPTH_BUFFER_BIT, gl.NEAREST); if (this.blitOk === undefined) { this.blitOk = gl.getError() === 0; if (!this.blitOk) this.noBlit = true; } r.state.bindFramebuffer(gl.READ_FRAMEBUFFER, null); return !this.noBlit;
  }
  _shadowPass(rt, cam, still, moving, twigs, clear) {
    const r = this.r, s = this.scene; r.setRenderTarget(rt); if (clear) r.clear(); s.overrideMaterial = this.depthMat; if (still) { cam.layers.set(still); r.render(s, cam); } if (moving) { cam.layers.set(moving); r.render(s, cam); } if (twigs) { s.overrideMaterial = this.depthTwig; r.render(s, this.twigCam); } s.overrideMaterial = null;
  }
  lampShadow() {
    const c = this.shCam, n = this.movers.size; c.position.copy(this.U.uLp.value); c.up.set(0, 1, 0); c.lookAt(c.position.x + .45, c.position.y - .77, c.position.z - .45); c.updateMatrixWorld(); c.updateProjectionMatrix(); this.twigCam.position.copy(c.position); this.twigCam.quaternion.copy(c.quaternion); this.twigCam.updateMatrixWorld(); this.twigCam.updateProjectionMatrix(); this.U.uShM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    const L = LAYER.LAMPSH, D = LAYER.LAMPDYN; if (this.shadowStale) { this._shadowPass(this.shStat, c, L, 0, true, true); this.shadowStale = false; } if (n) { this.r.setRenderTarget(this.shRT); this.r.clear(); if (this._copyDepth(this.shStat, this.shRT, this.shRT.width)) this._shadowPass(this.shRT, c, 0, D, false, false); else this._shadowPass(this.shRT, c, L, D, true, true); } this.U.tSh.value = (n ? this.shRT : this.shStat).depthTexture; this.shadowDirty = false;
  }
  treeShadow() {
    const c = this.tsCam, t = this.U.uTree.value, n = this.movers.size, r = this.r; c.position.set(t.x, .92, t.z); c.up.set(0, 1, 0); c.lookAt(t.x + .66, .80, t.z + .75); c.updateMatrixWorld(); c.updateProjectionMatrix(); this.U.uTsM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    const L = LAYER.TREESH, D = LAYER.TREEDYN; if (this.treeStale) { this._shadowPass(this.tsStat, c, L, 0, false, true); this.treeStale = false; } if (n) { r.setRenderTarget(this.tsRT); r.clear(); if (this._copyDepth(this.tsStat, this.tsRT, 512)) this._shadowPass(this.tsRT, c, 0, D, false, false); else this._shadowPass(this.tsRT, c, L, D, false, true); } this.U.tTs.value = (n ? this.tsRT : this.tsStat).depthTexture; this.treeShadowDirty = false;
  }
  env(all) {
    const r = this.r, U = this.U, k = U.uEnvK.value || 1, dst = this.envRTs[1]; if (this.envFace === undefined) this.envFace = 0; const first = this.envFirst; if (first) { U.tEnv.value = this.envNone.texture; U.uEnvK.value = 0; }
    for (const m of Object.values(this.mirrors)) { m.on = m.u.uMirOn.value; m.u.uMirOn.value = 0; } U.uCam.value.copy(U.uEnvP.value); this.envCam.position.copy(U.uEnvP.value); if (this.envCam.coordinateSystem !== r.coordinateSystem) { this.envCam.coordinateSystem = r.coordinateSystem; this.envCam.updateCoordinateSystem(); } this.envCam.updateMatrixWorld(true); r.setClearColor(0, 0);
    do { const i = this.envFace++; dst.texture.generateMipmaps = i === 5; r.setRenderTarget(dst, i); r.clear(); r.render(this.scene, this.envCam.children[i]); } while (all && this.envFace < 6); r.setRenderTarget(null);
    for (const m of Object.values(this.mirrors)) m.u.uMirOn.value = m.on; if (this.envFace >= 6) { this.envFace = undefined; this.envRTs.reverse(); U.tEnv.value = this.envRTs[0].texture; U.uEnvK.value = k; this.envFirst = false; this.envDirty = false; this.envAge = 0; }
  }
  render(dt) {
    const r = this.r, U = this.U, c = this.cam; r.info.reset(); this.time += dt; U.uTime.value = this.time % 3600; c.updateProjectionMatrix(); c.updateMatrixWorld(); this.scene.updateMatrixWorld();
    this._giVis(this.gi.fast ? 6000 : 260); if (this.giDirty) this._giMix(); if (this.clusterDirty) this._clusters(); this._lights();
    if (this.shadowDirty || this.shadowStale) this.lampShadow(); if (this.treeShadowDirty || this.treeStale) this.treeShadow(); this.envAge += dt; if ((this.envDirty && (this.envAge > (this.eco ? 2.5 : .8) || this.envFirst)) || this.envFace !== undefined) { if (this.envFirst && !this.gi.pending) this.env(true); else if (!this.envFirst) this.env(false); }
    // the most visible mirror is refreshed each frame, the others take turns
    const fr = new T.Frustum().setFromProjectionMatrix(new T.Matrix4().multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)); let vis = Object.values(this.mirrors).filter(m => { const p = m.plane(); const s = new T.Sphere(p.p, p.w); return fr.intersectsSphere(s) && (c.position.x - p.p.x) * p.n.x + (c.position.y - p.p.y) * p.n.y + (c.position.z - p.p.z) * p.n.z > .02; }); vis.sort((a, b) => a.seen - b.seen); if (this.noMirrors || this.eco > 2) vis = []; else if (this.eco > 0) { this.odd = !this.odd; if (this.odd) vis = vis.filter(m => !m.seen); } for (const m of vis.slice(0, this.allMirrors ? 3 : 1)) { this._mirror(m); m.seen = ++this.tick || (this.tick = 1); }
    U.uCam.value.copy(c.position); U.uPxK.value = 2 * Math.tan(c.fov * Math.PI / 360) / this.rtH; r.setRenderTarget(this.main); r.setClearColor(0, 0); r.clear(); c.layers.enable(LAYER.FX); r.render(this.scene, c);
    this.draws = r.info.render.calls; this.tris = r.info.render.triangles; const P = this.P, tx = this.main.texture;
    const ao = this.q > 0 && !(this.eco > 1); if (ao) { const a = P.ao.uniforms, th = Math.tan(c.fov * Math.PI / 360); a.tD.value = this.main.depthTexture; a.uP.value.set(th * c.aspect, th, 0, 0); a.uNF.value.set(c.near, c.far); a.uPx.value.set(1 / this.rtW, 1 / this.rtH); r.setRenderTarget(this.ao); this.quad(P.ao); const b = P.aob.uniforms; b.tA.value = this.ao.texture; b.uDir.value.set(2 / this.rtW, 0); r.setRenderTarget(this.ao2); this.quad(P.aob); b.tA.value = this.ao2.texture; b.uDir.value.set(0, 2 / this.rtH); r.setRenderTarget(this.ao); this.quad(P.aob); }
    const d = P.down.uniforms; let src = tx, w = this.rtW, h = this.rtH; this.bl.forEach((t, i) => { d.tA.value = src; d.uPx.value.set(1 / w, 1 / h); d.uFirst.value = i ? 0 : 1; r.setRenderTarget(t); this.quad(P.down); src = t.texture; w = t.width; h = t.height; });
    const u = P.up.uniforms; let last = this.bl[5]; for (let i = 4; i >= 0; i--) { u.tA.value = last.texture; u.tB.value = this.bl[i].texture; u.uPx.value.set(.5 / last.width, .5 / last.height); u.uK.value = 1.0; r.setRenderTarget(this.up[i]); this.quad(P.up); last = this.up[i]; }
    const lp = P.lum.uniforms; src = tx; w = this.rtW / 2; h = this.rtH / 2; this.lm.forEach((t, i) => { lp.tA.value = src; lp.uFirst.value = i ? 0 : 1; lp.uPx.value.set(i ? .5 / w : 2 / this.rtW, i ? .5 / h : 2 / this.rtH); r.setRenderTarget(t); this.quad(P.lum); src = t.texture; w = t.width; h = t.height; });
    const lq = P.lup.uniforms; last = this.lm[3]; for (let i = 2; i >= 0; i--) { lq.tA.value = last.texture; lq.tB.value = this.lm[i].texture; lq.uPx.value.set(.5 / last.width, .5 / last.height); lq.uK.value = [.55, .55, .5][i]; r.setRenderTarget(this.lu[i]); this.quad(P.lup); last = this.lu[i]; } const loc = last;
    const aq = P.adapt.uniforms; aq.tA.value = this.lm[3].texture; aq.tB.value = this.ad[0].texture; aq.uK.value = this.adNew ? 1 : 1 - Math.exp(-dt * 1.6); this.adNew = false; r.setRenderTarget(this.ad[1]); this.quad(P.adapt); this.ad.reverse(); last = this.up[0];
    const f = P.fin.uniforms; f.tL.value = loc.texture; f.tAd.value = this.ad[0].texture; f.tA.value = tx; f.tB.value = last.texture; f.tO.value = this.ao.texture; f.tD.value = this.main.depthTexture; f.uNF.value.set(c.near, c.far); f.uAoK.value = ao ? 1 : 0; f.uPx.value.set(1 / this.rtW, 1 / this.rtH); f.uTime.value = this.time; f.uExp.value = this.exposure; f.uFade.value = this.fade; r.setRenderTarget(null); this.quad(P.fin);
  }
}
Gfx.DIRS = (() => { const o = [], n = 18; for (let i = 0; i < n; i++) { const y = 1 - (2 * i + 1) / n, r = Math.sqrt(1 - y * y), a = i * 2.399963; o.push(Math.cos(a) * r, y, Math.sin(a) * r); } return new Float32Array(o); })();
export { MD, MID, lin };
