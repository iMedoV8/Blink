/* The deck's chrome and motion language (CHOREOGRAPHY.md, "The motion language"):
   - the top bar (text over a hairline) and the live recording strip (eye openness from BLINK_NUMBERS.ear);
   - the blink between speakers: lids close over the slide, the next act holds, the lids open;
   - the drift between slides of one speaker; the halo light on the subject; a shared "rise" entrance.
   Nothing here computes a statistic: the trace and the cut-off are R's numbers. */
(() => {
'use strict';
const N = window.BLINK_NUMBERS || {};
const params = new URLSearchParams(location.search);
const STATIC = params.has('print') || params.has('presenter') || matchMedia('(prefers-reduced-motion: reduce)').matches;
const W = 1600, H = 900, NS = 'http://www.w3.org/2000/svg';
/* five parts: what Blink is, then four plain questions; the close lights them all */
const SEG = {'What is Blink?': 0, 'How does Blink get to know you?': 1, 'What does Blink see?': 2, 'When does Blink warn you?': 3, 'Can you trust Blink?': 4, 'Close': 5};
const ACTS = [['What it is', 'Ahmed'], ['Knows you', 'Ahmed'], ['Sees', 'Yasmine'], ['Warns', 'Ammar'], ['Trust', 'Omar']];
const CLOSE = ACTS.length;
const slides = () => window.BLINK_SLIDES.filter(s => !s.backup);
const css = (el, name) => getComputedStyle(el).getPropertyValue(name).trim();

/* ---------- entrances ---------- */
BLINK.rise = (t, targets, at = 0, o = {}) => t.fromTo(targets, {opacity: 0, y: o.y ?? 24, filter: `blur(${o.blur ?? 10}px)`},
  {opacity: 1, y: 0, filter: 'blur(0px)', duration: o.dur ?? .9, stagger: o.stagger ?? .08, ease: 'expo.out', clearProps: 'filter'}, at);

/* ---------- the recording strip ---------- */
const strips = new Set();
let dips = [];                                        /* blink times (seconds on the strip clock) */
let clock = 0;
BLINK.blinkStrip = () => { dips.push(clock); if (dips.length > 12) dips.shift(); };

function makeStrip(stage){
  const box = document.createElement('div'); box.className = 'strip';
  const cv = document.createElement('canvas'); box.append(cv); stage.append(box);
  const k = Math.min(2, devicePixelRatio || 1), SW = W - 80, SH = 150;
  cv.width = SW * k; cv.height = SH * k;
  const g = cv.getContext('2d'); g.scale(k, k);
  const s = {stage, g, SW, SH, seg: 0, prog: 0};
  strips.add(s);
  return s;
}
const trace = (N.ear && N.ear.trace) || [];
const cut = N.ear ? N.ear.cutoff : null;
function earAt(tSec){
  if (!trace.length) return null;
  const n = trace.length, f = ((tSec * 10) % n + n) % n, i = Math.floor(f), j = (i + 1) % n;
  let v = trace[i].ear + (trace[j].ear - trace[i].ear) * (f - i);
  for (const d of dips) { const u = (tSec - d) / .32; if (u >= 0 && u <= 1) v = Math.min(v, v * (1 - .78 * Math.sin(Math.PI * u))); }
  return v;
}
function drawStrip(s){
  const {g, SW, SH} = s, x0 = 72 + 154, x1 = SW - 36, y0 = 24, y1 = 94, lo = .06, hi = .4;
  const yv = v => y1 - (v - lo) / (hi - lo) * (y1 - y0);
  const ink = css(s.stage, '--ink'), ink3 = css(s.stage, '--ink-3'), grid = css(s.stage, '--grid'), rule = css(s.stage, '--rule'), ear = css(s.stage, '--ear');
  g.clearRect(0, 0, SW, SH);
  const span = 20, pps = (x1 - x0) / span;           /* the last 20 seconds, "now" at the right edge */
  g.strokeStyle = grid; g.lineWidth = 1;
  for (let sec = Math.ceil(clock - span); sec <= clock; sec++) { const x = x1 - (clock - sec) * pps; g.beginPath(); g.moveTo(x, 16); g.lineTo(x, 102); g.stroke(); }
  if (cut != null) { g.setLineDash([3, 5]); g.strokeStyle = ink3; g.beginPath(); g.moveTo(x0, yv(cut)); g.lineTo(x1, yv(cut)); g.stroke(); g.setLineDash([]);
    g.fillStyle = ink3; g.font = '500 12px "Roboto Mono"'; g.textAlign = 'right'; g.fillText(`cut ${cut.toFixed(3)}`, x1, yv(cut) - 7); }
  if (trace.length) {
    g.strokeStyle = ear; g.lineWidth = 1.8; g.lineJoin = 'round'; g.beginPath();
    for (let x = x0; x <= x1; x += 2) { const v = earAt(clock - (x1 - x) / pps); x === x0 ? g.moveTo(x, yv(v)) : g.lineTo(x, yv(v)); }
    g.stroke();
    const vn = earAt(clock); g.fillStyle = ear; g.beginPath(); g.arc(x1, yv(vn), 3.5, 0, 7); g.fill();
  }
  g.textAlign = 'left';
  g.fillStyle = ear; g.font = '700 16px Inter'; g.fillText('EAR', 72, 52);
  g.fillStyle = ink3; g.font = '400 13px Inter'; g.fillText('eye openness', 72, 72);
  const aw = (x1 - x0) / ACTS.length;
  ACTS.forEach(([a, who], i) => {
    const x = x0 + i * aw, on = s.seg === i || s.seg === CLOSE, done = s.seg > i && s.seg !== CLOSE;
    g.fillStyle = rule; g.fillRect(x + 2, 114, aw - 4, 3);
    const fill = on ? (s.seg === CLOSE ? 1 : s.prog) : done ? 1 : 0;
    if (fill) { g.fillStyle = on ? ear : ink3; g.fillRect(x + 2, 114, (aw - 4) * fill, 3); }
    g.fillStyle = on ? ink : ink3; g.font = '700 15px Inter'; g.fillText(a, x + 2, 140);
    const w = g.measureText(a).width; g.fillStyle = on ? css(s.stage, '--ink-2') : ink3; g.font = '400 15px Inter'; g.fillText(who, x + 12 + w, 140);
  });
}
if (!STATIC) gsap.ticker.add((time, dt) => { clock += dt / 1000; strips.forEach(drawStrip); });
/* static strips (print, presenter, reduced motion) are drawn once; draw them again when the fonts have loaded */
document.fonts.ready.then(() => strips.forEach(drawStrip));

/* ---------- the top bar ---------- */
const EYE = '<svg viewBox="0 0 26 14" aria-hidden="true"><path d="M1 7 Q13 -3 25 7 Q13 17 1 7Z" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="13" cy="7" r="2.6" fill="currentColor"/></svg>';
function makeBar(stage){
  const bar = document.createElement('div'); bar.className = 'bar';
  bar.innerHTML = `<span class="mark">${EYE}Blink</span><span class="where"></span><span class="r"><span class="rec"><i></i>params ${((N.meta && N.meta.params_version) || 'v1').replace(/-simulated$/, '')}</span><span class="num"></span></span>`;
  stage.append(bar);
  return bar;
}

/* ---------- decorate every stage on every slide ---------- */
BLINK.decorate = (S, info, h, final) => {
  const stage = S.stage;
  if (!S.chrome) S.chrome = {bar: makeBar(stage), strip: makeStrip(stage)};
  const main = slides(), i = main.indexOf(info);
  S.chrome.bar.querySelector('.where').innerHTML = info.backup ? '<b>Backup</b>' : `<b>${info.act}</b> · ${info.speaker}`;
  S.chrome.bar.querySelector('.num').textContent = info.backup ? '' : `${i + 1} / ${main.length}`;
  const seg = SEG[info.act] ?? CLOSE, same = main.filter(s => (SEG[s.act] ?? CLOSE) === seg);
  S.chrome.strip.seg = seg; S.chrome.strip.prog = (same.indexOf(info) + 1) / same.length;
  if (STATIC || final) drawStrip(S.chrome.strip);
  /* the halo: light on the subject only */
  const halo = h.def.halo || {v: 0};
  const to = {'--halo': halo.v, '--halo-x': (halo.x ?? 72) + '%', '--halo-y': (halo.y ?? 44) + '%'};
  if (STATIC || final) gsap.set(stage, to); else gsap.to(stage, {...to, duration: 1.6, ease: 'power2.out'});
};

/* ---------- the drift between slides of one speaker ---------- */
BLINK.leave = (old) => {
  if (STATIC) return old.remove();
  gsap.to(old, {y: -30, opacity: 0, filter: 'blur(10px)', duration: .38, ease: 'power2.in', onComplete: () => old.remove()});
};

/* ---------- the blink between speakers ---------- */
function lidPaths(c, meet){
  /* c: 0 open, 1 closed. The upper lid travels far and bows; the lower lid rises a little. */
  const bow = Math.sin(Math.PI * c);
  const yu = -280 + c * (meet + 280), bu = 230 * bow;
  const yl = H + 120 - c * (H + 120 - meet), bl = -70 * bow;
  return [`M-40,-40 L${W + 40},-40 L${W + 40},${yu} Q${W / 2},${yu + bu * 2} -40,${yu} Z`,
          `M-40,${H + 40} L${W + 40},${H + 40} L${W + 40},${yl} Q${W / 2},${yl + bl * 2} -40,${yl} Z`,
          `M-40,${yu} Q${W / 2},${yu + bu * 2} ${W + 40},${yu}`];
}
BLINK.transition = (from, to) => new Promise(resolve => {
  const stage = document.querySelector('.stage');
  if (STATIC || !stage) return resolve();
  if (to.backup || from.backup) {               /* backup slides: a quiet fade, not a blink */
    const slidesEl = stage.querySelector('.slides');
    gsap.to(slidesEl, {opacity: 0, duration: .2, onComplete: () => { resolve(); gsap.to(slidesEl, {opacity: 1, duration: .3, delay: .05}); }});
    return;
  }
  const seg = SEG[to.act] ?? CLOSE, meet = 500;
  const lids = document.createElement('div'); lids.className = 'lids';
  lids.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}"><path class="u"/><path class="l"/><path class="e" fill="none"/></svg>
    <div class="card"><div class="act">${seg === CLOSE ? 'In closing' : to.act}</div><div class="who">${to.speaker}</div><div class="n">${seg === CLOSE ? 'AHMED · TEAM LEAD' : seg ? `PART ${seg} OF 4` : ''}</div></div>`;
  stage.append(lids);
  const [u, l, e] = lids.querySelectorAll('path'), card = lids.querySelector('.card'), slidesEl = stage.querySelector('.slides');
  u.setAttribute('fill', css(stage, '--lid')); l.setAttribute('fill', css(stage, '--lid'));
  e.setAttribute('stroke', css(stage, '--lid-edge')); e.setAttribute('stroke-width', 2);
  const st = {c: 0}, draw = () => { const [a, b, d] = lidPaths(st.c, meet); u.setAttribute('d', a); l.setAttribute('d', b); e.setAttribute('d', d); e.style.opacity = st.c < .98 ? 1 : 0; };
  draw(); gsap.set(card, {opacity: 0, y: 18});
  BLINK.blinkStrip();
  const tl = gsap.timeline();
  tl.to(slidesEl, {scale: 1.025, filter: 'blur(6px)', duration: .42, ease: 'power2.in'}, 0)
    .to(st, {c: 1, duration: .42, ease: 'power3.in', onUpdate: draw}, 0)
    .to(card, {opacity: 1, y: 0, duration: .5, ease: 'expo.out'}, .5)
    .to(card, {opacity: 0, y: -14, filter: 'blur(6px)', duration: .28, ease: 'power2.in'}, 1.55)
    .add(() => {
      gsap.set(slidesEl, {scale: 1, filter: 'blur(0px)', clearProps: 'filter,scale'});
      resolve();                                   /* the engine mounts the next slide under the closed lids */
      requestAnimationFrame(() => gsap.to(st, {c: 0, duration: .7, ease: 'power2.out', onUpdate: draw, onComplete: () => lids.remove()}));
    }, 1.85);
});
})();
