/* Slide 5: 600 simulated one-second windows (BLINK_NUMBERS.model.embedding, the first three principal
   components computed in R) start as one grey cloud and separate into the six states. The slide can dim
   the cloud through BLINK_CLOUD.dim (0..1). Driven by elapsed time; t = 1e6 is the final frame. */
(() => {
'use strict';
if (!window.THREE || !window.BLINK3D || !window.BLINK_NUMBERS) return;
const E = BLINK_NUMBERS.model.embedding, n = E.length;
const COL = {'Normal': '#009E73', 'Drowsy': '#CC79A7', 'Distracted': '#E69F00', 'Using Phone': '#D55E00', 'Eating': '#C9B800', 'Drinking': '#56B4E9'};
window.BLINK_CLOUD = {dim: 0};
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ease = u => 1 - Math.pow(1 - u, 4);
BLINK3D.scene('model', (() => {
  let pos, start, end, col, c0, c1, geo, mat, group, delay;
  return {
    init(scene, camera, renderer){
      camera.fov = 24; camera.position.set(0, 0, 60); camera.updateProjectionMatrix();
      let seed = 21; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
      start = new Float32Array(n * 3); end = new Float32Array(n * 3); pos = new Float32Array(n * 3);
      col = new Float32Array(n * 3); c0 = new THREE.Color('#8A8F98'); c1 = []; delay = new Float32Array(n);
      const size = new Float32Array(n), alpha = new Float32Array(n).fill(1);
      E.forEach((p, i) => {
        const th = rnd() * 6.283, ph = Math.acos(2 * rnd() - 1), r = 1.6 * Math.cbrt(rnd());
        start.set([r * Math.sin(ph) * Math.cos(th), r * Math.sin(ph) * Math.sin(th), r * Math.cos(ph)], i * 3);
        end.set([p.x * 6, p.y * 6, p.z * 6], i * 3);
        c1.push(new THREE.Color(COL[p.state] || '#8A8F98')); delay[i] = rnd() * .45; size[i] = .34 + rnd() * .12;
      });
      pos.set(start);
      geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
      geo.setAttribute('size', new THREE.BufferAttribute(size, 1));
      geo.setAttribute('alpha', new THREE.BufferAttribute(alpha, 1));
      mat = new THREE.ShaderMaterial({transparent: true, depthWrite: false,
        uniforms: {uPx: {value: renderer.getPixelRatio() * 900}, uA: {value: 1}},
        vertexShader: `attribute float size; attribute vec3 color; varying vec3 vC; uniform float uPx;
          void main(){ vC = color; vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_PointSize = size * uPx / -mv.z; gl_Position = projectionMatrix * mv; }`,
        fragmentShader: `varying vec3 vC; uniform float uA; void main(){ float d = length(gl_PointCoord - 0.5); float a = 1.0 - smoothstep(0.38, 0.5, d); if (a < 0.01) discard; gl_FragColor = vec4(vC, a * uA * 0.9); }`});
      group = new THREE.Group(); group.add(new THREE.Points(geo, mat)); scene.add(group);
      group.position.set(8.6, 2.6, 0); group.rotation.x = .25;
    },
    update(dt, t){
      const final = t > 1e5;
      for (let i = 0; i < n; i++) {
        const u = final ? 1 : ease(clamp((t - .7 - delay[i] * 1.6) / 1.9));
        for (let a = 0; a < 3; a++) pos[i * 3 + a] = start[i * 3 + a] + (end[i * 3 + a] - start[i * 3 + a]) * u;
        c0.clone().lerp(c1[i], clamp(u * 1.3)).toArray(col, i * 3);
      }
      geo.attributes.position.needsUpdate = true; geo.attributes.color.needsUpdate = true;
      group.rotation.y = final ? .6 : .6 + t * .12;
      mat.uniforms.uA.value = 1 - .78 * BLINK_CLOUD.dim;
    },
    dispose(){ geo?.dispose(); mat?.dispose(); }
  };
})());
})();
