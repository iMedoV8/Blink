/* The face: MediaPipe's canonical mesh (face-mesh.js, a generic average face) as points in Three.js.
   BLINKFACE.scene(opts) returns a BLINK3D scene that assembles the face from a scattered cloud
   (eyes first), draws the eye outlines and blinks; every blink also dips the recording strip.
   update(dt, t) is driven by elapsed time, so t = 1e6 gives the final frame (print, reduced motion). */
(() => {
'use strict';
if (!window.THREE || !window.BLINK_FACE) return;
const F = window.BLINK_FACE, n = F.points.length;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const ease = u => 1 - Math.pow(1 - u, 4);                       /* quartic out: fast arrival, soft landing */
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

/* a fixed scatter: every point starts somewhere on a wide shell around the face */
const scatter = new Float32Array(n * 3);
for (let i = 0; i < n; i++) {
  const th = rnd() * Math.PI * 2, ph = Math.acos(2 * rnd() - 1), r = 26 + rnd() * 34;
  scatter.set([r * Math.sin(ph) * Math.cos(th), r * Math.sin(ph) * Math.sin(th) * .7, r * Math.cos(ph) - 10], i * 3);
}
const eyeSet = new Set([...F.upper_right, ...F.lower_right, ...F.upper_left, ...F.lower_left, ...F.ear_right, ...F.ear_left]);
const eyeC = [0, 1, 2].map(a => [...eyeSet].reduce((s, i) => s + F.points[i][a], 0) / eyeSet.size);
const dist = F.points.map(p => Math.hypot(p[0] - eyeC[0], (p[1] - eyeC[1]) * 1.3, p[2] - eyeC[2]));
const dmax = Math.max(...dist);
const edges = (() => { const seen = new Set(), seg = [];
  for (let t = 0; t < F.triangles.length; t += 3) for (let k = 0; k < 3; k++) {
    const a = F.triangles[t + k], b = F.triangles[t + (k + 1) % 3], key = a < b ? a * 1000 + b : b * 1000 + a;
    if (!seen.has(key)) { seen.add(key); seg.push(a, b); } }
  return seg; })();
const loops = [[33, ...F.lower_right, 133, ...F.upper_right.slice().reverse()], [263, ...F.lower_left, 362, ...F.upper_left.slice().reverse()]];
const pairs = [[F.upper_right, F.lower_right], [F.upper_left, F.lower_left]];

const VS = `attribute float size; attribute vec3 color; attribute float alpha; varying vec3 vC; varying float vA; varying float vD; uniform float uPx;
  void main(){ vC = color; vA = alpha; vec4 mv = modelViewMatrix * vec4(position, 1.0); vD = clamp((position.z + 2.5) / 10.0, 0.0, 1.0);
    gl_PointSize = size * uPx / -mv.z; gl_Position = projectionMatrix * mv; }`;
const FS = `varying vec3 vC; varying float vA; varying float vD; uniform float uSoft; uniform float uAlpha;
  void main(){ float d = length(gl_PointCoord - 0.5); float a = 1.0 - smoothstep(0.5 - uSoft, 0.5, d);
    if (a < 0.01) discard; gl_FragColor = vec4(vC, a * vA * uAlpha * (0.45 + 0.55 * vD)); }`;

window.BLINKFACE = {scene(o = {}){
  const opt = Object.assign({x: 9.6, y: 1.6, scale: 1.02, yaw: -.72, pitch: .06, pt: .3, eye: .52, assemble: 2.6, firstBlink: 3.4, every: 4.6, closeAt: null,
    start: 'shell', delay: 0, startYaw: null, yawFn: null, gridW: 18, gridH: 13.5}, o);
  if (opt.startYaw == null) opt.startYaw = opt.start === 'grid' ? 0 : opt.yaw - .9;
  /* 'grid': the points start as a flat camera frame (26 x 18 cells), in reading order, facing the camera */
  let start = scatter;
  if (opt.start === 'grid') {
    start = new Float32Array(n * 3);
    const order = [...Array(n).keys()].sort((a, b) => (F.points[b][1] - F.points[a][1]) || (F.points[a][0] - F.points[b][0]));
    order.forEach((i, k) => { const c = k % 26, r = Math.floor(k / 26);
      start.set([(c - 12.5) * opt.gridW / 26 / opt.scale, (8.5 - r) * opt.gridH / 18 / opt.scale, 4], i * 3); });
  }
  let pos, base, alpha, geo, glowGeo, lineMat, eyeMats = [], group, lastBlink = -1, blinkT = -1;
  return {
    init(scene, camera, renderer){
      camera.fov = 24; camera.position.set(0, 0, 60); camera.updateProjectionMatrix();
      const ink = new THREE.Color('#4A5869'), eyeCol = new THREE.Color('#2F6FC0'), pink = new THREE.Color('#E58BBE'), sky = new THREE.Color('#7DB4F5');
      base = new Float32Array(n * 3); F.points.forEach((p, i) => base.set(p, i * 3));
      pos = start.slice(); alpha = new Float32Array(n);
      const size = new Float32Array(n), col = new Float32Array(n * 3), gsize = new Float32Array(n), gcol = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) {
        const e = eyeSet.has(i), k = clamp((F.points[i][0] + 7.7) / 15.4);
        size[i] = e ? opt.eye : opt.pt * (.75 + .5 * ((i * 7919) % 97) / 97);
        (e ? eyeCol : ink).toArray(col, i * 3);
        pink.clone().lerp(sky, k).toArray(gcol, i * 3); gsize[i] = opt.pt * 5.5;
      }
      const px = renderer.getPixelRatio() * 900;
      geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      geo.setAttribute('size', new THREE.BufferAttribute(size, 1));
      geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
      geo.setAttribute('alpha', new THREE.BufferAttribute(alpha, 1));
      glowGeo = new THREE.BufferGeometry();
      glowGeo.setAttribute('position', geo.getAttribute('position'));
      glowGeo.setAttribute('size', new THREE.BufferAttribute(gsize, 1));
      glowGeo.setAttribute('color', new THREE.BufferAttribute(gcol, 3));
      glowGeo.setAttribute('alpha', geo.getAttribute('alpha'));
      const mk = (soft, a) => new THREE.ShaderMaterial({transparent: true, depthWrite: false, vertexShader: VS, fragmentShader: FS,
        uniforms: {uPx: {value: px}, uSoft: {value: soft}, uAlpha: {value: a}}});
      group = new THREE.Group(); scene.add(group);
      group.add(new THREE.Points(glowGeo, mk(.5, .06)));
      const lineGeo = new THREE.BufferGeometry(); lineGeo.setAttribute('position', geo.getAttribute('position')); lineGeo.setIndex(edges);
      lineMat = new THREE.LineBasicMaterial({color: ink, transparent: true, opacity: 0, depthWrite: false});
      group.add(new THREE.LineSegments(lineGeo, lineMat));
      for (const loop of loops) {
        const g = new THREE.BufferGeometry(); g.setAttribute('position', geo.getAttribute('position'));
        g.setIndex([...loop, loop[0]].flatMap((v, i, a) => i ? [a[i - 1], v] : []));
        const m = new THREE.LineBasicMaterial({color: eyeCol, transparent: true, opacity: 0}); eyeMats.push(m);
        group.add(new THREE.LineSegments(g, m));
      }
      group.add(new THREE.Points(geo, mk(.12, .95)));
      group.position.set(opt.x, opt.y, 0); group.scale.setScalar(opt.scale);
    },
    update(dt, t){
      const final = t > 1e5, p = final ? 1 : clamp((t - opt.delay) / opt.assemble), grid = opt.start === 'grid';
      /* 1 · assemble: eyes first, the rim last (from a grid: every point at once, in a wave) */
      for (let i = 0; i < n; i++) {
        const q = ease(clamp((p * 1.7 - .7 * dist[i] / dmax) / 1));
        for (let a = 0; a < 3; a++) pos[i * 3 + a] = start[i * 3 + a] + (base[i * 3 + a] - start[i * 3 + a]) * q;
        alpha[i] = grid ? .55 + .45 * q : clamp(q * 1.4);
      }
      lineMat.opacity = .1 * clamp((p - .75) / .25);
      eyeMats.forEach(m => m.opacity = .9 * clamp((p - .55) / .3));
      /* 2 · blink: on a schedule after assembly, or a slow final close */
      let b = 0;
      if (!final && t > opt.firstBlink + opt.delay) {
        const k = Math.floor((t - opt.firstBlink - opt.delay) / opt.every);
        if (k !== lastBlink) { lastBlink = k; blinkT = opt.firstBlink + opt.delay + k * opt.every; window.BLINK?.blinkStrip?.(); }
        const u = (t - blinkT) / .34; if (u >= 0 && u <= 1) b = u < .3 ? ease(u / .3) : 1 - ease((u - .3) / .7);
      }
      if (opt.closeAt != null) b = Math.max(b, final ? 1 : ease(clamp((t - opt.closeAt) / 1.4)));
      if (b) for (const [up, lo] of pairs) up.forEach((ui, k) => { const li = lo[k];
        for (let a = 0; a < 3; a++) { const U = base[ui * 3 + a], L = base[li * 3 + a]; pos[ui * 3 + a] = U + (L - U) * b * .92; pos[li * 3 + a] = L + (U - L) * b * .06; } });
      geo.attributes.position.needsUpdate = true; geo.attributes.alpha.needsUpdate = true;
      /* 3 · life: a slow turn while assembling, then breathing */
      const settle = final ? 1 : ease(clamp((t - opt.delay) / (opt.assemble + .6)));
      group.rotation.y = opt.startYaw + (opt.yaw - opt.startYaw) * settle + (final ? 0 : Math.sin(t * .32) * .06 * settle) + (opt.yawFn ? opt.yawFn() : 0);
      group.rotation.x = opt.pitch + (final ? 0 : Math.sin(t * .21) * .02);
    },
    dispose(){ geo?.dispose(); glowGeo?.dispose(); }
  };
}};
if (window.BLINK3D) {
  BLINK3D.scene('title', BLINKFACE.scene());
  BLINK3D.scene('pixels', BLINKFACE.scene({start: 'grid', x: 6, y: 1, scale: .95, yaw: -.32, delay: 1.1, assemble: 2.4, firstBlink: 2.6}));
  window.BLINK_HEAD = {yaw: 0};
  BLINK3D.scene('head', BLINKFACE.scene({x: 8.6, y: 2.4, scale: .82, yaw: -.1, assemble: 1.8, firstBlink: 2.4, every: 5.2, yawFn: () => BLINK_HEAD.yaw}));
  BLINK3D.scene('close', BLINKFACE.scene({x: 9.6, y: 1.6, assemble: 2.6, firstBlink: 3.4, every: 99, closeAt: 6.2}));
}
})();
