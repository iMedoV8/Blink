// One transparent background renderer shared by all registered scenes.
(() => {
  'use strict';
  const scenes = new Map();
  const params = new URLSearchParams(location.search);
  const printing = params.has('print');
  let renderer, active, scene, camera, elapsed;
  let ratio = Math.min(devicePixelRatio || 1, 1.75);
  let frames = 0, accumulated = 0;
  const api = window.BLINK3D = {
    ok: !!window.THREE && !params.has('nogl') && !params.has('presenter'),
    scene(id, hooks) { scenes.set(id, hooks); },
    show
  };

  function frame(time, ms) {
    // Lower resolution in two steps if frames consistently take over 24 ms.
    accumulated += ms;
    if (++frames === 120) {
      if (accumulated / frames > 24 && ratio > .75) {
        ratio = ratio > 1 ? 1 : .75;
        renderer.setPixelRatio(ratio);
      }
      frames = accumulated = 0;
    }
    const dt = ms / 1000;
    elapsed += dt;
    active.update?.(dt, elapsed);
    renderer.render(scene, camera);
  }

  function clear() {
    gsap.ticker.remove(frame);
    active?.dispose?.();
    renderer?.domElement.remove();
    active = scene = camera = null;
  }

  function show(stage, id, final) {
    clear();
    if (!api.ok || !scenes.has(id)) return;
    if (!renderer) {
      try {
        renderer = new THREE.WebGLRenderer({alpha: true, antialias: true, preserveDrawingBuffer: printing});
        renderer.setPixelRatio(ratio);
        renderer.setSize(1600, 900, false);
        renderer.domElement.className = 'gl';
      } catch {
        api.ok = false;
        return;
      }
    }
    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(42, 16 / 9, .1, 100);
    camera.position.z = 5;
    elapsed = 0;
    active = scenes.get(id);
    active.init(scene, camera, renderer);
    stage.prepend(renderer.domElement);
    active.update?.(0, final ? 1e6 : 0);
    renderer.render(scene, camera);
    if (printing) {
      const still = new Image();
      still.className = 'gl';
      still.alt = '';
      still.src = renderer.domElement.toDataURL();
      stage.prepend(still);
      clear();
    } else if (!final) gsap.ticker.add(frame);
  }
})();
