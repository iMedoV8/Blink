/* Act 2, Ammar: the eyes. Slides 7 to 10 (CHOREOGRAPHY.md). Numbers from BLINK_NUMBERS; the face is the
   canonical mesh. Nothing here computes a statistic. */
(() => {
'use strict';
const N = window.BLINK_NUMBERS, F = window.BLINK_FACE;
const f2 = v => v.toFixed(2), f3 = v => v.toFixed(3);

/* ============================== 7 · from pixels to points ============================== */
BLINK.def('pixels', {
  halo: {v: .8, x: 63, y: 46},
  html: () => `<h2 class="s-h">From pixels to points</h2>
    <p class="s-p" style="top:276px">In every frame, MediaPipe finds <b>468 points</b> on the face. Blink keeps the points and their measurements, and <b>throws the picture away</b>.</p>
    <p class="s-p p2" style="top:480px"><b>No video is stored.</b> Not one frame. Volunteers are codes (P01, P02…), never names.</p>
    <div class="frame"><span>camera frame</span><i></i><i></i><i></i><i></i></div>
    <div class="kept">kept: 468 points · eye, mouth, head, hands, objects</div>`,
  build(t, h){
    BLINK.rise(t, [h.q('.s-h'), h.q('.s-p')], .1);
    t.fromTo(h.q('.frame'), {opacity: 0, scale: 1.04}, {opacity: 1, scale: 1, duration: .8, ease: 'expo.out'}, .2);
    /* the grid of "pixels" flies into the face (the 3-D scene); the frame burns away behind it */
    t.to(h.q('.frame'), {clipPath: 'inset(0% 0% 100% 0%)', opacity: .4, duration: 1.6, ease: 'power2.inOut'}, 1.3);
    BLINK.rise(t, h.q('.kept'), 3.1);
    gsap.set(h.q('.p2'), {opacity: 0});
    h.beat(t, t.duration());
    BLINK.rise(t, h.q('.p2'), t.duration());
  }
});

/* ============================== 8 · how open is an eye? ============================== */
BLINK.def('ear', {
  halo: {v: .35, x: 68, y: 30},
  html: () => `<h2 class="s-h">How open is an eye?</h2>
    <p class="s-p" style="top:276px">Six points around each eye. Two heights divided by twice the width: the <b>eye aspect ratio</b>, EAR. It does not care how far you sit from the camera.</p>
    <div class="s-formula" style="top:478px">EAR = (‖p₂ − p₆‖ + ‖p₃ − p₅‖) / (2 ‖p₁ − p₄‖)<br>Soukupová &amp; Čech, 2016</div>
    <div class="s-stamp" style="top:704px">${N.ear.label}</div>
    <div class="datacard"></div>
    <div class="readout2"><span class="k">EAR</span><span class="v mono">${f2(N.setup.people[0].components.find(c => c.state === 'open').mean)}</span><small>P01's set-up: open ${f2(N.setup.people[0].components.find(c => c.state === 'open').mean)}, closed ${f2(N.setup.people[0].components.find(c => c.state === 'closed').mean)}</small></div>
    <svg class="overlay" viewBox="0 0 1600 900"></svg>`,
  build(t, h){
    const svg = h.q('svg.overlay'), ink = BLINK.cssVar(h, '--ink'), ink3 = BLINK.cssVar(h, '--ink-3'), ear = BLINK.cssVar(h, '--ear'), closed = BLINK.cssVar(h, '--closed');
    const comps = N.setup.people[0].components, open = comps.find(c => c.state === 'open').mean, shut = comps.find(c => c.state === 'closed').mean;
    /* the eye, drawn from the canonical mesh's six EAR points and lid contours, scaled up */
    const idx = F.ear_right, P = i => F.points[i], cx = (P(33)[0] + P(133)[0]) / 2, cy = (P(33)[1] + P(133)[1]) / 2, k = 150;
    const X = i => 990 + (P(i)[0] - cx) * k, Y = i => 260 - (P(i)[1] - cy) * k;
    const st = {b: 0};
    const upper = [33, ...F.upper_right, 133], lower = [33, ...F.lower_right, 133];
    const pairOf = i => { const u = F.upper_right.indexOf(i); return u >= 0 ? F.lower_right[u] : null; };
    const yAt = i => { const l = pairOf(i); return l == null ? Y(i) : Y(i) + (Y(l) - Y(i)) * st.b * .92; };
    const lidU = BLINK.svgEl('path', {fill: 'none', stroke: ink, 'stroke-width': 2.5, 'stroke-linecap': 'round'}, svg);
    const lidL = BLINK.svgEl('path', {d: lower.map((i, j) => `${j ? 'L' : 'M'}${X(i)},${Y(i)}`).join(''), fill: 'none', stroke: ink, 'stroke-width': 2.5}, svg);
    const v1 = BLINK.svgEl('line', {stroke: ear, 'stroke-width': 3}, svg), v2 = BLINK.svgEl('line', {stroke: ear, 'stroke-width': 3}, svg);
    const hz = BLINK.svgEl('line', {x1: X(idx[0]), x2: X(idx[3]), y1: Y(idx[0]), y2: Y(idx[3]), stroke: ink3, 'stroke-width': 2, 'stroke-dasharray': '6 6'}, svg);
    const dots = idx.map((i, j) => { const c = BLINK.svgEl('circle', {r: 7, fill: '#fff', stroke: ear, 'stroke-width': 3}, svg);
      const l = BLINK.svgText(svg, 0, 0, `p${j + 1}`, {'font-size': 15, fill: ink3, class: 'mono', 'text-anchor': 'middle'}); return {i, c, l, up: j === 1 || j === 2, lo: j === 4 || j === 5}; });
    const draw = () => {
      lidU.setAttribute('d', upper.map((i, j) => `${j ? 'L' : 'M'}${X(i)},${yAt(i)}`).join(''));
      const p2 = [X(idx[1]), yAt(idx[1])], p3 = [X(idx[2]), yAt(idx[2])];
      v1.setAttribute('x1', p2[0]); v1.setAttribute('y1', p2[1]); v1.setAttribute('x2', X(idx[5])); v1.setAttribute('y2', Y(idx[5]));
      v2.setAttribute('x1', p3[0]); v2.setAttribute('y1', p3[1]); v2.setAttribute('x2', X(idx[4])); v2.setAttribute('y2', Y(idx[4]));
      dots.forEach(d => { const x = X(d.i), y = yAt(d.i); d.c.setAttribute('cx', x); d.c.setAttribute('cy', y); d.l.setAttribute('x', x); d.l.setAttribute('y', d.lo ? y + 30 : y - 18); });
      h.q('.readout2 .v').textContent = f2(open + (shut - open) * st.b);
    };
    draw();
    BLINK.rise(t, [h.q('.s-h'), h.q('.s-p')], .1);
    t.fromTo(h.q('.datacard'), {opacity: 0, y: 40}, {opacity: 1, y: 0, duration: 1}, .2);
    BLINK.drawPath(t, lidU, .6, 1); BLINK.drawPath(t, lidL, .7, 1);
    t.fromTo(dots.map(d => d.c), {attr: {r: 0}}, {attr: {r: 7}, duration: .6, stagger: .08, ease: 'back.out(2)'}, 1.2);
    t.fromTo([...dots.map(d => d.l), v1, v2, hz], {opacity: 0}, {opacity: 1, duration: .5, stagger: .04}, 1.6);
    BLINK.rise(t, [h.q('.readout2'), h.q('.s-formula')], 1.8);
    t.to(st, {b: 1, duration: .9, ease: 'power2.inOut', onUpdate: draw}, 2.8).to(st, {b: 0, duration: .9, ease: 'power2.inOut', onUpdate: draw}, 4.1);
    BLINK.rise(t, h.q('.s-stamp'), 3);
    /* beat 1: the real 20-second trace, drawn by a comet of particles; below the cut-off they turn pink */
    h.beat(t, t.duration());
    const at = t.duration(), tr = N.ear.trace, cut = N.ear.cutoff, L = 680, R = 1500, T = 440, B = 620;
    const Xt = s => L + s / 20 * (R - L), Yt = v => B - v / .42 * (B - T);
    const g = BLINK.svgEl('g', {}, svg);
    BLINK.svgEl('line', {x1: L, x2: R, y1: B, y2: B, stroke: BLINK.cssVar(h, '--rule')}, g);
    [0, 5, 10, 15, 20].forEach(s => BLINK.svgText(g, Xt(s), B + 22, `${s} s`, {'text-anchor': 'middle', 'font-size': 13, fill: ink3, class: 'mono'}));
    BLINK.svgEl('line', {x1: L, x2: R, y1: Yt(cut), y2: Yt(cut), stroke: ink3, 'stroke-dasharray': '4 6'}, g);
    BLINK.svgText(g, R, Yt(cut) - 8, `${N.ear.participant_code}'s cut-off ${f3(cut)}`, {'text-anchor': 'end', 'font-size': 13, fill: ink3, class: 'mono'});
    const line = BLINK.svgEl('path', {d: tr.map((p, i) => `${i ? 'L' : 'M'}${Xt(p.time_s).toFixed(1)},${Yt(p.ear).toFixed(1)}`).join(''), fill: 'none', stroke: ear, 'stroke-width': 1.6, opacity: .55}, g);
    gsap.set(g, {opacity: 0});
    t.to(g, {opacity: 1, duration: .4}, at);
    BLINK.drawPath(t, line, at + .2, 3.2, 'none');
    BLINK.swarm(h, t, {at: at + .2, dur: 3.4, span: .08, ease: 'out', path: 'line', glow: true,
      items: tr.map((p, i) => ({sx: Xt(p.time_s), sy: Yt(p.ear) - 34, ex: Xt(p.time_s), ey: Yt(p.ear), d: i / tr.length, r: 3, c: ear, c2: p.ear < cut ? closed : ear, a: 0, a2: 1}))});
  }
});

/* ============================== 9 · head, hands, objects ============================== */
BLINK.def('head', {
  halo: {v: .7, x: 70, y: 40},
  html: () => {
    const pop = N.params.content.population, z = N.params.content.head_pose_z, v = N.model.example.values;
    return `<h2 class="s-h">Head, hands, objects</h2>
    <p class="s-p" style="top:276px">A turned head is measured against <b>your own normal</b>, from your set-up, not against everyone's.</p>
    <div class="ruler"><svg viewBox="0 0 470 110" width="470" height="110"></svg>
      <small>population normal ${pop.yaw_mu.toFixed(1)}° ± ${pop.yaw_sd.toFixed(1)}° · flagged beyond z = ${z}</small></div>
    <div class="feat f1"><b>Hands</b><span>closest hand to the ear <i class="mono">${f2(v.hand_ear_min)}</i></span><span>closest hand to the mouth <i class="mono">${f2(v.hand_mouth_min)}</i></span><small>in eye-widths, one simulated second</small></div>
    <div class="feat f2"><b>Objects</b><span>phone <i class="mono">${f2(v.phone_score)}</i></span><span>cup or bottle <i class="mono">${f2(v.cup_score)}</i></span><span>food <i class="mono">${f2(v.food_score)}</i></span><small>YOLO's strongest detection that second</small></div>`;
  },
  build(t, h){
    const pop = N.params.content.population, z = N.params.content.head_pose_z, svg = h.q('.ruler svg');
    const ink = BLINK.cssVar(h, '--ink'), ink3 = BLINK.cssVar(h, '--ink-3'), warn = BLINK.cssVar(h, '--distracted'), ear = BLINK.cssVar(h, '--ear');
    const X = d => 235 + d / 45 * 220, lo = pop.yaw_mu - z * pop.yaw_sd, hi = pop.yaw_mu + z * pop.yaw_sd;
    BLINK.svgEl('rect', {x: X(lo), y: 30, width: X(hi) - X(lo), height: 26, rx: 6, fill: ear, 'fill-opacity': .14}, svg);
    BLINK.svgEl('line', {x1: X(-45), x2: X(45), y1: 56, y2: 56, stroke: BLINK.cssVar(h, '--rule')}, svg);
    [-40, -20, 0, 20, 40].forEach(d => { BLINK.svgEl('line', {x1: X(d), x2: X(d), y1: 56, y2: 62, stroke: ink3}, svg); BLINK.svgText(svg, X(d), 80, `${d}°`, {'text-anchor': 'middle', 'font-size': 13, fill: ink3, class: 'mono'}); });
    const needle = BLINK.svgEl('line', {x1: X(0), x2: X(0), y1: 18, y2: 60, stroke: ink, 'stroke-width': 3, 'stroke-linecap': 'round'}, svg);
    const tag = BLINK.svgText(svg, X(0), 12, 'yaw 0°', {'text-anchor': 'middle', 'font-size': 14, fill: ink, class: 'mono', 'font-weight': 600});
    /* one shared yaw drives the face (3-D) and the needle; it sweeps out of the normal band and back */
    const head = BLINK_HEAD, deg = () => -head.yaw * 180 / Math.PI;
    const sync = () => { const d = deg(), out = d < lo || d > hi; needle.setAttribute('x1', X(d)); needle.setAttribute('x2', X(d)); tag.setAttribute('x', X(d));
      tag.textContent = out ? `yaw ${d.toFixed(0)}° · Distracted` : `yaw ${d.toFixed(0)}°`; needle.setAttribute('stroke', out ? warn : ink); tag.setAttribute('fill', out ? warn : ink); };
    head.yaw = 0; sync();
    if (!h.reduce) h.state.sweep = gsap.timeline({repeat: -1, delay: 2.2, onUpdate: sync})
      .to(head, {yaw: -.62, duration: 1.8, ease: 'sine.inOut'}).to(head, {yaw: -.62, duration: 1.2}).to(head, {yaw: .3, duration: 2, ease: 'sine.inOut'}).to(head, {yaw: 0, duration: 1.4, ease: 'sine.inOut'}).to(head, {yaw: 0, duration: 1.4});
    BLINK.rise(t, [h.q('.s-h'), h.q('.s-p')], .1);
    BLINK.rise(t, h.q('.ruler'), 1.4);
    gsap.set([h.q('.f1'), h.q('.f2')], {opacity: 0});
    h.beat(t, t.duration()); BLINK.rise(t, h.q('.f1'), t.duration());
    h.beat(t, t.duration()); BLINK.rise(t, h.q('.f2'), t.duration());
  },
  leave(h){ h.state.sweep?.kill(); BLINK_HEAD.yaw = 0; }
});

/* ============================== 10 · every second, eleven numbers ============================== */
BLINK.def('window', {
  halo: {v: .3, x: 72, y: 45},
  html: () => `<h2 class="s-h">Every second, eleven numbers</h2>
    <p class="s-p" style="top:276px">About ten frames a second stream in. Each second they become <b>one row of eleven numbers</b>, the model's input.</p>
    <p class="s-p p2" style="top:480px"><b>The unit is never the frame.</b> Every interval in this talk resamples people, never frames.</p>
    <div class="belt"><span>10 frames</span><span>1 second</span></div>
    <div class="rows">${N.model.features.map(f => `<div class="r"><span>${f.label}</span><i class="mono">${(+N.model.example.values[f.name]).toFixed(2)}</i></div>`).join('')}</div>
    <div class="tiers">${[['frame', '≈ 10 a second'], ['second', 'eleven numbers'], ['trial', 'one acted behaviour'], ['person', 'the unit we test on']].map(([a, b]) => `<div><b>${a}</b><small>${b}</small></div>`).join('')}</div>`,
  build(t, h){
    const ink3 = BLINK.cssVar(h, '--ink-3'), ear = BLINK.cssVar(h, '--ear'), ink = BLINK.cssVar(h, '--ink'), rnd = BLINK.seeded(4);
    BLINK.rise(t, [h.q('.s-h'), h.q('.s-p')], .1);
    BLINK.rise(t, h.q('.belt'), .4);
    const rows = h.qa('.rows .r');
    gsap.set([...rows, h.q('.p2'), ...h.qa('.tiers div')], {opacity: 0});
    /* ten frames slide along the belt into the one-second bracket */
    const frames = [...Array(10)].map((_, i) => ({sx: 640, sy: 230, ex: 830 + i * 26, ey: 230, d: i / 10, r: 8, c: ink3, c2: ear}));
    const belt = BLINK.swarm(h, t, {at: .8, dur: 1.8, items: frames, path: 'line', span: .5, ease: 'out'});
    /* each frame bursts into eleven particles, one per feature row */
    const burst = [];
    frames.forEach((f, i) => rows.forEach((r, k) => burst.push({sx: f.ex, sy: f.ey, ex: 1462 - i * 7, ey: 318 + k * 36, d: (i + k) / 22, r: 2.6, c: ear, c2: ink, a: 1, a2: .0, lift: 30 + rnd() * 80})));
    const b2 = BLINK.swarm(h, t, {at: 2.6, dur: 2, items: burst, span: .6});
    belt.next = b2;
    t.to(rows, {opacity: 1, duration: .5, stagger: .07}, 3.2);
    /* beat 1: frames → seconds → trials → people: particles merge tier by tier */
    h.beat(t, t.duration());
    const at = t.duration(), tiers = h.qa('.tiers div'), TX = [150, 280, 410, 530], TY = 668;
    BLINK.rise(t, h.q('.p2'), at + .2);
    t.to(tiers, {opacity: 1, duration: .5, stagger: .25}, at + .3);
    const merge = [];
    for (let i = 0; i < 48; i++) merge.push({sx: TX[0] + (i % 8) * 9 - 32, sy: TY - 30 - Math.floor(i / 8) * 9, ex: TX[1] + (i % 4) * 14 - 21, ey: TY - 34 - Math.floor(i / 12) * 14, d: i / 48, r: 3, r2: 5, c: ink3, c2: ear});
    const m1 = BLINK.swarm(h, t, {at: at + .5, dur: 1.4, items: merge, span: .5, lift: 40, showStart: true});
    m1.then(t, {at: at + 2, dur: 1.2, span: .5, lift: 40, map: (it, i) => ({ex: TX[2] + (i % 2) * 18 - 9, ey: TY - 40 - Math.floor(i / 24) * 18, r2: 8, c2: ear})})
      .then(t, {at: at + 3.3, dur: 1.2, span: .5, lift: 40, map: () => ({ex: TX[3], ey: TY - 46, r2: 16, c2: ink})});
  }
});
})();
