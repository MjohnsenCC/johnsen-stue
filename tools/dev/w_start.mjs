// does it start at all, and what does the engine say about it?
export default async h => {
  console.log(await h.start()); await h.go(process.env.QS || 'manual&keep&scale=.5'); const t = Date.now();
  await h.eval(() => { window.__err = window.__err || []; addEventListener('error', e => __err.push(String(e.message))); addEventListener('unhandledrejection', e => __err.push('rej ' + String(e.reason && e.reason.stack || e.reason))); });
  let s; for (;;) { s = await h.eval(() => ({ sn: !!window.__sn && !!window.__sn.game, status: document.getElementById('status') && document.getElementById('status').textContent, play: !!document.getElementById('play') && getComputedStyle(document.getElementById('play')).visibility, cls: document.documentElement.className + '|' + document.body.className, err: window.__err })); if (s.sn || Date.now() - t > 70000) break; await h.wait(700); }
  console.log('after', Date.now() - t, 'ms', JSON.stringify(s)); await h.shot('wk_start');
  console.log(JSON.stringify(await h.eval(() => { const c = document.createElement('canvas'), gl = c.getContext('webgl2'); if (!gl) return 'no webgl2'; const d = gl.getExtension('WEBGL_debug_renderer_info'); return { r: d && gl.getParameter(d.UNMASKED_RENDERER_WEBGL), v: gl.getParameter(gl.VERSION), fu: gl.getParameter(gl.MAX_FRAGMENT_UNIFORM_VECTORS), ua: navigator.userAgent, ext: gl.getSupportedExtensions().filter(e => /float|aniso|half/.test(e)), ds: typeof DecompressionStream, sb: typeof SharedArrayBuffer }; })));
};
