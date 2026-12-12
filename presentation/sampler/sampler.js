/* Blink deck style sampler: one page, three looks x dark/light x two slides.
   The face is MediaPipe's canonical mesh (face-mesh.js); the set-up data is simulated and made in R
   (sample-data.js). Nothing here computes a statistic: the cut-offs and curves come from R. */
(() => {
'use strict';
const Q = new URLSearchParams(location.search);
const LOOK = Q.get('look') || 'night', THEME = Q.get('theme') || 'dark', SLIDE = Q.get('slide') || 'title';
const GLOW = Q.get('glow'), LIGHT = Q.get('light'), CHROME = Q.get('chrome');
const STILL = Q.has('still') || matchMedia('(prefers-reduced-motion: reduce)').matches;
const W = 1600, H = 900, NS = 'http://www.w3.org/2000/svg';
const stage = document.getElementById('stage');
stage.dataset.look = LOOK; stage.dataset.theme = THEME; if (GLOW && LOOK === 'night') stage.dataset.glow = GLOW; if (LIGHT && LOOK === 'night') stage.dataset.light = LIGHT; if (CHROME && LOOK === 'night') stage.dataset.chrome = CHROME; stage.classList.add(LOOK);
const css = n => getComputedStyle(stage).getPropertyValue(n).trim();
const P1 = SAMPLE.people[0], P2 = SAMPLE.people[1], POP = SAMPLE.population_threshold;
const f3 = v => v.toFixed(3);

function fit(){ const s = Math.min(innerWidth / W, innerHeight / H); stage.style.transform = `scale(${s})`; }
addEventListener('resize', fit); fit();

const svgEl = (tag, attrs = {}, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; };
const html = (s) => { const t = document.createElement('template'); t.innerHTML = s.trim(); return t.content; };

/* ============================== the face (Three.js) ============================== */
function face(opts){
  if (!window.THREE) return null;
  const canvas = document.createElement('canvas'); canvas.className = 'gl'; stage.appendChild(canvas);
  const renderer = new THREE.WebGLRenderer({canvas, antialias: true, alpha: true, preserveDrawingBuffer: true});
  renderer.setPixelRatio(Math.min(2, devicePixelRatio || 1)); renderer.setSize(W, H, false);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(24, W / H, 1, 200); camera.position.set(0, 0, 60);
  const F = BLINK_FACE, n = F.points.length;
  const base = new Float32Array(n * 3); F.points.forEach((p, i) => base.set(p, i * 3));
  const pos = base.slice();
  const eyeSet = new Set([...F.upper_right, ...F.lower_right, ...F.upper_left, ...F.lower_left, ...F.ear_right, ...F.ear_left]);
  const lipSet = new Set(F.lips_outer);
  const size = new Float32Array(n), col = new Float32Array(n * 3);
  const cPt = new THREE.Color(css('--pt')), cEye = new THREE.Color(css('--ear'));
  for (let i = 0; i < n; i++) {
    const eye = eyeSet.has(i), lip = lipSet.has(i);
    size[i] = eye ? opts.eyeSize : lip ? opts.ptSize * 1.15 : opts.ptSize * (0.75 + 0.5 * ((i * 7919) % 97) / 97);
    if (!eye && opts.tint) {
      const k = Math.min(1, Math.max(0, (F.points[i][0] + 7.7) / 15.4));
      cPt.clone().lerp(new THREE.Color(opts.tint[0]).lerp(new THREE.Color(opts.tint[1]), k), 0.55).toArray(col, i * 3);
    } else (eye ? cEye : cPt).toArray(col, i * 3);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('size', new THREE.BufferAttribute(size, 1));
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: opts.additive ? THREE.AdditiveBlending : THREE.NormalBlending,
    uniforms: {uPx: {value: renderer.getPixelRatio() * 900}, uSoft: {value: opts.soft}, uAlpha: {value: opts.alpha}},
    vertexShader: `attribute float size; attribute vec3 color; varying vec3 vC; varying float vDepth; uniform float uPx;
      void main(){ vC = color; vec4 mv = modelViewMatrix * vec4(position, 1.0); vDepth = clamp((position.z + 2.5) / 10.0, 0.0, 1.0);
        gl_PointSize = size * uPx / -mv.z; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `varying vec3 vC; varying float vDepth; uniform float uSoft; uniform float uAlpha;
      void main(){ float d = length(gl_PointCoord - 0.5); float a = 1.0 - smoothstep(0.5 - uSoft, 0.5, d);
        if (a < 0.01) discard; gl_FragColor = vec4(vC, a * uAlpha * (0.45 + 0.55 * vDepth)); }`
  });
  const group = new THREE.Group(); scene.add(group);
  if (opts.underglow) {
    const gcol = new Float32Array(n * 3), gsize = new Float32Array(n);
    for (let i = 0; i < n; i++) { const k = Math.min(1, Math.max(0, (F.points[i][0] + 7.7) / 15.4));
      new THREE.Color(opts.underglow[0]).lerp(new THREE.Color(opts.underglow[1]), k).toArray(gcol, i * 3); gsize[i] = opts.ptSize * 5.5; }
    const g2 = new THREE.BufferGeometry(); g2.setAttribute('position', geo.getAttribute('position'));
    g2.setAttribute('size', new THREE.BufferAttribute(gsize, 1)); g2.setAttribute('color', new THREE.BufferAttribute(gcol, 3));
    const m2 = mat.clone(); m2.uniforms = {uPx: {value: mat.uniforms.uPx.value}, uSoft: {value: 0.5}, uAlpha: {value: opts.underglowAlpha || 0.16}};
    group.add(new THREE.Points(g2, m2));
  }
  group.add(new THREE.Points(geo, mat));
  /* the faint triangulation */
  const edges = new Set(), seg = [];
  for (let t = 0; t < F.triangles.length; t += 3) {
    const tri = F.triangles.slice(t, t + 3);
    for (let k = 0; k < 3; k++) { const a = tri[k], b = tri[(k + 1) % 3], key = a < b ? a + '_' + b : b + '_' + a; if (!edges.has(key)) { edges.add(key); seg.push(a, b); } }
  }
  const lineGeo = new THREE.BufferGeometry(); lineGeo.setAttribute('position', geo.getAttribute('position')); lineGeo.setIndex(seg);
  group.add(new THREE.LineSegments(lineGeo, new THREE.LineBasicMaterial({color: cPt, transparent: true, opacity: parseFloat(css('--mesh')), depthWrite: false})));
  /* the two eyes, outlined */
  const loops = [[33, ...F.lower_right, 133, ...F.upper_right.slice().reverse()], [263, ...F.lower_left, 362, ...F.upper_left.slice().reverse()]];
  for (const loop of loops) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', geo.getAttribute('position')); g.setIndex([...loop, loop[0]].flatMap((v, i, a) => i ? [a[i - 1], v] : []));
    group.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({color: cEye, transparent: true, opacity: opts.eyeLine})));
  }
  group.position.set(opts.x, opts.y, 0); group.scale.setScalar(opts.scale); group.rotation.set(opts.pitch || 0, opts.yaw, 0);

  /* the blink: each upper-lid point travels to its lower-lid partner */
  const pairs = [[F.upper_right, F.lower_right], [F.upper_left, F.lower_left]];
  const state = {blink: 0, t: 0};
  function setBlink(b){
    for (const [up, lo] of pairs) up.forEach((u, k) => {
      const l = lo[k];
      for (let a = 0; a < 3; a++) {
        pos[u * 3 + a] = base[u * 3 + a] + (base[l * 3 + a] - base[u * 3 + a]) * b * 0.92;
        pos[l * 3 + a] = base[l * 3 + a] + (base[u * 3 + a] - base[l * 3 + a]) * b * 0.06;
      }
    });
    geo.attributes.position.needsUpdate = true;
  }
  function render(){ setBlink(state.blink); group.rotation.y = opts.yaw + (STILL ? 0 : Math.sin(state.t * .35) * .07); group.rotation.x = (opts.pitch || 0) + (STILL ? 0 : Math.sin(state.t * .23) * .025); renderer.render(scene, camera); }
  function project(i){ const v = new THREE.Vector3(base[i * 3], base[i * 3 + 1], base[i * 3 + 2]); group.updateMatrixWorld(); v.applyMatrix4(group.matrixWorld).project(camera); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; }
  if (!STILL) {
    gsap.ticker.add((time) => { state.t = time; render(); });
    const tl = gsap.timeline({repeat: -1, repeatDelay: 2.6, delay: 1.2});
    tl.to(state, {blink: 1, duration: .09, ease: 'power2.in'}).to(state, {blink: 0, duration: .2, ease: 'power2.out'}, '+=.07');
  } else render();
  return {render, project};
}

/* ============================== the recording strip (Night) ============================== */
function strip(active){
  const box = html(`<div class="strip"><svg></svg></div>`); stage.appendChild(box);
  /* the strip may be full width or a floating panel: draw to its own size */
  const sEl = stage.querySelector('.strip'), SW = sEl.clientWidth || W, inset = CHROME ? 112 - sEl.offsetLeft : SW < W ? 36 : 56;  /* with a frame, labels share the titles' 112 px edge */
  const svg = stage.querySelector('.strip svg');
  svg.setAttribute('viewBox', `0 0 ${SW} 150`); svg.setAttribute('width', SW); svg.setAttribute('height', 150);
  const x0 = inset + 154, x1 = SW - (CHROME ? 36 : inset), y0 = 22, y1 = 92;
  for (let x = x0; x <= x1; x += 48) svgEl('line', {x1: x, x2: x, y1: 14, y2: 100, stroke: css('--grid'), 'stroke-width': 1}, svg);
  const lo = 0.08, hi = 0.38, yv = v => y1 - (v - lo) / (hi - lo) * (y1 - y0);
  /* the trace is P01's own simulated set-up, in order: look ahead, blink, eyes closed */
  const e = P1.ear, step = (x1 - x0) / (e.length - 1);
  const d = e.map((v, i) => `${i ? 'L' : 'M'}${(x0 + i * step).toFixed(1)},${yv(v).toFixed(1)}`).join('');
  svgEl('line', {x1: x0, x2: x1, y1: yv(P1.threshold), y2: yv(P1.threshold), stroke: css('--ink3'), 'stroke-dasharray': '3 5', 'stroke-width': 1}, svg);
  const tr = svgEl('path', {d, fill: 'none', stroke: css('--ear'), 'stroke-width': 1.8, 'stroke-linejoin': 'round'}, svg);
  const lab = (x, y, t, c, w = 600, s = 14, anchor = 'start', fam = 'Inter') => { const tx = svgEl('text', {x, y, fill: c, 'font-size': s, 'font-weight': w, 'font-family': fam, 'text-anchor': anchor}, svg); tx.textContent = t; return tx; };
  lab(inset, 50, 'EAR', css('--ear'), 700, 16);
  lab(inset, 70, 'eye openness', css('--ink3'), 400, 13);
  lab(x1, yv(P1.threshold) - 6, `cut ${f3(P1.threshold)}`, css('--ink3'), 500, 12, 'end', 'Roboto Mono');
  const acts = [['Brain', 'Ahmed'], ['Eyes', 'Ammar'], ['Voice', 'Yasmine'], ['Trial', 'Omar']], aw = (x1 - x0) / 4;
  acts.forEach(([a, who], i) => {
    const on = i === active, x = x0 + i * aw;
    svgEl('rect', {x: x + 2, y: 112, width: aw - 4, height: 3, rx: 1.5, fill: on ? css('--ear') : css('--rule')}, svg);
    lab(x + 2, 138, a, on ? css('--ink') : css('--ink3'), 700, 15);
    lab(x + 2 + (a.length * 9.2) + 10, 138, who, on ? css('--ink2') : css('--ink3'), 400, 15);
  });
  if (!STILL) { const L = tr.getTotalLength(); gsap.fromTo(tr, {strokeDasharray: L, strokeDashoffset: L}, {strokeDashoffset: 0, duration: 3.2, ease: 'power2.inOut', delay: .3}); }
}

/* ============================== the mixture chart (all looks) ============================== */
function mixture(host, look){
  const w = host.clientWidth, h = host.clientHeight;
  const svg = svgEl('svg', {viewBox: `0 0 ${w} ${h}`, width: w, height: h}, host);
  const serif = look === 'paper', fam = serif ? '"Sampler Serif", serif' : look === 'aurora' ? 'Geist, sans-serif' : 'Inter, sans-serif';
  const mono = serif ? fam : '"Roboto Mono", monospace';
  const L = 70, R = w - 30, T = serif ? 84 : 40, B = 380, xmin = 0.05, xmax = 0.42;
  const X = v => L + (v - xmin) / (xmax - xmin) * (R - L);
  const bw = 0.01, bins = {}; P1.ear.forEach(v => { const k = Math.floor(v / bw); bins[k] = (bins[k] || 0) + 1; });
  const dens = Object.entries(bins).map(([k, c]) => [k * bw, c / (P1.ear.length * bw)]);
  const ymax = Math.max(...dens.map(d => d[1]), ...P1.open_d, ...P1.closed_d) * 1.08;
  const Y = v => B - v / ymax * (B - T);
  const defs = svgEl('defs', {}, svg);
  if (serif) {
    const p = svgEl('pattern', {id: 'hatch', width: 6, height: 6, patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(45)'}, defs);
    svgEl('line', {x1: 0, y1: 0, x2: 0, y2: 6, stroke: css('--ink3'), 'stroke-width': 1.4}, p);
  }
  if (look === 'aurora') { const f = svgEl('filter', {id: 'glow', x: '-20%', y: '-20%', width: '140%', height: '140%'}, defs); svgEl('feGaussianBlur', {stdDeviation: 5, result: 'b'}, f); const m = svgEl('feMerge', {}, f); svgEl('feMergeNode', {in: 'b'}, m); svgEl('feMergeNode', {in: 'SourceGraphic'}, m); }
  const txt = (x, y, t, o = {}) => { const e = svgEl('text', {x, y, fill: o.c || css('--ink2'), 'font-size': o.s || 15, 'font-family': o.f || fam, 'font-weight': o.w || 400, 'text-anchor': o.a || 'start', 'font-style': o.i ? 'italic' : 'normal'}, svg); e.textContent = t; return e; };
  /* axis */
  if (serif) svgEl('rect', {x: L, y: T, width: R - L, height: B - T, fill: 'none', stroke: css('--ink'), 'stroke-width': 1}, svg);
  else svgEl('line', {x1: L, x2: R, y1: B, y2: B, stroke: css('--rule'), 'stroke-width': 1}, svg);
  [0.1, 0.2, 0.3, 0.4].forEach(v => { svgEl('line', {x1: X(v), x2: X(v), y1: B, y2: B + (serif ? -6 : 6), stroke: serif ? css('--ink') : css('--ink3')}, svg); txt(X(v), B + 26, v.toFixed(1), {a: 'middle', c: css('--ink3'), f: mono, s: serif ? 17 : 14}); });
  txt((L + R) / 2, B + 48, serif ? 'eye aspect ratio, EAR' : 'eye openness (EAR)', {a: 'middle', c: css('--ink3'), s: serif ? 18 : 14, i: serif});
  /* histogram of the 115 set-up frames */
  const bars = dens.map(([x, d]) => svgEl('rect', {x: X(x) + 1, y: Y(d), width: X(x + bw) - X(x) - 2, height: B - Y(d),
    fill: serif ? 'url(#hatch)' : look === 'aurora' ? (THEME === 'dark' ? 'rgba(255,255,255,.16)' : 'rgba(13,17,32,.12)') : css('--ink3'),
    'fill-opacity': look === 'night' ? .32 : 1, stroke: serif ? css('--ink3') : 'none', 'stroke-width': serif ? .8 : 0}, svg));
  /* the two curves R fitted */
  const curve = (arr, color, dash) => {
    const d = P1.grid.map((g, i) => `${i ? 'L' : 'M'}${X(g).toFixed(1)},${Y(arr[i]).toFixed(1)}`).join('');
    if (!serif) svgEl('path', {d: d + `L${X(P1.grid.at(-1))},${B}L${X(P1.grid[0])},${B}Z`, fill: color, 'fill-opacity': look === 'aurora' ? .16 : .12}, svg);
    return svgEl('path', {d, fill: 'none', stroke: color, 'stroke-width': serif ? 2 : 3, 'stroke-dasharray': dash || 'none', 'stroke-linecap': 'round', filter: look === 'aurora' ? 'url(#glow)' : 'none'}, svg);
  };
  const cC = curve(P1.closed_d, css('--closed'), serif ? '6 5' : null), cO = curve(P1.open_d, css('--open'));
  const peak = (arr) => { let m = 0; arr.forEach((v, i) => { if (v > arr[m]) m = i; }); return [X(P1.grid[m]), Y(arr[m])]; };
  const [cx, cy] = peak(P1.closed_d), [ox, oy] = peak(P1.open_d);
  txt(cx + (serif ? 30 : -6), cy - (serif ? 46 : 16), 'eyes closed', {a: 'middle', c: css('--closed'), w: 600, s: serif ? 19 : 16, i: serif});
  txt(ox + 40, oy - 2, 'eyes open', {c: css('--open'), w: 600, s: serif ? 19 : 16, i: serif});
  /* population (dashed) and personal (the number) */
  svgEl('line', {x1: X(POP), x2: X(POP), y1: T + 70, y2: B, stroke: css('--ink3'), 'stroke-dasharray': '4 6', 'stroke-width': 1.5}, svg);
  txt(X(POP) - 10, T + 62, `population ${f3(POP)}`, {a: 'end', c: css('--ink3'), f: mono, s: serif ? 17 : 14, i: serif});
  const tokC = css('--token');
  const cut = svgEl('line', {x1: X(P1.threshold), x2: X(P1.threshold), y1: T - 6, y2: B, stroke: tokC, 'stroke-width': serif ? 1.6 : 2}, svg);
  const tg = svgEl('g', {transform: `translate(${X(P1.threshold)},${T - 6})`}, svg);
  if (serif) {
    const a = svgEl('text', {x: 10, y: -30, fill: tokC, 'font-size': 21, 'font-family': fam, 'font-style': 'italic'}, tg); a.textContent = `cut-off c = ${f3(P1.threshold)}`;
    const b = svgEl('text', {x: 10, y: -8, fill: css('--ink3'), 'font-size': 17, 'font-family': fam, 'font-style': 'italic'}, tg); b.textContent = 'where the curves cross';
  } else {
    const label = `your cut-off ${f3(P1.threshold)}`, pw = label.length * 9.4 + 28;
    svgEl('rect', {x: 12, y: -2, width: pw, height: 34, rx: 17, fill: look === 'night' ? css('--bg') : 'none', stroke: tokC, 'stroke-width': 1.5, filter: look === 'aurora' ? 'url(#glow)' : 'none'}, tg);
    const t = svgEl('text', {x: 12 + pw / 2, y: 21, fill: tokC, 'font-size': 15, 'font-family': '"Roboto Mono", monospace', 'font-weight': 600, 'text-anchor': 'middle'}, tg); t.textContent = label;
  }
  /* the second beat: the same rule gives each person their own number */
  const ny = h - 40;
  svgEl('line', {x1: L, x2: R, y1: ny, y2: ny, stroke: serif ? css('--ink') : css('--rule'), 'stroke-width': 1}, svg);
  txt(L, B + 90, serif ? 'Each driver, their own cut-off' : 'Same rule, different people, different cut-offs', {c: css('--ink'), w: serif ? 400 : 600, s: serif ? 20 : 16, i: serif});
  const marks = [[POP, 'population', css('--ink3'), 'dash'], [P2.threshold, P2.code, css('--ink2')], [P1.threshold, P1.code, tokC]];
  /* labels alternate below / above the line so close values never collide */
  marks.forEach(([v, name, c, dash], i) => {
    svgEl('circle', {cx: X(v), cy: ny, r: dash ? 5 : 7, fill: dash ? css('--bg') : c, stroke: c, 'stroke-width': 1.5}, svg);
    const below = i % 2 === 0;
    svgEl('line', {x1: X(v), x2: X(v), y1: ny + (below ? 9 : -9), y2: ny + (below ? 14 : -14), stroke: c, 'stroke-width': 1}, svg);
    txt(dash ? X(v) + 6 : X(v), below ? ny + 28 : ny - 18, `${name} ${f3(v)}`, {a: dash ? 'end' : 'middle', c, f: mono, s: serif ? 17 : 14, w: 500});
  });
  if (!STILL) {
    const tl = gsap.timeline({delay: .4});
    tl.from(bars, {attr: {y: B, height: 0}, duration: .7, ease: 'expo.out', stagger: .025});
    for (const p of [cC, cO]) { const len = p.getTotalLength(); tl.fromTo(p, {strokeDasharray: len, strokeDashoffset: len}, {strokeDashoffset: 0, duration: 1.1, ease: 'power2.inOut'}, '-=.6'); }
    tl.from([cut, tg], {y: -40, opacity: 0, duration: .8, ease: 'expo.out'});
  }
}

/* ============================== compositions ============================== */
const team = ['Ahmed', 'Ammar', 'Yasmine', 'Omar'];
const TITLE_LINE = 'Every alert is a <em>statistical decision.</em>';
const MIX = {h: '23 seconds to learn your eyes',
  p: 'Look ahead, blink, then close your eyes for three seconds. R fits <b>two bell curves</b> to that one person\'s eye openness. Their cut-off is <b>where the curves cross</b>.',
  f: 'two-Gaussian mixture (mclust, model V) · cut-off c: w₁φ(c; μ₁, σ₁) = w₂φ(c; μ₂, σ₂)',
  stamp: 'Simulated: shows the method, not a result'};

const build = {
  night: {
    light(slide){
      if (!LIGHT) return;
      if (LIGHT === 'key') { stage.append(html(`<div class="light key"><div class="grain"></div></div>`)); return; }
      if (LIGHT === 'halo') {
        const spots = slide === 'title'
          ? [[760, 40, 760, 720, 'radial-gradient(closest-side, rgba(150,195,250,.55), rgba(150,195,250,.18) 55%, rgba(150,195,250,0))'],
             [820, 330, 420, 360, 'radial-gradient(closest-side, rgba(214,140,180,.12), rgba(214,140,180,0))']]
          : [[560, 20, 1100, 760, 'radial-gradient(closest-side, rgba(150,195,250,.40), rgba(150,195,250,0))']];
        stage.append(html(`<div class="light halo">${spots.map(([x, y, w, h, bg]) => `<i style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;background:${bg}"></i>`).join('')}<div class="grain"></div></div>`));
        return;
      }
      /* ribbon: P01's own set-up trace (the same data as the strip), smoothed, stretched across the slide */
      const e = P1.ear, sm = e.map((_, i) => { const a = e.slice(Math.max(0, i - 3), i + 4); return a.reduce((x, y) => x + y, 0) / a.length; });
      const path = (y0, amp, phase) => sm.map((v, i) => { const x = -80 + i / (sm.length - 1) * (W + 160); const y = y0 - (v - 0.2) * amp + Math.sin(i / 9 + phase) * 26; return `${i ? 'L' : 'M'}${x.toFixed(1)},${y.toFixed(1)}`; }).join('');
      const y0 = slide === 'title' ? 735 : 745;
      stage.append(html(`<div class="light ribbon"><svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}">
        <defs><linearGradient id="rib" x1="0" x2="1"><stop offset="0" stop-color="#E7A9C9"/><stop offset=".5" stop-color="#B9B4F0"/><stop offset="1" stop-color="#8CC4F5"/></linearGradient>
        <linearGradient id="rib2" x1="0" x2="1"><stop offset="0" stop-color="#9ED8C4"/><stop offset="1" stop-color="#A9CDF3"/></linearGradient></defs>
        <path d="${path(y0, 1500, 0)}" fill="none" stroke="url(#rib)" stroke-width="120" stroke-linecap="round" opacity=".55"/>
        <path d="${path(y0 - 40, 1100, 2)}" fill="none" stroke="url(#rib2)" stroke-width="70" stroke-linecap="round" opacity=".38"/>
      </svg><div class="grain"></div></div>`));
    },
    glow(spots){ if (!GLOW) return; stage.append(html(`<div class="glow">${spots.map(([x, y, w, h, r, v]) => `<i style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;transform:rotate(${r}deg);background:var(${v})"></i>`).join('')}</div>`));
      if (!STILL) gsap.utils.toArray('.glow i').forEach((e, i) => gsap.to(e, {x: i % 2 ? 40 : -40, y: i % 2 ? -24 : 24, duration: 10 + i * 2, yoyo: true, repeat: -1, ease: 'sine.inOut'})); },
    title(){
      this.glow([[700, 120, 620, 300, -16, '--g1'], [1080, 90, 640, 380, 14, '--g2'], [860, 470, 700, 250, 6, '--g3'], [40, 560, 560, 220, -6, '--g4']]);
      this.light('title');
      stage.append(html(`<div class="bar"><b>Blink</b><span>Advanced Statistics · December 2026</span><span class="r rec"><i></i>params v1 · simulated</span></div>
        <div class="title"><h1>Blink</h1><p>${TITLE_LINE}</p></div>
        <div class="who">${team.map((t, i) => `<span><b>${['Brain', 'Eyes', 'Voice', 'Trial'][i]}</b>${t}</span>`).join('')}</div>`));
      face({x: 9.6, y: 1.6, scale: 1.02, yaw: -0.72, pitch: 0.06, ptSize: 0.3, eyeSize: 0.52, soft: 0.12, alpha: 0.95, additive: false, eyeLine: 0.9, tint: GLOW === 'rich' ? ['#B0487F', '#2F6FC0'] : null, underglow: LIGHT === 'halo' ? ['#E58BBE', '#7DB4F5'] : null, underglowAlpha: 0.06});
      strip(0);
      if (!STILL) gsap.from('.title h1, .title p, .who', {opacity: 0, y: 26, filter: 'blur(8px)', duration: 1.2, stagger: .12, ease: 'expo.out', delay: .2});
    },
    mixture(){
      /* the light matches the curves: pink behind "eyes closed" (left), blue behind "eyes open" (right) */
      this.glow([[600, 300, 520, 360, -10, '--g1'], [1150, 60, 520, 460, 12, '--g2'], [-80, 120, 560, 300, 8, '--g3'], [380, 520, 520, 200, -4, '--g4']]);
      this.light('mixture');
      stage.append(html(`${GLOW || LIGHT ? '<div class="card"></div>' : ''}<div class="bar"><b>Blink</b><span>The brain · Ahmed</span><span class="r rec"><i></i>params v1 · simulated</span></div>
        <h2 class="slide-h">${MIX.h}</h2><p class="slide-p">${MIX.p}</p><div class="formula">${MIX.f}</div><div class="stamp">${MIX.stamp}</div><div class="chart"></div>`));
      mixture(stage.querySelector('.chart'), 'night'); strip(0);
    }
  },
  aurora: {
    sky(){ stage.append(html(`<div class="layer sky"><i></i><i></i><i></i><i></i></div><div class="layer vignette"></div><div class="layer grain"></div>`));
      if (!STILL) gsap.utils.toArray('.sky i').forEach((e, i) => gsap.to(e, {xPercent: i % 2 ? 8 : -8, yPercent: i % 2 ? -6 : 6, rotation: '+=' + (i % 2 ? 6 : -6), duration: 9 + i * 2, yoyo: true, repeat: -1, ease: 'sine.inOut'})); },
    title(){
      this.sky();
      face({x: 0, y: 3.4, scale: 1.0, yaw: -0.18, pitch: 0.08, ptSize: THEME === 'dark' ? 0.5 : 0.28, eyeSize: THEME === 'dark' ? 0.8 : 0.46, soft: THEME === 'dark' ? 0.5 : 0.14, alpha: THEME === 'dark' ? 0.9 : 0.85, additive: THEME === 'dark', eyeLine: 0.7});
      stage.append(html(`<div class="title"><h1>Blink</h1><p>${TITLE_LINE}</p></div><div class="who">${team.join('  ·  ')}  ·  Advanced Statistics 2026</div>`));
      if (!STILL) gsap.from('.title h1, .title p, .who', {opacity: 0, y: 30, filter: 'blur(14px)', duration: 1.6, stagger: .15, ease: 'expo.out', delay: .3});
    },
    mixture(){
      this.sky();
      stage.append(html(`<div class="card"></div><h2 class="slide-h">${MIX.h}</h2><p class="slide-p">${MIX.p}</p><div class="formula">${MIX.f}</div><div class="stamp">${MIX.stamp}</div><div class="chart"></div>`));
      mixture(stage.querySelector('.chart'), 'aurora');
    }
  },
  paper: {
    frame(n){ stage.append(html(`<div class="head"><span>Blink: a driver monitor in which every decision is statistical</span><span>Advanced Statistics, 2026</span></div>
      <div class="foot"><span>Ahmed · Ammar · Yasmine · Omar</span><span>${n}</span></div>`)); },
    title(){
      this.frame(1);
      stage.append(html(`<div class="title"><h1>Blink</h1><p>Every alert is a statistical decision.</p></div>
        <div class="authors">Ahmed, Ammar, Yasmine and Omar<small>Advanced Statistics · December 2026</small></div>
        <div class="abstract"><b>Abstract.</b> A laptop webcam measures a seated driver. Every cut-off and weight the app applies is estimated in R, fitted to each person, checked for calibration, and tested on people the model never saw.</div>`));
      const fc = face({x: 8.9, y: 1.1, scale: 0.94, yaw: -0.38, pitch: 0.02, ptSize: 0.24, eyeSize: 0.36, soft: 0.1, alpha: 1, additive: false, eyeLine: 1});
      if (fc) {
        fc.render();
        const ov = svgEl('svg', {viewBox: `0 0 ${W} ${H}`, width: W, height: H, style: 'position:absolute;inset:0;pointer-events:none'}); stage.appendChild(ov);
        const notes = [[159, 1330, 250, '1', 'six eye points'], [1, 1330, 470, '2', 'head turn and nod'], [14, 1330, 640, '3', 'mouth opening']];
        notes.forEach(([i, lx, ly, k, t]) => {
          const [px, py] = fc.project(i);
          svgEl('circle', {cx: px, cy: py, r: 5, fill: 'none', stroke: css('--ink'), 'stroke-width': 1.2}, ov);
          svgEl('polyline', {points: `${px + 6},${py} ${lx - 40},${ly - 6} ${lx - 14},${ly - 6}`, fill: 'none', stroke: css('--ink'), 'stroke-width': .9}, ov);
          stage.append(html(`<div class="anno" style="left:${lx - 10}px;top:${ly - 17}px"><i>${k}</i>${t}</div>`));
        });
        stage.append(html(`<div class="figcap" style="left:880px;top:770px;width:640px"><b>Fig. 1.</b> The canonical face: 468 measured points, a generic average face. No video is kept, only these numbers.</div>`));
      }
      if (!STILL) gsap.from('.title h1, .title p, .authors, .abstract, .anno, .figcap', {opacity: 0, y: 14, duration: 1, stagger: .08, ease: 'expo.out', delay: .2});
    },
    mixture(){
      this.frame(4);
      stage.append(html(`<h2 class="slide-h">${MIX.h}<small>The personal set-up</small></h2><p class="slide-p">${MIX.p}</p><div class="formula">${MIX.f.replace('two-Gaussian', 'A two-Gaussian')}</div><div class="stamp">${MIX.stamp}</div><div class="chart"></div>
        <div class="figcap" style="left:720px;top:700px;width:780px"><b>Fig. 4.</b> One simulated driver's 115 set-up frames (hatched), the two curves R fitted, and the cut-off where they cross. Below: the same rule gives each driver their own number.</div>`));
      mixture(stage.querySelector('.chart'), 'paper');
    }
  }
};
document.fonts.ready.then(() => { build[LOOK][SLIDE].call(build[LOOK]); document.body.dataset.ready = '1'; });
})();
