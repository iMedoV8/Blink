/* Backup slides B1 to B6: quiet, for the doctor's questions (CHOREOGRAPHY.md). Text follows docs/statistics.md;
   numbers come from BLINK_NUMBERS. */
(() => {
'use strict';
const N = window.BLINK_NUMBERS;
const f2 = v => v.toFixed(2);
const page = (title, body, extra = '') => `<h2 class="s-h" style="width:900px">${title}</h2><div class="bk">${body}</div>${extra}`;
const quiet = (t, h) => { BLINK.rise(t, h.q('.s-h'), .05); BLINK.rise(t, h.qa('.bk > *'), .2, {stagger: .06}); };

BLINK.def('b-frames', {
  html: () => page('Why never the frame', `
    <p>Ten frames a second from one face are almost copies of each other. Twenty-four thousand frames from one person are <b>not</b> twenty-four thousand independent observations.</p>
    <p>Counting frames as units would make every interval far too narrow and every test far too confident. So the unit is the <b>trial, the event or the person</b>: accuracy per trial, intervals by resampling people (cluster bootstrap), and event counts from the events table, never from frames.</p>
    <p>Slide 15 shows the cost of the wrong unit on our simulated study.</p>`),
  build: quiet
});

BLINK.def('b-samplesize', {
  html: () => page('How many people?', `
    <p>Before any volunteer, R simulated studies of different sizes and measured how wide the 95% interval for accuracy comes out. <b>More people narrow it slowly</b>, roughly with the square root of their number.</p>
    <div class="s-stamp" style="position:static;margin-top:18px">${N.samplesize.label}</div>`, '<div class="datacard"></div><svg class="overlay" viewBox="0 0 1600 900"></svg>'),
  build(t, h){
    quiet(t, h);
    const rows = N.samplesize.rows, svg = h.q('svg.overlay'), ink = BLINK.cssVar(h, '--ink'), ink3 = BLINK.cssVar(h, '--ink-3'), ear = BLINK.cssVar(h, '--ear');
    const L = 760, R = 1440, T = 180, B = 560, nmin = rows[0].n_people, nmax = rows.at(-1).n_people, wmax = Math.max(...rows.map(r => r.half_width_pp)) * 1.15;
    const X = n => L + (n - nmin) / (nmax - nmin) * (R - L), Y = w => B - w / wmax * (B - T);
    BLINK.svgEl('line', {x1: L - 20, x2: R + 20, y1: B, y2: B, stroke: BLINK.cssVar(h, '--rule')}, svg);
    BLINK.svgText(svg, L - 20, T - 24, 'half-width of the 95% interval, percentage points', {'font-size': 14, fill: ink3});
    const path = BLINK.svgEl('path', {d: rows.map((r, i) => `${i ? 'L' : 'M'}${X(r.n_people)},${Y(r.half_width_pp)}`).join(''), fill: 'none', stroke: ear, 'stroke-width': 3}, svg);
    rows.forEach(r => { BLINK.svgEl('circle', {cx: X(r.n_people), cy: Y(r.half_width_pp), r: 7, fill: ink}, svg);
      BLINK.svgText(svg, X(r.n_people), Y(r.half_width_pp) - 16, `± ${r.half_width_pp.toFixed(1)}`, {'text-anchor': 'middle', 'font-size': 14, fill: ink, class: 'mono', 'font-weight': 600});
      BLINK.svgText(svg, X(r.n_people), B + 26, `${r.n_people} people`, {'text-anchor': 'middle', 'font-size': 14, fill: ink3}); });
    BLINK.drawPath(t, path, .4, 1);
  }
});

BLINK.def('b-logistic', {
  html: () => page('Why one multinomial logistic model', `
    <p><b>Small data, honest probabilities.</b> With 10 to 12 people, a model with eleven inputs and six states is about as much as the data can carry. Its output is a probability for every state, which we then check for calibration (slide 16).</p>
    <p><b>It travels.</b> Its weights fit in the params file; Python applies them with one softmax, and nothing is learned on the laptop.</p>
    <p><b>It can be read.</b> Each weight says how a feature moves the odds of a state against Normal.</p>
    <p>A random forest is on the list of optional extras, compared on the same leave-one-person-out folds; it is not part of the plan.</p>`),
  build: quiet
});

BLINK.def('b-missing', {
  html: () => page('Missing data and Unknown', `
    <p><b>No face, no guess.</b> When fewer than half the frames in a second show a face, that second has no features and its state is <b>Unknown</b>, never Normal.</p>
    <p><b>Missing is NULL, never 0.</b> A measurement the camera could not make is stored empty; a 0 would claim the eyes were shut.</p>
    <p><b>No hand seen:</b> the hand distances take a fill value (the 95th percentile of observed distances, "hand far away"), set in R and exported, so Python fills the same way.</p>
    <p>In the headline accuracy, Unknown counts as wrong, and it is also reported on its own.</p>`),
  build: quiet
});

BLINK.def('b-prereg', {
  html: () => { const O = N.outside; return page('Fixed in advance, tested outside', `
    <p><b>The analysis plan is written before the study</b> (docs/statistics.md) and tagged in git before the first volunteer. Anything decided later is labelled exploratory. The tag is not set yet: it waits for the outside training data.</p>
    <p><b>Outside test:</b> a second public dataset (UTA-RLDD), people filmed by someone else, never used for training. On the simulated version: AUC ${f2(O.auc)}, Drowsy events in ${Math.round(O.recall_drowsy * 100)}% of drowsy videos, ${O.n_videos} videos.</p>
    <div class="s-stamp" style="position:static;margin-top:18px">${O.label}</div>`); },
  build: quiet
});

BLINK.def('b-formulas', {
  html: () => page('The formulas', `<dl class="fx">
    <dt>Eye openness</dt><dd>EAR = (‖p₂ − p₆‖ + ‖p₃ − p₅‖) / (2 ‖p₁ − p₄‖)</dd>
    <dt>Personal cut-off</dt><dd>two-Gaussian mixture; c solves w₁φ(c; μ₁, σ₁) = w₂φ(c; μ₂, σ₂)</dd>
    <dt>Six states</dt><dd>P(k | x) = exp(βₖ·x) / Σⱼ exp(βⱼ·x), Normal as reference</dd>
    <dt>Events</dt><dd>open when p ≥ p_enter, close when p &lt; p_exit, length ≥ the minimum</dd>
    <dt>Fair accuracy</dt><dd>leave one person out; 95% percentile interval from resampling people</dd>
    <dt>H1</dt><dd>Wilcoxon signed-rank on per-person differences in false alarms</dd>
    <dt>H2</dt><dd>repeated-measures correlation of eye closure and KSS within people</dd>
    <dt>Challenge</dt><dd>Clopper–Pearson exact interval; Beta(1, 1) → Beta(1 + right, 1 + wrong)</dd></dl>`),
  build: quiet
});
})();
