// Loads room.json + room.txt (deflated, delta coded geometry) and turns them into three.js geometries.
import * as T from '../lib/three.js';

export async function fetchWithProgress(url, onBytes, type = 'arrayBuffer') {
  const r = await fetch(url);
  if (!r.ok) throw new Error(url + ' ' + r.status);
  if (!r.body || !r.body.getReader) { const b = await r.arrayBuffer(); onBytes(b.byteLength); return finish(b, type); }
  const rd = r.body.getReader(), parts = []; let n = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; onBytes(value.length); }
  const u = new Uint8Array(n); let o = 0; for (const p of parts) { u.set(p, o); o += p.length; }
  return finish(u.buffer, type);
}
const finish = (b, t) => t === 'json' ? JSON.parse(new TextDecoder().decode(b)) : t === 'text' ? new TextDecoder().decode(b) : b;

export function b64bytes(s) {
  const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < u.length; i++) u[i] = b.charCodeAt(i); return u;
}
export async function inflate(u8, size) {
  if (typeof DecompressionStream === 'function') {
    try { return new Uint8Array(await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer()); } catch (e) { /* older Safari lacks deflate-raw */ }
  }
  return inflateJS(u8, size);
}
// Small raw-deflate decoder for browsers without DecompressionStream('deflate-raw').
export function inflateJS(src, size) {
  const out = new Uint8Array(size); let ip = 0, op = 0, bb = 0, bl = 0;
  const bits = n => { while (bl < n) { bb |= src[ip++] << bl; bl += 8; } const v = bb & ((1 << n) - 1); bb >>>= n; bl -= n; return v; };
  const tree = L => {
    const c = new Uint16Array(16), o = new Uint16Array(16), s = new Uint16Array(L.length);
    for (const l of L) c[l]++; c[0] = 0; for (let i = 1; i < 16; i++) o[i] = o[i - 1] + c[i - 1];
    for (let i = 0; i < L.length; i++) if (L[i]) s[o[L[i]]++] = i; return { c, s };
  };
  const sym = t => {
    let code = 0, first = 0, idx = 0;
    for (let l = 1; l < 16; l++) { code |= bits(1); const n = t.c[l]; if (code - n < first) return t.s[idx + (code - first)]; idx += n; first = (first + n) << 1; code <<= 1; }
    throw new Error('inflate');
  };
  const LB = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258], LE = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0];
  const DB = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577], DE = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13];
  let fl, fd, last;
  do {
    last = bits(1); const type = bits(2); let lt, dt;
    if (type === 0) { bb = 0; bl = 0; const n = src[ip] | src[ip + 1] << 8; ip += 4; out.set(src.subarray(ip, ip + n), op); ip += n; op += n; continue; }
    if (type === 1) {
      if (!fl) { const l = new Uint8Array(288).fill(8); l.fill(9, 144, 256); l.fill(7, 256, 280); fl = tree(l); fd = tree(new Uint8Array(30).fill(5)); }
      lt = fl; dt = fd;
    } else {
      const nl = bits(5) + 257, nd = bits(5) + 1, nc = bits(4) + 4, cl = new Uint8Array(19), O = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
      for (let i = 0; i < nc; i++) cl[O[i]] = bits(3);
      const ct = tree(cl), L = new Uint8Array(nl + nd); let i = 0;
      while (i < nl + nd) {
        const s = sym(ct);
        if (s < 16) L[i++] = s; else { let p = 0, r; if (s === 16) { p = L[i - 1]; r = 3 + bits(2); } else r = s === 17 ? 3 + bits(3) : 11 + bits(7); while (r--) L[i++] = p; }
      }
      lt = tree(L.subarray(0, nl)); dt = tree(L.subarray(nl));
    }
    for (;;) {
      let s = sym(lt);
      if (s < 256) out[op++] = s; else if (s === 256) break;
      else { s -= 257; const len = LB[s] + bits(LE[s]), d = sym(dt), dist = DB[d] + bits(DE[d]); for (let k = 0; k < len; k++) { out[op] = out[op - dist]; op++; } }
    }
  } while (!last);
  return out;
}

const unplane = (raw, o, n, c) => { // byte planes -> zigzag -> running sum
  const out = new Uint16Array(n * c), hi = o + n * c;
  for (let k = 0; k < c; k++) {
    let a = 0; const p = o + k * n, q = hi + k * n;
    for (let i = 0; i < n; i++) { const z = raw[p + i] | raw[q + i] << 8; a = (a + (z & 1 ? -((z + 1) >> 1) : z >> 1)) & 65535; out[i * c + k] = a; }
  }
  return out;
};

export function decodeMeshes(json, raw) {
  const M = {};
  for (const name in json.meshes) {
    const m = json.meshes[name], n = m.n; let o = m.o;
    const take = c => { const a = unplane(raw, o, n, c); o += n * c * 2; return a; };
    const qp = take(3), qn = take(2), qu = take(2), qc = take(4), qm = m.pm ? take(4) : null;
    const P = new Float32Array(n * 3), N = new Int8Array(n * 4), U = new Float32Array(n * 2), C = new Uint8Array(n * 4);
    for (let i = 0; i < n; i++) {
      for (let k = 0; k < 3; k++) P[i * 3 + k] = m.lo[k] + qp[i * 3 + k] / 65535 * m.ex[k];
      for (let k = 0; k < 2; k++) U[i * 2 + k] = m.ul[k] + qu[i * 2 + k] / 65535 * m.ue[k];
      let x = (qn[i * 2] - 128) / 127, y = (qn[i * 2 + 1] - 128) / 127; const z = 1 - Math.abs(x) - Math.abs(y);
      if (z < 0) { const t = x; x = (1 - Math.abs(y)) * (t >= 0 ? 1 : -1); y = (1 - Math.abs(t)) * (y >= 0 ? 1 : -1); }
      const l = 127 / Math.hypot(x, y, z); N[i * 4] = Math.round(x * l); N[i * 4 + 1] = Math.round(y * l); N[i * 4 + 2] = Math.round(z * l);
      for (let k = 0; k < 4; k++) C[i * 4 + k] = qc[i * 4 + k];
    }
    const lo = unplane(raw, o, m.i, 1); o += m.i * 2; let I = lo;
    if (n > 65535) { const hi = unplane(raw, o, m.i, 1); I = new Uint32Array(m.i); for (let i = 0; i < m.i; i++) I[i] = lo[i] | hi[i] << 16; }
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(N, 4, true));
    g.setAttribute('uv', new T.BufferAttribute(U, 2)); g.setAttribute('color', new T.BufferAttribute(C, 4, true));
    if (qm) { const pm = new Uint8Array(n * 4); for (let i = 0; i < pm.length; i++) pm[i] = qm[i]; g.setAttribute('pm', new T.BufferAttribute(pm, 4, true)); }
    g.setIndex(new T.BufferAttribute(I, 1)); m.p.forEach((p, i) => g.addGroup(p[1], p[2], i));
    g.boundingBox = new T.Box3(new T.Vector3(...m.lo), new T.Vector3(m.lo[0] + m.ex[0], m.lo[1] + m.ex[1], m.lo[2] + m.ex[2]));
    g.boundingSphere = g.boundingBox.getBoundingSphere(new T.Sphere());
    M[name] = { geo: g, mats: m.p.map(p => p[0]) };
  }
  return M;
}
