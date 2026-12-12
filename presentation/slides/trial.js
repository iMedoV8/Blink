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

/* ============================== 14 · tested on people it never saw ============================== */
BLINK.def('lopo', {
  halo: {v: .35, x: 68, y: 40},
  html: () => { const Lp = N.lopo; return `<h2 class="s-h">Tested on people it never saw</h2>
    <p class="s-p" style="top:276px">Leave one person out: train on everyone else, test on that person, repeat for each. <b>No one's data tunes the model that tests them.</b> Each dot is one acted trial.</p>
    <div class="big"><span class="mono">${f2(Lp.accuracy)}</span><small>accuracy, 95% CI ${f2(Lp.accuracy_ci[0])}–${f2(Lp.accuracy_ci[1])}<br>${Lp.n_people} people · ${Lp.n_trials} trials · people resampled</small></div>
    <div class="leak"><span class="mono">${f2(Lp.leaky.accuracy)}</span><small><b>leaky split:</b> a person's own trials in training and test. It looks better, and it is wrong for a new driver.</small></div>
    <div class="s-stamp" style="top:704px">${Lp.label}</div>
    <svg class="overlay" viewBox="0 0 1600 900"></svg>`; },
  build(t, h){
    const Lp = N.lopo, P = Lp.per_person, svg = h.q('svg.overlay'), dots = dotCanvas(h);
    const ink = BLINK.cssVar(h, '--ink'), ink3 = BLINK.cssVar(h, '--ink-3'), right = '#2F6FC0', wrong = '#C2417E', grey = '#9AA6B6';
    const CX = 1040, CY = 380, RAD = 205, TX = 1430, TY = 380;
    const node = k => { const a = -Math.PI / 2 + k * 2 * Math.PI / P.length; return [CX + RAD * Math.cos(a), CY + RAD * Math.sin(a)]; };
    const core = BLINK.svgEl('circle', {cx: CX, cy: CY, r: 38, fill: 'rgba(255,255,255,.8)', stroke: ink, 'stroke-width': 1.5}, svg);
    const coreT = BLINK.svgText(svg, CX, CY + 5, 'model', {'text-anchor': 'middle', 'font-size': 15, fill: ink, 'font-weight': 600});
    const bay = BLINK.svgEl('circle', {cx: TX, cy: TY, r: 44, fill: 'none', stroke: ink3, 'stroke-dasharray': '4 5'}, svg);
    const bayT = BLINK.svgText(svg, TX, TY + 70, 'tested', {'text-anchor': 'middle', 'font-size': 14, fill: ink3});
    const lines = P.map((p, k) => { const [x, y] = node(k); return BLINK.svgEl('line', {x1: x, y1: y, x2: CX, y2: CY, stroke: '#2F6FC0', 'stroke-width': 2, opacity: 0}, svg); });
    const toBay = BLINK.svgEl('line', {x1: CX + 38, y1: CY, x2: TX - 44, y2: TY, stroke: ink, 'stroke-width': 2, opacity: 0}, svg);
    const labels = P.map((p, k) => { const [x, y] = node(k); return BLINK.svgText(svg, x, y + (y > CY ? 52 : -40), p.participant_code, {'text-anchor': 'middle', 'font-size': 14, fill: ink3, class: 'mono'}); });
    P.forEach((p, k) => { const [x, y] = node(k), nr = Math.round(p.accuracy * p.n_trials);
      for (let j = 0; j < p.n_trials; j++) { const [ox, oy] = phyllo(j); dots.push({x: x + ox, y: y + oy, hx: x + ox, hy: y + oy, bx: TX + ox, by: TY + oy, r: 3.6, a: 0, c: grey, c2: j < nr ? right : wrong, m: 0, k, j}); } });
    const mine = k => dots.filter(d => d.k === k);
    gsap.set([core, coreT, bay, bayT, ...labels, h.q('.big'), h.q('.leak')], {opacity: 0});
    BLINK.rise(t, [h.q('.s-h'), h.q('.s-p'), h.q('.s-stamp')], .1);
    t.to([core, coreT, bay, bayT], {opacity: 1, duration: .6}, .4);
    t.to(labels, {opacity: 1, duration: .4, stagger: .05}, .6);
    t.to(dots, {a: 1, duration: .4, stagger: .003}, .5);
    let s = 1.4;
    P.forEach((p, k) => {
      const step = k < 2 ? 2.2 : 1.25, me = mine(k);
      t.to(me, {x: (i, d) => d.bx, y: (i, d) => d.by, duration: step * .3, ease: 'power3.inOut', stagger: .004}, s);
      lines.forEach((l, j) => { if (j !== k) t.fromTo(l, {opacity: 0}, {opacity: .7, duration: step * .15, yoyo: true, repeat: 1}, s + step * .2); });
      t.fromTo(toBay, {opacity: 0}, {opacity: .8, duration: step * .12, yoyo: true, repeat: 1}, s + step * .45);
      t.to(me, {m: 1, duration: .25, stagger: .008}, s + step * .5);
      t.to(me, {x: (i, d) => d.hx, y: (i, d) => d.hy, duration: step * .3, ease: 'power3.inOut', stagger: .004}, s + step * .72);
      t.set(labels[k], {textContent: `${p.participant_code} ${f2(p.accuracy)}`, fill: ink}, s + step * .6);
      s += step;
    });
    BLINK.rise(t, h.q('.big'), s);
    /* beat 1: the leaky split: everyone's trials pooled and shuffled */
    h.beat(t, t.duration());
    const at = t.duration(), rnd = BLINK.seeded(8);
    t.to(dots, {x: () => CX - 150 + rnd() * 300, y: () => CY - 150 + rnd() * 300, duration: 1.4, ease: 'power3.inOut', stagger: .003}, at);
    t.to([...lines, toBay, bay, bayT, ...labels], {opacity: .15, duration: .5}, at);
    BLINK.rise(t, h.q('.leak'), at + 1.2);
  },
  draw: drawDots
});

/* ============================== 15 · how sure are we? ============================== */
BLINK.def('bootstrap', {
  halo: {v: .3, x: 68, y: 40},
  html: () => { const Bt = N.bootstrap; return `<h2 class="s-h">How sure are we?</h2>
    <p class="s-p" style="top:276px">Draw the six people again, with replacement, and score again. Two thousand times. The middle 95% of those scores is the interval: <b>people are the unit, not trials.</b></p>
    <p class="s-p p2" style="top:520px">Resampling trials instead pretends ${N.lopo.n_trials} trials are ${N.lopo.n_trials} independent people: the interval comes out <b>narrower than the data allow</b>.</p>
    <div class="s-stamp" style="top:704px">${Bt.label}</div>
    <div class="datacard"></div><svg class="overlay" viewBox="0 0 1600 900"></svg>`; },
  build(t, h){
    const Bt = N.bootstrap, svg = h.q('svg.overlay'), P = N.lopo.per_person;
    const ink = BLINK.cssVar(h, '--ink'), ink3 = BLINK.cssVar(h, '--ink-3'), ear = BLINK.cssVar(h, '--ear'), pink = BLINK.cssVar(h, '--closed');
    const L = 700, R = 1500, B = 640, lo = .64, hi = .92, X = v => L + (v - lo) / (hi - lo) * (R - L);
    /* the six people, and three example resamples */
    const tok = P.map((p, k) => { const x = 760 + k * 120, g = BLINK.svgEl('g', {}, svg);
      BLINK.svgEl('circle', {cx: x, cy: 168, r: 20, fill: PEOPLE[k]}, g); BLINK.svgText(g, x, 173, p.participant_code, {'text-anchor': 'middle', 'font-size': 12, fill: '#fff', class: 'mono', 'font-weight': 600}); return {g, x}; });
    const pick = BLINK.seeded(31), samples = [0, 1, 2].map(r => [...Array(6)].map(() => Math.floor(pick() * 6)));
    const copies = [];
    samples.forEach((row, r) => row.forEach((k, i) => { const g = BLINK.svgEl('g', {opacity: 0}, svg);
      BLINK.svgEl('circle', {cx: 0, cy: 0, r: 11, fill: PEOPLE[k]}, g); copies.push({g, k, tx: 760 + i * 34 + r * 260, ty: 250}); }));
    BLINK.svgText(svg, 760, 228, 'e.g. three resamples (with replacement)', {'font-size': 13, fill: ink3});
    /* the histogram axis and the interval */
    BLINK.svgEl('line', {x1: L, x2: R, y1: B, y2: B, stroke: BLINK.cssVar(h, '--rule')}, svg);
    [.65, .7, .75, .8, .85, .9].forEach(v => BLINK.svgText(svg, X(v), B + 22, v.toFixed(2), {'text-anchor': 'middle', 'font-size': 13, fill: ink3, class: 'mono'}));
    const ciG = BLINK.svgEl('g', {}, svg), nvG = BLINK.svgEl('g', {}, svg);
    const bracket = (g, ci, y, c, dash, label) => { BLINK.svgEl('path', {d: `M${X(ci[0])},${y + 10}V${y}H${X(ci[1])}V${y + 10}`, fill: 'none', stroke: c, 'stroke-width': 2, 'stroke-dasharray': dash || 'none'}, g);
      BLINK.svgText(g, (X(ci[0]) + X(ci[1])) / 2, y - 10, label, {'text-anchor': 'middle', 'font-size': 14, fill: c, class: 'mono', 'font-weight': 600}); };
    bracket(ciG, Bt.ci, 330, ink, null, `people resampled: ${f3(Bt.ci[0])}–${f3(Bt.ci[1])}`);
    bracket(nvG, Bt.naive_ci, 380, pink, '6 5', `trials resampled (wrong unit): ${f3(Bt.naive_ci[0])}–${f3(Bt.naive_ci[1])}`);
    gsap.set([ciG, nvG, h.q('.p2'), ...tok.map(o => o.g)], {opacity: 0});
    BLINK.rise(t, [h.q('.s-h'), h.q('.s-p'), h.q('.s-stamp')], .1);
    t.fromTo(h.q('.datacard'), {opacity: 0, y: 40}, {opacity: 1, y: 0, duration: 1}, .2);
    t.to(tok.map(o => o.g), {opacity: 1, duration: .4, stagger: .06}, .6);
    copies.forEach((c, i) => t.fromTo(c.g, {opacity: 0, x: tok[c.k].x, y: 168}, {opacity: 1, x: c.tx, y: c.ty, duration: .55, ease: 'power3.out'}, 1.1 + i * .05));
    /* two thousand replicates rain into their histogram (R's numbers, placed in drawing columns) */
    const bw = .01, per = 5, pitch = 3.7, lvl = {}, rnd = BLINK.seeded(13);
    const items = Bt.replicates.map((v, i) => { const b = Math.floor(v / bw), j = lvl[b] = (lvl[b] ?? -1) + 1, x0 = X(b * bw) + 2;
      return {sx: 760 + (i % 3) * 260 + 90 + (rnd() - .5) * 60, sy: 250, ex: x0 + (j % per) * pitch + 1, ey: B - 3 - Math.floor(j / per) * pitch, d: i / Bt.replicates.length, r: 1.6, c: ear, a: .9, lift: 40 + rnd() * 60}; });
    BLINK.swarm(h, t, {at: 2.4, dur: 3.4, items, span: .25});
    t.to(ciG, {opacity: 1, duration: .6}, 5.6);
    /* beat 1: the wrong unit */
    h.beat(t, t.duration());
    const at = t.duration();
    t.fromTo(nvG, {opacity: 0, y: 10}, {opacity: 1, y: 0, duration: .7}, at);
    BLINK.rise(t, h.q('.p2'), at + .3);
  }
});

/* ============================== 16 · is 80% really 80%? ============================== */
BLINK.def('reliability', {
  halo: {v: .3, x: 68, y: 40},
  html: () => { const Rl = N.reliability; return `<h2 class="s-h">Is 80% really 80%?</h2>
    <p class="s-p" style="top:276px">Group the held-out trials by how sure the model was. In each group, how often was it right? On the diagonal, <b>a probability means what it says.</b> We call it calibrated only after this check.</p>
    <p class="s-p p2" style="top:520px">Brier score <b class="mono">${f3(Rl.brier)}</b> against <b class="mono">${f3(Rl.brier_no_skill)}</b> for a model with no skill. Lower is better.</p>
    <div class="s-stamp" style="top:704px">${Rl.label}</div>
    <div class="datacard"></div><svg class="overlay" viewBox="0 0 1600 900"></svg>`; },
  build(t, h){
    const rows = N.reliability.rows, svg = h.q('svg.overlay'), dots = dotCanvas(h);
    const ink = BLINK.cssVar(h, '--ink'), ink3 = BLINK.cssVar(h, '--ink-3'), right = '#2F6FC0', wrong = '#C2417E';
    const L = 760, R = 1460, T = 150, B = 600, X = p => L + p * (R - L), Y = s => B - s * (B - T);
    BLINK.svgEl('rect', {x: L, y: T, width: R - L, height: B - T, fill: 'none', stroke: BLINK.cssVar(h, '--rule')}, svg);
    const diag = BLINK.svgEl('line', {x1: X(0), y1: Y(0), x2: X(1), y2: Y(1), stroke: ink3, 'stroke-dasharray': '5 6'}, svg);
    BLINK.svgText(svg, X(.62), Y(.68), 'perfectly calibrated', {'font-size': 13, fill: ink3, transform: `rotate(-32.7 ${X(.62)} ${Y(.68)})`});
    [0, .25, .5, .75, 1].forEach(v => { BLINK.svgText(svg, X(v), B + 22, v.toFixed(2), {'text-anchor': 'middle', 'font-size': 13, fill: ink3, class: 'mono'});
      BLINK.svgText(svg, L - 10, Y(v) + 4, v.toFixed(2), {'text-anchor': 'end', 'font-size': 13, fill: ink3, class: 'mono'}); });
    BLINK.svgText(svg, (L + R) / 2, B + 46, "the model's probability", {'text-anchor': 'middle', 'font-size': 14, fill: ink3});
    BLINK.svgText(svg, L, T - 14, 'share that was right', {'font-size': 14, fill: ink3});
    const marks = rows.map(r => { const g = BLINK.svgEl('g', {opacity: 0}, svg);
      if (r.n > 1) BLINK.svgEl('line', {x1: X(r.mean_prob), x2: X(r.mean_prob), y1: Y(r.lower), y2: Y(r.upper), stroke: ink, 'stroke-width': 2}, g);
      BLINK.svgEl('circle', {cx: X(r.mean_prob), cy: Y(r.share_right), r: 7, fill: ink}, g);
      BLINK.svgText(g, X(r.mean_prob) + 12, Y(r.share_right) + 18, `n = ${r.n} · ${r.people} people`, {'font-size': 12, fill: ink3, class: 'mono'}); return g; });
    /* each trial is a dot: stacked in its group's column, right ones (blue) under wrong ones (pink) */
    rows.forEach((r, b) => { const nr = Math.round(r.share_right * r.n), per = 5, pitch = 7;
      for (let j = 0; j < r.n; j++) dots.push({x: 1110 + (j % 20) * 7 - 70, y: 90, sx: X(r.mean_prob) - 14 + (j % per) * pitch, sy: B - 6 - Math.floor(j / per) * pitch,
        px: X(r.mean_prob), py: Y(r.share_right), r: 2.8, a: 0, c: j < nr ? right : wrong, m: 0, b, j}); });
    gsap.set(h.q('.p2'), {opacity: 0});
    BLINK.rise(t, [h.q('.s-h'), h.q('.s-p'), h.q('.s-stamp')], .1);
    t.fromTo(h.q('.datacard'), {opacity: 0, y: 40}, {opacity: 1, y: 0, duration: 1}, .2);
    t.fromTo(diag, {opacity: 0}, {opacity: 1, duration: .6}, .7);
    t.to(dots, {a: 1, x: (i, d) => d.sx, y: (i, d) => d.sy, duration: 1, ease: 'power3.inOut', stagger: .008}, 1);
    /* beat 1: each column collapses into its point, with its interval */
    h.beat(t, t.duration());
    const at = t.duration();
    rows.forEach((r, b) => { const mine = dots.filter(d => d.b === b);
      t.to(mine, {x: (i, d) => d.px, y: (i, d) => d.py, a: 0, duration: .9, ease: 'power3.in', stagger: .004}, at + b * .25);
      t.to(marks[b], {opacity: 1, duration: .4}, at + b * .25 + .8); });
    BLINK.rise(t, h.q('.p2'), at + 1.6);
  },
  draw: drawDots
});

/* ============================== 17 · two questions fixed in advance ============================== */
BLINK.def('hypotheses', {
  halo: {v: .3, x: 68, y: 40},
  html: () => { const H1 = N.hypotheses.h1, H2 = N.hypotheses.h2; return `<h2 class="s-h">Two questions we fixed in advance</h2>
    <p class="s-p" style="top:276px"><b>H1:</b> personal cut-offs give fewer false alarms than population ones. <b>H2:</b> within each person, more eye closure goes with feeling sleepier.</p>
    <div class="h1n s-p" style="top:450px">H1 · Wilcoxon signed-rank, V = ${H1.statistic}, p = ${f2(H1.p)}. <b>${H1.n_zero} of ${H1.n_people} people had no false alarm either way</b>: six people cannot settle it.</div>
    <div class="h2n s-p" style="top:560px">H2 · repeated-measures r = <b>${f2(H2.r)}</b> (95% CI ${f2(H2.ci[0])}–${f2(H2.ci[1])}), ${H2.n_ratings} ratings, ${H2.n_people} people. Pooled, ignoring people: r = ${f2(H2.pooled_naive_r)}.</div>
    <div class="s-stamp" style="top:704px">${N.hypotheses.label}</div>
    <div class="datacard"></div><svg class="overlay" viewBox="0 0 1600 900"></svg>`; },
  build(t, h){
    const H1 = N.hypotheses.h1, H2 = N.hypotheses.h2, svg = h.q('svg.overlay');
    const ink = BLINK.cssVar(h, '--ink'), ink3 = BLINK.cssVar(h, '--ink-3'), rule = BLINK.cssVar(h, '--rule');
    /* H1: paired false alarms per Normal hour, population vs personal */
    const fmax = Math.max(1, ...H1.per_person.flatMap(p => [p.false_per_normal_hour_population, p.false_per_normal_hour_personal]));
    const aX = 760, bX = 960, T = 190, B = 560, Yf = v => B - v / fmax * (B - T);
    const g1 = BLINK.svgEl('g', {}, svg);
    BLINK.svgText(g1, 700, 160, 'H1 · false alarms per Normal hour', {'font-size': 15, fill: ink, 'font-weight': 600});
    [[aX, 'population'], [bX, 'personal']].forEach(([x, l]) => { BLINK.svgEl('line', {x1: x, x2: x, y1: T, y2: B, stroke: rule}, g1); BLINK.svgText(g1, x, B + 24, l, {'text-anchor': 'middle', 'font-size': 14, fill: ink3}); });
    [0, fmax].forEach(v => BLINK.svgText(g1, aX - 14, Yf(v) + 4, v.toFixed(0), {'text-anchor': 'end', 'font-size': 13, fill: ink3, class: 'mono'}));
    const pairs = H1.per_person.map((p, k) => { const g = BLINK.svgEl('g', {opacity: 0}, g1), dy = (k - 2.5) * 5;
      BLINK.svgEl('line', {x1: aX, y1: Yf(p.false_per_normal_hour_population) + dy, x2: bX, y2: Yf(p.false_per_normal_hour_personal) + dy, stroke: PEOPLE[k], 'stroke-width': 2}, g);
      [[aX, p.false_per_normal_hour_population], [bX, p.false_per_normal_hour_personal]].forEach(([x, v]) => BLINK.svgEl('circle', {cx: x, cy: Yf(v) + dy, r: 5.5, fill: PEOPLE[k]}, g));
      BLINK.svgText(g, bX + 14, Yf(p.false_per_normal_hour_personal) + dy + 4, p.participant_code, {'font-size': 11, fill: PEOPLE[k], class: 'mono'}); return g; });
    /* H2: KSS against eye closure; pooled grey first, then each person */
    const R2 = H2.ratings, L = 1120, R = 1480, T2 = 190, B2 = 560, emax = Math.max(...R2.map(r => r.eye_closure)) * 1.1;
    const Xk = s => L + (s - 1) / 8 * (R - L), Ye = v => B2 - v / emax * (B2 - T2);
    const g2 = BLINK.svgEl('g', {}, svg);
    BLINK.svgText(g2, L - 30, 160, 'H2 · sleepiness vs eye closure', {'font-size': 15, fill: ink, 'font-weight': 600});
    BLINK.svgEl('line', {x1: L, x2: R, y1: B2, y2: B2, stroke: rule}, g2);
    [1, 3, 5, 7, 9].forEach(s => BLINK.svgText(g2, Xk(s), B2 + 24, s, {'text-anchor': 'middle', 'font-size': 13, fill: ink3, class: 'mono'}));
    BLINK.svgText(g2, (L + R) / 2, B2 + 46, 'sleepiness rating (KSS)', {'text-anchor': 'middle', 'font-size': 13, fill: ink3});
    const codes = [...new Set(R2.map(r => r.participant_code))], ci = c => codes.indexOf(c);
    const plines = codes.map(c => { const pts = R2.filter(r => r.participant_code === c).sort((a, b) => a.score - b.score);
      return BLINK.svgEl('path', {d: pts.map((r, i) => `${i ? 'L' : 'M'}${Xk(r.score)},${Ye(r.eye_closure)}`).join(''), fill: 'none', stroke: PEOPLE[ci(c)], 'stroke-width': 2, opacity: 0}, g2); });
    gsap.set([g1, g2, h.q('.h1n'), h.q('.h2n')], {opacity: 0});
    BLINK.rise(t, [h.q('.s-h'), h.q('.s-p'), h.q('.s-stamp')], .1);
    t.fromTo(h.q('.datacard'), {opacity: 0, y: 40}, {opacity: 1, y: 0, duration: 1}, .2);
    t.to(g1, {opacity: 1, duration: .5}, .8);
    t.to(pairs, {opacity: 1, duration: .5, stagger: .15}, 1.1);
    BLINK.rise(t, h.q('.h1n'), 2.1);
    /* beat 1: the ratings rise from the strip as grey particles (pooled) */
    h.beat(t, t.duration());
    const at = t.duration(), rnd = BLINK.seeded(6), grey = '#9AA6B6';
    t.to(g2, {opacity: 1, duration: .5}, at);
    const sw = BLINK.swarm(h, t, {at: at + .2, dur: 1.6, span: .5, items: R2.map((r, i) => ({sx: 300 + rnd() * 1200, sy: 820, ex: Xk(r.score), ey: Ye(r.eye_closure), d: i / R2.length, r: 6, c: grey, lift: 120}))});
    /* beat 2: each person's own colour and own line: the within-person link */
    h.beat(t, t.duration());
    const at2 = t.duration();
    sw.then(t, {at: at2, dur: .9, span: .6, path: 'line', map: (it, i) => ({c2: PEOPLE[ci(R2[i].participant_code)]})});
    t.to(plines, {opacity: 1, duration: .5, stagger: .1}, at2 + .5);
    BLINK.rise(t, h.q('.h2n'), at2 + .9);
  }
});

/* ============================== 18 · your turn, Doctor ============================== */
BLINK.def('challenge', {
  halo: {v: .4, x: 68, y: 40},
  html: () => `<h2 class="s-h">Your turn, Doctor</h2>
    <p class="s-p" style="top:276px">Act out any behaviour. Blink guesses; we press what you really did. After each try R updates the score: an <b>exact interval</b> and a <b>Bayesian curve</b> that starts flat, with no head start from our own results.</p>
    <div class="s-formula" style="top:500px">Clopper–Pearson exact 95% interval<br>Beta(${N.challenge.prior_a}, ${N.challenge.prior_b}) prior → Beta(1 + right, 1 + wrong)</div>
    <div class="live-hint">Live: press <b>L</b> for Blink Lab. This slide is the replay.</div>
    <div class="s-stamp" style="top:704px">${N.challenge.label}</div>
    <div class="datacard"></div><svg class="overlay" viewBox="0 0 1600 900"></svg>
    <div class="score"><span class="mono xn">0 / 0</span><small class="cis">no tries yet</small></div>`,
  build(t, h){
    const C = N.challenge, tries = C.tries, svg = h.q('svg.overlay');
    const ink = BLINK.cssVar(h, '--ink'), ink3 = BLINK.cssVar(h, '--ink-3'), ear = BLINK.cssVar(h, '--ear'), pink = BLINK.cssVar(h, '--closed');
    const L = 1060, R = 1490, T = 160, B = 470, dmax = Math.max(...tries.flatMap(tr => tr.density.map(d => d.density))) * 1.05;
    const X = a => L + a * (R - L), Y = d => B - d / dmax * (B - T);
    BLINK.svgEl('line', {x1: L, x2: R, y1: B, y2: B, stroke: BLINK.cssVar(h, '--rule')}, svg);
    [0, .5, 1].forEach(v => BLINK.svgText(svg, X(v), B + 22, v.toFixed(1), {'text-anchor': 'middle', 'font-size': 13, fill: ink3, class: 'mono'}));
    BLINK.svgText(svg, (L + R) / 2, B + 44, 'accuracy', {'text-anchor': 'middle', 'font-size': 13, fill: ink3});
    const grid = tries[0].density.map(d => d.accuracy);
    const flat = grid.map(() => 1), shape = {k: 0, from: flat, to: flat};
    const area = BLINK.svgEl('path', {fill: ear, 'fill-opacity': .14}, svg), curve = BLINK.svgEl('path', {fill: 'none', stroke: ear, 'stroke-width': 3}, svg);
    const ci = BLINK.svgEl('line', {y1: B + 64, y2: B + 64, stroke: ink, 'stroke-width': 4, 'stroke-linecap': 'round', opacity: 0}, svg);
    const cr = BLINK.svgEl('line', {y1: B + 80, y2: B + 80, stroke: ear, 'stroke-width': 4, 'stroke-linecap': 'round', opacity: 0}, svg);
    const ciL = BLINK.svgText(svg, R, B + 60, 'exact', {'text-anchor': 'start', 'font-size': 12, fill: ink, class: 'mono', opacity: 0});
    const crL = BLINK.svgText(svg, R, B + 84, 'Bayes', {'text-anchor': 'start', 'font-size': 12, fill: ear, class: 'mono', opacity: 0});
    const paint = () => { const v = grid.map((a, i) => shape.from[i] + (shape.to[i] - shape.from[i]) * shape.k);
      const d = grid.map((a, i) => `${i ? 'L' : 'M'}${X(a).toFixed(1)},${Y(v[i]).toFixed(1)}`).join('');
      curve.setAttribute('d', d); area.setAttribute('d', d + `L${X(1)},${B}L${X(0)},${B}Z`); };
    paint();
    /* the tries list (left half of the card) */
    const rows = tries.map((tr, i) => { const g = BLINK.svgEl('g', {opacity: 0}, svg), y = 170 + i * 52;
      BLINK.svgText(g, 690, y, `${i + 1}`, {'font-size': 13, fill: ink3, class: 'mono'});
      BLINK.svgText(g, 716, y, tr.instructed, {'font-size': 16, fill: ink, 'font-weight': 600});
      BLINK.svgText(g, 716, y + 20, `Blink: ${tr.predicted}`, {'font-size': 14, fill: ink3});
      BLINK.svgEl('path', {d: tr.right ? `M990,${y - 6} l7,7 l13,-14` : `M990,${y - 13} l14,14 M1004,${y - 13} l-14,14`, fill: 'none', stroke: tr.right ? ear : pink, 'stroke-width': 3, 'stroke-linecap': 'round'}, g);
      return g; });
    BLINK.rise(t, [h.q('.s-h'), h.q('.s-p'), h.q('.s-formula'), h.q('.live-hint'), h.q('.s-stamp')], .1);
    t.fromTo(h.q('.datacard'), {opacity: 0, y: 40}, {opacity: 1, y: 0, duration: 1}, .2);
    BLINK.drawPath(t, curve, .8, .8);
    t.fromTo(h.q('.score'), {opacity: 0}, {opacity: 1, duration: .5}, 1);
    /* each press is one try: a particle drops into the curve, R's posterior and intervals update */
    tries.forEach((tr, i) => {
      h.beat(t, t.duration());
      const at = t.duration(), prev = i ? tries[i - 1].density.map(d => d.density) : flat, next = tr.density.map(d => d.density);
      t.to(rows[i], {opacity: 1, duration: .4}, at);
      BLINK.swarm(h, t, {at: at + .1, dur: .9, span: 1, items: [{sx: 1000, sy: 170 + i * 52 - 6, ex: X(tr.accuracy), ey: B - 4, r: 6, c: tr.right ? ear : pink, a: 1, a2: 0, lift: 80}]});
      t.fromTo(shape, {k: 0}, {k: 1, duration: .9, ease: 'power2.inOut', onStart(){ shape.from = prev; shape.to = next; }, onUpdate: paint}, at + .5);
      t.to(ci, {attr: {x1: X(tr.exact_ci[0]), x2: X(tr.exact_ci[1])}, opacity: 1, duration: .8, ease: 'power2.inOut'}, at + .6);
      t.to(cr, {attr: {x1: X(tr.credible[0]), x2: X(tr.credible[1])}, opacity: 1, duration: .8, ease: 'power2.inOut'}, at + .6);
      t.to([ciL, crL], {opacity: 1, duration: .3}, at + .6);
      t.set(h.q('.score .xn'), {textContent: `${tr.x} / ${tr.n}`}, at + .6);
      t.set(h.q('.score .cis'), {textContent: `exact 95% CI ${f2(tr.exact_ci[0])}–${f2(tr.exact_ci[1])} · Bayesian 95% ${f2(tr.credible[0])}–${f2(tr.credible[1])}`}, at + .6);
    });
  }
});

/* ============================== 19 · what we can and cannot claim ============================== */
BLINK.def('close', {
  halo: {v: 1, x: 72, y: 44},
  html: () => `<h2 class="s-h" style="width:560px">What we can and cannot claim</h2>
    <div class="claims"><div><b>We can show</b><span>the whole method, end to end, on simulated data</span><span>every rule estimated in R, versioned, applied by Python</span><span>intervals by person, a plan fixed in advance</span></div>
      <div><b>Not yet, or never</b><span>accuracy on real people: the study has not run</span><span>10–12 seated volunteers, acted behaviour</span><span>Blink is not a safety device</span></div></div>
    <div class="last">Every alert is a <em>statistical decision.</em><small>Thank you. Questions welcome.</small></div>`,
  build(t, h){
    BLINK.rise(t, h.q('.s-h'), .2);
    BLINK.rise(t, h.qa('.claims div'), 1, {stagger: .3});
    BLINK.rise(t, h.qa('.claims span'), 1.3, {stagger: .12});
    BLINK.rise(t, h.q('.last'), 5.4, {dur: 1.4});
  }
});
})();
