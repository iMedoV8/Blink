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
    <div class="t-team">${['Ahmed', 'Yasmine', 'Ammar', 'Omar'].map(w => `<span><b>${w}</b></span>`).join('')}</div>`,
  build(t, h){
    t.fromTo(h.qa('h1 span'), {opacity: 0, y: 90, rotateX: -60, filter: 'blur(18px)'},
      {opacity: 1, y: 0, rotateX: 0, filter: 'blur(0px)', duration: 1.3, stagger: .07, ease: 'expo.out', clearProps: 'filter'}, 1.1);
    BLINK.rise(t, h.q('p'), 1.75, {dur: 1.1});
    BLINK.rise(t, h.qa('.t-team span'), 2.15, {stagger: .1});
  }
});

/* ============================== 2 · what Blink is: watch, recognise, warn, record ============================== */
BLINK.def('about', {
  halo: {v: .25, x: 50, y: 50},
  html: () => {
    const steps = [['Watches', 'A laptop webcam films a seated driver, about ten frames a second. No video is kept.'],
      ['Recognises', 'Every second: Normal, Drowsy, Distracted, Using Phone, Eating or Drinking, or Unknown.'],
      ['Warns', 'On screen, growing calmly with time: info, then warning, then critical.'],
      ['Records', 'Every event is logged. R analyses the logs and tests Blink on people it never saw.']];
    return `${BLINK.hd('Blink watches, recognises, warns and records', 'Our Advanced Statistics project: a laptop webcam that looks after the driver.')}
    ${steps.map(([a, b], k) => `<div class="step" style="left:${112 + k * 366}px"><i>${k + 1}</i><b>${a}</b><p>${b}</p></div>`).join('')}
    <div class="ask">Our question: can <em>every</em> decision Blink makes stand up to a statistician?</div>
    <svg class="overlay" viewBox="0 0 1600 900"></svg>`;
  },
  build(t, h){
    const svg = h.q('svg.overlay'), c = n => BLINK.cssVar(h, n), F = window.BLINK_FACE;
    const ink = c('--ink'), ink2 = c('--ink-2'), ink3 = c('--ink-3'), rule = c('--rule'), ear = c('--ear');
    const X0 = k => 112 + k * 366, CX = k => X0(k) + 165, top = 350, rnd = BLINK.seeded(21);
    const STATES = ['Normal', 'Drowsy', 'Distracted', 'Using Phone', 'Eating', 'Drinking', 'Unknown'];
    /* 1 · the laptop, with the face as points on its screen */
    const g1 = BLINK.svgEl('g', {}, svg), sx = CX(0) - 110, sy = top + 4;
    BLINK.svgEl('rect', {x: sx, y: sy, width: 220, height: 138, rx: 10, fill: '#fff', stroke: ink, 'stroke-width': 3}, g1);
    BLINK.svgEl('path', {d: `M${sx - 26},${sy + 158} L${sx + 246},${sy + 158} L${sx + 226},${sy + 142} L${sx - 6},${sy + 142} Z`, fill: ink}, g1);
    BLINK.svgEl('circle', {cx: CX(0), cy: sy + 10, r: 4, fill: ear}, g1);
    const facePts = F.points.filter((p, i) => i % 3 === 0).map(p => BLINK.svgEl('circle', {cx: CX(0) + p[0] * 5.6, cy: sy + 76 - p[1] * 5.6, r: 1.4, fill: ink3}, g1));
    /* 2 · the seven answers */
    const g2 = BLINK.svgEl('g', {}, svg);
    const chips = STATES.map((st, i) => { const x = X0(1) + 10 + (i % 2) * 168, y = top + 20 + Math.floor(i / 2) * 40, e = BLINK.svgEl('g', {}, g2);
      BLINK.svgEl('circle', {cx: x + 8, cy: y - 6, r: 8, fill: BLINK.stateColor(h, st)}, e);
      BLINK.svgText(e, x + 24, y, st, {'font-size': 19, fill: st === 'Unknown' ? ink3 : ink, 'font-weight': 600}); return {e, x: x + 8, y: y - 6, st}; });
    /* 3 · the warning, growing */
    const g3 = BLINK.svgEl('g', {}, svg);
    const D = N.escalation.states.find(x => x.state === 'Drowsy');
    const bands = [['Info · Drowsy', '#1C2738', '#E6ECF5'], [`Warning · Drowsy ${D.warning_s} s`, '#E8A33D', '#111'], [`Critical · Drowsy ${D.critical_s} s`, '#E5484D', '#111']].map(([l, bg, fg], i) => {
      const e = BLINK.svgEl('g', {}, g3), y = top + 6 + i * 52;
      BLINK.svgEl('rect', {x: X0(2) + 8, y, width: 314, height: 42, rx: 9, fill: bg}, e);
      BLINK.svgText(e, X0(2) + 24, y + 28, l, {'font-size': 19, fill: fg, 'font-weight': 700}); return e; });
    /* 4 · the log, and R */
    const g4 = BLINK.svgEl('g', {}, svg);
    BLINK.svgText(g4, X0(3) + 8, top + 18, 'events', {'font-size': 17, fill: ink3});
    /* three of R's events from the session on slide 11 */
    const rowsT = N.cutoffs.events.slice(0, 3).map((ev, i) => [`E${i + 1}`, 'Drowsy', `${((ev.end_t_ms - ev.start_t_ms) / 1000).toFixed(1)} s`]).map(([a, b, d], i) => {
      const e = BLINK.svgEl('g', {}, g4), y = top + 54 + i * 36;
      BLINK.svgEl('line', {x1: X0(3) + 8, x2: X0(3) + 322, y1: y - 24, y2: y - 24, stroke: rule}, e);
      BLINK.svgText(e, X0(3) + 8, y, a, {'font-size': 18, fill: ink2, class: 'mono'});
      BLINK.svgText(e, X0(3) + 70, y, b, {'font-size': 18, fill: ink, class: 'mono'});
      BLINK.svgText(e, X0(3) + 322, y, d, {'text-anchor': 'end', 'font-size': 18, fill: ink2, class: 'mono'}); return e; });
    const rTag = BLINK.svgEl('g', {}, g4);
    BLINK.svgEl('rect', {x: X0(3) + 8, y: top + 140, width: 150, height: 34, rx: 17, fill: 'none', stroke: ink, 'stroke-width': 1.5}, rTag);
    BLINK.svgText(rTag, X0(3) + 83, top + 163, '→ analysed in R', {'text-anchor': 'middle', 'font-size': 17, fill: ink, 'font-weight': 600});
    const steps = h.qa('.step');
    gsap.set([g1, ...facePts, ...chips.map(x => x.e), ...bands, ...rowsT, rTag, h.q('.ask'), ...steps], {opacity: 0});
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    /* the system, stage by stage: data flows from the camera to the log */
    BLINK.rise(t, steps[0], .7);
    t.to(g1, {opacity: 1, duration: .4}, .8);
    t.to(facePts, {opacity: 1, duration: .25, stagger: .004}, 1);
    const hop = (at, from, to) => BLINK.swarm(h, t, {at, dur: 1.2, span: .5, lift: 70, items: to.map((p, i) => ({sx: from[0] + (rnd() - .5) * 60, sy: from[1] + (rnd() - .5) * 40, ex: p[0], ey: p[1], d: i / to.length, r: 3, c: ear, c2: p[2] || ear, a: 1, a2: 0}))});
    hop(1.8, [CX(0), sy + 70], chips.flatMap(ch => [...Array(5)].map(() => [ch.x, ch.y, BLINK.stateColor(h, ch.st)])));
    BLINK.rise(t, steps[1], 2.2);
    t.to(chips.map(x => x.e), {opacity: 1, duration: .3, stagger: .08}, 2.4);
    hop(3.1, [chips[1].x, chips[1].y], [...Array(30)].map((_, i) => [X0(2) + 30 + rnd() * 270, top + 27 + (i % 3) * 52, ['#2F6FC0', '#E8A33D', '#E5484D'][i % 3]]));
    BLINK.rise(t, steps[2], 3.5);
    bands.forEach((b, i) => t.fromTo(b, {opacity: 0, x: -14}, {opacity: 1, x: 0, duration: .45, ease: 'expo.out'}, 3.7 + i * .35));
    hop(4.8, [CX(2), top + 80], [...Array(30)].map((_, i) => [X0(3) + 40 + rnd() * 260, top + 48 + (i % 3) * 36, ink]));
    BLINK.rise(t, steps[3], 5.2);
    t.to(rowsT, {opacity: 1, duration: .3, stagger: .15}, 5.4);
    t.to(rTag, {opacity: 1, duration: .4}, 6);
    /* beat 1: the question the talk answers */
    h.beat(t, t.duration());
    BLINK.rise(t, h.q('.ask'), t.duration());
  }
});

/* ============================== 2 · the problem: a copied cut-off, three faces ============================== */
BLINK.def('problem', {
  halo: {v: .2, x: 70, y: 40},
  html: () => `${BLINK.hd('One cut-off for everyone is unfair',
      `Blink scores how open an eye is (EAR, higher = more open). A copied rule, <code>EAR &lt; ${N.problem.guessed_cutoff} → Drowsy</code>, on three people with eyes <b>open</b>:`)}<svg class="overlay" viewBox="0 0 1600 900"></svg>`,
  build(t, h){
    const Pb = N.problem, G = Pb.guessed_cutoff, br = Pb.breaks, bw = br[1] - br[0], svg = h.q('svg.overlay'), c = n => BLINK.cssVar(h, n);
    const ink = c('--ink'), ink2 = c('--ink-2'), ink3 = c('--ink-3'), rule = c('--rule'), open = c('--open'), crit = c('--red'), ear = c('--ear');
    const sorted = [...Pb.people].sort((a, b) => b.share_below_guess - a.share_below_guess);
    const pick = [sorted[0], sorted[1], sorted.at(-1)];                 /* most, next, least affected */
    const T = 380, B = 610, pitch = 6, r = 2.5;
    const pct = v => `${Math.round(v * 100)} %`;
    const items = [], rnd = BLINK.seeded(4), guessLines = [], ownLines = [], shares = [], owns = [], heads = [], axes = [];
    pick.forEach((p, k) => {
      const x0 = 112 + k * 504, L = x0 + 6, R = x0 + 434, X = v => L + (v - br[0]) / (br.at(-1) - br[0]) * (R - L);
      const ax = BLINK.svgEl('g', {}, svg); axes.push(ax);
      BLINK.svgEl('line', {x1: L - 6, x2: R + 6, y1: B, y2: B, stroke: rule, 'stroke-width': 1.5}, ax);
      [.1, .2, .3, .4].forEach(v => BLINK.svgText(ax, X(v), B + 28, v.toFixed(1), {'text-anchor': 'middle', 'font-size': 17, fill: ink3, class: 'mono'}));
      const hd = BLINK.svgEl('g', {}, svg); heads.push(hd);
      BLINK.svgText(hd, x0, 312, p.participant_code, {'font-size': 26, 'font-weight': 700, fill: ink, class: 'disp'});
      BLINK.svgText(hd, x0, 340, `open eyes ≈ ${p.open_mu.toFixed(2)}`, {'font-size': 18, fill: ink3});
      /* the frames: one dot per Normal-trial frame, stacked in its bin */
      p.counts.forEach((n, b) => { for (let j = 0; j < n; j++) {
        const v = br[b] + bw / 2;
        items.push({sx: 270 + rnd() * 1250, sy: 790 + rnd() * 60, ex: X(v), ey: B - pitch / 2 - 1 - j * pitch, d: rnd(), r, c: ink3, c2: open, a: .7, a2: .9, lift: 90 + rnd() * 120, below: v < G}); } });
      /* the copied cut-off, the same line in every panel */
      const gl = BLINK.svgEl('g', {}, svg); guessLines.push(gl);
      BLINK.svgEl('line', {x1: X(G), x2: X(G), y1: T - 4, y2: B, stroke: crit, 'stroke-width': 2.5, 'stroke-dasharray': '7 6'}, gl);
      BLINK.svgText(gl, X(G), T - 12, `${G}`, {'text-anchor': 'middle', 'font-size': 18, fill: crit, 'font-weight': 700, class: 'mono'});
      const sh = BLINK.svgEl('g', {}, svg); shares.push(sh);
      BLINK.svgText(sh, R + 6, 312, pct(p.share_below_guess), {'text-anchor': 'end', 'font-size': 44, 'font-weight': 700, fill: crit, class: 'disp'});
      BLINK.svgText(sh, R + 6, 340, `of open-eye frames below ${G}`, {'text-anchor': 'end', 'font-size': 17, fill: ink2});
      /* their own cut-off, fitted in R from their set-up */
      const ol = BLINK.svgEl('g', {}, svg); ownLines.push(ol);
      BLINK.svgEl('line', {x1: X(p.cutoff), x2: X(p.cutoff), y1: T + 26, y2: B, stroke: ear, 'stroke-width': 2.5}, ol);
      BLINK.svgText(ol, X(p.cutoff) - 8, T + 44, 'own', {'text-anchor': 'end', 'font-size': 18, fill: ear, 'font-weight': 700});
      const ow = BLINK.svgText(svg, x0, 690, `with own cut-off ${p.cutoff.toFixed(3)}: ${pct(p.share_below_own)}`, {'font-size': 20, fill: ear, 'font-weight': 600}); owns.push(ow);
    });
    gsap.set([...guessLines, ...ownLines, ...shares, ...owns, ...heads, ...axes], {opacity: 0});
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    t.to(axes, {opacity: 1, duration: .6, stagger: .1}, .5);
    BLINK.rise(t, heads, .6, {stagger: .12});
    const fly = BLINK.swarm(h, t, {at: .8, dur: 2.6, items, span: .5});
    /* beat 1: the copied line drops into every panel; the frames below it turn red */
    h.beat(t, t.duration());
    const at1 = t.duration();
    guessLines.forEach((g, k) => t.fromTo(g, {opacity: 0, y: -70}, {opacity: 1, y: 0, duration: .8, ease: 'expo.out'}, at1 + k * .12));
    fly.then(t, {at: at1 + .7, dur: 1.1, path: 'line', span: .6, map: it => ({ex: it.ex, ey: it.ey, c2: it.below ? crit : open, d: ((it.ex - 112) % 504) / 504})});
    t.to(shares, {opacity: 1, duration: .6, stagger: .15}, at1 + 1.3);
    /* beat 2: each person's own cut-off, from their own set-up */
    h.beat(t, t.duration());
    const at2 = t.duration();
    ownLines.forEach((g, k) => t.fromTo(g, {opacity: 0, y: -40}, {opacity: 1, y: 0, duration: .7, ease: 'expo.out'}, at2 + k * .12));
    BLINK.rise(t, owns, at2 + .5, {stagger: .12});
  }
});

/* ============================== 4 · set-up: the number is born ============================== */
BLINK.def('setup', {
  halo: {v: .4, x: 40, y: 50},
  html: () => { const S = N.setup, P = S.people[0], P2 = S.people[1];
    return `${BLINK.hd('Your own eyes set your cut-off', 'Two bell curves, eyes closed and eyes open: your cut-off is <b>where they cross</b>.', 'Gaussian mixture')}
    <div class="ro"><small>${P.participant_code}'s own cut-off</small><b class="v">${f3(P.cutoff)}</b>
      <div class="others"><span><i class="me"></i>${P.participant_code}<em>${f3(P.cutoff)}</em></span>
        ${P2 ? `<span><i class="p2"></i>${P2.participant_code}<em>${f3(P2.cutoff)}</em></span>` : ''}
        <span><i class="pop"></i>everyone (population)<em>${f3(S.population_cutoff)}</em></span></div></div><svg class="overlay" viewBox="0 0 1600 900"></svg>`; },
  build(t, h){
    const S = N.setup, P = S.people[0], P2 = S.people[1];
    const svg = h.q('svg.overlay'), css = n => BLINK.cssVar(h, n);
    const L = 150, R = 1150, B = 600, T = 320, xmin = .05, xmax = .42, bw = .01, pitch = 10, r = 4.4;
    const X = v => L + (v - xmin) / (xmax - xmin) * (R - L);
    const ink = css('--ink'), ink2 = css('--ink-2'), ink3 = css('--ink-3'), rule = css('--rule'), cC = css('--closed'), cO = css('--open');
    const axis = BLINK.svgEl('g', {}, svg);
    BLINK.svgEl('line', {x1: L, x2: R, y1: B, y2: B, stroke: rule, 'stroke-width': 1.5}, axis);
    [.1, .2, .3, .4].forEach(v => { BLINK.svgEl('line', {x1: X(v), x2: X(v), y1: B, y2: B + 6, stroke: ink3}, axis);
      BLINK.svgText(axis, X(v), B + 28, v.toFixed(1), {'text-anchor': 'middle', fill: ink3, 'font-size': 17, class: 'mono'}); });
    BLINK.svgText(axis, R, B + 56, 'eye openness (EAR)', {'text-anchor': 'end', fill: ink3, 'font-size': 17});
    /* the frames: each set-up frame is one dot, flying in from the recording strip */
    const level = {}, dots = P.samples.map((v, i) => {
      const k = Math.floor(v / bw), j = level[k] = (level[k] ?? -1) + 1;
      const ex = X((k + .5) * bw), ey = B - pitch / 2 - 1 - j * pitch;
      const sx = 266 + i / (P.samples.length - 1) * 1258, sy = 844 - (v - .06) / .34 * 70;
      const c = BLINK.svgEl('circle', {cx: sx, cy: sy, r, fill: ink3, 'fill-opacity': .55}, svg);
      return {c, v, sx, sy, ex, ey};
    });
    const fly = d => ({u: 0, onUpdate(){ const u = this.targets()[0].u, cx = (d.sx + d.ex) / 2, cy = Math.min(d.sy, d.ey) - 170;
      const x = (1 - u) ** 2 * d.sx + 2 * (1 - u) * u * cx + u * u * d.ex, y = (1 - u) ** 2 * d.sy + 2 * (1 - u) * u * cy + u * u * d.ey;
      d.c.setAttribute('cx', x.toFixed(1)); d.c.setAttribute('cy', y.toFixed(1)); }});
    /* R's two curves, on the same scale as the dots */
    const path = (who, key) => { const nb = who.samples.length * bw;
      return who.density.map((d, i) => `${i ? 'L' : 'M'}${X(d.ear).toFixed(1)},${(B - nb * d[key] * pitch).toFixed(1)}`).join(''); };
    const area = key => path(P, key) + `L${X(P.density.at(-1).ear)},${B}L${X(P.density[0].ear)},${B}Z`;
    const fills = [BLINK.svgEl('path', {d: area('closed'), fill: cC, 'fill-opacity': .1}, svg), BLINK.svgEl('path', {d: area('open'), fill: cO, 'fill-opacity': .1}, svg)];
    svg.insertBefore(fills[1], svg.firstChild); svg.insertBefore(fills[0], svg.firstChild);
    const curves = [BLINK.svgEl('path', {d: path(P, 'closed'), fill: 'none', stroke: cC, 'stroke-width': 3.5, 'stroke-linecap': 'round'}, svg),
                    BLINK.svgEl('path', {d: path(P, 'open'), fill: 'none', stroke: cO, 'stroke-width': 3.5, 'stroke-linecap': 'round'}, svg)];
    const peak = key => P.density.reduce((m, d) => d[key] > m[key] ? d : m, P.density[0]);
    const pc = peak('closed'), po = peak('open'), nb = P.samples.length * bw;
    const topC = Math.min(B - nb * pc.closed * pitch, ...dots.filter(d => d.v < P.cutoff).map(d => d.ey - r));
    const labC = BLINK.svgText(svg, X(pc.ear), topC - 16, 'eyes closed', {'text-anchor': 'middle', fill: cC, 'font-size': 20, 'font-weight': 700});
    const labO = BLINK.svgText(svg, X(po.ear) + 46, B - nb * po.open * pitch + 8, 'eyes open', {fill: cO, 'font-size': 20, 'font-weight': 700});
    /* this person's cut-off: the line, the ring, the pill */
    const cutG = BLINK.svgEl('g', {}, svg);
    BLINK.svgEl('line', {x1: X(P.cutoff), x2: X(P.cutoff), y1: T - 6, y2: B, stroke: ink, 'stroke-width': 2.5}, cutG);
    const ring = BLINK.svgEl('circle', {cx: X(P.cutoff), cy: B, r: 7, fill: 'none', stroke: ink, 'stroke-width': 1.5}, svg);
    const pillLabel = `cut-off ${f3(P.cutoff)}`, pw = pillLabel.length * 11 + 34;
    const pillAt = BLINK.svgEl('g', {transform: `translate(${X(P.cutoff) + 12},${T - 26})`}, svg), pill = BLINK.svgEl('g', {}, pillAt);
    BLINK.svgEl('rect', {x: 0, y: 0, width: pw, height: 38, rx: 19, fill: '#fff', stroke: ink, 'stroke-width': 1.5}, pill);
    BLINK.svgText(pill, pw / 2, 25, pillLabel, {'text-anchor': 'middle', fill: ink, class: 'pill'});
    /* another person: narrower eyes, their own curves, their own cut-off */
    const other = BLINK.svgEl('g', {}, svg);
    if (P2) {
      ['closed', 'open'].forEach(k => BLINK.svgEl('path', {d: path(P2, k), fill: 'none', stroke: ink2, 'stroke-width': 2, 'stroke-dasharray': '6 6'}, other));
      BLINK.svgEl('line', {x1: X(P2.cutoff), x2: X(P2.cutoff), y1: T + 40, y2: B, stroke: ink2, 'stroke-width': 2, 'stroke-dasharray': '6 6'}, other);
      BLINK.svgText(other, X(P2.cutoff) - 10, T + 56, `${P2.participant_code} ${f3(P2.cutoff)}`, {'text-anchor': 'end', fill: ink2, 'font-size': 18, 'font-weight': 600, class: 'mono'});
    }
    const ro = h.q('.ro');
    ro.querySelector('.me').style.background = ink; ro.querySelector('.pop').style.border = `2px solid ${ink3}`;
    if (P2) ro.querySelector('.p2').style.border = `2px dashed ${ink2}`;
    /* ---------- the timeline ---------- */
    gsap.set([...fills, ...curves, labC, labO, cutG, ring, pill, other, axis, ro.querySelector('small'), ro.querySelector('.v'), ...ro.querySelectorAll('.others span')], {opacity: 0});
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    t.to(axis, {opacity: 1, duration: .6}, .6);
    dots.forEach((d, i) => t.to({u: 0}, {...fly(d), u: 1, duration: 1.05, ease: 'power2.inOut'}, .8 + i * .014));
    t.to(dots.map(d => d.c), {attr: {'fill-opacity': .8}, duration: .4}, .8);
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
    dots.forEach(d => t.to(d.c, {attr: {fill: d.v < P.cutoff ? cC : cO}, duration: .4}, at2 + .7 + Math.abs(d.ex - X(P.cutoff)) / 900));
    BLINK.rise(t, [ro.querySelector('small'), ro.querySelector('.v')], at2 + .9, {stagger: .1});
    /* beat 3: another person, another cut-off; and the one-size number */
    h.beat(t, t.duration());
    const at3 = t.duration();
    t.to(dots.map(d => d.c), {attr: {'fill-opacity': .35}, duration: .6}, at3);
    t.fromTo(other, {opacity: 0}, {opacity: 1, duration: .9}, at3 + .2);
    BLINK.rise(t, [...ro.querySelectorAll('.others span')], at3 + .5, {stagger: .15});
  }
});

/* ============================== 5 · one model, six probabilities ============================== */
const STATES = ['Normal', 'Drowsy', 'Distracted', 'Using Phone', 'Eating', 'Drinking'];
BLINK.def('model', {
  halo: {v: .35, x: 72, y: 42},
  html: () => `${BLINK.hd('From numbers to a chance for each behaviour', 'Eleven numbers in; one chance per behaviour out, adding up to 100 %.', 'multinomial logistic model')}
    <div class="cloudcap">Each dot is <b>one second</b>, placed by its eleven numbers and coloured by what the person was really doing. The states form clusters, with overlap.</div>
    <div class="legend">${STATES.map(s => `<span><i data-s="${s}"></i>${s}</span>`).join('')}<span class="unk"><i data-s="Unknown"></i>Unknown: no face seen</span></div>
    <div class="truth"><b>This second was Normal.</b> The model says <em>Using Phone ${Math.round(N.model.example.probabilities['Using Phone'] * 100)} %</em>: a phone was in view.</div>
    <svg class="overlay" viewBox="0 0 1600 900"></svg>`,
  init(h){ h.qa('.legend i').forEach(i => i.style.background = BLINK.stateColor(h, i.dataset.s)); },
  build(t, h){
    BLINK_CLOUD.dim = 0;
    const M = N.model, Ex = M.example, svg = h.q('svg.overlay'), c = n => BLINK.cssVar(h, n);
    const ink = c('--ink'), ink2 = c('--ink-2'), ink3 = c('--ink-3'), rule = c('--rule');
    gsap.set(h.q('.truth'), {opacity: 0});
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    BLINK.rise(t, h.q('.cloudcap'), .9);
    BLINK.rise(t, h.qa('.legend span'), 1.6, {stagger: .06});
    /* ---------- beat 1: one second, through the model ---------- */
    const g = BLINK.svgEl('g', {}, svg);
    const col = (x, title) => BLINK.svgText(g, x, 300, title, {'font-size': 18, 'font-weight': 700, fill: ink});
    const tA = col(112, '1 · its eleven numbers'), tB = col(700, '2 · one score per behaviour'), tC = col(1150, '3 · chances, out of 100');
    /* column A: the features, standardised, as small bars around zero */
    const feats = M.features.map((f, i) => { const y = 336 + i * 31, z = Math.max(-3, Math.min(3, Ex.standardised[f.name] ?? 0)), row = BLINK.svgEl('g', {}, g);
      BLINK.svgText(row, 112, y + 6, f.label, {'font-size': 17, fill: ink2});
      BLINK.svgEl('line', {x1: 520, x2: 520, y1: y - 10, y2: y + 10, stroke: rule}, row);
      const w = z / 3 * 60; BLINK.svgEl('rect', {x: Math.min(520, 520 + w), y: y - 6, width: Math.max(2, Math.abs(w)), height: 12, rx: 3, fill: f.name === 'phone_score' ? c('--phone') : ink3}, row);
      return row; });
    /* column B: one linear score per state (Normal is the reference, 0) */
    const s = Ex.scores, smin = Math.min(...STATES.map(k => s[k])), zero = 975, k = Math.min(9, 140 / Math.max(1, -smin));
    BLINK.svgEl('line', {x1: zero, x2: zero, y1: 320, y2: 680, stroke: rule}, g);
    const rows = STATES.map((st, i) => { const y = 352 + i * 56, row = BLINK.svgEl('g', {}, g), v = s[st];
      BLINK.svgEl('circle', {cx: 708, cy: y - 6, r: 7, fill: BLINK.stateColor(h, st)}, row);
      BLINK.svgText(row, 724, y, st, {'font-size': 19, fill: ink, 'font-weight': 500});
      const bar = BLINK.svgEl('rect', {x: v < 0 ? zero + v * k : zero, y: y - 16, width: Math.max(2, Math.abs(v) * k), height: 18, rx: 3, fill: BLINK.stateColor(h, st), 'fill-opacity': .75}, row);
      BLINK.svgText(row, 990, y, (v >= 0 ? '+' : '−') + Math.abs(v).toFixed(1), {'font-size': 17, fill: ink2, class: 'mono'});
      return {row, bar, y, st}; });
    /* arrows between the columns */
    const arr = (x1, x2, y, l1, l2) => { const a = BLINK.svgEl('g', {}, g);
      BLINK.svgEl('line', {x1, x2: x2 - 4, y1: y, y2: y, stroke: ink, 'stroke-width': 2}, a);
      BLINK.svgEl('path', {d: `M${x2},${y} l-12,-7 v14 z`, fill: ink}, a);
      BLINK.svgText(a, (x1 + x2) / 2, y - 30, l1, {'text-anchor': 'middle', 'font-size': 17, fill: ink2});
      BLINK.svgText(a, (x1 + x2) / 2, y - 10, l2, {'text-anchor': 'middle', 'font-size': 17, fill: ink2}); return a; };
    const a1 = arr(605, 690, 510, 'weights', 'from R'), a2 = arr(1060, 1140, 510, 'turned', 'into %');
    /* column C: 100 dots, split in proportion to R's probabilities (largest remainder) */
    const P = Ex.probabilities, raw = STATES.map(k2 => P[k2] * 100), cnt = raw.map(Math.floor);
    raw.map((v, i) => [v - cnt[i], i]).sort((a, b) => b[0] - a[0]).slice(0, 100 - cnt.reduce((a, b) => a + b, 0)).forEach(([, i]) => cnt[i]++);
    const items = [], rnd = BLINK.seeded(9), per = 25, pitch = 9, pcts = [];
    rows.forEach(({y, st}, i) => {
      for (let j = 0; j < cnt[i]; j++) items.push({sx: 1100 + (rnd() - .5) * 30, sy: 510 + (rnd() - .5) * 30, ex: 1158 + (j % per) * pitch, ey: y - 12 + Math.floor(j / per) * pitch - (Math.ceil(cnt[i] / per) - 1) * pitch / 2 + 2,
        d: (i * 22 + j) / 140, r: 3.6, c: ink3, c2: BLINK.stateColor(h, st), lift: 40 + rnd() * 50});
      pcts.push(BLINK.svgText(g, 1158 + Math.max(1, Math.min(per, cnt[i])) * pitch + 12, y, `${(P[st] * 100).toFixed(P[st] < .001 ? 2 : 1)} %`,
        {'font-size': 19, fill: cnt[i] ? BLINK.stateColor(h, st) : ink3, class: 'mono', 'font-weight': 700}));
    });
    gsap.set(g.children, {opacity: 0});
    h.beat(t, t.duration());
    const at = t.duration();
    t.to(BLINK_CLOUD, {dim: 1.28, duration: .9}, at);
    t.to([h.q('.cloudcap'), h.q('.legend')], {opacity: 0, duration: .5}, at);
    t.to(tA, {opacity: 1, duration: .4}, at + .5);
    t.fromTo(feats, {opacity: 0, x: -14}, {opacity: 1, x: 0, duration: .4, stagger: .05}, at + .6);
    t.to([a1, tB], {opacity: 1, duration: .5}, at + 1.3);
    rows.forEach(({row, bar}, i) => { t.to(row, {opacity: 1, duration: .3}, at + 1.6 + i * .08);
      t.fromTo(bar, {scaleX: 0, transformOrigin: `${zero}px 0px`}, {scaleX: 1, duration: .6, ease: 'expo.out'}, at + 1.6 + i * .08); });
    t.to([a2, tC], {opacity: 1, duration: .5}, at + 2.4);
    BLINK.swarm(h, t, {at: at + 2.5, dur: 2.2, items, span: .45});
    t.to(pcts, {opacity: 1, duration: .4, stagger: .06}, at + 4.2);
    BLINK.rise(t, h.q('.truth'), at + 4.4);
  },
  leave(){ BLINK_CLOUD.dim = 0; }
});

/* ============================== 6 · the params file: every decision, then deleted ============================== */
BLINK.def('params', {
  halo: {v: .3, x: 70, y: 45},
  html: () => {
    const C = N.params.content, E = C.events, r3 = v => +v.toFixed(3), nW = C.model.coefficients.length * C.model.coefficients[0].length;
    const lines = [
      ['{'], [`  "calibrated": ${C.calibrated},`],
      [`  "population": { "ear_threshold": ${r3(C.population.ear_threshold)}, … },`, 'pop'],
      [`  "model": { "coefficients": [${nW} weights], … },`, 'model'],
      [`  "events": { "enter_prob": ${E.enter_prob}, "exit_prob": ${E.exit_prob}, … },`, 'events'],
      [`  "alerts": { … }, "timing": { … }`], ['}']];
    const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
    return `${BLINK.hd('R writes the rulebook; the app only reads it', 'One file, <b>params_v1.json</b>. Its version is saved with every warning.')}
      <div class="datacard"></div><pre class="json">${lines.map(([l, k]) => `<span${k ? ` class="hot" data-k="${k}"` : ''}>${esc(l)}</span>`).join('\n')}</pre>
<svg class="overlay" viewBox="0 0 1600 900"></svg>`;
  },
  build(t, h){
    const svg = h.q('svg.overlay'), ink = BLINK.cssVar(h, '--ink'), ink2 = BLINK.cssVar(h, '--ink-2'), ear = BLINK.cssVar(h, '--ear');
    BLINK.rise(t, h.qa('.hd > *'), .1, {stagger: .12});
    t.fromTo(h.q('.datacard'), {opacity: 0, y: 40}, {opacity: 1, y: 0, duration: 1, ease: 'expo.out'}, .3);
    const spans = h.qa('pre.json span');
    t.fromTo(spans, {opacity: 0, x: -12}, {opacity: 1, x: 0, duration: .35, stagger: .08, ease: 'power2.out'}, .7);
    /* the three fields R fitted, each linked to the slide that showed it being born */
    const links = {pop: ['the population cut-off', 'from the set-ups'], model: ['the model\'s weights', 'from the model'], events: ['the two event cut-offs', 'Ammar shows them']};
    const hot = h.qa('pre.json span.hot');
    const tags = hot.map((sp, i) => { const y = 318 + [...spans].indexOf(sp) * 31 + 20, g = BLINK.svgEl('g', {}, svg);
      BLINK.svgEl('line', {x1: 830, x2: 900, y1: y - 6, y2: y - 6, stroke: ear, 'stroke-width': 2}, g);
      BLINK.svgEl('circle', {cx: 830, cy: y - 6, r: 4, fill: ear}, g);
      const [a, b] = links[sp.dataset.k];
      BLINK.svgText(g, 914, y, a, {'font-size': 22, fill: ink, 'font-weight': 600});
      BLINK.svgText(g, 914 + a.length * 11.4 + 12, y, b, {'font-size': 18, fill: ink2});
      return g; });
    gsap.set(tags, {opacity: 0});
    t.fromTo(tags, {opacity: 0, x: -16}, {opacity: 1, x: 0, duration: .6, stagger: .25, ease: 'expo.out'}, 1.6);
  }
});

})();
