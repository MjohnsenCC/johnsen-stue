// Everything on the glass: title, thread, hats, captions, panels. The room itself is drawn elsewhere.
import { Sampler, drawHats, Thread } from './stitch.js';
const $ = id => document.getElementById(id);
export const store = { get(k, d) { try { const v = localStorage.getItem('sn.' + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem('sn.' + k, JSON.stringify(v)); } catch (e) { /* private mode */ } } };
export const clock = s => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');

export class UI {
  constructor() { this.sampler = new Sampler($('sampler'), $('needle')); this.thread = new Thread($('thread')); this.found = 0; this.hatT = 1; this.sayT = 0; this.stickAt = null; this.g = null; document.body.classList.toggle('mouse', !matchMedia('(pointer: coarse)').matches); addEventListener('resize', () => this.layout()); }
  bind(g) {
    this.g = g; const on = (id, f) => $(id).addEventListener('click', e => { e.preventDefault(); f(); }); on('play', () => g.start('play')); on('free', () => g.start('free')); on('menu', () => g.menu()); on('crouch', () => g.crouch()); on('listen', () => g.listen()); for (const id of ['menu', 'crouch', 'listen', 'panel']) $(id).addEventListener('pointerdown', e => e.stopPropagation());
    addEventListener('pointerdown', e => { document.body.classList.toggle('mouse', e.pointerType === 'mouse'); this.layout(); }, true);
  }
  layout() { this.sampler.layout(); this._pad(); }
  _pad() { const r = $('pad').getBoundingClientRect(); this.stickAt = r.width ? { x: r.left + r.width / 2, y: r.top + r.height / 2, r: r.width / 2 } : null; }
  ready(best) { document.body.className = document.body.className.replace('loading', 'title'); $('status').hidden = true; $('start').hidden = false; const b = $('best'); b.hidden = !best; if (best) b.textContent = 'Your fastest quiet night: ' + clock(best); }
  fail(t) { $('status').textContent = t; }
  mode(m) { const c = document.body.classList; c.toggle('title', m === 'title'); c.toggle('freeplay', m === 'free'); $('start').hidden = m !== 'title'; }
  hud(on) { $('hud').hidden = !on; if (on) { this._pad(); drawHats($('hats'), this.found); } }
  hats(n, pop) { this.found = n; if (pop) { this.hatT = 0; } drawHats($('hats'), n); $('hats').setAttribute('aria-label', n + ' of 7 nisser found'); }
  crouch(on) { const b = $('crouch'); b.setAttribute('aria-pressed', on); b.setAttribute('aria-label', on ? 'Stand up' : 'Crouch'); }
  cool(k) { $('listen').querySelector('.cool').style.setProperty('--k', (k * 100).toFixed(1) + '%'); }
  stick(x, y, on) { const p = $('pad'); p.classList.toggle('on', on); p.firstElementChild.style.transform = `translate(${x * 40}px,${y * 40}px)`; }
  ring(k, x, y) { const r = $('ring'); if (!k) { r.style.opacity = 0; return; } r.style.opacity = .9; r.style.transform = `translate(${x}px,${y}px) scale(${1.25 - .25 * k})`; r.querySelector('circle').style.strokeDasharray = k * 100 + ' 100'; }
  say(t, sec = 3.4) { const s = $('say'); if (!t) { this.sayT = 0; s.classList.remove('on'); return; } s.textContent = t; s.classList.add('on'); this.sayT = sec; }
  ping(x, y, edge, ang) { const p = $('ping'); p.classList.remove('go', 'edge'); void p.offsetWidth; p.style.transform = `translate(${x}px,${y}px)`; p.querySelector('svg').style.transform = `rotate(${ang}rad)`; p.classList.add('go'); if (edge) p.classList.add('edge'); clearTimeout(this.pt); this.pt = setTimeout(() => p.classList.remove('go', 'edge'), 3200); }
  panel(o) { const p = $('panel'); if (!o) { p.hidden = true; return; } $('ptitle').textContent = o.title; const b = $('pbody'); b.replaceChildren(); if (o.hats !== undefined) { const c = document.createElement('canvas'); b.append(c); drawHats(c, o.hats); } for (const l of o.lines || []) { const e = document.createElement('p'); e.textContent = l; b.append(e); } const q = $('pbtn'); q.replaceChildren(); o.buttons.forEach(([label, act, main]) => { const e = document.createElement('button'); e.className = 'patch' + (main ? ' main' : ''); e.textContent = label; e.addEventListener('click', () => act(e)); q.append(e); }); p.hidden = false; }
  get open() { return !$('panel').hidden; }
  toggleSound() { const m = !this.g.sound.on; this.g.sound.mute(!m); store.set('mute', !m); return m; }
  poked() { if (this.g && !this.open) this.g.skip(); }
  frame(dt, level, spike) { if (this.sayT > 0 && (this.sayT -= dt) <= 0) $('say').classList.remove('on'); if (!$('hud').hidden && this.g.mode === 'play') this.thread.draw(dt, level, spike); if (this.hatT < 1) { this.hatT = Math.min(1, this.hatT + dt * 2.2); drawHats($('hats'), this.found, this.found - 1, this.hatT); } }
}
