/* Act 4, Omar: the trial, and Ahmed's close. Slides 14 to 19 (CHOREOGRAPHY.md). Every number is R's
   (BLINK_NUMBERS). Particles are real units: trials, people, replicates, tries. No statistic is computed here;
   histograms only place R's replicates into drawing columns. */
(() => {
'use strict';
const N = window.BLINK_NUMBERS;
const f2 = v => v.toFixed(2), f3 = v => v.toFixed(3);
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const PEOPLE = ['#2F6FC0', '#A4487A', '#B87400', '#007A5A', '#6A4FB3', '#5E6780'];
const phyllo = (j, s = 5.6) => [s * Math.sqrt(j + .5) * Math.cos(j * 2.39996), s * Math.sqrt(j + .5) * Math.sin(j * 2.39996)];

/* a canvas of plain particle objects that GSAP tweens directly (for choreography too rich for one swarm) */
function dotCanvas(h){
  const cv = document.createElement('canvas'); cv.className = 'swarm'; const k = Math.min(2, devicePixelRatio || 1);
  cv.width = 1600 * k; cv.height = 900 * k; h.root.append(cv); const g = cv.getContext('2d'); g.scale(k, k);
  h.state.dots = []; h.state.g = g; return h.state.dots;
}
const mix = (a, b, m) => { const p = x => [parseInt(x.slice(1, 3), 16), parseInt(x.slice(3, 5), 16), parseInt(x.slice(5, 7), 16)], A = p(a), B = p(b);
  return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * m)).join(',')})`; };
function drawDots(h){
  const g = h.state.g; if (!g) return; g.clearRect(0, 0, 1600, 900);
  for (const d of h.state.dots) { if (d.a <= 0) continue; g.globalAlpha = d.a; g.fillStyle = d.m ? mix(d.c, d.c2, d.m) : d.c; g.beginPath(); g.arc(d.x, d.y, d.r, 0, 6.283); g.fill(); }
  g.globalAlpha = 1;
}
const pct = v => `${Math.round(v * 100)} %`;
const axisLabel = (g, x, y, s, a = {}) => BLINK.svgText(g, x, y, s, {'font-size': 17, fill: a.fill, class: 'mono', 'text-anchor': a.anchor || 'middle'});

/* ============================== 14 · tested on people it never saw ============================== */
BLINK.def('lopo', {
  halo: {v: .25, x: 60, y: 45},
  html: () => { const Lp = N.lopo; return `${BLINK.hd('An exam on people Blink has never met',
      `${Lp.n_people} rounds: ${Lp.n_people - 1} people teach the model; the one left out is tested.`, 'leave-one-person-out')}
    <svg class="overlay" viewBox="0 0 1600 900"></svg>`; },
  build(t, h){
    const Lp = N.lopo, P = Lp.per_person, n = P.length, svg = h.q('svg.overlay'), dots = dotCanvas(h), c = v => BLINK.cssVar(h, v);
    const ink = c('--ink'), ink2 = c('--ink-2'), ink3 = c('--ink-3'), rule = c('--rule'), right = '#2F6FC0', wrong = '#C2417E', grey = '#9AA6B6';
    const CX0 = 236, CW = 78, RY0 = 326, RH = 46, SX = 790, AX0 = 1090, AX1 = 1530, lo = .5, hi = 1, AX = v => AX0 + (v - lo) / (hi - lo) * (AX1 - AX0);
    const g = BLINK.svgEl('g', {}, svg);
    /* the grid: one row per round, one column per person */
    BLINK.svgText(g, 112, 292, 'round', {'font-size': 17, fill: ink3});
    P.forEach((p, j) => BLINK.svgText(g, CX0 + j * CW + CW / 2 - 4, 292, p.participant_code, {'text-anchor': 'middle', 'font-size': 17, fill: ink2, class: 'mono', 'font-weight': 600}));
    BLINK.svgText(g, SX, 292, 'the left-out person\'s trials', {'font-size': 17, fill: ink3});
    BLINK.svgText(g, AX0, 292, 'their accuracy', {'font-size': 17, fill: ink3});
    const cells = [], rowLab = [];
    P.forEach((p, i) => { const y = RY0 + i * RH;
      rowLab.push(BLINK.svgText(g, 112, y + 6, `${i + 1}`, {'font-size': 18, fill: ink3, class: 'mono'}));
      cells.push(P.map((q, j) => BLINK.svgEl('rect', {x: CX0 + j * CW, y: y - 15, width: CW - 8, height: 30, rx: 7, fill: '#fff', stroke: rule, 'stroke-width': 1.5}, g))); });
    const legend = BLINK.svgEl('g', {}, g);
    BLINK.svgEl('rect', {x: CX0, y: 616, width: 26, height: 18, rx: 4, fill: 'rgba(47,111,192,.18)', stroke: 'rgba(47,111,192,.5)'}, legend);
    BLINK.svgText(legend, CX0 + 36, 631, 'trains the model', {'font-size': 17, fill: ink2});
    BLINK.svgEl('rect', {x: CX0 + 200, y: 616, width: 26, height: 18, rx: 4, fill: ink}, legend);
    BLINK.svgText(legend, CX0 + 236, 631, 'tested, never seen', {'font-size': 17, fill: ink2});
    /* the accuracy axis */
    BLINK.svgEl('line', {x1: AX0, x2: AX1, y1: 604, y2: 604, stroke: rule}, g);
    [.5, .6, .7, .8, .9, 1].forEach(v => axisLabel(g, AX(v), 628, v.toFixed(1), {fill: ink3}));
    P.forEach((p, i) => BLINK.svgEl('line', {x1: AX0, x2: AX1, y1: RY0 + i * RH, y2: RY0 + i * RH, stroke: rule, 'stroke-dasharray': '2 6'}, g));
    const accDots = P.map((p, i) => { const e = BLINK.svgEl('g', {opacity: 0}, g);
      BLINK.svgEl('circle', {cx: AX(p.accuracy), cy: RY0 + i * RH, r: 8, fill: PEOPLE[i]}, e);
      BLINK.svgText(e, AX(p.accuracy) + 14, RY0 + i * RH + 6, f2(p.accuracy), {'font-size': 17, fill: ink2, class: 'mono'}); return e; });
    /* everyone, with the interval over people; then the leaky split */
    const all = BLINK.svgEl('g', {opacity: 0}, g), yA = 666;
    BLINK.svgEl('line', {x1: AX(Lp.accuracy_ci[0]), x2: AX(Lp.accuracy_ci[1]), y1: yA, y2: yA, stroke: ink, 'stroke-width': 4, 'stroke-linecap': 'round'}, all);
    BLINK.svgEl('path', {d: `M${AX(Lp.accuracy)},${yA - 11} l11,11 l-11,11 l-11,-11 z`, fill: ink}, all);
    BLINK.svgText(all, AX0 - 20, yA + 7, `all ${n} people: ${f2(Lp.accuracy)}, 95 % range ${f2(Lp.accuracy_ci[0])}–${f2(Lp.accuracy_ci[1])}`, {'text-anchor': 'end', 'font-size': 20, fill: ink, 'font-weight': 700});
    const leak = BLINK.svgEl('g', {opacity: 0}, g), yL = 706;
    BLINK.svgEl('path', {d: `M${AX(Lp.leaky.accuracy)},${yL - 10} l10,10 l-10,10 l-10,-10 z`, fill: '#fff', stroke: wrong, 'stroke-width': 2.5}, leak);
    BLINK.svgText(leak, AX0 - 20, yL + 7, `leaky split ${f2(Lp.leaky.accuracy)}: looks better, is wrong`, {'text-anchor': 'end', 'font-size': 20, fill: wrong, 'font-weight': 700});
    /* each person's trials: dots that fly from their test cell to their row's strip */
    P.forEach((p, i) => { const nr = Math.round(p.accuracy * p.n_trials), cx = CX0 + i * CW + (CW - 8) / 2, cy = RY0 + i * RH;
      for (let j = 0; j < p.n_trials; j++) dots.push({x: cx, y: cy, tx: SX + j * 11.5 + 5, ty: cy, r: 4.2, a: 0, c: grey, c2: j < nr ? right : wrong, m: 0, k: i}); });
    gsap.set([...g.children], {opacity: 0});
    gsap.set([all, leak, ...accDots], {opacity: 0});
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    t.to([...g.children].filter(e => e !== all && e !== leak && !accDots.includes(e)), {opacity: 1, duration: .5, stagger: .01}, .6);
    let s = 1.6;
    P.forEach((p, i) => {
      const step = i < 2 ? 1.9 : 1, me = dots.filter(d => d.k === i);
      cells[i].forEach((r, j) => t.to(r, {attr: {fill: j === i ? ink : 'rgba(47,111,192,.18)', stroke: j === i ? ink : 'rgba(47,111,192,.5)'}, duration: .3}, s + (j === i ? .2 : 0)));
      t.to(me, {a: 1, duration: .1}, s + .3);
      t.to(me, {x: (k, d) => d.tx, y: (k, d) => d.ty, duration: step * .45, ease: 'power3.inOut', stagger: .01}, s + .35);
      t.to(me, {m: 1, duration: .25, stagger: .008}, s + .35 + step * .45);
      t.to(accDots[i], {opacity: 1, duration: .4}, s + .5 + step * .5);
      s += step;
    });
    t.to(all, {opacity: 1, duration: .6}, s + .1);
    /* beat 1: the leaky split */
    h.beat(t, t.duration());
    t.fromTo(leak, {opacity: 0, x: 20}, {opacity: 1, x: 0, duration: .7, ease: 'expo.out'}, t.duration());
  },
  draw: drawDots
});

/* ============================== 15 · how sure are we? ============================== */
BLINK.def('bootstrap', {
  halo: {v: .25, x: 60, y: 45},
  html: () => `${BLINK.hd('How sure are we? Re-draw the people', `Draw the ${N.lopo.n_people} people again at random, ${N.bootstrap.replicates.length.toLocaleString('en')} times. The middle 95 % is our range.`, 'bootstrap interval')}<svg class="overlay" viewBox="0 0 1600 900"></svg>`,
  build(t, h){
    const Bt = N.bootstrap, svg = h.q('svg.overlay'), P = N.lopo.per_person, c = v => BLINK.cssVar(h, v);
    const ink = c('--ink'), ink2 = c('--ink-2'), ink3 = c('--ink-3'), ear = c('--ear'), pink = c('--closed'), rule = c('--rule');
    const L = 660, R = 1540, B = 576, lo = .64, hi = .92, X = v => L + (v - lo) / (hi - lo) * (R - L);
    const g = BLINK.svgEl('g', {}, svg);
    /* the six people, and three example resamples */
    BLINK.svgText(g, 112, 300, `the ${P.length} people`, {'font-size': 18, fill: ink2, 'font-weight': 600});
    const tok = P.map((p, k) => { const x = 132 + k * 72, e = BLINK.svgEl('g', {}, g);
      BLINK.svgEl('circle', {cx: x, cy: 334, r: 22, fill: PEOPLE[k]}, e); BLINK.svgText(e, x, 340, p.participant_code, {'text-anchor': 'middle', 'font-size': 17, fill: '#fff', class: 'mono', 'font-weight': 700}); return {e, x}; });
    BLINK.svgText(g, 112, 404, 'three of the resamples', {'font-size': 18, fill: ink2, 'font-weight': 600});
    const pick = BLINK.seeded(31), samples = [0, 1, 2].map(() => [...Array(P.length)].map(() => Math.floor(pick() * P.length)));
    const copies = [];
    samples.forEach((row, r) => row.forEach((k, i) => { const e = BLINK.svgEl('g', {opacity: 0}, svg);
      BLINK.svgEl('circle', {cx: 0, cy: 0, r: 14, fill: PEOPLE[k]}, e);
      copies.push({e, k, tx: 132 + i * 40, ty: 440 + r * 42}); }));
    /* the histogram axis and the two intervals */
    BLINK.svgEl('line', {x1: L, x2: R, y1: B, y2: B, stroke: rule}, g);
    [.65, .7, .75, .8, .85, .9].forEach(v => axisLabel(g, X(v), B + 26, v.toFixed(2), {fill: ink3}));
    BLINK.svgText(g, L, 300, `${Bt.replicates.length.toLocaleString('en')} resampled accuracies`, {'font-size': 18, fill: ink2, 'font-weight': 600});
    const bar = (ci, y, col, dash, label) => { const e = BLINK.svgEl('g', {}, svg);
      BLINK.svgEl('line', {x1: X(ci[0]), x2: X(ci[1]), y1: y, y2: y, stroke: col, 'stroke-width': 6, 'stroke-linecap': 'round', 'stroke-dasharray': dash || 'none'}, e);
      [ci[0], ci[1]].forEach(v => BLINK.svgEl('line', {x1: X(v), x2: X(v), y1: B, y2: y, stroke: col, 'stroke-width': 1, 'stroke-dasharray': '3 4', opacity: .6}, e));
      BLINK.svgText(e, L - 24, y + 6, label, {'text-anchor': 'end', 'font-size': 20, fill: col, 'font-weight': 700}); return e; };
    const ciG = bar(Bt.ci, 640, ink, null, `people resampled: ${f3(Bt.ci[0])}–${f3(Bt.ci[1])}`);
    const nvG = bar(Bt.naive_ci, 684, pink, '2 9', `trials resampled: ${f3(Bt.naive_ci[0])}–${f3(Bt.naive_ci[1])}, too narrow`);
    gsap.set([ciG, nvG, ...g.children], {opacity: 0});
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    t.to(g.children, {opacity: 1, duration: .4, stagger: .03}, .5);
    copies.forEach((cp, i) => t.fromTo(cp.e, {opacity: 0, x: tok[cp.k].x, y: 334}, {opacity: 1, x: cp.tx, y: cp.ty, duration: .55, ease: 'power3.out'}, 1.1 + i * .05));
    /* two thousand replicates rain into their histogram (R's numbers, placed in drawing columns) */
    const bw = .01, per = 8, pitch = 3.8, lvl = {}, rnd = BLINK.seeded(13);
    const items = Bt.replicates.map((v, i) => { const b = Math.floor(v / bw), j = lvl[b] = (lvl[b] ?? -1) + 1, x0 = X(b * bw) + 1;
      return {sx: 200 + (i % 6) * 40 + (rnd() - .5) * 20, sy: 440 + (i % 3) * 42, ex: x0 + (j % per) * pitch + 1.5, ey: B - 3 - Math.floor(j / per) * pitch, d: i / Bt.replicates.length, r: 1.7, c: ear, a: .9, lift: 60 + rnd() * 60}; });
    BLINK.swarm(h, t, {at: 2.4, dur: 3.4, items, span: .25});
    t.to(ciG, {opacity: 1, duration: .6}, 5.6);
    /* beat 1: the wrong unit */
    h.beat(t, t.duration());
    t.fromTo(nvG, {opacity: 0, y: 10}, {opacity: 1, y: 0, duration: .7}, t.duration());
  }
});

/* ============================== honest checks: as sure as it says? H1 and H2, fixed in advance ============================== */
BLINK.def('honest', {
  halo: {v: .2, x: 50, y: 50},
  html: () => `${BLINK.hd('Honest checks, fixed in advance', 'Is Blink as sure as it says? And two questions we wrote down before any data.')}<svg class="overlay" viewBox="0 0 1600 900"></svg>`,
  build(t, h){
    const svg = h.q('svg.overlay'), c = v => BLINK.cssVar(h, v);
    const ink = c('--ink'), ink2 = c('--ink-2'), ink3 = c('--ink-3'), rule = c('--rule'), amber = c('--amber'), warn = c('--distracted');
    const X0 = [112, 592, 1072], PW = 416;
    const panel = (k, title, sub) => { const g = BLINK.svgEl('g', {}, svg), x = X0[k];
      if (k) BLINK.svgEl('line', {x1: x - 32, x2: x - 32, y1: 268, y2: 720, stroke: rule}, g);
      BLINK.svgText(g, x, 290, title, {'font-size': 26, 'font-weight': 700, fill: ink, class: 'disp'});
      BLINK.svgText(g, x, 318, sub, {'font-size': 19, fill: ink2}); return g; };
    /* ---- 1 · reliability: how sure it was against how often it was right ---- */
    const Rl = N.reliability.rows, top = Rl.reduce((a, b) => b.n > a.n ? b : a), few = r => r.n < 5;
    const g1 = panel(0, 'As sure as it says?', 'how sure it was vs. how often right');
    const L = 160, R = 440, T = 350, B = 600, X = p => L + p * (R - L), Y = s => B - s * (B - T), x0 = X0[0];
    BLINK.svgEl('rect', {x: L, y: T, width: R - L, height: B - T, fill: 'none', stroke: rule}, g1);
    BLINK.svgEl('line', {x1: X(0), y1: Y(0), x2: X(1), y2: Y(1), stroke: ink3, 'stroke-dasharray': '6 7', 'stroke-width': 1.5}, g1);
    [0, .5, 1].forEach(v => { axisLabel(g1, X(v), B + 26, pct(v), {fill: ink3}); axisLabel(g1, L - 10, Y(v) + 6, pct(v), {fill: ink3, anchor: 'end'}); });
    BLINK.svgText(g1, L + 10, T + 26, 'right', {'font-size': 17, fill: ink3});
    BLINK.svgText(g1, R - 10, B - 12, 'sure', {'text-anchor': 'end', 'font-size': 17, fill: ink3});
    const rmax = Math.max(...Rl.map(r => r.n));
    const marks = Rl.map(r => { const e = BLINK.svgEl('g', {}, g1), col = few(r) ? ink3 : ink;
      if (!few(r)) BLINK.svgEl('line', {x1: X(r.mean_prob), x2: X(r.mean_prob), y1: Y(r.lower), y2: Y(r.upper), stroke: col, 'stroke-width': 2.5}, e);
      BLINK.svgEl('circle', {cx: X(r.mean_prob), cy: Y(r.share_right), r: 5 + 9 * Math.sqrt(r.n / rmax), fill: few(r) ? '#fff' : col, stroke: col, 'stroke-width': 2, 'fill-opacity': few(r) ? 1 : .85}, e); return e; });
    const v1 = BLINK.svgEl('g', {}, g1);
    BLINK.svgText(v1, x0, 676, `says ${pct(top.mean_prob)} → right ${pct(top.share_right)}`, {'font-size': 30, 'font-weight': 700, fill: ink, class: 'mono'});
    BLINK.svgText(v1, x0, 704, `${top.n} trials · ${top.people} people · hollow = too few`, {'font-size': 18, fill: ink2});
    /* ---- 2 · H1: false alarms during Normal time, one cut-off against your own ---- */
    const H1 = N.hypotheses.h1, P = H1.per_person, x1 = X0[1], CA = x1 + 215, CB = x1 + 345;
    const g2 = panel(1, 'H1 · fewer false alarms?', 'one cut-off for all vs. your own');
    BLINK.svgText(g2, CA, 356, 'one for all', {'text-anchor': 'middle', 'font-size': 17, fill: ink3});
    BLINK.svgText(g2, CB, 356, 'your own', {'text-anchor': 'middle', 'font-size': 17, fill: ink3});
    const items = [], rnd = BLINK.seeded(14), cells = [];
    P.forEach((p, i) => { const y = 392 + i * 34;
      BLINK.svgText(g2, x1, y, p.participant_code, {'font-size': 20, fill: PEOPLE[i], class: 'mono', 'font-weight': 700});
      [[CA, p.false_count_population], [CB, p.false_count_personal]].forEach(([x, n]) => { const e = BLINK.svgEl('g', {}, g2); cells.push(e);
        BLINK.svgText(e, x, y, `${n}`, {'text-anchor': 'middle', 'font-size': 22, fill: n ? amber : ink3, class: 'mono', 'font-weight': n ? 700 : 400});
        for (let j = 0; j < n; j++) items.push({sx: 300 + rnd() * 1000, sy: 800 + rnd() * 40, ex: x - 34 - j * 12, ey: y - 7, d: j / Math.max(1, n), r: 5, c: ink3, c2: warn, lift: 160}); }); });
    const v2 = BLINK.svgEl('g', {}, g2);
    BLINK.svgText(v2, x1, 646, `p = ${f2(H1.p)}`, {'font-size': 30, 'font-weight': 700, fill: ink, class: 'mono'});
    BLINK.svgText(v2, x1 + 166, 646, 'too few to decide yet', {'font-size': 20, 'font-weight': 700, fill: ink});
    BLINK.svgText(v2, x1, 676, `${H1.n_zero} of ${H1.n_people} people: no false alarm either way`, {'font-size': 18, fill: ink2});
    BLINK.svgText(v2, x1, 704, `each person: ${P[0].normal_seconds} s of Normal time`, {'font-size': 18, fill: ink2});
    /* ---- 3 · H2: sleepiness against eye closure, one line per person ---- */
    const H2 = N.hypotheses.h2, R2 = H2.ratings, x2 = X0[2], L3 = x2 + 40, R3 = x2 + 400, T3 = 350, B3 = 590;
    const g3 = panel(2, 'H2 · sleepier = eyes close more?', 'measured within each person');
    const emax = Math.max(...R2.map(r => r.eye_closure)) * 1.1, Xk = s => L3 + (s - 1) / 8 * (R3 - L3), Ye = v => B3 - v / emax * (B3 - T3);
    BLINK.svgEl('line', {x1: L3, x2: R3, y1: B3, y2: B3, stroke: rule}, g3);
    BLINK.svgEl('line', {x1: L3, x2: L3, y1: T3, y2: B3, stroke: rule}, g3);
    [1, 5, 9].forEach(s => axisLabel(g3, Xk(s), B3 + 26, `${s}`, {fill: ink3}));
    BLINK.svgText(g3, R3, B3 + 50, 'sleepiness, 1–9', {'text-anchor': 'end', 'font-size': 17, fill: ink3});
    BLINK.svgText(g3, L3 + 10, T3 + 18, 'eyes closed', {'font-size': 17, fill: ink3});
    const codes = [...new Set(R2.map(r => r.participant_code))], ci = cd => codes.indexOf(cd);
    const plines = codes.map(cd => { const pts = R2.filter(r => r.participant_code === cd).sort((a, b) => a.score - b.score);
      return BLINK.svgEl('path', {d: pts.map((r, i) => `${i ? 'L' : 'M'}${Xk(r.score)},${Ye(r.eye_closure)}`).join(''), fill: 'none', stroke: PEOPLE[ci(cd)], 'stroke-width': 3}, g3); });
    const v3 = BLINK.svgEl('g', {}, g3);
    BLINK.svgText(v3, x2, 676, `r = ${f2(H2.r)}`, {'font-size': 34, 'font-weight': 700, fill: ink, class: 'mono'});
    BLINK.svgText(v3, x2, 704, `95 % range ${f2(H2.ci[0])}–${f2(H2.ci[1])} · ${H2.n_people} people`, {'font-size': 18, fill: ink2});
    /* ---------- the timeline ---------- */
    gsap.set([g1, g2, g3, ...marks, v1, ...cells, v2, ...plines, v3], {opacity: 0});
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    t.to(g1, {opacity: 1, duration: .6}, .5);
    marks.forEach((m, i) => t.fromTo(m, {opacity: 0, scale: .3, transformOrigin: `${X(Rl[i].mean_prob)}px ${Y(Rl[i].share_right)}px`}, {opacity: 1, scale: 1, duration: .6, ease: 'back.out(2)'}, .9 + i * .2));
    BLINK.rise(t, v1, 1.9);
    /* beat 1: H1 */
    h.beat(t, t.duration());
    const at1 = t.duration();
    t.to(g2, {opacity: 1, duration: .5}, at1);
    t.to(cells, {opacity: 1, duration: .25, stagger: .05}, at1 + .3);
    BLINK.swarm(h, t, {at: at1 + .5, dur: 1.2, items, span: .6});
    BLINK.rise(t, v2, at1 + 1.4);
    /* beat 2: H2, grey ratings first, then each person's own colour and line */
    h.beat(t, t.duration());
    const at2 = t.duration(), rnd2 = BLINK.seeded(6), grey = '#9AA6B6';
    t.to(g3, {opacity: 1, duration: .5}, at2);
    const sw = BLINK.swarm(h, t, {at: at2 + .2, dur: 1.3, span: .5, items: R2.map((r, i) => ({sx: 300 + rnd2() * 1200, sy: 820, ex: Xk(r.score), ey: Ye(r.eye_closure), d: i / R2.length, r: 6, c: grey, lift: 120}))});
    sw.then(t, {at: at2 + 1.6, dur: .8, span: .6, path: 'line', map: (it, i) => ({c2: PEOPLE[ci(R2[i].participant_code)]})});
    t.to(plines, {opacity: 1, duration: .5, stagger: .08}, at2 + 2);
    BLINK.rise(t, v3, at2 + 2.4);
  }
});

/* ============================== 18 · your turn, Doctor ============================== */
BLINK.def('challenge', {
  halo: {v: .3, x: 70, y: 50},
  html: () => `${BLINK.hd('Your turn, Doctor', 'Act out any behaviour in front of Blink; we press what you really did. Is Blink right?')}
    <div class="score"><span class="mono xn">0 of 0</span><span class="lbl">right so far</span></div>
    <div class="say">No tries yet: Blink could be right anywhere from 0 % to 100 % of the time.</div>
    <svg class="overlay" viewBox="0 0 1600 900"></svg>`,
  build(t, h){
    const C = N.challenge, tries = C.tries, svg = h.q('svg.overlay'), c = v => BLINK.cssVar(h, v);
    const ink = c('--ink'), ink3 = c('--ink-3'), ear = c('--ear'), pink = c('--closed');
    const L = 760, R = 1520, T = 440, B = 600, dmax = Math.max(...tries.flatMap(tr => tr.density.map(d => d.density))) * 1.05;
    const X = a => L + a * (R - L), Y = d => B - d / dmax * (B - T);
    BLINK.svgEl('line', {x1: L, x2: R, y1: B, y2: B, stroke: c('--rule')}, svg);
    [0, .25, .5, .75, 1].forEach(v => axisLabel(svg, X(v), B + 26, pct(v), {fill: ink3}));
    BLINK.svgText(svg, L, B + 54, 'how often Blink is right', {'font-size': 17, fill: ink3});
    const grid = tries[0].density.map(d => d.accuracy);
    const flat = grid.map(() => 1), shape = {k: 0, from: flat, to: flat};
    /* the curve: where Blink's true score probably is (R's posterior, starting flat) */
    const area = BLINK.svgEl('path', {fill: ear, 'fill-opacity': .14}, svg), curve = BLINK.svgEl('path', {fill: 'none', stroke: ear, 'stroke-width': 3.5}, svg);
    /* the bar: the 95 % range (R's exact interval) */
    const ci = BLINK.svgEl('line', {y1: 688, y2: 688, stroke: ink, 'stroke-width': 7, 'stroke-linecap': 'round', opacity: 0}, svg);
    const ciL = BLINK.svgText(svg, L - 20, 695, '95 % range', {'text-anchor': 'end', 'font-size': 20, fill: ink, 'font-weight': 700, opacity: 0});
    const paint = () => { const v = grid.map((a, i) => shape.from[i] + (shape.to[i] - shape.from[i]) * shape.k);
      const d = grid.map((a, i) => `${i ? 'L' : 'M'}${X(a).toFixed(1)},${Y(v[i]).toFixed(1)}`).join('');
      curve.setAttribute('d', d); area.setAttribute('d', d + `L${X(1)},${B}L${X(0)},${B}Z`); };
    paint();
    /* the tries list */
    const rows = tries.map((tr, i) => { const e = BLINK.svgEl('g', {opacity: 0}, svg), y = 312 + i * 50;
      BLINK.svgText(e, 112, y, `${i + 1}`, {'font-size': 18, fill: ink3, class: 'mono'});
      BLINK.svgText(e, 146, y, tr.instructed, {'font-size': 20, fill: ink, 'font-weight': 700});
      BLINK.svgText(e, 146, y + 22, `Blink said ${tr.predicted}`, {'font-size': 17, fill: ink3});
      BLINK.svgEl('path', {d: tr.right ? `M440,${y - 6} l8,8 l15,-16` : `M440,${y - 14} l16,16 M456,${y - 14} l-16,16`, fill: 'none', stroke: tr.right ? ear : pink, 'stroke-width': 3.5, 'stroke-linecap': 'round'}, e);
      return e; });
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    BLINK.drawPath(t, curve, .8, .8);
    t.fromTo([h.q('.score'), h.q('.say')], {opacity: 0}, {opacity: 1, duration: .5, stagger: .15}, 1);
    /* each press is one try: a particle drops into the curve; R's curve and range update */
    tries.forEach((tr, i) => {
      h.beat(t, t.duration());
      const at = t.duration(), prev = i ? tries[i - 1].density.map(d => d.density) : flat, next = tr.density.map(d => d.density);
      t.to(rows[i], {opacity: 1, duration: .4}, at);
      BLINK.swarm(h, t, {at: at + .1, dur: .9, span: 1, items: [{sx: 470, sy: 312 + i * 50 - 6, ex: X(tr.accuracy), ey: B - 4, r: 7, c: tr.right ? ear : pink, a: 1, a2: 0, lift: 80}]});
      t.fromTo(shape, {k: 0}, {k: 1, duration: .9, ease: 'power2.inOut', onStart(){ shape.from = prev; shape.to = next; }, onUpdate: paint}, at + .5);
      t.to(ci, {attr: {x1: X(tr.exact_ci[0]), x2: X(tr.exact_ci[1])}, opacity: 1, duration: .8, ease: 'power2.inOut'}, at + .6);
      t.to(ciL, {opacity: 1, duration: .3}, at + .6);
      t.set(h.q('.score .xn'), {textContent: `${tr.x} of ${tr.n}`}, at + .6);
      t.set(h.q('.say'), {innerHTML: `So far, Blink is right somewhere between <b>${pct(tr.exact_ci[0])}</b> and <b>${pct(tr.exact_ci[1])}</b> of the time.${tr.n < 20 ? ` ${tr.n} ${tr.n === 1 ? 'try is' : 'tries are'} not much evidence.` : ''}`}, at + .6);
    });
  }
});

/* ============================== 21 · the goodbye: the face closes its eyes ============================== */
BLINK.def('close', {
  halo: {v: 1, x: 74, y: 44},
  html: () => `<div class="bye"><h2>Thank you.</h2>
      <p>Every alert is a <em>statistical decision.</em></p></div>
    <div class="team">${[['Ahmed', 'how it knows you'], ['Yasmine', 'what it sees'], ['Ammar', 'when it warns'], ['Omar', 'can you trust it']].map(([n, r]) => `<span><b>${n}</b>${r}</span>`).join('')}</div>
    <div class="qs">Questions welcome.</div>`,
  build(t, h){
    t.fromTo(h.q('.bye h2'), {opacity: 0, y: 60, filter: 'blur(16px)'}, {opacity: 1, y: 0, filter: 'blur(0px)', duration: 1.4, ease: 'expo.out', clearProps: 'filter'}, .6);
    BLINK.rise(t, h.q('.bye p'), 1.6, {dur: 1.1});
    BLINK.rise(t, h.qa('.team span'), 2.6, {stagger: .15});
    BLINK.rise(t, h.q('.qs'), 5.6, {dur: 1.2});
  }
});
})();
