/* Part 2, Yasmine: what Blink sees. Slides 7 to 10 (CHOREOGRAPHY.md). Numbers from BLINK_NUMBERS; the face is the
   canonical mesh. Nothing here computes a statistic. */
(() => {
'use strict';
const N = window.BLINK_NUMBERS, F = window.BLINK_FACE;
const f2 = v => v.toFixed(2), f3 = v => v.toFixed(3);
const deg = v => `${v < 0 ? '−' : ''}${Math.abs(v).toFixed(1)}°`;

/* ============================== 7 · from pixels to points ============================== */
BLINK.def('pixels', {
  halo: {v: .8, x: 63, y: 46},
  html: () => `${BLINK.hd('Points, not pictures', 'A free library, MediaPipe, finds <b>468 points</b> on the face. The picture is thrown away.')}
    <div class="kept"><small>kept from each frame</small>${['eyes', 'mouth', 'head', 'hands', 'objects'].map(s => `<span>${s}</span>`).join('')}</div>
    <div class="novideo"><b>No video is stored.</b> Not one frame.<small>Volunteers are codes: P01, P02… Never names.</small></div>
    <div class="frame"><span>camera frame</span></div>`,
  build(t, h){
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    t.fromTo(h.q('.frame'), {opacity: 0, scale: 1.04}, {opacity: 1, scale: 1, duration: .8, ease: 'expo.out'}, .2);
    /* the grid of "pixels" flies into the face (the 3-D scene); the frame burns away behind it */
    t.to(h.q('.frame'), {clipPath: 'inset(0% 0% 100% 0%)', opacity: .4, duration: 1.6, ease: 'power2.inOut'}, 1.3);
    BLINK.rise(t, [h.q('.kept small'), ...h.qa('.kept span')], 2.8, {stagger: .08});
    gsap.set(h.q('.novideo'), {opacity: 0});
    h.beat(t, t.duration());
    BLINK.rise(t, h.q('.novideo'), t.duration());
  }
});

/* ============================== 8 · how open is an eye? ============================== */
BLINK.def('ear', {
  halo: {v: .3, x: 30, y: 45},
  html: () => { const C = N.setup.people[0].components, o = C.find(c => c.state === 'open').mean, c = C.find(c => c.state === 'closed').mean;
    return `${BLINK.hd('One number says how open your eye is', 'Eye height over eye width: sitting closer or farther does not change it.', 'eye aspect ratio, EAR')}
    <div class="readout2"><span class="k">EAR now</span><span class="v mono">${f2(o)}</span><small>${N.setup.people[0].participant_code}'s set-up: open ${f2(o)}, closed ${f2(c)}</small></div>
    <div class="s-formula" style="left:780px;top:478px">EAR = (‖p₂ − p₆‖ + ‖p₃ − p₅‖) / (2 ‖p₁ − p₄‖)<br>Soukupová &amp; Čech, 2016</div>
    <svg class="overlay" viewBox="0 0 1600 900"></svg>`; },
  build(t, h){
    const svg = h.q('svg.overlay'), ink = BLINK.cssVar(h, '--ink'), ink2 = BLINK.cssVar(h, '--ink-2'), ink3 = BLINK.cssVar(h, '--ink-3'), ear = BLINK.cssVar(h, '--ear'), closed = BLINK.cssVar(h, '--closed');
    const comps = N.setup.people[0].components, open = comps.find(c => c.state === 'open').mean, shut = comps.find(c => c.state === 'closed').mean;
    /* the eye, drawn from the canonical mesh's six EAR points and lid contours, scaled up */
    const idx = F.ear_right, P = i => F.points[i], cx = (P(33)[0] + P(133)[0]) / 2, cy = (P(33)[1] + P(133)[1]) / 2, k = 165;
    const X = i => 420 + (P(i)[0] - cx) * k, Y = i => 395 - (P(i)[1] - cy) * k;
    const st = {b: 0};
    const upper = [33, ...F.upper_right, 133], lower = [33, ...F.lower_right, 133];
    const pairOf = i => { const u = F.upper_right.indexOf(i); return u >= 0 ? F.lower_right[u] : null; };
    const yAt = i => { const l = pairOf(i); return l == null ? Y(i) : Y(i) + (Y(l) - Y(i)) * st.b * .92; };
    const lidU = BLINK.svgEl('path', {fill: 'none', stroke: ink, 'stroke-width': 3, 'stroke-linecap': 'round'}, svg);
    const lidL = BLINK.svgEl('path', {d: lower.map((i, j) => `${j ? 'L' : 'M'}${X(i)},${Y(i)}`).join(''), fill: 'none', stroke: ink, 'stroke-width': 3}, svg);
    const v1 = BLINK.svgEl('line', {stroke: ear, 'stroke-width': 4}, svg), v2 = BLINK.svgEl('line', {stroke: ear, 'stroke-width': 4}, svg);
    const hz = BLINK.svgEl('line', {x1: X(idx[0]), x2: X(idx[3]), y1: Y(idx[0]), y2: Y(idx[3]), stroke: ink3, 'stroke-width': 2.5, 'stroke-dasharray': '7 7'}, svg);
    const mx = (X(idx[1]) + X(idx[2])) / 2, my = (Y(idx[0]) + Y(idx[3])) / 2;
    const lab = [BLINK.svgText(svg, mx, my - 14, 'heights', {'text-anchor': 'middle', 'font-size': 18, fill: ear, 'font-weight': 700}),
                 BLINK.svgText(svg, mx, my + 26, 'width', {'text-anchor': 'middle', 'font-size': 18, fill: ink2, 'font-weight': 700})];
    const dots = idx.map((i, j) => { const c = BLINK.svgEl('circle', {r: 8, fill: '#fff', stroke: ear, 'stroke-width': 3}, svg);
      const l = BLINK.svgText(svg, 0, 0, `p${j + 1}`, {'font-size': 18, fill: ink2, class: 'mono', 'text-anchor': 'middle'}); return {i, c, l, lo: j === 4 || j === 5, side: j === 0 ? -1 : j === 3 ? 1 : 0}; });
    const draw = () => {
      lidU.setAttribute('d', upper.map((i, j) => `${j ? 'L' : 'M'}${X(i)},${yAt(i)}`).join(''));
      const p2 = [X(idx[1]), yAt(idx[1])], p3 = [X(idx[2]), yAt(idx[2])];
      v1.setAttribute('x1', p2[0]); v1.setAttribute('y1', p2[1]); v1.setAttribute('x2', X(idx[5])); v1.setAttribute('y2', Y(idx[5]));
      v2.setAttribute('x1', p3[0]); v2.setAttribute('y1', p3[1]); v2.setAttribute('x2', X(idx[4])); v2.setAttribute('y2', Y(idx[4]));
      dots.forEach(d => { const x = X(d.i), y = yAt(d.i); d.c.setAttribute('cx', x); d.c.setAttribute('cy', y);
        d.l.setAttribute('x', x + d.side * 34); d.l.setAttribute('y', d.side ? y + 6 : d.lo ? y + 34 : y - 20); });
      h.q('.readout2 .v').textContent = f2(open + (shut - open) * st.b);
    };
    draw();
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    BLINK.drawPath(t, lidU, .6, 1); BLINK.drawPath(t, lidL, .7, 1);
    t.fromTo(dots.map(d => d.c), {attr: {r: 0}}, {attr: {r: 8}, duration: .6, stagger: .08, ease: 'back.out(2)'}, 1.2);
    t.fromTo([...dots.map(d => d.l), v1, v2, hz, ...lab], {opacity: 0}, {opacity: 1, duration: .5, stagger: .04}, 1.6);
    BLINK.rise(t, [h.q('.readout2'), h.q('.s-formula')], 1.8);
    t.to(st, {b: 1, duration: .9, ease: 'power2.inOut', onUpdate: draw}, 2.8).to(st, {b: 0, duration: .9, ease: 'power2.inOut', onUpdate: draw}, 4.1);
    /* beat 1: the real 20-second trace, drawn by a comet of particles; below the cut-off they turn pink */
    h.beat(t, t.duration());
    const at = t.duration(), tr = N.ear.trace, cut = N.ear.cutoff, L = 112, R = 1540, T = 556, B = 676;
    const Xt = s => L + s / 20 * (R - L), Yt = v => B - v / .42 * (B - T);
    const g = BLINK.svgEl('g', {}, svg);
    BLINK.svgEl('line', {x1: L, x2: R, y1: B, y2: B, stroke: BLINK.cssVar(h, '--rule')}, g);
    [5, 10, 15, 20].forEach(s => BLINK.svgText(g, Xt(s), B + 24, `${s} s`, {'text-anchor': s === 20 ? 'end' : 'middle', 'font-size': 17, fill: ink3, class: 'mono'}));
    BLINK.svgEl('line', {x1: L, x2: R, y1: Yt(cut), y2: Yt(cut), stroke: closed, 'stroke-dasharray': '6 6', 'stroke-width': 1.5}, g);
    BLINK.svgText(g, R, Yt(cut) + 26, `${N.ear.participant_code}'s cut-off ${f3(cut)}`, {'text-anchor': 'end', 'font-size': 18, fill: closed, class: 'mono', 'font-weight': 600});
    BLINK.svgText(g, L, T - 14, '20 seconds of one set-up: blinks, then three seconds closed', {'font-size': 18, fill: ink2});
    const line = BLINK.svgEl('path', {d: tr.map((p, i) => `${i ? 'L' : 'M'}${Xt(p.time_s).toFixed(1)},${Yt(p.ear).toFixed(1)}`).join(''), fill: 'none', stroke: ear, 'stroke-width': 1.8, opacity: .55}, g);
    gsap.set(g, {opacity: 0});
    t.to(g, {opacity: 1, duration: .4}, at);
    BLINK.drawPath(t, line, at + .2, 3.2, 'none');
    BLINK.swarm(h, t, {at: at + .2, dur: 3.4, span: .08, ease: 'out', path: 'line', glow: true,
      items: tr.map((p, i) => ({sx: Xt(p.time_s), sy: Yt(p.ear) - 34, ex: Xt(p.time_s), ey: Yt(p.ear), d: i / tr.length, r: 3.2, c: ear, c2: p.ear < cut ? closed : ear, a: 0, a2: 1}))});
  }
});

/* ============================== 9 · head, hands, objects: measured against your own normal ============================== */
BLINK.def('head', {
  halo: {v: .7, x: 74, y: 44},
  html: () => { const v = N.model.example.values;
    return `${BLINK.hd('Judged against your own normal', 'The same head turn can be normal for one person and a warning for another.')}
    <div class="feat f1"><svg viewBox="0 0 64 64"><circle cx="18" cy="32" r="12" fill="none" stroke="currentColor" stroke-width="3"/><circle cx="50" cy="20" r="7" fill="currentColor"/><path d="M30 29 L44 22" stroke="currentColor" stroke-width="2.5" stroke-dasharray="3 3"/></svg>
      <span><b>hand to ear</b>${f2(v.hand_ear_min)} eye-widths</span></div>
    <div class="feat f2"><svg viewBox="0 0 64 64"><rect x="20" y="8" width="24" height="44" rx="5" fill="none" stroke="currentColor" stroke-width="3"/><rect x="8" y="2" width="48" height="58" rx="3" fill="none" stroke="currentColor" stroke-width="2" stroke-dasharray="5 4"/></svg>
      <span><b>phone in view</b>detector ${f2(v.phone_score)}</span></div>
    <svg class="overlay" viewBox="0 0 1600 900"></svg>`; },
  build(t, h){
    const Hd = N.head, svg = h.q('svg.overlay'), c = n => BLINK.cssVar(h, n);
    const ink = c('--ink'), ink2 = c('--ink-2'), ink3 = c('--ink-3'), rule = c('--rule'), ear = c('--ear'), warn = c('--distracted'), amber = c('--amber');
    const zf = Hd.flag_z, pick = [...Hd.people].sort((a, b) => Math.abs(a.z) - Math.abs(b.z));
    const rowsP = [pick[0], pick.at(-1)];                                  /* the calmest and the most flagged for the same angle */
    const L = 112, R = 640, X = d => L + (d + 30) / 50 * (R - L), y0 = 452, gap = 92;
    const g = BLINK.svgEl('g', {}, svg);
    BLINK.svgText(g, L, 368, `The same head turn, ${deg(Hd.angle)}, for two people`, {'font-size': 20, 'font-weight': 700, fill: ink});
    const rows = rowsP.map((p, i) => { const y = y0 + i * gap, r = BLINK.svgEl('g', {}, g), lo = p.yaw_mu - zf * p.yaw_sd, hi = p.yaw_mu + zf * p.yaw_sd, out = Math.abs(p.z) > zf;
      BLINK.svgText(r, L, y - 22, `${p.participant_code}`, {'font-size': 20, 'font-weight': 700, fill: ink});
      BLINK.svgText(r, L + 52, y - 22, `own normal ${deg(p.yaw_mu)} ± ${p.yaw_sd.toFixed(1)}°`, {'font-size': 18, fill: ink2});
      BLINK.svgEl('line', {x1: L, x2: R, y1: y, y2: y, stroke: rule, 'stroke-width': 1.5}, r);
      const band = BLINK.svgEl('rect', {x: X(Math.max(-30, lo)), y: y - 12, width: X(Math.min(20, hi)) - X(Math.max(-30, lo)), height: 24, rx: 6, fill: ear, 'fill-opacity': .16}, r);
      BLINK.svgEl('line', {x1: X(p.yaw_mu), x2: X(p.yaw_mu), y1: y - 12, y2: y + 12, stroke: ear, 'stroke-width': 2.5}, r);
      const verdict = BLINK.svgText(r, R + 26, y + 7, `z = ${p.z < 0 ? '−' : ''}${Math.abs(p.z).toFixed(1)} · ${out ? 'Distracted' : 'normal'}`, {'font-size': 20, 'font-weight': 700, fill: out ? amber : ink});
      return {r, band, verdict}; });
    const yB = y0 + gap + 40;
    [-30, -20, -10, 0, 10, 20].forEach(d => BLINK.svgText(g, X(d), yB, `${d}°`, {'text-anchor': 'middle', 'font-size': 17, fill: ink3, class: 'mono'}));
    const turn = BLINK.svgEl('g', {}, g);
    BLINK.svgEl('line', {x1: X(Hd.angle), x2: X(Hd.angle), y1: y0 - 6, y2: y0 + gap + 18, stroke: warn, 'stroke-width': 3}, turn);
    gsap.set([...g.children, turn, ...rows.map(r => r.verdict), h.q('.f1'), h.q('.f2')], {opacity: 0});
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    t.to(g.children, {opacity: 1, duration: .5, stagger: .1}, .8);
    rows.forEach(r => t.set(r.verdict, {opacity: 0}, .8));
    /* beat 1: the head turns to the same angle; the line crosses both rows; two verdicts */
    h.beat(t, t.duration());
    const at = t.duration(), head = BLINK_HEAD;
    head.yaw = 0;
    t.to(head, {yaw: -Hd.angle * Math.PI / 180, duration: 1.4, ease: 'sine.inOut'}, at);
    t.fromTo(turn, {opacity: 0, x: X(0) - X(Hd.angle)}, {opacity: 1, x: 0, duration: 1.4, ease: 'sine.inOut'}, at);
    rows.forEach((r, i) => t.fromTo(r.verdict, {opacity: 0, x: -12}, {opacity: 1, x: 0, duration: .6, ease: 'expo.out'}, at + 1.3 + i * .3));
    /* beat 2: hands and objects, the same idea in distances and detector scores */
    h.beat(t, t.duration());
    BLINK.rise(t, [h.q('.f1'), h.q('.f2')], t.duration(), {stagger: .15});
  },
  leave(){ BLINK_HEAD.yaw = 0; }
});

/* ============================== 10 · ten frames become one row ============================== */
BLINK.def('window', {
  halo: {v: .25, x: 72, y: 45},
  html: () => `${BLINK.hd('Ten frames become one row of numbers', 'Each second, the frames are summarised into the model\'s eleven inputs. We never test on frames.')}
    <div class="films">${[...Array(10)].map((_, i) => `<i style="left:${i * 44}px"><b>${i + 1}</b></i>`).join('')}<span>about 10 frames in one second</span></div>
    <div class="rows"><span class="cap2">one second, eleven numbers</span>${N.model.features.map(f => `<div class="r"><span>${f.label}</span><i class="mono">${(+N.model.example.values[f.name]).toFixed(2)}</i></div>`).join('')}</div>
    <div class="ladder">${[['frame', '≈ 10 a second'], ['second', 'one row of 11'], ['trial', `${N.lopo.per_person[0].n_trials} per person`], ['person', 'the unit we test on']].map(([a, b], i) => `<div style="left:${i * 170}px"><b>${a}</b><small>${b}</small></div>`).join('')}</div>`,
  build(t, h){
    const ink3 = BLINK.cssVar(h, '--ink-3'), ear = BLINK.cssVar(h, '--ear'), ink = BLINK.cssVar(h, '--ink'), rnd = BLINK.seeded(4);
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    const films = h.qa('.films i'), rows = h.qa('.rows .r');
    t.fromTo(films, {opacity: 0, x: -30}, {opacity: 1, x: 0, duration: .5, stagger: .06, ease: 'expo.out'}, .5);
    BLINK.rise(t, h.q('.films span'), 1.1);
    gsap.set([...rows, h.q('.cap2'), ...h.qa('.ladder div')], {opacity: 0});
    /* each frame bursts into eleven particles, one per feature row */
    const burst = [];
    films.forEach((f, i) => rows.forEach((r, k) => burst.push({sx: 134 + i * 44, sy: 400 + (rnd() - .5) * 90, ex: 1520 - i * 6, ey: 340 + k * 33, d: (i + k) / 22, r: 2.8, c: ear, c2: ink, a: 1, a2: 0, lift: 40 + rnd() * 90})));
    BLINK.swarm(h, t, {at: 1.6, dur: 2.2, items: burst, span: .6});
    t.to(films, {opacity: .35, duration: .6}, 1.8);
    BLINK.rise(t, h.q('.cap2'), 2.2);
    t.to(rows, {opacity: 1, duration: .45, stagger: .06}, 2.4);
    /* beat 1: frames → seconds → trials → people: particles merge rung by rung */
    h.beat(t, t.duration());
    const at = t.duration(), rungs = h.qa('.ladder div'), TX = [150, 320, 490, 660].map(x => x + 26), TY = 616;
    t.to(rungs, {opacity: 1, duration: .5, stagger: .4}, at + .2);
    const merge = [];
    for (let i = 0; i < 40; i++) merge.push({sx: TX[0] + (i % 8) * 8 - 28, sy: TY - Math.floor(i / 8) * 8 + 16, ex: TX[1] + (i % 4) * 12 - 18, ey: TY - Math.floor(i / 10) * 12 + 18, d: i / 40, r: 3, r2: 4.5, c: ink3, c2: ear});
    const m1 = BLINK.swarm(h, t, {at: at + .5, dur: 1.4, items: merge, span: .5, lift: 40, showStart: true});
    m1.then(t, {at: at + 2, dur: 1.2, span: .5, lift: 40, map: (it, i) => ({ex: TX[2] + (i % 2) * 16 - 8, ey: TY - Math.floor(i / 20) * 16 + 8, r2: 7, c2: ear})})
      .then(t, {at: at + 3.3, dur: 1.2, span: .5, lift: 40, map: () => ({ex: TX[3], ey: TY, r2: 14, c2: ink})});
  }
});
})();
