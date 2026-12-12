(() => {
  const placeholder = {
    html: info => `<h1>${info.title}</h1><div>${info.speaker} · <code>${info.id}</code></div><p>placeholder</p>`,
    build(t, h) {
      h.capIn(t, h.q('h1'), 0);
      h.beat(t, t.duration());
      t.fromTo(h.q('p'), {opacity: 0}, {opacity: 1, duration: .25});
    }
  };

  BLINK.def('title', placeholder);
  BLINK.def('problem', placeholder);
  BLINK.def('boundary', placeholder);
  BLINK.def('setup', placeholder);
  BLINK.def('model', placeholder);
  BLINK.def('params', placeholder);
  BLINK.def('pixels', placeholder);
  BLINK.def('ear', placeholder);
  BLINK.def('head', placeholder);
  BLINK.def('window', placeholder);
  BLINK.def('cutoffs', placeholder);
  BLINK.def('escalation', placeholder);
  BLINK.def('event', placeholder);
  BLINK.def('lopo', placeholder);
  BLINK.def('bootstrap', placeholder);
  BLINK.def('reliability', placeholder);
  BLINK.def('hypotheses', placeholder);
  BLINK.def('challenge', placeholder);
  BLINK.def('close', placeholder);
  BLINK.def('b-frames', placeholder);
  BLINK.def('b-samplesize', placeholder);
  BLINK.def('b-logistic', placeholder);
  BLINK.def('b-missing', placeholder);
  BLINK.def('b-prereg', placeholder);
  BLINK.def('b-formulas', placeholder);
})();
