/* Part 0, Ahmed: why Blink, a tour of the app (drawn in the deck's own style) and the map of how it works:
   the one overview of the talk, shown once.
   Every number shown comes from BLINK_NUMBERS (R); nothing here computes a statistic. */
(() => {
'use strict';
const N = window.BLINK_NUMBERS, F = window.BLINK_FACE;
const el = BLINK.svgEl, tx = BLINK.svgText;
const pct = v => `${Math.round(v * 100)} %`;
const STATES = ['Normal', 'Drowsy', 'Distracted', 'Using Phone', 'Eating', 'Drinking'];
const PKEY = {'Normal': 'p_normal', 'Drowsy': 'p_drowsy', 'Distracted': 'p_distracted', 'Using Phone': 'p_phone', 'Eating': 'p_eating', 'Drinking': 'p_drinking'};
const DARK = {bg: '#0F1520', panel: '#161F2D', rule: '#2A3546', ink: '#E6ECF5', ink2: '#AEBACB', ink3: '#8796AB'};

/* the canonical face as flat points; close(b) shuts the eyes (0 open, 1 closed) */
function flatFace(parent, cx, cy, k, o = {}){
  const P = F.points, closing = new Map(), g = el('g', {}, parent);
  F.upper_right.forEach((u, i) => closing.set(u, F.lower_right[i])); F.upper_left.forEach((u, i) => closing.set(u, F.lower_left[i]));
  const eyes = new Set([...F.upper_right, ...F.lower_right, ...F.upper_left, ...F.lower_left]);
  const dots = P.map((p, i) => ({i, e: el('circle', {cx: (cx + p[0] * k).toFixed(1), cy: (cy - p[1] * k).toFixed(1), r: eyes.has(i) ? o.re || 3 : o.r || 2.1,
    fill: eyes.has(i) ? o.eye : o.dot, 'fill-opacity': eyes.has(i) ? 1 : o.a ?? .55}, g)}));
  const st = {b: 0};
  const draw = () => dots.forEach(d => { const l = closing.get(d.i); if (l == null) return;
    const p = P[d.i]; d.e.setAttribute('cy', (cy - (p[1] + (P[l][1] - p[1]) * st.b * .9) * k).toFixed(1)); });
  return {g, st, draw, dots: dots.map(d => d.e)};
}
/* an app window: a rounded frame with a title bar; returns the inner box */
function appWindow(parent, x, y, w, hgt, title, dark){
  const g = el('g', {}, parent), c = dark ? DARK : null;
  el('rect', {x, y, width: w, height: hgt, rx: 16, fill: dark ? c.bg : '#fff', stroke: dark ? '#0B0F16' : '#C9D2DE', 'stroke-width': 2}, g);
  el('path', {d: `M${x},${y + 16} a16,16 0 0 1 16,-16 h${w - 32} a16,16 0 0 1 16,16 v28 h${-w} Z`, fill: dark ? '#0B0F16' : '#E9EEF4'}, g);
  [0, 1, 2].forEach(i => el('circle', {cx: x + 24 + i * 20, cy: y + 22, r: 6, fill: dark ? '#2A3546' : '#C9D2DE'}, g));
  tx(g, x + w / 2, y + 28, title, {'text-anchor': 'middle', 'font-size': 17, 'font-weight': 600, fill: dark ? DARK.ink2 : '#4A5869'});
  return {g, x: x + 20, y: y + 60, w: w - 40, h: hgt - 80};
}
/* a numbered callout to the right of a mock */
const callouts = (h, items) => `<ol class="callouts">${items.map(([a, b]) => `<li><b>${a}</b><span>${b}</span></li>`).join('')}</ol>`;

/* ============================== why it matters ============================== */
BLINK.def('why', {
  halo: {v: .45, x: 27, y: 56},
  html: () => {
    const rows = [['Drowsy', 'Eyes close for longer', 'a blink becomes seconds'], ['Distracted', 'Eyes leave the road', 'a glance away, then another'],
      ['Using Phone', 'Hands get busy', 'a phone, a snack, a cup']];
    return `${BLINK.hd("A tired driver doesn't see their own eyes close", 'Tiredness and distraction creep in slowly, and the driver is the last to notice.')}
    <div class="why-rows">${rows.map(([s, a, b]) => `<div class="wr" data-s="${s}"><i></i><b>${a}</b><span>${b}</span></div>`).join('')}</div>
    <div class="why-can">A webcam can notice, <em>every second</em>, without getting tired.</div>
    <svg class="overlay" viewBox="0 0 1600 900"></svg>`;
  },
  init(h){ h.qa('.wr i').forEach(i => i.style.background = BLINK.stateColor(h, i.parentElement.dataset.s)); },
  build(t, h){
    const svg = h.q('svg.overlay'), c = n => BLINK.cssVar(h, n);
    const face = flatFace(svg, 400, 492, 22, {dot: c('--ink-3'), eye: c('--ear'), re: 3.4, r: 2.3});
    gsap.set(face.dots, {opacity: 0});
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    t.to(face.dots, {opacity: 1, duration: .3, stagger: {each: .002, from: 'center'}}, .4);
    /* a quick blink, then the eyes drift shut and stay shut a little too long */
    t.to(face.st, {b: 1, duration: .12, onUpdate: face.draw}, 1.6).to(face.st, {b: 0, duration: .16, onUpdate: face.draw}, 1.75);
    t.to(face.st, {b: .55, duration: 1.4, ease: 'sine.inOut', onUpdate: face.draw}, 2.6).to(face.st, {b: .2, duration: .4, onUpdate: face.draw}, 4.1);
    t.to(face.st, {b: 1, duration: 1.6, ease: 'sine.in', onUpdate: face.draw}, 4.7);
    BLINK.rise(t, h.qa('.wr'), 1.4, {stagger: .9});
    gsap.set(h.q('.why-can'), {opacity: 0});
    h.beat(t, t.duration());
    const at = t.duration();
    t.to(face.st, {b: 0, duration: .25, onUpdate: face.draw}, at);
    t.to(face.dots, {attr: {fill: c('--ear')}, duration: .5, stagger: {each: .001, from: 'center'}}, at + .1);
    BLINK.rise(t, h.q('.why-can'), at + .3);
  }
});

/* ============================== tour 1 · the set-up ============================== */
BLINK.def('tour-setup', {
  halo: {v: .3, x: 35, y: 55},
  html: () => { const S = N.setup, P = S.people[0];
    return `${BLINK.hd('First, Blink learns your face', `Before driving: a ${Math.round(S.setup_seconds)}-second set-up in Blink Live. No video is kept.`)}
    ${callouts(null, [['Look ahead', 'how your face sits when you drive'], ['Blink normally', 'your eyes, open'], ['Close your eyes, 3 s', 'your eyes, closed']])}
    <div class="learned"><small>Blink learned ${P.participant_code}'s own eye cut-off</small><b class="mono">${P.cutoff.toFixed(3)}</b><span>Part 1 shows how.</span></div>
    <svg class="overlay" viewBox="0 0 1600 900"></svg>`; },
  build(t, h){
    const S = N.setup, svg = h.q('svg.overlay'), W = appWindow(svg, 112, 236, 860, 500, 'Blink Live · set-up', true), c = n => BLINK.cssVar(h, n);
    const steps = ['Look ahead', 'Blink normally', 'Close your eyes'];
    const prompt = tx(W.g, W.x + W.w / 2, W.y + 40, steps[0], {'text-anchor': 'middle', 'font-size': 34, 'font-weight': 700, fill: DARK.ink, class: 'disp'});
    const sub = tx(W.g, W.x + W.w / 2, W.y + 72, 'step 1 of 3', {'text-anchor': 'middle', 'font-size': 18, fill: DARK.ink3});
    const face = flatFace(W.g, W.x + W.w / 2, W.y + 238, 13.5, {dot: DARK.ink3, eye: '#7FAEF0', re: 2.6, r: 1.6, a: .8});
    const by = W.y + W.h - 14, bx = W.x + 40, bw = W.w - 80;
    el('rect', {x: bx, y: by - 8, width: bw, height: 8, rx: 4, fill: DARK.rule}, W.g);
    const bar = el('rect', {x: bx, y: by - 8, width: bw, height: 8, rx: 4, fill: '#7FAEF0'}, W.g);
    const secs = tx(W.g, bx + bw, by - 20, '0 s', {'text-anchor': 'end', 'font-size': 18, fill: DARK.ink2, class: 'mono'});
    tx(W.g, bx, by - 20, 'set-up', {'font-size': 18, fill: DARK.ink2});
    const lis = h.qa('.callouts li'), learned = h.q('.learned');
    gsap.set([...lis, learned], {opacity: 0}); gsap.set(bar, {attr: {width: 0}});
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    t.fromTo(W.g, {opacity: 0, y: 30}, {opacity: 1, y: 0, duration: .9, ease: 'expo.out'}, .3);
    /* the set-up plays in about five seconds of slide time; the clock shows R's set-up length */
    const total = S.setup_seconds, clock = {s: 0}, T0 = 1.2, D = 5.4;
    t.to(clock, {s: total, duration: D, ease: 'none', onUpdate(){ secs.textContent = `${Math.round(clock.s)} s`; bar.setAttribute('width', bw * clock.s / total); }}, T0);
    [0, 1, 2].forEach(i => { const at = T0 + i * D / 3;
      t.call(() => { prompt.textContent = steps[i]; sub.textContent = `step ${i + 1} of 3`; }, null, at);
      t.fromTo(lis[i], {opacity: 0, x: -14}, {opacity: 1, x: 0, duration: .5, ease: 'expo.out'}, at); });
    t.to(face.st, {b: 1, duration: .1, onUpdate: face.draw}, T0 + D / 3 + .4).to(face.st, {b: 0, duration: .14, onUpdate: face.draw}, T0 + D / 3 + .55);
    t.to(face.st, {b: 1, duration: .1, onUpdate: face.draw}, T0 + D / 3 + 1.2).to(face.st, {b: 0, duration: .14, onUpdate: face.draw}, T0 + D / 3 + 1.35);
    t.to(face.st, {b: 1, duration: .3, onUpdate: face.draw}, T0 + 2 * D / 3 + .2).to(face.st, {b: 0, duration: .3, onUpdate: face.draw}, T0 + D - .1);
    t.call(() => { prompt.textContent = 'Set-up done'; sub.textContent = 'ready to drive'; }, null, T0 + D + .1);
    h.beat(t, t.duration());
    BLINK.rise(t, learned, t.duration());
  }
});

/* ============================== tour 2 · driving: the live window ============================== */
BLINK.def('tour-drive', {
  halo: {v: .3, x: 35, y: 55},
  html: () => { const s = N.escalation.states.find(x => x.state === 'Drowsy');
    return `${BLINK.hd('Then it watches, and warns when it matters', 'Blink Live, replaying one real moment of a session: the eyes close.')}
    ${callouts(null, [['What you are doing', 'one of six behaviours, every second'], ['How sure it is', 'a chance for each behaviour'],
      ['A calm warning', `info first; warning after ${s.warning_s} s; critical after ${s.critical_s} s`]])}
    <svg class="overlay" viewBox="0 0 1600 900"></svg>`; },
  build(t, h){
    const E = N.event, M = E.measurements, svg = h.q('svg.overlay'), W = appWindow(svg, 112, 236, 860, 500, 'Blink Live', true);
    const col = s => BLINK.stateColor(h, s);
    /* the banner */
    const band = el('rect', {x: W.x - 20, y: W.y - 16, width: W.w + 40, height: 58, fill: DARK.panel}, W.g);
    const bandT = tx(W.g, W.x + 4, W.y + 22, 'Watching', {'font-size': 24, 'font-weight': 700, fill: DARK.ink, class: 'disp'});
    const bandS = tx(W.g, W.x + W.w - 4, W.y + 21, 'quiet', {'text-anchor': 'end', 'font-size': 18, fill: DARK.ink2});
    /* the state and the six chances */
    const nm = tx(W.g, W.x + 4, W.y + 104, 'Normal', {'font-size': 44, 'font-weight': 700, fill: col('Normal'), class: 'disp'});
    const bars = STATES.map((st, i) => { const y = W.y + 150 + i * 38, g = el('g', {}, W.g);
      tx(g, W.x + 4, y + 6, st, {'font-size': 18, fill: DARK.ink2});
      el('rect', {x: W.x + 140, y: y - 7, width: 170, height: 12, rx: 6, fill: DARK.rule}, g);
      const b = el('rect', {x: W.x + 140, y: y - 7, width: 0, height: 12, rx: 6, fill: col(st)}, g);
      const v = tx(g, W.x + 376, y + 6, '0.00', {'text-anchor': 'end', 'font-size': 18, fill: DARK.ink, class: 'mono'});
      return {st, b, v}; });
    const face = flatFace(W.g, W.x + 610, W.y + 222, 12.5, {dot: DARK.ink3, eye: '#7FAEF0', re: 2.6, r: 1.6, a: .8});
    const clockT = tx(W.g, W.x + W.w - 4, W.y + W.h - 4, '', {'text-anchor': 'end', 'font-size': 17, fill: DARK.ink3, class: 'mono'});
    /* R's replay of one Drowsy episode: from 4 s before it opened to its last moment, so the slide ends on the open event */
    const seq = M.filter(m => m.t_s >= -4 && m.t_s * 1000 < E.row.duration_ms && m.p_normal != null);
    const earOpen = Math.max(...seq.map(m => m.ear_avg ?? 0)), earMin = Math.min(...seq.map(m => m.ear_avg ?? earOpen));
    const show = m => {
      bars.forEach(b => { const p = m[PKEY[b.st]] ?? 0; b.b.setAttribute('width', (170 * p).toFixed(1)); b.v.textContent = p.toFixed(2); });
      nm.textContent = m.primary_state; nm.setAttribute('fill', col(m.primary_state));
      face.st.b = m.ear_avg == null ? 0 : Math.max(0, Math.min(1, (earOpen - m.ear_avg) / Math.max(1e-6, earOpen - earMin))); face.draw();
      clockT.textContent = `${m.t_s >= 0 ? '+' : '−'}${Math.abs(m.t_s).toFixed(1)} s`;
      const open = m.t_s >= 0 && m.t_s * 1000 < E.row.duration_ms;
      band.setAttribute('fill', open ? '#1C2738' : DARK.panel);
      bandT.textContent = open ? `Drowsy for ${m.t_s.toFixed(1)} s` : m.t_s >= 0 ? 'Event closed' : 'Watching';
      bandS.textContent = open ? 'Info · event open' : m.t_s >= 0 ? 'written to the log' : 'quiet';
    };
    show(seq[0]);
    const lis = h.qa('.callouts li'); gsap.set(lis, {opacity: 0});
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    t.fromTo(W.g, {opacity: 0, y: 30}, {opacity: 1, y: 0, duration: .9, ease: 'expo.out'}, .3);
    BLINK.rise(t, [lis[0], lis[1]], 1, {stagger: .4});
    /* beat 1: the moment plays, a little slower than real time */
    h.beat(t, t.duration());
    const at = t.duration(), k = {i: 0};
    t.to(k, {i: seq.length - 1, duration: seq.length * .08, ease: 'none', onUpdate(){ show(seq[Math.round(k.i)]); }}, at);
    BLINK.rise(t, lis[2], at + seq.length * .04);
  }
});

/* ============================== tour 3 · after the drive: Blink Lab ============================== */
BLINK.def('tour-lab', {
  halo: {v: .25, x: 35, y: 55},
  html: () => `${BLINK.hd('Afterwards, every warning can be replayed', 'Blink Lab lists every event of a session and shows the 20 seconds around it.')}
    ${callouts(null, [['Every event, once', 'listed from the events table'], ['The Black Box', 'how sure Blink was, second by second'], ['Explainable', 'any warning can be checked afterwards']])}
    <svg class="overlay" viewBox="0 0 1600 900"></svg>`,
  build(t, h){
    const C = N.cutoffs, svg = h.q('svg.overlay'), W = appWindow(svg, 112, 236, 860, 500, 'Blink Lab · Black Box', false), c = n => BLINK.cssVar(h, n);
    const ink = c('--ink'), ink2 = c('--ink-2'), ink3 = c('--ink-3'), rule = c('--rule'), dr = c('--drowsy');
    /* the event list */
    const LX = W.x, LW = 250;
    tx(W.g, LX, W.y + 14, `Session ${C.session_id}`, {'font-size': 18, 'font-weight': 700, fill: ink});
    const sel = el('rect', {x: LX - 8, y: W.y + 36, width: LW, height: 44, rx: 8, fill: 'none', stroke: ink, 'stroke-width': 1.8}, W.g);
    C.events.forEach((e, i) => { const y = W.y + 64 + i * 52;
      el('circle', {cx: LX + 8, cy: y - 6, r: 7, fill: dr}, W.g);
      tx(W.g, LX + 24, y, 'Drowsy', {'font-size': 18, fill: ink, 'font-weight': 600});
      tx(W.g, LX + LW - 20, y, `${((e.end_t_ms - e.start_t_ms) / 1000).toFixed(1)} s`, {'text-anchor': 'end', 'font-size': 18, fill: ink2, class: 'mono'});
      el('line', {x1: LX - 8, x2: LX + LW - 8, y1: y + 20, y2: y + 20, stroke: rule}, W.g); });
    /* the chart: 20 s of the chance of Drowsy around the chosen event, from R's replay */
    const GL = W.x + 290, GR = W.x + W.w - 10, GT = W.y + 70, GB = W.y + W.h - 60;
    tx(W.g, GL, W.y + 14, '20 seconds around the event', {'font-size': 18, 'font-weight': 700, fill: ink});
    tx(W.g, GL, GT - 14, 'chance of Drowsy', {'font-size': 17, fill: ink3});
    el('line', {x1: GL, x2: GR, y1: GB, y2: GB, stroke: rule, 'stroke-width': 1.5}, W.g);
    [0, 1].forEach(v => tx(W.g, GL - 8, GB - v * (GB - GT) + 6, v.toFixed(0), {'text-anchor': 'end', 'font-size': 17, fill: ink3, class: 'mono'}));
    [-10, 0, 10].forEach(s => tx(W.g, GL + (s + 10) / 20 * (GR - GL), GB + 26, `${s > 0 ? '+' : ''}${s} s`, {'text-anchor': s < 0 ? 'start' : s > 0 ? 'end' : 'middle', 'font-size': 17, fill: ink3, class: 'mono'}));
    const shade = el('rect', {x: 0, y: GT, width: 0, height: GB - GT, fill: dr, 'fill-opacity': .18}, W.g);
    const line = el('path', {fill: 'none', stroke: c('--ear'), 'stroke-width': 2.6, 'stroke-linejoin': 'round'}, W.g);
    const pick = i => { const e = C.events[i], t0 = e.start_t_ms, X = ms => GL + ((ms - t0) / 1000 + 10) / 20 * (GR - GL), Y = p => GB - p * (GB - GT);
      const pts = C.trace.filter(r => r.t_ms >= t0 - 10000 && r.t_ms <= t0 + 10000 && r.p_drowsy != null);
      line.setAttribute('d', pts.map((r, j) => `${j ? 'L' : 'M'}${X(r.t_ms).toFixed(1)},${Y(r.p_drowsy).toFixed(1)}`).join(''));
      shade.setAttribute('x', X(t0)); shade.setAttribute('width', Math.max(4, X(e.end_t_ms) - X(t0)));
      sel.setAttribute('y', W.y + 36 + i * 52); };
    pick(0);
    const lis = h.qa('.callouts li'); gsap.set(lis, {opacity: 0});
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    t.fromTo(W.g, {opacity: 0, y: 30}, {opacity: 1, y: 0, duration: .9, ease: 'expo.out'}, .3);
    BLINK.drawPath(t, line, 1, 1.4);
    BLINK.rise(t, lis, 1.2, {stagger: .5});
    /* beat 1: pick the next events; the Black Box follows */
    h.beat(t, t.duration());
    const at = t.duration();
    C.events.slice(1).forEach((e, i) => { t.call(() => pick(i + 1), null, at + i * 1.4); BLINK.drawPath(t, line, at + i * 1.4, 1); });
  }
});

/* ============================== the map: how Blink works ============================== */
/* top row: the app (Python) measures, live; bottom row: R, the statistical engine, which decides.
   The data dips from the measurements into R's decision and comes back up as a warning. */
const TOP = 346, BOT = 520;
const NODES = [
  {k: 'cam', x: 330, y: TOP, a: 'Camera', b: 'a picture of the face', part: 2},
  {k: 'pts', x: 560, y: TOP, a: 'Face points', b: '468 points, no video', part: 2},
  {k: 'num', x: 790, y: TOP, a: 'Measurements', b: 'eyes, head, hands', part: 2},
  {k: 'warn', x: 1250, y: TOP, a: 'Warning', b: 'calm, grows with time', part: 3},
  {k: 'log', x: 1480, y: TOP, a: 'Log', b: 'each event, once', part: 3},
  {k: 'learn', x: 560, y: BOT, a: 'Learns your rules', b: 'from your set-up', part: 1},
  {k: 'dec', x: 1020, y: BOT, a: 'Decision', b: 'a chance for each, every second', part: 1},
  {k: 'test', x: 1480, y: BOT, a: 'Tests Blink', b: 'on people it never saw', part: 4}];
const QUESTIONS = {1: 'How does Blink get to know you?', 2: 'What does Blink see?', 3: 'When does Blink warn you?', 4: 'Can you trust Blink?'};
function glyph(g, k, x, y, col){
  const s = {fill: 'none', stroke: col, 'stroke-width': 2.4, 'stroke-linecap': 'round', 'stroke-linejoin': 'round'};
  if (k === 'cam') { el('rect', {x: x - 16, y: y - 11, width: 32, height: 22, rx: 4, ...s}, g); el('circle', {cx: x, cy: y, r: 6, ...s}, g); }
  if (k === 'pts') [[-9, -8], [0, -11], [9, -8], [-12, 2], [12, 2], [-6, 10], [6, 10], [0, 0]].forEach(([a, b]) => el('circle', {cx: x + a, cy: y + b, r: 2.6, fill: col}, g));
  if (k === 'num') tx(g, x, y + 7, '0.31', {'text-anchor': 'middle', 'font-size': 18, 'font-weight': 700, fill: col, class: 'mono'});
  if (k === 'dec') tx(g, x, y + 8, '%', {'text-anchor': 'middle', 'font-size': 26, 'font-weight': 700, fill: col, class: 'disp'});
  if (k === 'warn') { el('path', {d: `M${x},${y - 13} L${x + 14},${y + 11} L${x - 14},${y + 11} Z`, ...s}, g); el('line', {x1: x, x2: x, y1: y - 4, y2: y + 3, ...s}, g); }
  if (k === 'log') [-8, 0, 8].forEach(d => el('line', {x1: x - 13, x2: x + 13, y1: y + d, y2: y + d, ...s}, g));
  if (k === 'learn') { el('path', {d: `M${x - 15},${y + 8} Q${x - 7},${y - 16} ${x},${y + 8} Q${x + 7},${y - 16} ${x + 15},${y + 8}`, ...s}, g); }
  if (k === 'test') el('path', {d: `M${x - 12},${y} L${x - 3},${y + 9} L${x + 13},${y - 9}`, ...s}, g);
}
/* the statistical engine's logo: a chip with R inside, pins on every side */
function engineChip(g, x, y, col){
  el('rect', {x, y, width: 56, height: 56, rx: 9, fill: '#fff', stroke: col, 'stroke-width': 3}, g);
  [14, 28, 42].forEach(d => { [[x + d, y, x + d, y - 9], [x + d, y + 56, x + d, y + 65], [x, y + d, x - 9, y + d], [x + 56, y + d, x + 65, y + d]]
    .forEach(([x1, y1, x2, y2]) => el('line', {x1, y1, x2, y2, stroke: col, 'stroke-width': 3, 'stroke-linecap': 'round'}, g)); });
  tx(g, x + 28, y + 39, 'R', {'text-anchor': 'middle', 'font-size': 32, 'font-weight': 700, fill: col, class: 'disp'});
}
const SPEAKER = {1: 'Ahmed', 2: 'Yasmine', 3: 'Ammar', 4: 'Omar'};
/* the map, built once in the intro; each click then lights one part and who explains it */
function drawMap(h, t){
  const svg = h.q('svg.overlay'), c = n => BLINK.cssVar(h, n);
  const ink = c('--ink'), ink2 = c('--ink-2'), ink3 = c('--ink-3'), rule = c('--rule'), ear = c('--ear');
  const bands = el('g', {}, svg);
  el('rect', {x: 112, y: 296, width: 1440, height: 140, rx: 20, fill: '#fff', 'fill-opacity': .7, stroke: rule}, bands);
  el('rect', {x: 112, y: 462, width: 1440, height: 152, rx: 20, fill: ear, 'fill-opacity': .07, stroke: ear, 'stroke-opacity': .5, 'stroke-width': 1.5}, bands);
  tx(bands, 140, 352, 'Python', {'font-size': 30, 'font-weight': 700, fill: ink, class: 'disp'});
  tx(bands, 140, 380, 'the app:', {'font-size': 18, fill: ink2}); tx(bands, 140, 402, 'measures live', {'font-size': 18, fill: ink2});
  engineChip(bands, 149, 506, ear);
  tx(bands, 232, 518, 'R, the statistical', {'font-size': 19, 'font-weight': 700, fill: ink});
  tx(bands, 232, 541, 'engine: decides', {'font-size': 19, 'font-weight': 700, fill: ink});
  tx(bands, 232, 564, 'every rule', {'font-size': 19, 'font-weight': 700, fill: ink});
  /* arrows (straight or with elbows) */
  const arrows = el('g', {}, svg);
  const arrow = (pts, label, lx, ly) => { const g = el('g', {}, arrows), [x1, y1] = pts.at(-2), [x2, y2] = pts.at(-1), ang = Math.atan2(y2 - y1, x2 - x1);
    const end = [x2 - 6 * Math.cos(ang), y2 - 6 * Math.sin(ang)];
    el('path', {d: pts.slice(0, -1).concat([end]).map(([x, y], i) => `${i ? 'L' : 'M'}${x},${y}`).join(''), fill: 'none', stroke: ink3, 'stroke-width': 2, 'stroke-linejoin': 'round'}, g);
    el('path', {d: `M${x2},${y2} l${-12 * Math.cos(ang - .45)},${-12 * Math.sin(ang - .45)} l${12 * Math.cos(ang - .45) - 12 * Math.cos(ang + .45)},${12 * Math.sin(ang - .45) - 12 * Math.sin(ang + .45)} Z`, fill: ink3}, g);
    if (label) tx(g, lx, ly, label, {'text-anchor': 'middle', 'font-size': 17, fill: ink2}); return g; };
  arrow([[364, TOP], [526, TOP]]); arrow([[594, TOP], [756, TOP]]); arrow([[1284, TOP], [1446, TOP]]);
  /* the measurements go down into R's decision; the chance comes back up to the warning */
  arrow([[824, TOP], [1004, TOP], [1004, BOT - 27]]);
  arrow([[1036, BOT - 27], [1036, TOP], [1216, TOP]]);
  /* R's rules reach the decision through the rulebook file; the logs go down to the tests */
  arrow([[594, BOT], [986, BOT]], 'rulebook file', 790, BOT - 12);
  arrow([[1480, 428], [1480, BOT - 36]], 'logs', 1512, 476);
  /* nodes: circle and glyph take the group's colour, so a part can light up */
  const nodes = NODES.map(n => { const g = el('g', {style: `color:${ink}`}, svg);
    const circle = el('circle', {cx: n.x, cy: n.y, r: 32, fill: '#fff', stroke: 'currentColor', 'stroke-width': 2}, g);
    glyph(g, n.k, n.x, n.y, 'currentColor');
    tx(g, n.x, n.y + 56, n.a, {'text-anchor': 'middle', 'font-size': 20, 'font-weight': 700, fill: ink});
    tx(g, n.x, n.y + 77, n.b, {'text-anchor': 'middle', 'font-size': 17, fill: ink2});
    return {n, g, circle}; });
  /* the four questions, each over or under its boxes, with a pill for who explains it */
  const qs = el('g', {}, svg), parts = {};
  const bracket = (x1, x2, y, part, up = true) => { const g = el('g', {style: `color:${ink2}`}, qs), mid = (x1 + x2) / 2;
    const line = el('path', {d: up ? `M${x1},${y + 10} V${y} H${x2} V${y + 10}` : `M${x1},${y - 10} V${y} H${x2} V${y - 10}`, fill: 'none', stroke: 'currentColor', 'stroke-width': 1.6}, g);
    tx(g, mid, up ? y - 22 : y + 34, `${part} · ${QUESTIONS[part]}`, {'text-anchor': 'middle', 'font-size': 21, 'font-weight': 700, fill: 'currentColor'});
    const name = SPEAKER[part], pw = name.length * 10.5 + 30, pill = el('g', {}, g);
    el('rect', {x: mid - pw / 2, y: y - 13, width: pw, height: 26, rx: 13, fill: ear}, pill);
    tx(pill, mid, y + 6, name, {'text-anchor': 'middle', 'font-size': 17, 'font-weight': 700, fill: '#fff'});
    parts[part] = {g, line, pill, mid, y}; };
  bracket(296, 824, 278, 2); bracket(1216, 1514, 278, 3);
  bracket(470, 1120, 638, 1, false); bracket(1330, 1530, 638, 4, false);
  /* the build: the live row, a packet of data dipping into R's decision and up to the log, then the four questions */
  gsap.set([bands, arrows, ...nodes.map(x => x.g), qs, ...Object.values(parts).map(p => p.pill)], {opacity: 0});
  BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
  t.to(bands, {opacity: 1, duration: .6}, .3);
  nodes.forEach((x, i) => t.fromTo(x.g, {opacity: 0, scale: .7, svgOrigin: `${x.n.x} ${x.n.y}`}, {opacity: 1, scale: 1, duration: .5, ease: 'back.out(2)'}, .6 + i * .16));
  t.to(arrows, {opacity: 1, duration: .5}, 1.2);
  const rnd = BLINK.seeded(7), items = [];
  for (let i = 0; i < 60; i++) items.push({sx: 330 + (rnd() - .5) * 30, sy: TOP + (rnd() - .5) * 30, ex: 1020 + (rnd() - .5) * 36, ey: BOT + (rnd() - .5) * 36, d: i / 60, r: 2.8, c: ear, a: .95, lift: 40 + rnd() * 30});
  const fly = BLINK.swarm(h, t, {at: 1.6, dur: 1.4, items, span: .5, glow: true});
  fly.then(t, {at: 3, dur: 1.2, span: .5, glow: true, map: () => ({ex: 1480 + (rnd() - .5) * 40, ey: TOP + (rnd() - .5) * 30, a2: 0, lift: 50 + rnd() * 30})});
  t.to(qs, {opacity: 1, duration: .6}, 3.6);
  /* four clicks: 1 → 2 → 3 → 4; each lights its boxes, its question and its speaker */
  [1, 2, 3, 4].forEach(p => {
    h.beat(t, t.duration());
    const at = t.duration(), P = parts[p];
    nodes.forEach(x => { const on = x.n.part === p;
      t.to(x.g, {opacity: on ? 1 : .25, color: on ? ear : ink, duration: .4}, at);
      t.to(x.circle, {attr: {'stroke-width': on ? 3.5 : 2}, duration: .3}, at);
      if (on) t.fromTo(x.g, {scale: 1}, {scale: 1.08, duration: .25, yoyo: true, repeat: 1, svgOrigin: `${x.n.x} ${x.n.y}`}, at); });
    Object.entries(parts).forEach(([q, Q]) => { t.to(Q.g, {opacity: +q === p ? 1 : .35, color: +q === p ? ear : ink2, duration: .4}, at);
      t.to(Q.line, {attr: {'stroke-width': +q === p ? 3 : 1.6}, duration: .3}, at); });
    t.fromTo(P.pill, {opacity: 0, scale: .5, svgOrigin: `${P.mid} ${P.y}`}, {opacity: 1, scale: 1, duration: .5, ease: 'back.out(2.5)'}, at + .1);
    /* dots run from the speaker to the boxes they will explain */
    const dots = [], r2 = BLINK.seeded(10 + p);
    nodes.filter(x => x.n.part === p).forEach(x => { for (let i = 0; i < 16; i++) dots.push({sx: P.mid + (r2() - .5) * 30, sy: P.y, ex: x.n.x + (r2() - .5) * 40, ey: x.n.y + (r2() - .5) * 40, d: i / 16, r: 2.6, c: ear, a: .95, a2: 0, lift: 40}); });
    BLINK.swarm(h, t, {at: at + .2, dur: .9, items: dots, span: .5});
  });
}

BLINK.def('map', {
  halo: {v: .2, x: 50, y: 55},
  html: () => `${BLINK.hd('How Blink works, in one picture', 'The app only measures. R, our statistical engine, makes every decision rule.')}<svg class="overlay" viewBox="0 0 1600 900"></svg>`,
  build(t, h){ drawMap(h, t); }
});

/* ============================== the summary: four questions, four answers ============================== */
BLINK.def('summary', {
  halo: {v: .25, x: 50, y: 50},
  html: () => {
    const S = N.setup, P = S.people[0], C = N.cutoffs, Lp = N.lopo, f2 = v => v.toFixed(2);
    const cards = [
      [1, P.cutoff.toFixed(3), `${P.participant_code}'s own eye cut-off, learned from a ${Math.round(S.setup_seconds)}-second set-up`],
      [2, `${F.points.length}`, 'points on the face, and no video is kept'],
      [3, `${C.single_alarms} → ${C.n_events}`, 'flickering alarms become steady warnings with two cut-offs'],
      [4, f2(Lp.accuracy), `right on ${Lp.n_people} people it never saw (95 % range ${f2(Lp.accuracy_ci[0])}–${f2(Lp.accuracy_ci[1])})`]];
    return `${BLINK.hd('Four questions, four answers', 'What Blink does, and how we know it, in one page.')}
    <div class="sum">${cards.map(([p, big, line]) => `<div class="card" data-p="${p}"><span class="who">${SPEAKER[p]}</span>
      <small>${p} · ${QUESTIONS[p]}</small><b class="mono">${big}</b><p>${line}</p></div>`).join('')}</div>
    <div class="sum-line">The app measures. <em>R, our statistical engine,</em> decides every rule and checks it.</div>
    <svg class="overlay" viewBox="0 0 1600 900"></svg>`;
  },
  build(t, h){
    const cards = h.qa('.sum .card'), ear = BLINK.cssVar(h, '--ear'), rnd = BLINK.seeded(31);
    gsap.set([...cards, h.q('.sum-line')], {opacity: 0});
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    /* one click per answer: the card rises and a few dots settle into its number */
    cards.forEach((card, i) => {
      if (i) h.beat(t, t.duration());
      const at = t.duration() + (i ? 0 : .5), x = 112 + i * 364 + 160, y = 430;
      t.fromTo(card, {opacity: 0, y: 30}, {opacity: 1, y: 0, duration: .7, ease: 'expo.out'}, at);
      BLINK.swarm(h, t, {at: at + .1, dur: .9, span: .5, items: [...Array(24)].map((_, j) => ({sx: x + (rnd() - .5) * 300, sy: 820 + rnd() * 40, ex: x + (rnd() - .5) * 120, ey: y + (rnd() - .5) * 30, d: j / 24, r: 2.6, c: ear, a: .9, a2: 0, lift: 90}))});
    });
    h.beat(t, t.duration());
    BLINK.rise(t, h.q('.sum-line'), t.duration());
  }
});
})();
