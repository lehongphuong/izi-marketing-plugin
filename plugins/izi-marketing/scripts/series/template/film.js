// film.js — one episode of a Manga Panels series (izi-marketing engine). Canvas 2D, logical size from episode.json, every time from beats.json.
// Page contract (Lemo-Opuscar renderer): window.DUR, window.render(t), window.TEXTS(t) (every text the viewer must read), window.EV (foley), window.READY.
// Code adapted from the Lemo-Opuscar Manga Panels demo (LemoLab, MIT licence — see CREDITS).
//
// HOW TO MAKE AN EPISODE FROM THIS TEMPLATE (director):
//   1. tools/images.txt: every drawing of the episode (library raw → img/<name>.png). The name "recap" = last episode's cliffhanger drawing.
//   2. tools/beats.py: the shot list SC (scene id, seconds) + lines L → beats.json (python3 tools/beats.py).
//   3. Here: one function per scene id in SCENES. The standard scenes recap / black / stamp are ready; keep them.
//      Helpers: plate (background + figure), split2 (two stacked panels), fbPanel / fbLabel (flashback grade), focus / speed lines, sfx.
//   4. POS: where each line's balloon / box sits (optional: lines without POS are placed top / bottom in turn).
//   5. buildEvents: foley on the timeline (mix.py knows the event types).
// The sample below (scenes a, b, c) runs as-is with the template's sample images and voices, so `QUICK=1 sh build.sh` can be tested.
import {
  EP, W, H, PAPER, INK, ACC, X, reset, font, label, clamp, lerp, seg, eo, ei, eio, back, rng, boil, IMG, load, halo, tone, lineTone,
  makeGrain, grain, TX, reg, passText, path, panel, put, cover, coverPt, focus, speed, rings, star, sfx, text, fitSize, afBox,
  hballoon, hbox, shout, vballoon, ph, sweat, HITS, cam, flash
} from './kit.js';

const SER = EP.series || {};
const N = EP.n || 1;
let BJ, NAMES = [], KEYED = new Set();
const T = id => BJ.cuts[id];
const LN = id => BJ.lines.find(l => l.id === id);
const SC0 = id => (BJ.scenes.find(s => s.id === id) || { t0: 0 }).t0;
const SC1 = id => (BJ.scenes.find(s => s.id === id) || { t1: 0 }).t1;

// ── drawing helpers (page coordinates: centre (0,0), frame ±W/2 × ±H/2) ──
const HW = W / 2, HH = H / 2, M = 35;                                  // half sizes, page margin
const FULL = [[-HW + M, -HH + M], [HW - M, -HH + M], [HW - M, HH - M], [-HW + M, HH - M]];
const page = (c = PAPER) => { X.fillStyle = c; X.fillRect(-W, -H, W * 2, H * 2); };
const tbg = (k, x0, y0, w, h, fn, cell = 8) => X.drawImage(tone(k, w, h, fn, cell), x0, y0);
// image covering a box, or the placeholder if the drawing is missing
function C(n, x0, y0, w, h, o = {}) { if (IMG[n]) cover(n, x0, y0, w, h, o); else ph(n, x0, y0, w, h); }
// background printed lighter (a = how much of the drawing stays)
function BG(n, x0, y0, w, h, o = {}, a = .55) { C(n, x0, y0, w, h, o); X.save(); X.globalAlpha = 1 - a; X.fillStyle = PAPER; X.fillRect(x0, y0, w, h); X.restore(); }
// figure (cut-out with its white outline when keyed): relative point (u, v) at (ax, ay), display height hgt
function F(n, u, v, ax, ay, hgt, rot = 0, o = {}) { const im = IMG[n + 'H'] || IMG[n]; if (im) put(im, u, v, ax, ay, hgt, rot, o); else ph(n, ax - hgt * .3, ay - hgt * v, hgt * .6, hgt); }

// plate + figure: one full panel, a background plate (lightened) and a figure standing at the bottom, slow push in
function plate(t, t0, bg, fig, o = {}) {
  const l = t - t0;
  cam(t, 0, 0, 1 + (o.push ?? .02) * l, 0, () => {
    page();
    panel(t, o.pts || FULL, t0, o.dir || 'D', (x0, y0, w, h) => {
      if (bg) BG(bg, x0, y0, w, h, { z: 1.05 + .03 * l, fu: o.fu ?? .5, fv: o.fv ?? .5 }, o.bgA ?? .6);
      else tbg('pl' + w + 'x' + h, x0, y0, w, h, (u, v) => .12 + .1 * v, 9);
      if (fig) F(fig, .5, 1, x0 + w * (o.figU ?? .5), y0 + h + 20, h * (o.figH ?? .78), 0, { flip: o.flip });
    }, { slam: o.slam ?? 40 });
  });
}
// two stacked panels (top / bottom), the second inks in at t0 + gap; each draw(x0, y0, w, h, l)
function split2(t, t0, top, bottom, o = {}) {
  const g = 18, mid = o.mid ?? -40, gap = o.gap ?? .35;
  const P1 = [[-HW + M, -HH + M], [HW - M, -HH + M], [HW - M, mid - g + 30], [-HW + M, mid - g - 30]];
  const P2 = [[-HW + M, mid + g - 30], [HW - M, mid + g + 30], [HW - M, HH - M], [-HW + M, HH - M]];
  cam(t, 0, 0, 1 + .012 * (t - t0), 0, () => {
    page();
    panel(t, P1, t0, 'R', top, { slam: 50 });
    panel(t, P2, t0 + gap, 'L', bottom, { slam: 50 });
  });
}

// ── flashback grade: old paper, coarse grain, flicker, scratches, soft dark vignette ──
const OLD = '#16110C', NOISE = [];
function makeNoise() {
  for (let k = 0; k < 4; k++) {
    const c = document.createElement('canvas'); c.width = 270; c.height = 480; const g = c.getContext('2d'), d = g.createImageData(270, 480), r = rng(100 + k);
    for (let i = 0; i < d.data.length; i += 4) { const v = 150 + r() * 105; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
    g.putImageData(d, 0, 0); NOISE.push(c);
  }
}
function fbGrade(x0, y0, w, h, t, amt = 1) {
  if (amt <= 0) return;
  const b = boil(t, 12), r = rng(b * 13 + 7);
  X.save(); X.beginPath(); X.rect(x0, y0, w, h); X.clip();
  X.globalAlpha = amt; X.globalCompositeOperation = 'multiply';
  X.fillStyle = '#CDB993'; X.fillRect(x0, y0, w, h);
  X.globalAlpha = .38 * amt; X.drawImage(NOISE[b % 4], x0, y0, w, h);
  X.globalCompositeOperation = 'source-over';
  X.globalAlpha = (.04 + r() * .07) * amt; X.fillStyle = '#000'; X.fillRect(x0, y0, w, h);
  const g = X.createRadialGradient(x0 + w / 2, y0 + h / 2, Math.min(w, h) * .28, x0 + w / 2, y0 + h / 2, Math.hypot(w, h) * .56);
  g.addColorStop(0, 'rgba(22,17,12,0)'); g.addColorStop(.7, 'rgba(22,17,12,.35)'); g.addColorStop(1, 'rgba(22,17,12,.92)');
  X.globalAlpha = amt; X.fillStyle = g; X.fillRect(x0, y0, w, h);
  X.globalAlpha = .55 * amt; X.lineCap = 'round';
  for (let i = 0; i < 3; i++) { if (r() < .45) continue; const xx = x0 + r() * w; X.strokeStyle = r() < .5 ? '#F3EAD6' : '#100C08'; X.lineWidth = .8 + r() * 1.6; X.beginPath(); X.moveTo(xx, y0 + r() * h * .3); X.lineTo(xx + (r() - .5) * 10, y0 + h * (.6 + r() * .4)); X.stroke(); }
  for (let i = 0; i < 6; i++) { X.fillStyle = r() < .5 ? '#F3EAD6' : '#100C08'; X.beginPath(); X.arc(x0 + r() * w, y0 + r() * h, 1 + r() * 3, 0, Math.PI * 2); X.fill(); }
  X.restore();
}
// a panel in the flashback: content + grade, a dark brown line instead of ink. Draw flashback drawings with a coarse screen (images.txt --cell 11).
function fbPanel(t, pts, tin, dir, draw, o = {}) {
  panel(t, pts, tin, dir, (x0, y0, w, h, l) => { draw(x0, y0, w, h, l); fbGrade(x0, y0, w, h, t); }, { slam: o.slam ?? 30, line: '#2A2118', lw: 4, bg: OLD });
}
// flashback tag (labels.flashback, "{k} … ago"), screen space bottom-left
function fbLabel(t, t0, k) {
  if (t < t0) return;
  const s = label('flashback', { k });
  X.save(); X.font = font('label', 44, 800); const wd = X.measureText(s).width; X.restore();
  X.save(); X.globalAlpha = eo(seg(t, t0, t0 + .25)); X.fillStyle = '#E9DDC4'; X.fillRect(40, H - 138, wd + 40, 70); X.restore();
  text(t, s, 58, H - 84, 44, t0, { f: 'label', w: 800, noPop: true, col: OLD, id: 'fb', ls: 4 });
}

// ════════ STANDARD SCENES (keep) ════════
// recap: last episode's cliffhanger drawing ("recap" in images.txt) in a soft-edged paper window on black + labels.recap ("EPISODE n−1")
function S_recap(t) {
  const t0 = SC0('recap');
  cam(t, 0, 0, 1 + .02 * (t - t0), 0, () => {
    page(INK);
    X.save(); X.beginPath();
    const rx = (HW - M) * .94, ry = (HH - M) * .88, cy = 30;
    for (let i = 0; i <= 64; i++) { const a = i / 64 * Math.PI * 2, rr = 1 + .03 * Math.sin(i * 1.7 + 1); X.lineTo(Math.cos(a) * rx * rr, cy + Math.sin(a) * ry * rr); }
    X.closePath(); X.fillStyle = PAPER; X.fill(); X.clip();
    BG('recap', -rx, cy - ry, rx * 2, ry * 2, { z: 1.08 }, .82);
    X.restore();
    text(t, label('recap', { n: N - 1 }), -HW + 80, -HH + 300, 52, t0 + .05, { dur: .05, f: 'label', w: 800, noPop: true, col: PAPER, rim: INK, rimW: 10, id: 'recap', ls: 3 });
  });
}
function S_black() { reset(); X.fillStyle = INK; X.fillRect(0, 0, W, H); }
// stamp: the series stamp in the accent colour (labels.stamp, "TITLE|#n"), the signature (series.sign), the next episode's title only
function S_stamp(t) {
  const ts = SC0('stamp');
  reset(); X.fillStyle = INK; X.fillRect(0, 0, W, H);
  cam(t, 0, 0, 1, 0, () => {
    const st = (LN('stamp') || { text: label('stamp', { n: N }) }).text.split('|');
    const k = seg(t, ts, ts + .16), s = lerp(1.7, 1, back(k, 1.2));
    X.save(); X.translate(0, -120); X.rotate(-.06); X.scale(s * 1.3, s * 1.3);
    X.fillStyle = ACC; X.beginPath(); X.roundRect(-170, -92, 340, 184, 14); X.fill();
    X.lineWidth = 6; X.strokeStyle = PAPER; X.beginPath(); X.roundRect(-156, -78, 312, 156, 9); X.stroke();
    X.fillStyle = PAPER; X.textAlign = 'center'; X.textBaseline = 'middle';
    const z1 = fitSize(st[0], 'balloon', 34, 280); X.font = font('balloon', z1); X.fillText(st[0], 0, -28);
    X.font = font('balloon', 62); X.fillText(st[1] || '', 0, 36);
    if (k >= 1) reg('stamp', st.join(' '), -170, -92, 170, 92);
    X.restore();
    const sg = (LN('sign') || { t0: ts + .3, text: SER.sign || '' });
    if (t >= sg.t0) { const kk = eo(seg(t, sg.t0, sg.t0 + .3)); X.fillStyle = PAPER; X.fillRect(-210, 150, 420 * kk, 3); }
    text(t, sg.text, 0, 230, 64, sg.t0, { dur: .05, f: 'label', w: 800, noPop: true, col: PAPER, id: 'sign', align: 'center' });
    const nx = LN('next');
    if (nx) text(t, nx.text, 0, 330, fitSize(nx.text, 'balloon', 44, W - 160), nx.t0, { dur: .05, f: 'balloon', w: 900, noPop: true, col: '#BDB8AC', id: 'next', align: 'center' });
  });
}
// a scene in beats.py with no function yet: placeholder panel (animatic), so the timing can be checked before the drawing exists
function S_missing(id) {
  return t => cam(t, 0, 0, 1, 0, () => { page(); panel(t, FULL, SC0(id), 'D', (x0, y0, w, h) => ph('scene ' + id, x0, y0, w, h), { slam: 0 }); });
}

// ════════ SAMPLE SCENES (replace with the episode's own) ════════
// a: a room, character aa at the bottom; slow push
function S_a(t) { plate(t, SC0('a'), 'bg_room', 'aa_normal', { figU: .38, figH: .74 }); }
// b: two stacked panels — bb answers on top (tone background), aa reacts below with a sweat drop
function S_b(t) {
  const t0 = SC0('b');
  split2(t, t0,
    (x0, y0, w, h) => { tbg('b1', x0, y0, w, h, (u, v) => .18 + .25 * v, 9); F('bb_normal', .5, 1, x0 + w * .62, y0 + h + 10, h * 1.05); },
    (x0, y0, w, h, l) => { BG('bg_room', x0, y0, w, h, { z: 1.3, fu: .3 }, .45); F('aa_normal', .5, .35, x0 + w * .4, y0 + h * .48, h * 1.6); sweat(x0 + w * .62, y0 + h * .3, 34, seg(l, .2, 1.2)); });
  sfx(t, '!?', 300, -560, 120, t0 + .9, { seed: 7, rot: -.1 });
}
// c: the cliffhanger — close-up on bb, focus lines, a hard hit; the narration box asks the open question
function S_c(t) {
  const t0 = SC0('c');
  cam(t, 0, 0, 1 + .06 * (t - t0), 0, () => {
    page(INK);
    panel(t, FULL, t0, 'U', (x0, y0, w, h) => {
      tbg('c1', x0, y0, w, h, (u, v) => .55 + .25 * Math.hypot(u - .5, v - .45), 9);
      focus(0, -120, 260, 360, 220, 11, PAPER, 7, 1500);
      F('bb_normal', .5, .42, 0, 40, 1500);
    }, { slam: 0, bg: INK });
  });
}

// ── Lettering in screen space (POS optional per line id: balloons {cx, cy, tail}, boxes {x, y} = top-right corner) ──
const POS = {
  a1: { cx: 600, cy: 300, tail: [-120, 230] },
  b1: { cx: 560, cy: 180, tail: [140, 200] },
  c1: { x: W - 50, y: 1540 },
};
function autoPos(l, i) { return i % 2 ? { cx: W / 2, cy: H - 300, tail: [0, -230], x: W - 50, y: H - 380 } : { cx: W / 2, cy: 260, tail: [0, 230], x: W - 50, y: 120 }; }
function lettering(t) {
  BJ.lines.forEach((l, i) => {
    if (t < l.t0 - .03 || t > l.t1) return;
    const p = POS[l.id] || autoPos(l, i);
    if (l.kind === 'label') text(t, l.text, 40, 66, 40, l.t0, { dur: .05, f: 'label', w: 800, noPop: true, id: l.id, rim: INK, rimW: 12, ls: 2, col: PAPER });
    else if (l.kind === 'box') hbox(t, l.id, l.text, l.t0, l.t1, p.x, p.y, { size: p.size || 54 });
    else if (l.kind === 'balloon') hballoon(t, l.id, l.text, l.t0, l.t1, p.cx, p.cy, { size: p.size || 54, tail: p.tail });
    else if (l.kind === 'shout') shout(t, l.id, l.text, l.t0, l.t1, p.x ?? 120, p.y ?? 300, p.size || 110);
  });
}

// scene id (beats.py SC) → drawing function
const SCENES = { recap: S_recap, black: S_black, stamp: S_stamp, a: S_a, b: S_b, c: S_c };
// impact frames: [cut id, offset s, inverted]
const FLASH = [['c', .05, false]];

function render(t) {
  TX.length = 0;
  reset(); X.globalAlpha = 1; X.globalCompositeOperation = 'source-over';
  let cur = BJ.scenes[0];
  for (const s of BJ.scenes) if (t >= s.t0) cur = s;
  (SCENES[cur.id] || S_missing(cur.id))(t);
  reset();
  for (const [id, d, inv] of FLASH) if (BJ.cuts[id] != null && flash(t, T(id) + d, inv)) { TX.length = 0; break; }
  reset();
  if (cur.id !== 'black') lettering(t);
  grain();
}

// ── Sound events (mix.py knows: brush whoosh hit stamp harp drip thunder rain tick tear bell glass shutter heart shine paper) + camera shakes ──
function buildEvents() {
  const EV = [], ev = (t, type, g = 1, pan = 0, extra = {}) => EV.push({ t: +Math.max(0, t).toFixed(4), type, g, pan, ...extra }), hit = (t, a) => HITS.push([t, a]);
  if (BJ.cuts.recap != null) ev(T('recap') + .05, 'harp', .7);
  for (const s of BJ.scenes) if (!['recap', 'black', 'stamp'].includes(s.id)) ev(s.t0 - .09, 'brush', .45);
  if (BJ.cuts.b != null) { ev(T('b') + .35, 'whoosh', .5, .3); ev(T('b') + .9, 'hit', .5); }
  if (BJ.cuts.c != null) { ev(T('c'), 'hit', 1.0); hit(T('c'), 16); ev(T('c') + .45, 'heart', .9); }
  ev(T('stamp'), 'stamp', 1.1); hit(T('stamp'), 10);
  return EV;
}

(async () => {
  BJ = await (await fetch(new URLSearchParams(location.search).get('beats') || 'beats.json')).json();
  window.DUR = BJ.dur;
  const res = await fetch('tools/images.txt');
  const txt = res.ok ? await res.text() : '';
  for (const line of txt.split('\n')) {
    const p = line.replace(/#.*/, '').trim().split(/\s+/); if (!p[0]) continue;
    NAMES.push(p[0]); if (p.includes('--key')) KEYED.add(p[0]);
  }
  await Promise.all(NAMES.map(load));
  for (const f of [font('balloon', 40), font('heavy', 40), font('sfx', 40, 400), font('label', 40, 800), font('hand', 40, 400)]) {
    try { await document.fonts.load(f, 'AaẦỰỄđ한글あア'); } catch (e) { console.warn('font', f, e.message); }   // a missing file falls back to a system face
  }
  await document.fonts.ready;
  for (const n of KEYED) if (IMG[n]) IMG[n + 'H'] = halo(IMG[n], 12);
  makeGrain(); makeNoise();
  window.ANIMATIC = NAMES.some(n => !IMG[n]);
  window.EV = buildEvents();
  window.TEXTS = () => TX.slice();
  window.render = render;
  window.READY = true;
})();
