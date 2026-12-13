/* Layout check for the deck's final frames. Open the deck with ?print in a 1600x900 window, paste
   this into the console (or load it), and read the result: every visible text box smaller than the
   type floor (17 stage px, the Simulated stamp excepted), every pair of text boxes that overlap, and
   every text box that leaves the stage or runs into the recording strip. An empty list means clean. */
(() => {
  const FLOOR = 17, STRIP = 745, out = [];
  document.querySelectorAll('.stage').forEach((st, si) => {
    const sr = st.getBoundingClientRect(), k = sr.width / 1600;
    const vis = e => { for (let n = e; n && n !== st; n = n.parentElement) { const cs = getComputedStyle(n);
      if (cs.opacity === '0' || cs.visibility === 'hidden' || cs.display === 'none') return false; } return true; };
    const els = [...st.querySelectorAll('.slide *')].filter(e => {
      if (e.closest('.bar, .strip, .lids, [data-over]')) return false;   /* data-over: a deliberate overlay, like a stamp */
      if (e.tagName === 'text') return true;
      if (e instanceof SVGElement) return false;
      return [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    }).filter(vis);
    const boxes = els.map(e => { let r;
      if (e.tagName === 'text') r = e.getBoundingClientRect();
      else { const g = document.createRange(); g.selectNodeContents(e); r = g.getBoundingClientRect(); }
      return {e, r, fs: parseFloat(getComputedStyle(e).fontSize) * (e.tagName === 'text' ? 1 : 1), t: e.textContent.trim().replace(/\s+/g, ' ').slice(0, 34)};
    }).filter(b => b.r.width > 0 && b.r.height > 0);
    const issues = [];
    boxes.forEach(b => { if (b.fs < FLOOR && !b.e.closest('.s-stamp')) issues.push(`small ${b.fs}px "${b.t}"`);
      const y = (b.r.bottom - sr.top) / k;
      if (b.r.left < sr.left - 1 || b.r.right > sr.right + 1 || (y > STRIP && !b.e.closest('.s-stamp'))) issues.push(`edge "${b.t}"`); });
    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
      const a = boxes[i], b = boxes[j];
      if (a.e.contains(b.e) || b.e.contains(a.e)) continue;
      if (a.e.parentElement === b.e.parentElement && getComputedStyle(a.e).display === 'inline' && getComputedStyle(b.e).display === 'inline') continue;   /* words of one wrapped line */
      const w = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left), h = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
      if (w > 2 && h > 3) issues.push(`overlap "${a.t}" × "${b.t}"`);
    }
    if (issues.length) out.push(`${si + 1} ${st.querySelector('.slide')?.id || ''}: ${issues.join(' | ')}`);
  });
  return out.length ? out.join('\n') : 'clean';
})();
