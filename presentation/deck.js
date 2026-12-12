(() => {
'use strict';
const slides = window.BLINK_SLIDES;
const main = slides.filter(s => !s.backup);
const defs = new Map();
const params = new URLSearchParams(location.search);
const MODE = params.has('print') ? 'print' : params.has('presenter') ? 'presenter' : 'deck';
const reduce = MODE !== 'deck' || matchMedia('(prefers-reduced-motion: reduce)').matches;
const W = 1600, H = 900;
const BLINK = window.BLINK = {
  def(id, definition) { defs.set(id, definition); },
  async transition(fromInfo, toInfo) {
    if (reduce) return;
    const cover = el('div', 'handoff');
    cover.textContent = toInfo.speaker + ' · ' + toInfo.act;
    document.querySelector('.stage').append(cover);
    await gsap.fromTo(cover, {opacity: 0}, {opacity: 1, duration: .35});
    // Resolve under the opaque cover so the new slide appears during the fade-in.
    gsap.to(cover, {opacity: 0, duration: .35, onComplete: () => cover.remove()});
  }
};

function el(tag, cls, html) {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (html != null) node.innerHTML = html;
  return node;
}

function makeStage(host) {
  const stage = el('div', 'stage');
  const S = {stage};
  for (const name of ['dim', 'slides', 'readout', 'strip']) {
    S[name] = el('div', name);
    stage.append(S[name]);
  }
  host.append(stage);
  if (MODE !== 'print') {
    new ResizeObserver(() => {
      const k = Math.min(host.clientWidth / W, host.clientHeight / H);
      stage.style.transform = `translate(-50%, -50%) scale(${k})`;
    }).observe(host);
  }
  return S;
}

function helpers(S, root, def){
  const h = {
    root, def, S, reduce, W, H,
    q: s => root.querySelector(s),
    qa: s => [...root.querySelectorAll(s)],
    pauses: [],
    state: {},
    beat(t, at){ t.addPause(at, () => BLINK._tell && BLINK._tell()); h.pauses.push(at); },
    ro(rows){ S.readout.innerHTML = rows.map(([l, v, c]) => `<div><span>${l}</span><b class="${c || ''}">${v}</b></div>`).join(''); },
    roShow(t, at = .2){ t.fromTo(S.readout, {opacity: 0, y: 16}, {opacity: 1, y: 0, duration: .8}, at); },
    capIn(t, target, at = .15){ t.fromTo(target, {opacity: 0}, {opacity: 1, duration: .25}, at); },
    sound: name => sound(name),
    countUp(t, target, to, at, digits = 3, dur = .9){
      const o = {v: 0};
      t.fromTo(o, {v: 0}, {v: to, duration: dur, ease: 'power2.out', onUpdate(){ target.textContent = o.v.toFixed(digits); }, onComplete(){ target.textContent = to.toFixed(digits); }}, at);
    },
    type(t, target, text, at, dur){
      const o = {n: 0};
      t.fromTo(o, {n: 0}, {n: text.length, duration: dur || text.length * .055, ease: 'none', onUpdate(){ target.textContent = text.slice(0, Math.round(o.n)); }}, at);
    },
    wave(t, bars, at, dur){
      t.to(bars, {scaleY: () => .25 + Math.random() * .85, duration: .14, ease: 'none', repeat: Math.max(1, Math.round(dur / .14)), yoyo: true, stagger: {each: .03, from: 'random'}}, at)
       .to(bars, {scaleY: .15, duration: .3}, at + dur);
    }
  };
  return h;
}

/* ---------- sound: short tones from WebAudio, off until M ---------- */
let audio = null, soundOn = false;
function sound(name){
  if (!soundOn || MODE !== 'deck') return;
  try {
    audio = audio || new AudioContext();
    const now = audio.currentTime, tones = {tick: [[880, .05, .04]], lock: [[660, .0, .1], [990, .09, .16]], whoosh: [[220, 0, .25]], soft: [[520, 0, .08]]}[name] || [[600, 0, .06]];
    for (const [f, at, len] of tones) {
      const o = audio.createOscillator(), g = audio.createGain();
      o.type = 'sine'; o.frequency.value = f;
      g.gain.setValueAtTime(0, now + at); g.gain.linearRampToValueAtTime(.08, now + at + .01); g.gain.exponentialRampToValueAtTime(.0001, now + at + len);
      o.connect(g).connect(audio.destination); o.start(now + at); o.stop(now + at + len + .05);
    }
  } catch (e) { /* sound is optional */ }
}

function identify(node, info) {
  node.dataset.act = info.act;
  node.dataset.speaker = info.speaker;
}

function mount(S, info, final) {
  S.h?.timeline.kill();
  S.h?.def.leave?.(S.h);
  const def = defs.get(info.id);
  identify(S.stage, info);
  const root = el('section', 'slide', def.html(info));
  root.id = 's-' + info.id;
  root.setAttribute('aria-label', info.title);
  const old = S.slides.firstElementChild;
  S.slides.replaceChildren(root);
  if (old && S.drift && BLINK.leave) { old.classList.add('ghost'); S.slides.append(old); BLINK.leave(old); }
  S.drift = false;
  S.dim.style.opacity = def.dim ?? 0;
  S.readout.replaceChildren();
  gsap.set(S.readout, {opacity: 0});
  const h = S.h = helpers(S, root, def);
  h.info = info;
  h.index = slides.indexOf(info);
  def.init?.(h);
  const t = h.timeline = gsap.timeline({paused: true, defaults: {ease: 'expo.out'}});
  def.build?.(t, h);
  if (final) {
    t.progress(1).pause();
    def.draw?.(h, 1e9);
  } else {
    t.play();
  }
  if (MODE !== 'presenter') BLINK3D.show(S.stage, info.id, final);
  BLINK.decorate?.(S, info, h, final);
  return h;
}

function runPrint(host) {
  for (const info of slides) mount(makeStage(host), info, true);
  document.fonts.ready.then(() => document.body.dataset.ready = '1');
}

function runDeck(host) {
  const S = makeStage(host);
  let current, h, busy = false, presenter, returnTo;
  const clock = {start: 0, since: 0, spent: {}};
  const notes = el('aside', 'notes');
  const overview = el('nav', 'overview');
  const toastEl = el('div', 'toast');
  toastEl.setAttribute('role', 'status');
  notes.hidden = overview.hidden = toastEl.hidden = true;
  document.body.append(notes, overview);
  S.stage.append(toastEl);
  let toastTimer;
  function toast(text) {
    clearTimeout(toastTimer);
    toastEl.textContent = text;
    toastEl.hidden = false;
    toastTimer = setTimeout(() => toastEl.hidden = true, 2600);
  }

  function adjacent(delta) {
    return current.backup ? returnTo : main[main.indexOf(current) + delta];
  }
  function tell() {
    if (!current || !presenter || presenter.closed) return;
    presenter.postMessage({blink: 'state', id: current.id, next: adjacent(1)?.id, clock}, '*');
  }
  BLINK._tell = tell;

  async function go(info, end = false) {
    if (busy || !info) return;
    closeLive();
    busy = true;
    try {
      if (current && current.speaker !== info.speaker) {
        await BLINK.transition(current, info);
        if (clock.start) {
          const now = Date.now();
          const name = current.speaker;
          clock.spent[name] = (clock.spent[name] || 0) + now - clock.since;
          clock.since = now;
        }
      }
      if (!current?.backup && info.backup) returnTo = current || main.at(-1);
      S.drift = !!current && current.speaker === info.speaker && current !== info;
      current = info;
      identify(document.body, info);
      h = mount(S, info, reduce || end);
      notes.innerHTML = `<h2>${info.title} · ${info.speaker}</h2>${info.notes}`;
      sound('soft');
      try { history.replaceState(null, '', '#' + (h.index + 1)); } catch { /* file URL */ }
      tell();
    } finally {
      busy = false;
    }
  }
  if (!reduce) gsap.ticker.add(() => h?.def.draw?.(h, performance.now()));

  function next() {
    if (!current || busy) return;
    if (!clock.start) {
      clock.start = clock.since = Date.now();
      tell();
    }
    const t = h.timeline;
    if (t.time() >= t.duration()) return go(adjacent(1));
    if (!t.paused()) {
      const stop = h.pauses.find(p => p > t.time());
      t.pause().seek(stop ?? t.duration(), false);
    } else {
      t.play();
      sound('tick');
    }
  }
  const back = () => go(adjacent(-1), true);
  BLINK.next = next;
  BLINK.go = index => go(slides[index]);

  for (const info of slides) {
    const button = el('button');
    button.textContent = `${info.act} · ${info.title} · ${info.speaker}`;
    button.onclick = () => { overview.hidden = true; go(info); };
    overview.append(button);
  }

  // Chrome can fire iframe load even for a refused connection. Require a
  // loopback response as well as frame load, both under the same deadline.
  let live;
  function closeLive() {
    if (!live) return;
    clearTimeout(live.timer);
    live.controller.abort();
    live.panel.remove();
    live = null;
    window.focus();
  }
  function openLive() {
    if (!current.live) return;
    const url = new URL(BLINK_CONFIG.liveUrl);
    if (!['localhost', '127.0.0.1', '[::1]'].includes(url.hostname) ||
        !['http:', 'https:'].includes(url.protocol)) return toast('Use a local Blink Lab address');
    notes.hidden = true;
    const panel = el('div', 'live', '<button>Back to deck</button>');
    const frame = el('iframe');
    frame.title = 'Blink Lab';
    frame.hidden = true;
    const controller = new AbortController();
    const attempt = live = {panel, controller};
    function fallback() {
      if (live !== attempt) return;
      closeLive();
      go(current);
      toast('Blink Lab not answering: showing the replay');
    }
    attempt.timer = setTimeout(fallback, 4000);
    panel.querySelector('button').onclick = closeLive;
    const loaded = new Promise(resolve => frame.onload = resolve);
    frame.src = url.href;
    panel.append(frame);
    S.stage.append(panel);
    const probe = fetch(url, {mode: 'no-cors', cache: 'no-store', signal: controller.signal});
    Promise.all([probe, loaded]).then(() => {
      if (live !== attempt) return;
      clearTimeout(attempt.timer);
      frame.hidden = false;
    }, fallback);
  }

  function key(k) {
    if (!current || busy) return;
    if (k === 'escape') {
      notes.hidden = overview.hidden = true;
      closeLive();
      return true;
    }
    if (live && k !== 'l' || !overview.hidden && k !== 'o') return;
    switch (k) {
      case 'arrowright': case ' ': case 'pagedown': case 'enter': next(); break;
      case 'arrowleft': case 'pageup': case 'backspace': back(); break;
      case 'home': go(main[0]); break;
      case 'end': go(main.at(-1), true); break;
      case 'r': go(current); break;
      case 'n': notes.hidden = !notes.hidden; break;
      case 'o':
        notes.hidden = true;
        overview.hidden = !overview.hidden;
        if (!overview.hidden) overview.children[h.index].focus();
        break;
      case 'f':
        if (document.fullscreenElement) document.exitFullscreen();
        else document.documentElement.requestFullscreen?.().catch(() => toast('Press F in the deck window'));
        break;
      case 'b': toast(document.body.classList.toggle('bright') ? 'Bright room on' : 'Bright room off'); break;
      case 'm': soundOn = !soundOn; toast(soundOn ? 'Sound on' : 'Sound off'); sound('soft'); break;
      case 'l': live ? closeLive() : openLive(); break;
      case 's':
        if (presenter && !presenter.closed) presenter.focus();
        else presenter = window.open('?presenter', 'blink-presenter', 'width=1280,height=800');
        if (!presenter) toast('Allow pop-ups for the presenter window');
        break;
      default: return false;
    }
    return true;
  }
  addEventListener('keydown', e => {
    if (!e.metaKey && !e.ctrlKey && !e.altKey && key(e.key.toLowerCase())) e.preventDefault();
  });
  addEventListener('message', e => {
    if (!presenter || e.source !== presenter) return;
    if (e.data?.blink === 'hello') tell();
    if (e.data?.blink === 'key') key(e.data.key);
  });
  S.stage.onclick = e => {
    if (current && !live && !e.target.closest('button, a, input, .live')) {
      e.clientX < innerWidth / 3 ? back() : next();
    }
  };
  go(slides[Number(location.hash.slice(1)) - 1] || main[0]);
}

function runPresenter(host) {
  document.title = 'Blink presenter';
  host.innerHTML = `<div id="current"></div><aside>
    <div>Total <time id="total"></time></div><div id="speaker"></div>
    <time id="budget"></time><h2 id="title"></h2><div id="notes">Press S in the deck.</div>
    <h3 id="next"></h3><div id="preview"></div></aside>`;
  const $ = id => document.getElementById(id);
  const now = makeStage($('current')), preview = makeStage($('preview'));
  const budgets = {};
  for (const s of main) budgets[s.speaker] = (budgets[s.speaker] || 0) + Math.round(s.minutes * 60000);
  let clock, info;
  function format(ms) {
    const seconds = Math.floor(ms / 1000);
    return [Math.floor(seconds / 60), seconds % 60].map(n => String(n).padStart(2, '0')).join(':');
  }
  function tick() {
    if (!clock) return;
    const time = Date.now(), limit = budgets[info.speaker];
    const elapsed = (clock.spent[info.speaker] || 0) + (clock.since ? time - clock.since : 0);
    $('total').textContent = format(clock.start ? time - clock.start : 0);
    $('budget').textContent = limit ? format(elapsed) + ' / ' + format(limit) : '';
    $('budget').className = elapsed > limit ? 'over' : elapsed >= limit * .85 ? 'near' : '';
  }
  addEventListener('message', e => {
    if (!window.opener || e.source !== window.opener || e.data?.blink !== 'state') return;
    clock = e.data.clock;
    if (info?.id !== e.data.id) {
      info = slides.find(s => s.id === e.data.id);
      identify(document.body, info);
      mount(now, info, true);
      $('speaker').textContent = info.speaker;
      $('title').textContent = info.title;
      $('notes').innerHTML = info.notes;
      const next = slides.find(s => s.id === e.data.next);
      $('next').textContent = next ? 'Next · ' + next.title : 'End of talk';
      $('preview').hidden = !next;
      if (next) mount(preview, next, true);
    }
    tick();
  });
  addEventListener('keydown', e => {
    if (window.opener && !e.metaKey && !e.ctrlKey && !e.altKey) {
      window.opener.postMessage({blink: 'key', key: e.key.toLowerCase()}, '*');
      e.preventDefault();
    }
  });
  setInterval(tick, 250);
  window.opener?.postMessage({blink: 'hello'}, '*');
}

addEventListener('DOMContentLoaded', () => {
  document.body.classList.add(MODE);
  const host = document.getElementById('viewport');
  ({deck: runDeck, print: runPrint, presenter: runPresenter})[MODE](host);
});
})();
