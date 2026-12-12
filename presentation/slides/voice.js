/* Act 3, Yasmine: the voice. Slides 11 to 13 (CHOREOGRAPHY.md). Every number is R's (BLINK_NUMBERS);
   the slides only apply R's cut-offs to draw where crossings are. */
(() => {
'use strict';
const N = window.BLINK_NUMBERS;
const f2 = v => v.toFixed(2);

/* ============================== 11 · two cut-offs, no flicker ============================== */
BLINK.def('cutoffs', {
  halo: {v: .3, x: 68, y: 40},
  html: () => { const C = N.cutoffs; return `<h2 class="s-h">Two cut-offs, no flicker</h2>
    <p class="s-p" style="top:276px">A probability hovering near one line raises an alarm at every crossing. Blink opens an event above <b>${C.enter_prob}</b> and closes it only below <b>${C.exit_prob}</b>, after at least ${C.min_event_ms / 1000} s.</p>
    <div class="count c1"><span class="mono n">0</span><small>alarms with one cut-off</small></div>
    <div class="count c2"><span class="mono n">0</span><small>events with two cut-offs</small></div>
    <div class="s-stamp" style="top:704px">${C.label} · session ${C.session_id}</div>
    <div class="datacard"></div><svg class="overlay" viewBox="0 0 1600 900"></svg>`; },
  build(t, h){
    const C = N.cutoffs, svg = h.q('svg.overlay'), tr = C.trace;
    const ink = BLINK.cssVar(h, '--ink'), ink3 = BLINK.cssVar(h, '--ink-3'), ear = BLINK.cssVar(h, '--ear'), dr = BLINK.cssVar(h, '--drowsy'), warn = BLINK.cssVar(h, '--distracted');
    const L = 690, R = 1500, T = 150, B = 600, tmax = tr.at(-1).t_ms;
    const X = ms => L + ms / tmax * (R - L), Y = p => B - p * (B - T);
    BLINK.svgEl('line', {x1: L, x2: R, y1: B, y2: B, stroke: BLINK.cssVar(h, '--rule')}, svg);
    [0, .5, 1].forEach(p => BLINK.svgText(svg, L - 12, Y(p) + 5, p.toFixed(1), {'text-anchor': 'end', 'font-size': 13, fill: ink3, class: 'mono'}));
    [0, 20, 40, 60].forEach(s => BLINK.svgText(svg, X(s * 1000), B + 24, `${s} s`, {'text-anchor': 'middle', 'font-size': 13, fill: ink3, class: 'mono'}));
    BLINK.svgText(svg, L, T - 22, 'probability of Drowsy, second by second', {'font-size': 14, fill: ink3});
    const bands = C.events.map(e => BLINK.svgEl('rect', {x: X(e.start_t_ms), y: T, width: X(e.end_t_ms) - X(e.start_t_ms), height: B - T, fill: dr, 'fill-opacity': .16, rx: 4}, svg));
    const enter = BLINK.svgEl('line', {x1: L, x2: R, y1: Y(C.enter_prob), y2: Y(C.enter_prob), stroke: ink, 'stroke-width': 1.5}, svg);
    const exit = BLINK.svgEl('line', {x1: L, x2: R, y1: Y(C.exit_prob), y2: Y(C.exit_prob), stroke: ink, 'stroke-width': 1.5, 'stroke-dasharray': '5 6'}, svg);
    const lE = BLINK.svgText(svg, R, Y(C.enter_prob) - 8, `open ${C.enter_prob}`, {'text-anchor': 'end', 'font-size': 13, fill: ink, class: 'mono'});
    const lX = BLINK.svgText(svg, R, Y(C.exit_prob) - 8, `close ${C.exit_prob}`, {'text-anchor': 'end', 'font-size': 13, fill: ink, class: 'mono'});
    const line = BLINK.svgEl('path', {d: tr.map((p, i) => `${i ? 'L' : 'M'}${X(p.t_ms).toFixed(1)},${Y(p.p_drowsy).toFixed(1)}`).join(''), fill: 'none', stroke: ear, 'stroke-width': 2}, svg);
    gsap.set([...bands, exit, lX], {opacity: 0});
    BLINK.rise(t, [h.q('.s-h'), h.q('.s-p')], .1);
    t.fromTo(h.q('.datacard'), {opacity: 0, y: 40}, {opacity: 1, y: 0, duration: 1}, .2);
    BLINK.rise(t, [h.q('.c1'), h.q('.s-stamp')], .8);
    /* the trace draws; every upward crossing of the one cut-off throws a spark burst: one alarm */
    const T0 = 1, dur = 4.2;
    BLINK.drawPath(t, line, T0, dur, 'none');
    const rnd = BLINK.seeded(17), cross = tr.map((p, i) => i && tr[i - 1].p_drowsy < C.enter_prob && p.p_drowsy >= C.enter_prob ? p : null).filter(Boolean);
    const sparks = [];
    cross.forEach((p, k) => { const at = p.t_ms / tmax; for (let j = 0; j < 30; j++) { const a = rnd() * 6.283, r = 26 + rnd() * 46;
      sparks.push({sx: X(p.t_ms), sy: Y(C.enter_prob), ex: X(p.t_ms) + Math.cos(a) * r, ey: Y(C.enter_prob) + Math.sin(a) * r, d: at, r: 2.6, c: warn, a: 1, a2: 0}); }
      t.set(h.q('.c1 .n'), {textContent: k + 1}, T0 + at * dur + .01); });
    BLINK.swarm(h, t, {at: T0, dur: dur + .6, items: sparks, path: 'line', span: .14, ease: 'out'});
    /* beat 1: two cut-offs: the crossings become R's events */
    h.beat(t, t.duration());
    const at = t.duration();
    t.to([exit, lX], {opacity: 1, duration: .5}, at);
    BLINK.rise(t, h.q('.c2'), at + .2);
    const rain = [];
    C.events.forEach((e, k) => { for (let j = 0; j < 40; j++) rain.push({sx: X(e.start_t_ms) + rnd() * (X(e.end_t_ms) - X(e.start_t_ms)), sy: T - 40 - rnd() * 60,
      ex: X(e.start_t_ms) + rnd() * (X(e.end_t_ms) - X(e.start_t_ms)), ey: T + rnd() * (B - T), d: k / C.events.length * .6 + rnd() * .4, r: 2.4, c: dr, a: .9, a2: 0}); });
    BLINK.swarm(h, t, {at: at + .3, dur: 1.6, items: rain, path: 'fall', span: .5});
    bands.forEach((b, k) => { t.to(b, {opacity: 1, duration: .5}, at + .6 + k * .3); t.set(h.q('.c2 .n'), {textContent: k + 1}, at + .6 + k * .3); });
    t.set(h.q('.c2 .n'), {textContent: C.n_events}, at + .6 + C.events.length * .3);
  }
});

/* ============================== 12 · calm escalation ============================== */
BLINK.def('escalation', {
  halo: {v: .25, x: 70, y: 40},
  html: () => { const s = N.escalation.states.find(x => x.state === 'Drowsy'); return `<h2 class="s-h">Calm escalation</h2>
    <p class="s-p" style="top:276px">A warning grows more insistent with time, never theatrical: <b>INFO</b> when the event opens, <b>WARNING</b> after ${s.warning_s} s, <b>CRITICAL</b> after ${s.critical_s} s. Sound only for serious warnings, and it mutes with M.</p>
    <p class="s-p p2" style="top:520px"><b>Never Normal, never 0.</b> A hidden face is Unknown, and its measurements are stored as NULL.</p>
    <div class="s-stamp" style="top:704px">${N.escalation.label}</div>
    <div class="datacard"></div>
    <div class="lband q"><span class="pic"></span><span><b class="msg">Watching</b><small class="lvl">Quiet</small></span></div>
    <div class="state"><b class="nm">Normal</b><div class="nums"><span><i class="mono pv">—</i><small>for</small></span><span><i class="mono ev">0.31</i><small>EAR now</small></span></div></div>
    <div class="facebox"><svg viewBox="0 0 160 160"><ellipse cx="80" cy="82" rx="52" ry="64" fill="none" stroke="currentColor" stroke-width="3"/>
      <path class="eyeL" d="M52 70 Q62 62 72 70 Q62 78 52 70Z" fill="currentColor"/><path class="eyeR" d="M88 70 Q98 62 108 70 Q98 78 88 70Z" fill="currentColor"/>
      <path d="M62 112 Q80 122 98 112" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg><div class="hand"></div></div>
    <div class="track"><svg viewBox="0 0 860 70" width="860" height="70"></svg></div>`; },
  build(t, h){
    const s = N.escalation.states.find(x => x.state === 'Drowsy'), svg = h.q('.track svg');
    const ink3 = BLINK.cssVar(h, '--ink-3'), X = v => 30 + v / 5 * 800;
    BLINK.svgEl('line', {x1: X(0), x2: X(5), y1: 30, y2: 30, stroke: BLINK.cssVar(h, '--rule'), 'stroke-width': 2}, svg);
    [[0, 'INFO', '#2F6FC0'], [s.warning_s, 'WARNING', '#B87400'], [s.critical_s, 'CRITICAL', '#C4262B']].forEach(([v, l, c]) => {
      BLINK.svgEl('circle', {cx: X(v), cy: 30, r: 6, fill: c}, svg); BLINK.svgText(svg, X(v), 60, `${l} · ${v} s`, {'text-anchor': 'middle', 'font-size': 13, fill: c, class: 'mono', 'font-weight': 600}); });
    const head = BLINK.svgEl('line', {x1: X(0), x2: X(0), y1: 14, y2: 46, stroke: BLINK.cssVar(h, '--ink'), 'stroke-width': 3, 'stroke-linecap': 'round'}, svg);
    const band = h.q('.lband'), msg = h.q('.msg'), lvl = h.q('.lvl'), nm = h.q('.nm'), pv = h.q('.pv'), ev = h.q('.ev');
    const level = (cls, m, l) => { band.className = 'lband ' + cls; msg.textContent = m; lvl.textContent = l; };
    BLINK.rise(t, [h.q('.s-h'), h.q('.s-p')], .1);
    t.fromTo(h.q('.datacard'), {opacity: 0, y: 40}, {opacity: 1, y: 0, duration: 1}, .2);
    BLINK.rise(t, [band, h.q('.state'), h.q('.facebox'), h.q('.track')], .5, {stagger: .1});
    /* the eyes close; the event opens; the band escalates on R's timings (5 s on the track) */
    const clock = {s: 0}, T0 = 1.6;
    t.to(h.qa('.facebox .eyeL, .facebox .eyeR'), {scaleY: .12, transformOrigin: '50% 50%', duration: .3}, T0 - .3);
    t.call(() => { level('info', 'Drowsy for 0.0 s', 'Info · event open'); nm.textContent = 'Drowsy'; nm.style.color = BLINK.cssVar(h, '--drowsy'); ev.textContent = '0.12'; }, null, T0);
    t.to(clock, {s: 5, duration: 5, ease: 'none', onUpdate(){ const v = clock.s; head.setAttribute('x1', X(v)); head.setAttribute('x2', X(v));
      pv.textContent = v.toFixed(1) + ' s'; msg.textContent = `Drowsy for ${v.toFixed(1)} s`;
      if (v >= s.critical_s) { if (!band.classList.contains('crit')) level('crit', msg.textContent, 'Critical · sound on'); }
      else if (v >= s.warning_s) { if (!band.classList.contains('warn')) level('warn', msg.textContent, `Warning · critical after ${s.critical_s} s`); } }}, T0);
    /* beat 1: a hand covers the face: Unknown, NULL */
    h.beat(t, t.duration());
    const at = t.duration();
    gsap.set(h.q('.p2'), {opacity: 0});
    t.fromTo(h.q('.hand'), {x: 220, opacity: 0}, {x: 0, opacity: 1, duration: .8, ease: 'power3.out'}, at);
    t.call(() => { level('q', 'Face not visible', 'Unknown · no warning'); nm.textContent = 'Unknown'; nm.style.color = BLINK.cssVar(h, '--unknown'); pv.textContent = '—'; ev.textContent = 'NULL'; }, null, at + .7);
    BLINK.rise(t, h.q('.p2'), at + .9);
  }
});

/* ============================== 13 · one event, one row ============================== */
BLINK.def('event', {
  halo: {v: .3, x: 68, y: 40},
  html: () => { const E = N.event, r = E.row, b = E.brief; const cell = v => v == null ? '<i class="null">NULL</i>' : v;
    return `<h2 class="s-h">One event, one row</h2>
    <p class="s-p" style="top:276px">Two hundred measurements around one Drowsy episode become <b>one row</b> in the events table. An event is counted once, from that table, never by counting frames.</p>
    <p class="s-p p2" style="top:520px">The brief's seven-column log comes straight from it. <b>Missing stays NULL.</b></p>
    <div class="s-stamp" style="top:704px">${E.label}</div>
    <div class="datacard"></div><svg class="overlay" viewBox="0 0 1600 900"></svg>
    <table class="tbl t1"><caption>events</caption><tr><th>event_id</th><th>behavior</th><th>start</th><th>duration_ms</th><th>peak_prob</th><th>alert_level</th><th>params</th></tr>
      <tr><td>${r.event_id}</td><td>${r.behavior}</td><td>${(r.start_t_ms / 1000).toFixed(1)} s</td><td>${r.duration_ms}</td><td>${f2(r.peak_prob)}</td><td>${r.alert_level}</td><td>${r.params_version}</td></tr></table>
    <table class="tbl t2"><caption>brief export (7 columns)</caption><tr>${Object.keys(b).map(k => `<th>${k}</th>`).join('')}</tr><tr>${Object.values(b).map(v => `<td>${cell(typeof v === 'number' ? f2(v) : v)}</td>`).join('')}</tr></table>`; },
  build(t, h){
    const E = N.event, M = E.measurements, svg = h.q('svg.overlay');
    const ink3 = BLINK.cssVar(h, '--ink-3'), ear = BLINK.cssVar(h, '--ear'), dr = BLINK.cssVar(h, '--drowsy'), ink = BLINK.cssVar(h, '--ink');
    const L = 690, R = 1500, T = 150, B = 400, X = s => L + (s + 10) / 20 * (R - L), Y = p => B - p * (B - T);
    BLINK.svgEl('line', {x1: L, x2: R, y1: B, y2: B, stroke: BLINK.cssVar(h, '--rule')}, svg);
    [-10, -5, 0, 5, 10].forEach(s => BLINK.svgText(svg, X(s), B + 22, `${s > 0 ? '+' : ''}${s} s`, {'text-anchor': 'middle', 'font-size': 13, fill: ink3, class: 'mono'}));
    BLINK.svgText(svg, L, T - 18, 'the Black Box: 20 seconds around the episode, probability of Drowsy', {'font-size': 14, fill: ink3});
    const ep = BLINK.svgEl('rect', {x: X(0), y: T, width: X(E.row.duration_ms / 1000) - X(0), height: B - T, fill: dr, 'fill-opacity': .18, rx: 4}, svg);
    BLINK.rise(t, [h.q('.s-h'), h.q('.s-p')], .1);
    t.fromTo(h.q('.datacard'), {opacity: 0, y: 40}, {opacity: 1, y: 0, duration: 1}, .2);
    BLINK.rise(t, h.q('.s-stamp'), .8);
    t.fromTo(ep, {opacity: 0}, {opacity: 1, duration: .6}, 2.4);
    const dots = M.filter(m => m.p_drowsy != null).map((m, i, a) => ({sx: X(m.t_s), sy: Y(m.p_drowsy) - 40, ex: X(m.t_s), ey: Y(m.p_drowsy), d: i / a.length, r: 2.8, c: ear, c2: m.p_drowsy > .5 ? dr : ear, a: 0, a2: 1}));
    const meas = BLINK.swarm(h, t, {at: .8, dur: 2.4, items: dots, path: 'line', span: .1, ease: 'out', glow: true});
    gsap.set([h.q('.t1'), h.q('.t2'), h.q('.p2')], {opacity: 0});
    /* beat 1: the two hundred measurements fold into the single events row */
    h.beat(t, t.duration());
    const at = t.duration(), rnd = BLINK.seeded(2);
    const ghost = BLINK.svgEl('path', {d: M.filter(m => m.p_drowsy != null).map((m, i) => `${i ? 'L' : 'M'}${X(m.t_s).toFixed(1)},${Y(m.p_drowsy).toFixed(1)}`).join(''), fill: 'none', stroke: ear, 'stroke-width': 1.5}, svg);
    gsap.set(ghost, {opacity: 0}); t.to(ghost, {opacity: .4, duration: .8}, at + .3);
    meas.then(t, {at, dur: 1.8, span: .55, lift: 60, map: (it, i) => ({ex: 700 + rnd() * 790, ey: 515 + rnd() * 18, c2: ink, a2: 0, r2: 1.5})});
    t.fromTo(h.q('.t1'), {opacity: 0, y: 14}, {opacity: 1, y: 0, duration: .7}, at + 1.3);
    /* beat 2: the brief's export row */
    h.beat(t, t.duration());
    BLINK.rise(t, [h.q('.t2'), h.q('.p2')], t.duration(), {stagger: .2});
  }
});
})();
