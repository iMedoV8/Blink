/* Act 1, Ahmed: the title and "23 seconds to learn your eyes" (CHOREOGRAPHY.md rows 1 and 4).
   Every number is R's (BLINK_NUMBERS.setup); the slide only draws and compares with R's cut-off. */
(() => {
'use strict';
const N = window.BLINK_NUMBERS, NS = 'http://www.w3.org/2000/svg';
const f3 = v => v.toFixed(3);
const svgEl = (tag, attrs = {}, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; };
const text = (parent, x, y, s, a = {}) => { const e = svgEl('text', {x, y, ...a}, parent); e.textContent = s; return e; };

/* ============================== 1 · title ============================== */
BLINK.def('title', {
  halo: {v: 1, x: 72, y: 44},
  html: () => `<div class="t-title"><h1>${[...'Blink'].map(c => `<span>${c}</span>`).join('')}</h1>
      <p>Every alert is a<br><em>statistical decision.</em></p></div>
    <div class="t-team">${[['Brain', 'Ahmed'], ['Eyes', 'Ammar'], ['Voice', 'Yasmine'], ['Trial', 'Omar']].map(([a, w]) => `<span><b>${a}</b>${w}</span>`).join('')}</div>`,
  build(t, h){
    t.fromTo(h.qa('h1 span'), {opacity: 0, y: 90, rotateX: -60, filter: 'blur(18px)'},
      {opacity: 1, y: 0, rotateX: 0, filter: 'blur(0px)', duration: 1.3, stagger: .07, ease: 'expo.out', clearProps: 'filter'}, 1.1);
    BLINK.rise(t, h.q('p'), 1.75, {dur: 1.1});
    BLINK.rise(t, h.qa('.t-team span'), 2.15, {stagger: .1});
  }
});

/* ============================== 4 · set-up: the number is born ============================== */
BLINK.def('setup', {
  halo: {v: .55, x: 68, y: 40},
  html: () => `<h2 class="s-h">23 seconds to learn your eyes</h2>
    <p class="s-p" style="top:276px">Look ahead, blink, then close your eyes for three seconds. R fits <b>two bell curves</b> to that one person's eye openness. Their cut-off is <b>where the curves cross</b>.</p>
    <div class="s-formula" style="top:560px">two-Gaussian mixture (mclust, model V)<br>cut-off c: w₁φ(c; μ₁, σ₁) = w₂φ(c; μ₂, σ₂)</div>
    <div class="s-stamp" style="top:704px">${N.setup.label}</div>
    <div class="datacard"></div><svg class="overlay" viewBox="0 0 1600 900"></svg>`,
  build(t, h){
    const S = N.setup, P = S.people[0], P2 = S.people[1], POP = S.population_cutoff;
    const svg = h.q('svg.overlay'), stage = h.S.stage, css = n => getComputedStyle(stage).getPropertyValue(n).trim();
    const L = 700, R = 1500, B = 452, T = 150, xmin = .05, xmax = .42, bw = .01, pitch = 11, r = 5;
    const X = v => L + (v - xmin) / (xmax - xmin) * (R - L);
    const nb = P.samples.length * bw;                            /* expected frames per bin = n · bw · density */
    const ink = css('--ink'), ink2 = css('--ink-2'), ink3 = css('--ink-3'), rule = css('--rule'), cC = css('--closed'), cO = css('--open');

    /* axis */
    const axis = svgEl('g', {}, svg);
    svgEl('line', {x1: L, x2: R, y1: B, y2: B, stroke: rule}, axis);
    [.1, .2, .3, .4].forEach(v => { svgEl('line', {x1: X(v), x2: X(v), y1: B, y2: B + 6, stroke: ink3}, axis);
      text(axis, X(v), B + 26, v.toFixed(1), {'text-anchor': 'middle', fill: ink3, 'font-size': 14, class: 'mono'}); });
    text(axis, (L + R) / 2, B + 50, 'eye openness (EAR)', {'text-anchor': 'middle', fill: ink3, 'font-size': 14});

    /* the frames: each set-up frame is one dot, stacked in its bin */
    const level = {}, dots = P.samples.map((v, i) => {
      const k = Math.floor(v / bw), j = level[k] = (level[k] ?? -1) + 1;
      const ex = X((k + .5) * bw), ey = B - pitch / 2 - j * pitch;
      /* the start: where this frame sits on the recording strip (its time, its value) */
      const sx = 266 + i / (P.samples.length - 1) * 1258, sy = 844 - (v - .06) / .34 * 70;
      const c = svgEl('circle', {cx: sx, cy: sy, r, fill: ink3, 'fill-opacity': .55}, svg);
      return {c, v, sx, sy, ex, ey};
    });
    const fly = d => ({u: 0, onUpdate(){ const u = this.targets()[0].u, cx = (d.sx + d.ex) / 2, cy = Math.min(d.sy, d.ey) - 170;
      const x = (1 - u) ** 2 * d.sx + 2 * (1 - u) * u * cx + u * u * d.ex, y = (1 - u) ** 2 * d.sy + 2 * (1 - u) * u * cy + u * u * d.ey;
      d.c.setAttribute('cx', x.toFixed(1)); d.c.setAttribute('cy', y.toFixed(1)); }});

    /* the two curves R fitted, on the same scale as the dots */
    const path = key => P.density.map((d, i) => `${i ? 'L' : 'M'}${X(d.ear).toFixed(1)},${(B - nb * d[key] * pitch).toFixed(1)}`).join('');
    const area = key => path(key) + `L${X(P.density.at(-1).ear)},${B}L${X(P.density[0].ear)},${B}Z`;
    const fills = [svgEl('path', {d: area('closed'), fill: cC, 'fill-opacity': .1}, svg), svgEl('path', {d: area('open'), fill: cO, 'fill-opacity': .1}, svg)];
    svg.insertBefore(fills[1], svg.firstChild); svg.insertBefore(fills[0], svg.firstChild);
    const curves = [svgEl('path', {d: path('closed'), fill: 'none', stroke: cC, 'stroke-width': 3, 'stroke-linecap': 'round'}, svg),
                    svgEl('path', {d: path('open'), fill: 'none', stroke: cO, 'stroke-width': 3, 'stroke-linecap': 'round'}, svg)];
    const peak = key => P.density.reduce((m, d) => d[key] > m[key] ? d : m, P.density[0]);
    const pc = peak('closed'), po = peak('open');
    const topC = Math.min(B - nb * pc.closed * pitch, ...dots.filter(d => d.v < P.cutoff).map(d => d.ey - r));
    const labC = text(svg, X(pc.ear), topC - 16, 'eyes closed', {'text-anchor': 'middle', fill: cC, 'font-size': 16, 'font-weight': 600});
    const labO = text(svg, X(po.ear) + 44, B - nb * po.open * pitch + 6, 'eyes open', {fill: cO, 'font-size': 16, 'font-weight': 600});

    /* the cut-offs: the population's (dashed) and this person's (the number token) */
    const pop = svgEl('g', {}, svg);
    svgEl('line', {x1: X(POP), x2: X(POP), y1: T + 40, y2: B, stroke: ink3, 'stroke-dasharray': '4 6', 'stroke-width': 1.5}, pop);
    text(pop, X(POP) - 10, T + 32, `population ${f3(POP)}`, {'text-anchor': 'end', fill: ink3, 'font-size': 14, class: 'mono'});
    const cutG = svgEl('g', {}, svg);
    svgEl('line', {x1: X(P.cutoff), x2: X(P.cutoff), y1: T - 18, y2: B, stroke: ink, 'stroke-width': 2}, cutG);
    const ring = svgEl('circle', {cx: X(P.cutoff), cy: B, r: 7, fill: 'none', stroke: ink, 'stroke-width': 1.5}, svg);
    const pillLabel = `your cut-off ${f3(P.cutoff)}`, pw = pillLabel.length * 9.2 + 30;
    const pillAt = svgEl('g', {transform: `translate(${X(P.cutoff) + 12},${T - 36})`}, svg), pill = svgEl('g', {}, pillAt);   /* GSAP moves the inner group only */
    svgEl('rect', {x: 0, y: 0, width: pw, height: 34, rx: 17, fill: '#fff', stroke: ink, 'stroke-width': 1.5}, pill);
    text(pill, pw / 2, 22, pillLabel, {'text-anchor': 'middle', fill: ink, class: 'pill'});

    /* the number line: the same rule, three different numbers */
    const ny = 612, line = svgEl('g', {}, svg);
    text(line, L, B + 92, 'Same rule, different people, different cut-offs', {fill: ink, 'font-size': 16, 'font-weight': 600});
    const base = svgEl('line', {x1: L, x2: R, y1: ny, y2: ny, stroke: rule}, line);
    const mark = (v, name, c, below, hollow) => { const g = svgEl('g', {}, line);
      svgEl('circle', {cx: X(v), cy: ny, r: hollow ? 5 : 7, fill: hollow ? '#fff' : c, stroke: c, 'stroke-width': 1.5}, g);
      text(g, hollow ? X(v) + 6 : X(v), below ? ny + 28 : ny - 16, `${name} ${f3(v)}`, {'text-anchor': hollow ? 'end' : 'middle', fill: c, 'font-size': 14, 'font-weight': 500, class: 'mono'});
      return g; };
    const mPop = mark(POP, 'population', ink3, true, true), mP2 = mark(P2.cutoff, P2.participant_code, ink2, false), mP1 = mark(P.cutoff, P.participant_code, ink, true);
    const token = svgEl('circle', {cx: X(P.cutoff), cy: T - 19, r: 7, fill: ink}, svg);

    /* ---------- the timeline ---------- */
    const hide = [...fills, ...curves, labC, labO, pop, cutG, ring, pill, line, token];
    gsap.set(hide, {opacity: 0}); gsap.set(axis, {opacity: 0});
    BLINK.rise(t, [h.q('.s-h'), h.q('.s-p')], .1);
    t.fromTo(h.q('.datacard'), {opacity: 0, y: 40, scale: .97}, {opacity: 1, y: 0, scale: 1, duration: 1.1, ease: 'expo.out'}, .25);
    t.to(axis, {opacity: 1, duration: .6}, .7);
    dots.forEach((d, i) => t.to({u: 0}, {...fly(d), u: 1, duration: 1.05, ease: 'power2.inOut'}, .9 + i * .014));
    t.to(dots.map(d => d.c), {attr: {'fill-opacity': .8}, duration: .4}, .9);
    BLINK.rise(t, [h.q('.s-formula'), h.q('.s-stamp')], 2.6);
    /* beat 1: the curves */
    h.beat(t, t.duration());
    curves.forEach((c, i) => { const len = c.getTotalLength(); t.set(c, {opacity: 1, strokeDasharray: len, strokeDashoffset: len}, '>-0.01');
      t.to(c, {strokeDashoffset: 0, duration: 1.2, ease: 'power2.inOut'}, i ? '<.15' : '>'); });
    t.to(fills, {opacity: 1, duration: .9}, '<.4');
    t.to([labC, labO], {opacity: 1, duration: .5, stagger: .1}, '<.3');
    /* beat 2: the cut-off drops where the curves cross; the frames take their side */
    h.beat(t, t.duration());
    const at2 = t.duration();
    t.fromTo(cutG, {opacity: 0, y: -60}, {opacity: 1, y: 0, duration: .9, ease: 'expo.out'}, at2);
    t.fromTo(ring, {opacity: 0, attr: {r: 30}}, {opacity: 1, attr: {r: 7}, duration: .8, ease: 'expo.out'}, at2 + .5);
    t.fromTo(pill, {opacity: 0, x: -20}, {opacity: 1, x: 0, duration: .8, ease: 'expo.out'}, at2 + .55);
    t.fromTo(token, {opacity: 0, attr: {r: 0}}, {opacity: 1, attr: {r: 7}, duration: .5}, at2 + .6);
    dots.forEach(d => t.to(d.c, {attr: {fill: d.v < P.cutoff ? cC : cO}, duration: .4}, at2 + .7 + Math.abs(d.ex - X(P.cutoff)) / 900));
    t.to(pop, {opacity: 1, duration: .7}, at2 + 1.3);
    /* beat 3: the token flies to the number line; the others join it */
    h.beat(t, t.duration());
    const at3 = t.duration();
    t.set(line, {opacity: 1}, at3);
    gsap.set([mPop, mP2, mP1], {opacity: 0});
    t.fromTo(line.querySelector('text'), {opacity: 0, y: 12}, {opacity: 1, y: 0, duration: .6}, at3);
    t.fromTo(base, {attr: {x2: L}}, {attr: {x2: R}, duration: .9, ease: 'power2.inOut'}, at3 + .1);
    t.to(token, {attr: {cy: ny}, duration: .9, ease: 'power3.inOut'}, at3 + .3);
    t.to(mP1, {opacity: 1, duration: .3}, at3 + 1.15);
    t.to(token, {opacity: 0, duration: .2}, at3 + 1.2);
    t.fromTo(mP2, {opacity: 0, y: -10}, {opacity: 1, y: 0, duration: .6}, at3 + 1.35);
    t.fromTo(mPop, {opacity: 0, y: 10}, {opacity: 1, y: 0, duration: .6}, at3 + 1.5);
  }
});

/* ============================== 2 · the problem: a guessed number shatters ============================== */
BLINK.def('problem', {
  halo: {v: .3, x: 70, y: 40},
  html: () => `<h2 class="s-h">Would you defend this warning?</h2>
    <p class="s-p" style="top:276px">Most webcam projects copy one cut-off from a blog post and call it a rule. A statistician asks: <b>where did it come from, for whom, and how sure are you?</b></p>
    <p class="s-p p2" style="top:500px"><b>In Blink, not one number is guessed.</b> Every rule is estimated in R, from data, for each person.</p>
    <div class="datacard"></div>
    <div class="band"><span class="pic"><svg viewBox="0 0 24 24"><path d="M3 12 Q12 19 21 12" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/><path d="M6 15.5l-1.6 2.2M12 17.2v2.6M18 15.5l1.6 2.2" stroke="#fff" stroke-width="2" stroke-linecap="round"/></svg></span><span><b>Drowsy</b><small>Warning · eyes closed</small></span></div>
    <div class="code"><span class="kw">if ear &lt;</span></div><div class="guess">0.25</div>
    <div class="cap">copied from a blog · the same for everyone · no interval</div>
    <div class="chips">${['Normal', 'Drowsy', 'Distracted', 'Using Phone', 'Eating', 'Drinking', 'Unknown'].map(s => `<span data-s="${s}">${s}</span>`).join('')}</div>`,
  build(t, h){
    const ink = BLINK.cssVar(h, '--ink'), ear = BLINK.cssVar(h, '--ear');
    BLINK.rise(t, [h.q('.s-h'), h.q('.s-p')], .1);
    t.fromTo(h.q('.datacard'), {opacity: 0, y: 40}, {opacity: 1, y: 0, duration: 1}, .2);
    t.fromTo(h.q('.band'), {opacity: 0, y: -30}, {opacity: 1, y: 0, duration: .8, ease: 'back.out(1.4)'}, .55);
    BLINK.rise(t, [h.q('.code'), h.q('.guess'), h.q('.cap')], .9, {stagger: .15});
    gsap.set([h.q('.p2'), ...h.qa('.chips span')], {opacity: 0});
    /* beat 1: the guess shatters into its own pixels, which fall into the recording strip */
    h.beat(t, t.duration());
    const at1 = t.duration(), rnd = BLINK.seeded(11);
    const pts = BLINK.textPoints('0.25', '700 150px Atkinson', 900, 412, 4);
    const items = pts.map(([x, y]) => ({sx: x, sy: y, ex: 270 + rnd() * 1250, ey: 790 + rnd() * 60, d: (x - 900) / 330 * .6 + rnd() * .4, r: 2.4, c: ink, c2: ear, a: 1, a2: .0}));
    t.to(h.q('.guess'), {opacity: 0, duration: .05}, at1);
    t.to(h.q('.cap'), {opacity: .35, duration: .4}, at1);
    const fall = BLINK.swarm(h, t, {at: at1, dur: 2.2, items, path: 'fall', span: .6});
    BLINK.rise(t, h.q('.p2'), at1 + 1.1);
    /* beat 2: the same particles rise from the data and become the six states and Unknown */
    h.beat(t, t.duration());
    const at2 = t.duration(), chips = h.qa('.chips span');
    /* fixed chip geometry (no measuring): width from the label, wrapping inside the card */
    let cx = 700, cy = 560;
    const boxes = chips.map(c => { const w = 32 + c.dataset.s.length * 9.2; if (cx + w > 1510) { cx = 700; cy += 52; }
      const b = {x: cx, y: cy, w, h: 38, col: BLINK.stateColor(h, c.dataset.s)}; Object.assign(c.style, {left: cx + 'px', top: cy + 'px', width: w + 'px'}); cx += w + 9; return b; });
    const per = Math.ceil(items.length / boxes.length);
    fall.then(t, {at: at2, dur: 2, path: 'arc', lift: 120, span: .55, map: (it, i) => {
      const b = boxes[Math.floor(i / per)] || boxes.at(-1), q = (i % per) / per, P = 2 * (b.w + b.h), s = q * P;
      const [ex, ey] = s < b.w ? [b.x + s, b.y] : s < b.w + b.h ? [b.x + b.w, b.y + s - b.w] : s < 2 * b.w + b.h ? [b.x + b.w - (s - b.w - b.h), b.y + b.h] : [b.x, b.y + b.h - (s - 2 * b.w - b.h)];
      return {ex, ey, d: (i % per) / per * .5 + Math.floor(i / per) / boxes.length * .5, c: ear, c2: b.col, a: .9, a2: .9, r: 2.4, r2: 1.6};
    }});
    chips.forEach((c, i) => t.fromTo(c, {opacity: 0, scale: .9}, {opacity: 1, scale: 1, duration: .6, ease: 'expo.out'}, at2 + 1.2 + i * .07));
  }
});

/* ============================== 3 · the boundary: Python measures, R decides ============================== */
BLINK.def('boundary', {
  halo: {v: .25, x: 75, y: 55},
  html: () => `<h2 class="s-h" style="width:900px">Python measures. R decides how to decide.</h2>
    <div class="zone py"><b>Python</b><small>Blink Live, every frame</small>
      ${['eye openness', 'mouth opening', 'head turn and nod', 'hands to mouth and ear', 'phone, cup, food'].map(s => `<div class="row">${s}</div>`).join('')}</div>
    <div class="divider"><span>the boundary · decision D-002</span></div>
    <div class="zone r"><b>R</b><small>blinkstats, from data</small>
      ${['personal cut-offs', 'the model\'s weights', 'event cut-offs', 'warning times'].map(s => `<div class="row">${s}</div>`).join('')}</div>
    <div class="pcard"><b>params_v1.json</b><small>every cut-off and weight</small></div>
    <p class="s-p stamp2" style="top:704px;width:1380px"><b>Not one hand-picked number in the app.</b> No file, or a broken one, and Blink shows UNCALIBRATED.</p>`,
  build(t, h){
    const cols = ['--ear', '--closed', '--distracted', '--normal', '--phone'].map(v => BLINK.cssVar(h, v)), rnd = BLINK.seeded(3);
    BLINK.rise(t, h.q('.s-h'), .1);
    BLINK.rise(t, [h.q('.zone.py'), h.q('.divider'), h.q('.zone.r')], .35, {stagger: .18});
    const rows = h.qa('.zone.py .row');
    gsap.set([h.q('.pcard'), h.q('.stamp2')], {opacity: 0});
    /* measurements stream across the boundary and condense into the params file */
    const items = [];
    rows.forEach((r, k) => { for (let i = 0; i < 64; i++) items.push({sx: 140 + rnd() * 260, sy: 364 + k * 50 + rnd() * 14, ex: 1105 + (rnd() - .5) * 260, ey: 633 + (rnd() - .5) * 64, d: rnd(), r: 2.6, c: cols[k], c2: BLINK.cssVar(h, '--ink'), a: .95, a2: .0, lift: 60 + rnd() * 120}); });
    BLINK.swarm(h, t, {at: 1, dur: 2.6, items, span: .45});
    t.fromTo(h.q('.pcard'), {opacity: 0, scale: .6, filter: 'blur(10px)'}, {opacity: 1, scale: 1, filter: 'blur(0px)', duration: 1, ease: 'expo.out', clearProps: 'filter'}, 2.9);
    /* beat 1: the file goes back across to Python; the stamp */
    h.beat(t, t.duration());
    const at = t.duration();
    t.to(h.q('.pcard'), {x: -785, y: 26, duration: 1.2, ease: 'power3.inOut'}, at);
    BLINK.rise(t, h.q('.stamp2'), at + .9);
  }
});

/* ============================== 6 · the params file: typed out, then deleted ============================== */
BLINK.def('params', {
  halo: {v: .35, x: 68, y: 42},
  html: () => {
    const C = N.params.content, round = v => typeof v === 'number' ? +v.toFixed(3) : v;
    const fmt = (v, d) => Array.isArray(v) ? (v.length > 3 ? `[… ${v.length} values]` : JSON.stringify(v.map(round)))
      : v && typeof v === 'object' ? (d ? `{… ${Object.keys(v).length} fields}` : null) : JSON.stringify(round(v));
    const lines = ['{'];
    for (const [k, v] of Object.entries(C)) {
      const f = fmt(v, 0);
      if (f != null) { lines.push(`  "${k}": ${f},`); continue; }
      lines.push(`  "${k}": {`); Object.entries(v).slice(0, 3).forEach(([k2, v2]) => lines.push(`    "${k2}": ${fmt(v2, 1)},`));
      if (Object.keys(v).length > 3) lines.push(`    …`); lines.push('  },');
    }
    lines.push('}');
    return `<h2 class="s-h">The params file</h2>
      <p class="s-p" style="top:276px">R writes one file, <b>params_v1.json</b>. Python reads it and applies it. Its version is saved with every session and every event.</p>
      <p class="s-p p2" style="top:470px"><b>Fail closed.</b> No file, or a broken one, and the app refuses to guess: it says so.</p>
      <div class="s-stamp" style="top:704px">${N.params.label}</div>
      <div class="datacard"></div><pre class="json">${(lines.length > 24 ? [...lines.slice(0, 23), '  …'] : lines).map(l => `<span>${l.replace(/&/g, '&amp;').replace(/</g, '&lt;')}</span>`).join('\n')}</pre>
      <div class="writer">written by <b>export_params()</b> in R</div>
      <div class="uncal"><span>UNCALIBRATED</span><small>no valid params file · no guessed numbers</small></div>`;
  },
  build(t, h){
    BLINK.rise(t, [h.q('.s-h'), h.q('.s-p')], .1);
    t.fromTo(h.q('.datacard'), {opacity: 0, y: 40}, {opacity: 1, y: 0, duration: 1}, .2);
    const spans = h.qa('pre.json span');
    t.fromTo(spans, {opacity: 0, x: -12}, {opacity: 1, x: 0, duration: .35, stagger: .06, ease: 'power2.out'}, .6);
    BLINK.rise(t, [h.q('.writer'), h.q('.s-stamp')], .6 + spans.length * .06);
    gsap.set([h.q('.p2'), h.q('.uncal')], {opacity: 0});
    /* beat 1: delete the file: its text falls apart into the strip */
    h.beat(t, t.duration());
    const at = t.duration(), pre = h.q('pre.json'), rnd = BLINK.seeded(5), ink = BLINK.cssVar(h, '--ink-2');
    const items = [];
    spans.forEach((s, i) => BLINK.textPoints(s.textContent, '400 15px "Roboto Mono"', 680, 160 + i * 19.5, 3)
      .forEach(([x, y]) => items.push({sx: x, sy: y, ex: 270 + rnd() * 1250, ey: 790 + rnd() * 60, d: i / spans.length * .7 + rnd() * .3, r: 1.3, c: ink, a: .9, a2: 0})));
    t.to([pre, h.q('.writer')], {opacity: 0, duration: .1}, at);
    BLINK.swarm(h, t, {at, dur: 2, items, path: 'fall', span: .55});
    t.fromTo(h.q('.uncal'), {opacity: 0, scale: .9}, {opacity: 1, scale: 1, duration: .9, ease: 'expo.out'}, at + 1.3);
    BLINK.rise(t, h.q('.p2'), at + 1.5);
  }
});


/* ============================== 5 · one model, six probabilities ============================== */
const STATES = ['Normal', 'Drowsy', 'Distracted', 'Using Phone', 'Eating', 'Drinking'];
BLINK.def('model', {
  halo: {v: .4, x: 69, y: 38},
  html: () => `<h2 class="s-h">One model, six probabilities</h2>
    <p class="s-p" style="top:276px">Every second becomes eleven numbers. <b>One multinomial logistic model</b>, fitted in R, turns them into a probability for each state. Each dot is one simulated second, placed by its first three principal components.</p>
    <div class="legend">${STATES.map(s => `<span><i data-s="${s}"></i>${s}</span>`).join('')}</div>
    <div class="s-formula" style="top:600px">P(state k | x) = exp(βₖ·x) / Σⱼ exp(βⱼ·x)<br>nnet::multinom, eleven features</div>
    <div class="s-stamp" style="top:704px">${N.model.label}</div>
    <div class="ex"><b>One second, scored.</b> True state: Normal. The model: <em>Using Phone ${Math.round(N.model.example.probabilities['Using Phone'] * 100)} %</em>: a phone was in view. Slide 16 checks how often the model is this sure and still wrong.</div>
    <svg class="overlay" viewBox="0 0 1600 900"></svg>`,
  init(h){ h.qa('.legend i').forEach(i => i.style.background = BLINK.stateColor(h, i.dataset.s)); },
  build(t, h){
    BLINK_CLOUD.dim = 0;
    BLINK.rise(t, [h.q('.s-h'), h.q('.s-p')], .1);
    BLINK.rise(t, h.qa('.legend span'), 1.4, {stagger: .06});
    BLINK.rise(t, [h.q('.s-formula'), h.q('.s-stamp')], 2);
    gsap.set(h.q('.ex'), {opacity: 0});
    /* beat 1: 100 particles = 100 %, poured into the six states in proportion to R's probabilities */
    h.beat(t, t.duration());
    const at = t.duration(), svg = h.q('svg.overlay'), P = N.model.example.probabilities;
    t.to(BLINK_CLOUD, {dim: 1, duration: .8}, at);
    const raw = STATES.map(s => P[s] * 100), cnt = raw.map(Math.floor);       /* largest remainder: whole dots that add to 100 */
    raw.map((v, i) => [v - cnt[i], i]).sort((a, b) => b[0] - a[0]).slice(0, 100 - cnt.reduce((a, b) => a + b, 0)).forEach(([, i]) => cnt[i]++);
    const x0 = 700, gap = 133, base = 680, pitch = 11.5, per = 5, items = [], rnd = BLINK.seeded(9);
    STATES.forEach((s, k) => {
      const c = BLINK.stateColor(h, s), cx = x0 + k * gap;
      for (let j = 0; j < cnt[k]; j++) items.push({sx: 1100 + (rnd() - .5) * 60, sy: 358 + (rnd() - .5) * 60, ex: cx + (j % per) * pitch, ey: base - Math.floor(j / per) * pitch,
        d: (k * 20 + j) / 120, r: 4.4, c: BLINK.cssVar(h, '--ink-3'), c2: c, lift: 80 + rnd() * 80});
      BLINK.svgText(svg, cx + 2 * pitch, base + 30, s, {'text-anchor': 'middle', 'font-size': 14, fill: BLINK.cssVar(h, '--ink-2'), class: 'lbl'});
      BLINK.svgText(svg, cx + 2 * pitch, base - Math.max(1, Math.ceil(cnt[k] / per)) * pitch - 6, `${(P[s] * 100).toFixed(P[s] < .001 ? 2 : 1)} %`,
        {'text-anchor': 'middle', 'font-size': 14, fill: c, class: 'mono pct', 'font-weight': 600});
    });
    BLINK.svgEl('line', {x1: x0 - 10, x2: x0 + 5 * gap + 60, y1: base + 8, y2: base + 8, stroke: BLINK.cssVar(h, '--rule')}, svg);
    gsap.set(svg.children, {opacity: 0});
    t.to(svg.querySelectorAll('.lbl, line'), {opacity: 1, duration: .5}, at + .3);
    BLINK.swarm(h, t, {at: at + .4, dur: 2.4, items, span: .45});
    t.to(svg.querySelectorAll('.pct'), {opacity: 1, duration: .5, stagger: .08}, at + 2.2);
    BLINK.rise(t, h.q('.ex'), at + 2.4);
  },
  leave(){ BLINK_CLOUD.dim = 0; }
});

})();
