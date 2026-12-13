/* The particle engine: the deck's signature language ("data arrives the way it was made").
   One canvas layer per slide; any number of swarms on it. Each swarm is driven by ONE tween on the
   slide's timeline, so beats, replay, back (final frame) and ?print all work with no extra code.

   BLINK.swarm(h, t, {at, dur, items, path, lift, span, ease, showStart, glow})
     items: [{sx, sy, ex, ey, d, r, c, c2, a, a2}]   start, end (stage px), d = start delay 0..1,
       r = radius, c / c2 = colour at start / end (hex), a / a2 = alpha at start / end.
     path: 'arc' (default, a lob through the air), 'line', 'fall' (gravity), 'spiral'.
     span: share of the swarm's duration each particle travels (default .5); the rest is the stagger.
   swarm.then(t, opts) continues the same particles from where they landed (the first swarm hides).
   BLINK.textPoints(text, font, x, y, step) samples a rendered string into points (for shattering).
   Nothing here computes a statistic: where particles land is decided by the slide from R's numbers. */
(() => {
'use strict';
const W = 1600, H = 900;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const E = {inOut: u => u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2, out: u => 1 - Math.pow(1 - u, 3), in: u => u * u * u, none: u => u};
const rgbCache = new Map();
function rgb(hex){
  if (!hex) return [18, 26, 38];
  if (!rgbCache.has(hex)) { const h = hex.replace('#', ''); const n = parseInt(h.length === 3 ? h.split('').map(c => c + c).join('') : h, 16); rgbCache.set(hex, [n >> 16 & 255, n >> 8 & 255, n & 255]); }
  return rgbCache.get(hex);
}

function layer(h){
  if (h.state.particles) return h.state.particles;
  const cv = document.createElement('canvas'); cv.className = 'swarm';
  const k = Math.min(2, devicePixelRatio || 1); cv.width = W * k; cv.height = H * k;
  h.root.append(cv);
  const g = cv.getContext('2d'); g.scale(k, k);
  const L = h.state.particles = {cv, g, swarms: [], raf: 0,
    draw(){ L.raf = 0; g.clearRect(0, 0, W, H); for (const s of L.swarms) if (!(s.next && s.next.p > 0)) paint(g, s); },
    dirty(){ if (!L.raf) L.raf = requestAnimationFrame(L.draw); }};
  return L;
}

function paint(g, s){
  const {items, o} = s, ease = E[o.ease || 'inOut'], span = o.span ?? .5;
  for (const it of items) {
    const u = clamp((s.p - (it.d ?? 0) * (1 - span)) / span);
    if (u <= 0 && !(o.showStart && s.p > 0)) continue;   /* shown at the start only once the swarm has begun */
    const e = ease(u);
    let x, y;
    if (o.path === 'line') { x = it.sx + (it.ex - it.sx) * e; y = it.sy + (it.ey - it.sy) * e; }
    else if (o.path === 'fall') { x = it.sx + (it.ex - it.sx) * E.out(u); y = it.sy + (it.ey - it.sy) * E.in(u); }
    else if (o.path === 'spiral') {
      const a = (1 - e) * (it.turn ?? 2.4), cx = it.ex, cy = it.ey, dx = it.sx - cx, dy = it.sy - cy;
      x = cx + (dx * Math.cos(a) - dy * Math.sin(a)) * (1 - e); y = cy + (dx * Math.sin(a) + dy * Math.cos(a)) * (1 - e);
    } else {
      const cx = (it.sx + it.ex) / 2 + (it.bend ?? 0), cy = Math.min(it.sy, it.ey) - (it.lift ?? o.lift ?? 160);
      x = (1 - e) ** 2 * it.sx + 2 * (1 - e) * e * cx + e * e * it.ex; y = (1 - e) ** 2 * it.sy + 2 * (1 - e) * e * cy + e * e * it.ey;
    }
    const c1 = rgb(it.c), c2 = it.c2 ? rgb(it.c2) : c1, m = it.c2 ? E.out(u) : 0;
    const r = (it.r ?? 4) * (it.r2 != null ? 1 + (it.r2 / (it.r ?? 4) - 1) * e : 1);
    const a = (it.a ?? 1) + ((it.a2 ?? it.a ?? 1) - (it.a ?? 1)) * e;
    const col = `${Math.round(c1[0] + (c2[0] - c1[0]) * m)},${Math.round(c1[1] + (c2[1] - c1[1]) * m)},${Math.round(c1[2] + (c2[2] - c1[2]) * m)}`;
    if (o.glow) { g.fillStyle = `rgba(${col},${a * .16})`; g.beginPath(); g.arc(x, y, r * 2.6, 0, 6.283); g.fill(); }
    g.fillStyle = `rgba(${col},${a})`; g.beginPath(); g.arc(x, y, r, 0, 6.283); g.fill();
  }
}

BLINK.swarm = (h, t, o) => {
  const L = layer(h), s = {items: o.items, o, p: 0, next: null};
  L.swarms.push(s);
  t.to(s, {p: 1, duration: o.dur ?? 1.6, ease: 'none', onUpdate: L.dirty, onComplete: L.dirty, onReverseComplete: L.dirty}, o.at ?? '>');
  s.then = (t2, o2) => {
    const items = s.items.map((it, i) => ({...it, sx: it.ex, sy: it.ey, c: it.c2 || it.c, a: it.a2 ?? it.a, r: it.r2 ?? it.r, ...(o2.map ? o2.map(it, i) : {})}));
    const n = BLINK.swarm(h, t2, {...o2, items}); s.next = n; return n;
  };
  return s;
};

BLINK.textPoints = (str, font, x, y, step = 5) => {
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const g = cv.getContext('2d'); g.font = font; g.textBaseline = 'alphabetic'; g.fillStyle = '#000'; g.fillText(str, x, y);
  const d = g.getImageData(0, 0, W, H).data, pts = [];
  for (let yy = 0; yy < H; yy += step) for (let xx = 0; xx < W; xx += step) if (d[(yy * W + xx) * 4 + 3] > 128) pts.push([xx, yy]);
  return pts;
};

/* drawing helpers shared by every slide file */
const NS = 'http://www.w3.org/2000/svg';
BLINK.svgEl = (tag, attrs = {}, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; };
BLINK.svgText = (parent, x, y, s, attrs = {}) => { const e = BLINK.svgEl('text', {x, y, ...attrs}, parent); e.textContent = s; return e; };
BLINK.cssVar = (h, name) => getComputedStyle(h.S.stage).getPropertyValue(name).trim();
BLINK.STATE_VAR = {'Normal': '--normal', 'Drowsy': '--drowsy', 'Distracted': '--distracted', 'Using Phone': '--phone', 'Eating': '--eating', 'Drinking': '--drinking', 'Unknown': '--unknown'};
BLINK.stateColor = (h, s) => BLINK.cssVar(h, BLINK.STATE_VAR[s] || '--unknown');
/* draw a path progressively on the timeline */
BLINK.drawPath = (t, path, at, dur = 1.2, ease = 'power2.inOut') => { const len = path.getTotalLength();
  t.fromTo(path, {strokeDasharray: len, strokeDashoffset: len, opacity: 1}, {strokeDashoffset: 0, duration: dur, ease}, at); };

/* the slide header: one takeaway headline and at most one short line (deck.css .hd) */
/* the header: the takeaway, one plain line, and (where a key idea is introduced) its statistician's name */
BLINK.hd = (title, sub = '', term = '') => `<header class="hd"><h2>${title}</h2>${sub || term ? `<p>${sub}${term ? ` <span class="term"><small>statistician's name</small>${term}</span>` : ''}</p>` : ''}</header>`;
/* type sizes for SVG labels, in stage px (deck.css --label / --small) */
BLINK.FS = {label: 18, small: 17, big: 48};

/* a seeded random for layouts that must look the same every time (and in print) */
BLINK.seeded = (seed = 1) => () => (seed = (seed * 16807) % 2147483647) / 2147483647;
})();
