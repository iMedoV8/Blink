/* Part 3, Ammar: when Blink warns. Slides 11 to 13 (CHOREOGRAPHY.md). Every number is R's (BLINK_NUMBERS);
   the slides only apply R's cut-offs to draw where crossings are. */
(() => {
'use strict';
const N = window.BLINK_NUMBERS, F = window.BLINK_FACE;
const f2 = v => v.toFixed(2);

/* ============================== 11 · two cut-offs, no flicker ============================== */
BLINK.def('cutoffs', {
  halo: {v: .2, x: 60, y: 40},
  html: () => { const C = N.cutoffs; return `${BLINK.hd('Two cut-offs stop the alarm flickering',
      `Like a thermostat: on above <b>${C.enter_prob}</b>, off only below <b>${C.exit_prob}</b>.`, 'hysteresis')}
    <div class="lane l1"><b>one cut-off</b><small>alarm at every crossing of ${C.enter_prob}</small></div>
    <div class="lane l2"><b>two cut-offs</b><small>open ${C.enter_prob}, close ${C.exit_prob}</small></div>
    <div class="count c1"><span class="n">0</span> alarms</div>
    <div class="count c2"><span class="n">0</span> events</div>
    <svg class="overlay" viewBox="0 0 1600 900"></svg>`; },
  build(t, h){
    const C = N.cutoffs, svg = h.q('svg.overlay'), tr = C.trace.filter(p => p.p_drowsy != null), c = n => BLINK.cssVar(h, n);
    const ink = c('--ink'), ink2 = c('--ink-2'), ink3 = c('--ink-3'), rule = c('--rule'), ear = c('--ear'), dr = c('--drowsy'), amber = c('--amber'), warn = c('--distracted');
    const L = 380, R = 1370, T = 300, B = 480, tmax = C.trace.at(-1).t_ms, Y1 = 566, Y2 = 642;
    const X = ms => L + ms / tmax * (R - L), Y = p => B - p * (B - T);
    BLINK.svgEl('line', {x1: L, x2: R, y1: B, y2: B, stroke: rule}, svg);
    [0, .5, 1].forEach(p => BLINK.svgText(svg, L - 12, Y(p) + 6, p.toFixed(1), {'text-anchor': 'end', 'font-size': 17, fill: ink3, class: 'mono'}));
    BLINK.svgText(svg, 112, T + 10, 'probability', {'font-size': 18, fill: ink2, 'font-weight': 600});
    BLINK.svgText(svg, 112, T + 34, 'of Drowsy,', {'font-size': 18, fill: ink2});
    BLINK.svgText(svg, 112, T + 58, 'second by second', {'font-size': 18, fill: ink2});
    [0, 20, 40, 60].forEach(s => BLINK.svgText(svg, X(s * 1000), 690, `${s} s`, {'text-anchor': s ? 'middle' : 'start', 'font-size': 17, fill: ink3, class: 'mono'}));
    [Y1, Y2].forEach(y => BLINK.svgEl('line', {x1: L, x2: R, y1: y, y2: y, stroke: rule}, svg));
    const bands = C.events.map(e => BLINK.svgEl('rect', {x: X(e.start_t_ms), y: T, width: X(e.end_t_ms) - X(e.start_t_ms), height: B - T, fill: dr, 'fill-opacity': .18, rx: 4}, svg));
    const bars = C.events.map(e => BLINK.svgEl('rect', {x: X(e.start_t_ms), y: Y2 - 13, width: Math.max(8, X(e.end_t_ms) - X(e.start_t_ms)), height: 26, fill: dr, rx: 6}, svg));
    const enter = BLINK.svgEl('line', {x1: L, x2: R, y1: Y(C.enter_prob), y2: Y(C.enter_prob), stroke: ink, 'stroke-width': 2}, svg);
    const exit = BLINK.svgEl('line', {x1: L, x2: R, y1: Y(C.exit_prob), y2: Y(C.exit_prob), stroke: ink, 'stroke-width': 2, 'stroke-dasharray': '7 7'}, svg);
    const lE = BLINK.svgText(svg, R + 12, Y(C.enter_prob) + 6, `open ${C.enter_prob}`, {'font-size': 18, fill: ink, class: 'mono', 'font-weight': 600});
    const lX = BLINK.svgText(svg, R + 12, Y(C.exit_prob) + 6, `close ${C.exit_prob}`, {'font-size': 18, fill: ink, class: 'mono', 'font-weight': 600});
    const line = BLINK.svgEl('path', {d: tr.map((p, i) => `${i ? 'L' : 'M'}${X(p.t_ms).toFixed(1)},${Y(p.p_drowsy).toFixed(1)}`).join(''), fill: 'none', stroke: ear, 'stroke-width': 2.2}, svg);
    /* where the one line is crossed upward: drawing R's cut-off onto R's trace */
    const cross = tr.filter((p, i) => i && tr[i - 1].p_drowsy < C.enter_prob && p.p_drowsy >= C.enter_prob);
    const ticks = cross.map(p => BLINK.svgEl('path', {d: `M${X(p.t_ms)},${Y1 - 16} l0,32`, stroke: amber, 'stroke-width': 4, 'stroke-linecap': 'round'}, svg));
    gsap.set([...bands, ...bars, exit, lX, ...ticks, h.q('.l2'), h.q('.c2')], {opacity: 0});
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    BLINK.rise(t, [h.q('.l1'), h.q('.c1')], .7, {stagger: .1});
    /* the trace draws; every upward crossing sparks once and leaves an alarm tick in lane 1 */
    const T0 = 1, dur = 4.2, rnd = BLINK.seeded(17), sparks = [];
    BLINK.drawPath(t, line, T0, dur, 'none');
    cross.forEach((p, k) => { const u = p.t_ms / tmax;
      for (let j = 0; j < 30; j++) { const a = rnd() * 6.283, r = 24 + rnd() * 44;
        sparks.push({sx: X(p.t_ms), sy: Y(C.enter_prob), ex: X(p.t_ms) + Math.cos(a) * r, ey: Y(C.enter_prob) + Math.sin(a) * r, d: u, r: 2.6, c: warn, a: 1, a2: 0}); }
      t.fromTo(ticks[k], {opacity: 0, scaleY: 0, transformOrigin: '50% 50%'}, {opacity: 1, scaleY: 1, duration: .3}, T0 + u * dur);
      t.set(h.q('.c1 .n'), {textContent: k + 1}, T0 + u * dur + .01); });
    t.set(h.q('.c1 .n'), {textContent: C.single_alarms}, T0 + dur + .1);       /* R's count */
    BLINK.swarm(h, t, {at: T0, dur: dur + .6, items: sparks, path: 'line', span: .14, ease: 'out'});
    /* beat 1: the second line: the crossings become R's events */
    h.beat(t, t.duration());
    const at = t.duration();
    t.to([exit, lX], {opacity: 1, duration: .5}, at);
    BLINK.rise(t, [h.q('.l2'), h.q('.c2')], at + .2, {stagger: .1});
    const rain = [];
    C.events.forEach((e, k) => { for (let j = 0; j < 36; j++) rain.push({sx: X(e.start_t_ms) + rnd() * (X(e.end_t_ms) - X(e.start_t_ms)), sy: T + rnd() * (B - T),
      ex: X(e.start_t_ms) + rnd() * Math.max(8, X(e.end_t_ms) - X(e.start_t_ms)), ey: Y2 + (rnd() - .5) * 20, d: k / C.events.length * .6 + rnd() * .4, r: 2.4, c: dr, a: .9, a2: 0}); });
    BLINK.swarm(h, t, {at: at + .3, dur: 1.6, items: rain, path: 'fall', span: .5});
    C.events.forEach((e, k) => { t.to([bands[k], bars[k]], {opacity: 1, duration: .5}, at + .7 + k * .3); t.set(h.q('.c2 .n'), {textContent: k + 1}, at + .7 + k * .3); });
    t.set(h.q('.c2 .n'), {textContent: C.n_events}, at + .7 + C.events.length * .3);
  }
});

/* ============================== 12 · calm escalation ============================== */
BLINK.def('escalation', {
  halo: {v: .3, x: 80, y: 50},
  html: () => { const s = N.escalation.states.find(x => x.state === 'Drowsy'); return `${BLINK.hd('A warning grows with time, never with drama',
      `Info first, warning after ${s.warning_s} s, critical after ${s.critical_s} s. A hidden face is <b>Unknown</b>, never Normal.`)}
    <div class="lband q"><span class="pic"></span><span><b class="msg">Watching</b><small class="lvl">Quiet</small></span></div>
    <div class="state"><b class="nm">Normal</b><div class="nums"><span><i class="mono pv">—</i><small>in this state</small></span><span><i class="mono ev">0.31</i><small>EAR now</small></span></div></div>
    <svg class="overlay" viewBox="0 0 1600 900"></svg>`; },
  build(t, h){
    const s = N.escalation.states.find(x => x.state === 'Drowsy'), svg = h.q('svg.overlay'), c = n => BLINK.cssVar(h, n);
    const ink = c('--ink'), ink3 = c('--ink-3'), rule = c('--rule'), ear = c('--ear');
    /* the timeline: five seconds of one Drowsy event, with R's two delays */
    const TL = 112, TR = 880, TY = 640, X = v => TL + v / 5 * (TR - TL);
    const tl = BLINK.svgEl('g', {}, svg);
    BLINK.svgEl('line', {x1: X(0), x2: X(5), y1: TY, y2: TY, stroke: rule, 'stroke-width': 3}, tl);
    [[0, 'INFO', '#2F6FC0', 'start'], [s.warning_s, 'WARNING', '#9A5B00', 'middle'], [s.critical_s, 'CRITICAL', '#C4262B', 'middle']].forEach(([v, l, col, a]) => {
      BLINK.svgEl('circle', {cx: X(v), cy: TY, r: 8, fill: col}, tl);
      BLINK.svgText(tl, X(v), TY + 34, l, {'text-anchor': a, 'font-size': 18, fill: col, 'font-weight': 700, class: 'mono'});
      BLINK.svgText(tl, X(v), TY + 56, `${v} s`, {'text-anchor': a, 'font-size': 17, fill: ink3, class: 'mono'}); });
    const head = BLINK.svgEl('line', {x1: X(0), x2: X(0), y1: TY - 20, y2: TY + 14, stroke: ink, 'stroke-width': 3, 'stroke-linecap': 'round'}, tl);
    /* the face: the canonical mesh, flat, as points; its eyes close, then it is covered */
    const k = 19, cx = 1270, cy = 500, P = F.points, closing = new Map();
    F.upper_right.forEach((u, i) => closing.set(u, F.lower_right[i])); F.upper_left.forEach((u, i) => closing.set(u, F.lower_left[i]));
    const eyeSet = new Set([...F.upper_right, ...F.lower_right, ...F.upper_left, ...F.lower_left]);
    const fg = BLINK.svgEl('g', {}, svg), st = {b: 0, cover: 0};
    const dots = P.map((p, i) => ({i, el: BLINK.svgEl('circle', {cx: cx + p[0] * k, cy: cy - p[1] * k, r: eyeSet.has(i) ? 3 : 2.2, fill: eyeSet.has(i) ? ear : ink3, 'fill-opacity': eyeSet.has(i) ? 1 : .55}, fg), x: p[0]}));
    const draw = () => dots.forEach(d => { const l = closing.get(d.i), p = P[d.i];
      const y = l == null ? cy - p[1] * k : cy - (p[1] + (P[l][1] - p[1]) * st.b * .9) * k;
      d.el.setAttribute('cy', y.toFixed(1));
      const gone = (d.x + 8) / 16 < st.cover * 1.15;                      /* the cover sweeps across from the left */
      d.el.setAttribute('opacity', gone ? .16 : 1); });
    draw();
    const noface = BLINK.svgText(svg, cx, cy + 8, 'no face', {'text-anchor': 'middle', 'font-size': 26, fill: ink3, 'font-weight': 700, class: 'disp'});
    const band = h.q('.lband'), msg = h.q('.msg'), lvl = h.q('.lvl'), nm = h.q('.nm'), pv = h.q('.pv'), ev = h.q('.ev');
    const level = (cls, m, l) => { band.className = 'lband ' + cls; msg.textContent = m; lvl.textContent = l; };
    gsap.set([noface], {opacity: 0});
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    BLINK.rise(t, [band, h.q('.state'), tl], .5, {stagger: .1});
    t.fromTo(fg, {opacity: 0}, {opacity: 1, duration: .8}, .6);
    /* the eyes close; the event opens; the band escalates on R's delays */
    const clock = {s: 0}, T0 = 1.8;
    t.to(st, {b: 1, duration: .4, onUpdate: draw}, T0 - .4);
    t.call(() => { level('info', 'Drowsy for 0.0 s', 'Info · event open'); nm.textContent = 'Drowsy'; nm.style.color = c('--drowsy'); ev.textContent = '0.12'; }, null, T0);
    t.to(clock, {s: 5, duration: 5, ease: 'none', onUpdate(){ const v = clock.s; head.setAttribute('x1', X(v)); head.setAttribute('x2', X(v));
      pv.textContent = v.toFixed(1) + ' s'; msg.textContent = `Drowsy for ${v.toFixed(1)} s`;
      if (v >= s.critical_s) { if (!band.classList.contains('crit')) level('crit', msg.textContent, 'Critical · sound on (M mutes)'); }
      else if (v >= s.warning_s) { if (!band.classList.contains('warn')) level('warn', msg.textContent, `Warning · critical after ${s.critical_s} s`); }
      else if (!band.classList.contains('info')) level('info', msg.textContent, 'Info · event open'); }}, T0);
    /* beat 1: the face is covered: Unknown, NULL, no warning */
    h.beat(t, t.duration());
    const at = t.duration();
    t.to(st, {cover: 1, duration: 1.1, ease: 'power2.in', onUpdate: draw}, at);
    t.to(noface, {opacity: 1, duration: .5}, at + .9);
    t.call(() => { level('q', 'Face not visible', 'Unknown · no warning'); nm.textContent = 'Unknown'; nm.style.color = c('--unknown'); pv.textContent = '—'; ev.textContent = 'NULL'; }, null, at + .8);
  }
});

/* ============================== 13 · one event, one row ============================== */
BLINK.def('event', {
  halo: {v: .2, x: 60, y: 40},
  html: () => { const E = N.event, r = E.row, b = E.brief; const cell = v => v == null ? '<i class="null">NULL</i>' : v;
    return `${BLINK.hd('Every warning is written down once', 'Two hundred measurements around one episode become <b>one row</b> of the events table.')}
    <svg class="overlay" viewBox="0 0 1600 900"></svg>
    <table class="tbl t1"><caption>events table</caption><tr><th>event_id</th><th>behavior</th><th>start</th><th>duration_ms</th><th>peak_prob</th><th>alert_level</th><th>params</th></tr>
      <tr><td>${r.event_id}</td><td>${r.behavior}</td><td>${(r.start_t_ms / 1000).toFixed(1)} s</td><td>${r.duration_ms}</td><td>${f2(r.peak_prob)}</td><td>${r.alert_level}</td><td>${r.params_version}</td></tr></table>
    <table class="tbl t2"><caption>the brief's export, 7 columns: missing stays NULL</caption><tr>${Object.keys(b).map(k => `<th>${k}</th>`).join('')}</tr><tr>${Object.values(b).map(v => `<td>${cell(typeof v === 'number' ? f2(v) : v)}</td>`).join('')}</tr></table>`; },
  build(t, h){
    const E = N.event, M = E.measurements, svg = h.q('svg.overlay'), c = n => BLINK.cssVar(h, n);
    const ink = c('--ink'), ink2 = c('--ink-2'), ink3 = c('--ink-3'), ear = c('--ear'), dr = c('--drowsy');
    const L = 112, R = 1540, T = 296, B = 430, X = s => L + (s + 10) / 20 * (R - L), Y = p => B - p * (B - T);
    BLINK.svgEl('line', {x1: L, x2: R, y1: B, y2: B, stroke: c('--rule')}, svg);
    [-10, -5, 0, 5, 10].forEach(s => BLINK.svgText(svg, X(s), B + 26, `${s > 0 ? '+' : ''}${s} s`, {'text-anchor': s === -10 ? 'start' : s === 10 ? 'end' : 'middle', 'font-size': 17, fill: ink3, class: 'mono'}));
    BLINK.svgText(svg, L, T - 14, 'the Black Box: 20 seconds around the episode, probability of Drowsy', {'font-size': 18, fill: ink2});
    const ep = BLINK.svgEl('rect', {x: X(0), y: T, width: X(E.row.duration_ms / 1000) - X(0), height: B - T, fill: dr, 'fill-opacity': .2, rx: 4}, svg);
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    t.fromTo(ep, {opacity: 0}, {opacity: 1, duration: .6}, 2.4);
    const dots = M.filter(m => m.p_drowsy != null).map((m, i, a) => ({sx: X(m.t_s), sy: Y(m.p_drowsy) - 40, ex: X(m.t_s), ey: Y(m.p_drowsy), d: i / a.length, r: 3, c: ear, c2: m.p_drowsy > .5 ? dr : ear, a: 0, a2: 1}));
    const meas = BLINK.swarm(h, t, {at: .8, dur: 2.4, items: dots, path: 'line', span: .1, ease: 'out', glow: true});
    /* the connector: from the episode down to its row */
    const link = BLINK.svgEl('path', {d: `M${(X(0) + X(E.row.duration_ms / 1000)) / 2},${B + 34} L${(X(0) + X(E.row.duration_ms / 1000)) / 2},500`, stroke: dr, 'stroke-width': 2.5, 'stroke-dasharray': '5 5'}, svg);
    gsap.set([h.q('.t1'), h.q('.t2'), link], {opacity: 0});
    /* beat 1: the two hundred measurements fold into the single events row */
    h.beat(t, t.duration());
    const at = t.duration(), rnd = BLINK.seeded(2);
    const ghost = BLINK.svgEl('path', {d: M.filter(m => m.p_drowsy != null).map((m, i) => `${i ? 'L' : 'M'}${X(m.t_s).toFixed(1)},${Y(m.p_drowsy).toFixed(1)}`).join(''), fill: 'none', stroke: ear, 'stroke-width': 1.6}, svg);
    gsap.set(ghost, {opacity: 0}); t.to(ghost, {opacity: .45, duration: .8}, at + .3);
    meas.then(t, {at, dur: 1.8, span: .55, lift: 60, map: () => ({ex: 130 + rnd() * 1390, ey: 558 + rnd() * 14, c2: ink, a2: 0, r2: 1.5})});
    t.to(link, {opacity: 1, duration: .5}, at + .4);
    t.fromTo(h.q('.t1'), {opacity: 0, y: 14}, {opacity: 1, y: 0, duration: .7}, at + 1.3);
    /* beat 2: the brief's export row */
    h.beat(t, t.duration());
    BLINK.rise(t, h.q('.t2'), t.duration());
  }
});
})();
