(() => {
  const $ = (selector) => document.querySelector(selector);
  const world = $("#world");
  const bli = $("#bli");
  const canvas = $("#cv");
  const ctx = canvas.getContext("2d");
  const states = ["Normal", "Drowsy", "Distracted", "Using Phone", "Eating", "Drinking"];
  const colors = {
    Normal: "#009E73", Drowsy: "#CC79A7", Distracted: "#E69F00",
    "Using Phone": "#D55E00", Eating: "#F0E442", Drinking: "#56B4E9", Unknown: "#8A8F98",
  };
  const iconPaths = {
    Normal: '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    Drowsy: '<path d="M3 3l18 18M10.6 6.1A10 10 0 0 1 12 6c6 0 10 6 10 6a17 17 0 0 1-3 3.6M6.4 7.4A16 16 0 0 0 2 12s4 7 10 7a10 10 0 0 0 4-.9"/>',
    Distracted: '<path d="M8 3 4 7l4 4M4 7h16M16 21l4-4-4-4M20 17H4"/>',
    "Using Phone": '<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/>',
    Eating: '<path d="M6 3v7a2 2 0 0 0 2 2v9M10 3v7M16 3c-2 2-2 6 0 8h1v10"/>',
    Drinking: '<path d="M7 8h10l-1.5 13h-7zM6 8l2-5h8l2 5"/>',
    Unknown: '<circle cx="12" cy="12" r="9" stroke-dasharray="3 3"/>',
  };
  const icon = (name, size = 22) => `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${iconPaths[name] || iconPaths.Unknown}</svg>`;
  const steps = [
    { title: "The camera: processed locally", target: "pC", text: "Blink Live processes each camera frame on this computer. The frame is used for measurements and is not saved to the study database." },
    { title: "The state, with its evidence", target: "pS", text: "The current state is shown beside its probability, time in state, and the measured eye openness. Missing values stay marked as —." },
    { title: "All six probabilities", target: "pP", text: "These bars show the detector's current probabilities for each state. When probabilities are unavailable, the screen shows — instead of inventing a value." },
    { title: "Warnings and recent events", target: "pE", text: "The warning band uses the detector's current alert level. Recent events come from events opened during this run." },
    { title: "The last 65 seconds", target: "pR", text: "The recording strip shows the real state, EAR, yaw, and pitch history. Gaps indicate missing face measurements." },
    { title: "Python measures. R decides.", target: "pL", text: "Python extracts measurements. The R-produced parameter file supplies the decision cut-offs. Blink stores rows in SQLite; it does not save video." },
    { title: "A calm warning band", target: "pB", text: "This band reflects the live alert level. Acknowledge acts on the running detector; the tour does not trigger a sample warning." },
  ];
  let data = null;
  let tourIndex = -1;
  let tourTimer = null;
  let tourToken = 0;
  const history = [];
  const maxHistory = 260;

  $("#rows").innerHTML = states.map((name) => `<div class="r"><span>${icon(name, 16)} ${name}</span><u><s></s></u><em>—</em></div>`).join("");
  $("#chips")?.remove();
  $("#pC .tag").textContent = "camera · processed locally";
  $("#ff").textContent = "waiting for data";
  $("#cT").textContent = "Blink Live · overview";
  $("#tx").textContent = "The full screen shows the camera, live state, six probabilities, recent events, a 65-second trace, and the Python → R pipeline. Start Bli’s tour to zoom into each panel.";
  $("#cN").textContent = "Overview";
  $(".fine").textContent = "Student prototype. Not a safety device. Never use while driving. Live or replay data only.";
  $("#chips")?.remove();
  $("#world").classList.remove("f");
  $("#pB").className = "p q";
  $("#bT").textContent = "Waiting for a camera frame";
  $("#bL").textContent = "Blink Live · starting";
  $("#sN").textContent = "Unknown";
  $("#sI").innerHTML = icon("Unknown", 40);
  $("#nP").textContent = "—";
  $("#nT").textContent = "—";
  $("#nE").textContent = "—";
  $("#evs").textContent = "No events yet";
  $("#rd").textContent = "EAR — · yaw — · pitch —";
  $("#sv").dataset.empty = "true";

  const callAction = (action) => {
    if (window.blinkBridge) window.blinkBridge.sendAction(action);
  };
  $("#ack").addEventListener("click", () => callAction("acknowledge"));
  $("#bk").addEventListener("click", () => goTour(Math.max(0, tourIndex - 1)));
  $("#nx").addEventListener("click", advanceTour);
  $("#overview").addEventListener("click", showOverview);
  $("#hideTour").addEventListener("click", hideTourCard);
  $("#showTour").addEventListener("click", showTourCard);
  $("#au").addEventListener("click", () => {
    if (tourTimer) {
      clearInterval(tourTimer);
      tourTimer = null;
      $("#au").textContent = "▶ Auto tour";
    } else {
      if (tourIndex < 0) goTour(0);
      $("#au").textContent = "❚❚ Pause tour";
      tourTimer = setInterval(advanceTour, 7000);
    }
  });

  const panelRects = {
    pB: { x: 40, y: 28, w: 1520, h: 76 }, pS: { x: 40, y: 130, w: 360, h: 300 },
    pC: { x: 420, y: 130, w: 760, h: 520 }, pP: { x: 1200, y: 130, w: 360, h: 300 },
    pE: { x: 1200, y: 450, w: 360, h: 200 }, pR: { x: 40, y: 672, w: 1000, h: 208 },
    pL: { x: 1060, y: 672, w: 500, h: 208 },
  };
  const camera = (rect, duration = 1.1, padding = 58) => {
    const areaHeight = window.innerHeight - $("#card").offsetHeight - 22;
    const scale = Math.min(window.innerWidth / (rect.w + padding * 2), areaHeight / (rect.h + padding), 2.2);
    world.style.transitionDuration = `${duration}s`;
    world.style.transform = `translate(${window.innerWidth / 2 - (rect.x + rect.w / 2) * scale}px,${areaHeight / 2 + 8 - (rect.y + rect.h / 2) * scale}px) scale(${scale})`;
    return scale;
  };
  function showOverview() {
    tourToken++;
    tourIndex = -1;
    if (tourTimer) clearInterval(tourTimer);
    tourTimer = null;
    $("#au").textContent = "▶ Auto tour";
    $("#cT").textContent = "Blink Live · overview";
    $("#cN").textContent = "Overview";
    $("#tx").textContent = "The full screen shows the camera, live state, six probabilities, recent events, a 65-second trace, and the Python → R pipeline. Start Bli’s tour to zoom into each panel.";
    $("#bk").disabled = true;
    $("#nx").textContent = "Start tour →";
    document.querySelectorAll(".dots button").forEach((button) => button.classList.remove("on"));
    document.querySelectorAll(".p").forEach((panel) => panel.classList.remove("on"));
    world.classList.remove("f");
    const scale = camera({ x: 0, y: 0, w: 1600, h: 900 }, 0.55, 0);
    moveBli({ x: 34, y: 20, w: 120, h: 78 }, scale);
  }
  function hideTourCard() {
    showOverview();
    $("#card").style.display = "none";
    $("#showTour").style.display = "block";
    const scale = camera({ x: 0, y: 0, w: 1600, h: 900 }, 0.55, 0);
    moveBli({ x: 34, y: 20, w: 120, h: 78 }, scale);
  }
  function showTourCard() {
    $("#card").style.display = "block";
    $("#showTour").style.display = "none";
    showOverview();
  }
  function finishTour() {
    if (tourTimer) clearInterval(tourTimer);
    tourTimer = null;
    hideTourCard();
  }
  function advanceTour() {
    if (tourIndex < 0) goTour(0);
    else if (tourIndex === steps.length - 1) finishTour();
    else goTour(tourIndex + 1);
  }
  const moveBli = (rect, scale) => {
    bli.style.transform = `translate(${rect.x + rect.w / 2 - 42}px,${rect.y - 12}px) scale(${Math.min(1.35, 1 / scale)})`;
  };
  async function goTour(index) {
    const current = ((index % steps.length) + steps.length) % steps.length;
    const token = ++tourToken;
    const step = steps[current];
    tourIndex = current;
    $("#cT").textContent = step.title;
    $("#cN").textContent = `${current + 1} / ${steps.length}`;
    $("#tx").textContent = step.text;
    $("#nx").textContent = current === steps.length - 1 ? "Finish tour →" : "Next →";
    $("#bk").disabled = current === 0;
    document.querySelectorAll(".dots button").forEach((button, index) => button.classList.toggle("on", index === current));
    world.classList.add("f");
    document.querySelectorAll(".p").forEach((panel) => panel.classList.remove("on"));
    const rect = panelRects[step.target];
    const scale = camera(rect);
    moveBli(rect, scale);
    await new Promise((resolve) => setTimeout(resolve, 1100));
    if (token === tourToken) $(`#${step.target}`).classList.add("on");
  }
  document.querySelectorAll(".dots button").forEach((button, index) => {
    button.setAttribute("aria-label", steps[index].title);
    button.addEventListener("click", () => goTour(index));
  });

  function drawPath(values, y0, height, low, high, step = false) {
    let path = "";
    let drawing = false;
    values.forEach((value, index) => {
      if (value == null || !Number.isFinite(value)) { drawing = false; return; }
      const x = 46 + 910 * index / Math.max(1, maxHistory - 1);
      const y = y0 + height - (value - low) / (high - low) * height;
      path += drawing ? (step ? `H${x.toFixed(1)}V${y.toFixed(1)}` : `L${x.toFixed(1)} ${y.toFixed(1)}`) : `M${x.toFixed(1)} ${y.toFixed(1)}`;
      drawing = true;
    });
    return path;
  }
  function renderTrace() {
    const states = history.map((row) => row.state == null ? null : 5 - Math.max(0, ["Normal", "Drowsy", "Distracted", "Using Phone", "Eating", "Drinking"].indexOf(row.state)));
    $("#h").setAttribute("d", drawPath(states, 4, 36, 0, 5, true));
    $("#e").setAttribute("d", drawPath(history.map((row) => row.ear), 46, 26, 0.05, 0.5));
    $("#y").setAttribute("d", drawPath(history.map((row) => row.yaw), 76, 24, -90, 90));
    $("#t").setAttribute("d", drawPath(history.map((row) => row.pitch), 106, 24, -90, 90));
  }
  function renderCamera(frame) {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    if (!frame) {
      ctx.fillStyle = "#060a12";
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.fillStyle = "#8494ab";
      ctx.font = "16px system-ui";
      ctx.textAlign = "center";
      ctx.fillText(data?.replay ? "Replay · no camera video was saved" : "Waiting for a camera frame", canvas.width / 2, canvas.height / 2);
      return;
    }
    const image = new Image();
    image.onload = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const scale = Math.max(canvas.width / image.width, canvas.height / image.height);
      const width = image.width * scale, height = image.height * scale;
      ctx.drawImage(image, (canvas.width - width) / 2, (canvas.height - height) / 2, width, height);
    };
    image.src = `data:image/jpeg;base64,${frame}`;
  }
  function render(next) {
    data = next;
    const state = next.state || "Unknown";
    const color = colors[state] || colors.Unknown;
    const probabilities = next.probabilities || {};
    const probability = probabilities[state];
    const ear = next.ear;
    const alert = next.alert || "OFF";
    document.documentElement.style.setProperty("--st", color);
    $("#sI").innerHTML = icon(state, 40);
    $("#sI").style.color = color;
    $("#sN").textContent = state;
    $("#nP").textContent = Number.isFinite(probability) ? probability.toFixed(2) : "—";
    $("#nT").textContent = Number.isFinite(next.duration) && state !== "Unknown" ? `${next.duration.toFixed(1)} s` : "—";
    $("#nE").textContent = Number.isFinite(ear) ? ear.toFixed(2) : "—";
    $("#pS .b.a").textContent = next.calibration || "UNCALIBRATED";
    $("#pS .b.r").textContent = next.session || "LIVE";
    $("#pS .pmeta").textContent = next.params || "params unavailable";
    $("#promptState").textContent = next.prompt ? `${next.prompt.context} · ${next.prompt.text} ${next.prompt.timer || ""}` : "";
    document.querySelectorAll("#rows .r").forEach((row, index) => {
      const value = probabilities[states[index]];
      const isTop = state === states[index];
      row.classList.toggle("top", isTop);
      row.querySelector("s").style.width = Number.isFinite(value) ? `${Math.max(0, Math.min(1, value)) * 100}%` : "0%";
      row.querySelector("s").style.background = isTop ? colors[states[index]] : "";
      row.querySelector("em").textContent = Number.isFinite(value) ? value.toFixed(2) : "—";
    });
    const band = $("#pB");
    const severity = alert === "CRITICAL" ? "c" : alert === "WARNING" ? "w" : alert === "INFO" ? "i" : "q";
    band.className = `p ${severity}`;
    $("#bT").textContent = next.banner || (severity === "q" ? "Watching · no warning" : `${alert}: ${state}`);
    $("#bL").textContent = next.status || "Blink Live";
    $("#bI").innerHTML = icon(state, 26);
    $("#ack").style.display = severity === "q" ? "none" : "block";
    $("#pB kbd").textContent = "A";
    $("#ff").textContent = next.replay ? "replay · camera off" : next.faceVisible ? "face found" : "no face · Unknown";
    $("#rd").textContent = `EAR ${Number.isFinite(ear) ? ear.toFixed(2) : "—"} · yaw ${Number.isFinite(next.yaw) ? `${next.yaw.toFixed(0)}°` : "—"} · pitch ${Number.isFinite(next.pitch) ? `${next.pitch.toFixed(0)}°` : "—"}`;
    const eventRows = next.events || [];
    $("#evs").innerHTML = eventRows.length ? eventRows.map((event) => {
      const eventColor = colors[event.state] || colors.Unknown;
      return `<div class="er"><i>${event.time}</i><span style="color:${eventColor}">● <span style="color:var(--ink)">${event.state}</span></span><i>${Number.isFinite(event.probability) ? event.probability.toFixed(2) : "—"}</i><i>${event.duration}</i><b>${event.alert}</b></div>`;
    }).join("") : "No events opened in this session";
    history.splice(0, history.length, ...(next.trace || []).slice(-maxHistory));
    renderTrace();
    renderCamera(next.frame);
  }
  window.updateFromBlink = render;
  window.addEventListener("resize", () => { if (tourIndex >= 0) goTour(tourIndex); else showOverview(); });
  if (window.qt && window.qt.webChannelTransport) {
    new QWebChannel(window.qt.webChannelTransport, (channel) => { window.blinkBridge = channel.objects.blink; });
  }
  $("#dots").innerHTML = steps.map((_, index) => `<button aria-label="Tour step ${index + 1}" class="${index === 0 ? "on" : ""}"></button>`).join("");
  document.querySelectorAll("#dots button").forEach((button, index) => button.addEventListener("click", () => goTour(index)));
  showOverview();
  renderCamera(null);
})();
