// Fit a brutalist title: words split into at most two balanced lines, the widest line fills its container.
document.querySelectorAll('.hero-title').forEach(el => {
  const words = [...el.querySelectorAll('.word')];
  function lines() {
    // data-lines="1" keeps the title on one line where the screen is wide enough
    if (words.length < 2 || (el.dataset.lines === '1' && el.parentElement.clientWidth > 700)) return [words];
    const len = w => w.textContent.length;
    const total = words.reduce((a, w) => a + len(w), 0);
    let best = 1, bestDiff = Infinity, acc = 0;
    for (let i = 1; i < words.length; i++) { acc += len(words[i - 1]); const d = Math.abs(total - 2 * acc); if (d < bestDiff) { bestDiff = d; best = i; } }
    return [words.slice(0, best), words.slice(best)];
  }
  let groups = [], shape = '';
  function layout() {
    const next = lines(), key = next.map(g => g.length).join();
    if (key === shape) return;
    shape = key; groups = next;
    el.replaceChildren(...groups.map(g => { const l = document.createElement('span'); l.className = 'title-line'; g.forEach((w, i) => { if (i) l.append(' '); l.append(w); }); return l; }));
  }
  function fit() {
    layout();
    el.style.fontSize = '100px';
    const ps = getComputedStyle(el.parentElement);
    const avail = el.parentElement.clientWidth - parseFloat(ps.paddingLeft) - parseFloat(ps.paddingRight);
    const widest = Math.max(...[...el.children].map(l => l.scrollWidth));
    const byWidth = 100 * avail / widest;
    const byHeight = (vh * 0.5) / (groups.length * 0.8);
    el.style.fontSize = Math.floor(Math.min(byWidth, byHeight, 360)) + 'px';
  }
  const vh = Math.min(innerHeight, screen.height); let lastW = 0;
  fit();
  document.fonts.ready.then(fit);
  new ResizeObserver(() => { const w = el.parentElement.clientWidth; if (w !== lastW) { lastW = w; fit(); } }).observe(el.parentElement);
});

// Halftone emblems: dots sized by light. "cube" is a turning 3x3 cube, "globe" a turning sphere; "glyph" samples a character.
// Every canvas[data-kind] gets one; each draws only while it is on screen.
document.querySelectorAll('canvas[data-kind]').forEach(cv => {
  const g = cv.getContext('2d');
  const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  const INK = css('--color-ink'), ACC = css('--color-accent');
  let W = 0, H = 0, step = 10, mask = null, px = -1e4, py = -1e4, tiltX = 0, tiltY = 0;
  const kind = cv.dataset.kind || 'glyph';
  function size() {
    const r = cv.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2);
    if (Math.abs(r.width - W) < 1 && Math.abs(r.height - H) < 1) return;
    W = r.width; H = r.height; cv.width = W * d; cv.height = H * d; g.setTransform(d, 0, 0, d, 0, 0);
    step = +cv.dataset.step || (W < 420 ? 8 : W > 700 ? 12 : 10);
    if (kind === 'glyph') {
      const o = document.createElement('canvas'); o.width = W; o.height = H;
      const c = o.getContext('2d'); c.fillStyle = '#000';
      c.font = `${Math.round(H * 0.78)}px Georgia, serif`; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText((cv.dataset.glyph || '*') + '\uFE0E', W / 2, H * 0.54);
      mask = c.getImageData(0, 0, W, H).data;
    }
  }
  // ray against the unit cube [-1,1]^3 turned by (a, b); returns [brightness, edge, face] or null
  function cube(x, y, a, b) {
    const ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b);
    // inverse rotation applied to an orthographic ray (origin (x,y,4), direction (0,0,-1))
    const rot = (vx, vy, vz) => { const y1 = vy * cb + vz * sb, z1 = -vy * sb + vz * cb; return [vx * ca - z1 * sa, y1, vx * sa + z1 * ca]; };
    const o = rot(x, y, 4), d = rot(0, 0, -1);
    let tin = -Infinity, tout = Infinity, ax = -1;
    for (let i = 0; i < 3; i++) {
      if (Math.abs(d[i]) < 1e-9) { if (Math.abs(o[i]) > 1) return null; continue; }
      let t1 = (-1 - o[i]) / d[i], t2 = (1 - o[i]) / d[i];
      if (t1 > t2) [t1, t2] = [t2, t1];
      if (t1 > tin) { tin = t1; ax = i; }
      if (t2 < tout) tout = t2;
    }
    if (tin > tout || ax < 0) return null;
    const p = [o[0] + d[0] * tin, o[1] + d[1] * tin, o[2] + d[2] * tin];
    const n = [0, 0, 0]; n[ax] = Math.sign(p[ax]);
    // normal back to world: forward rotation
    const nx = n[0] * ca + n[2] * sa, nz0 = -n[0] * sa + n[2] * ca, ny = n[1] * cb - nz0 * sb, nz = n[1] * sb + nz0 * cb;
    const lit = 0.28 + 0.72 * Math.max(0, nx * -0.35 + ny * 0.62 + nz * 0.7);
    let edge = false;
    for (let i = 0; i < 3; i++) if (i !== ax) { const f = ((p[i] + 1) * 1.5) % 1; if (f < 0.09 || f > 0.91) edge = true; }
    return [lit, edge, ax * 2 + (n[ax] > 0 ? 1 : 0)];
  }
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function frame(ms) {
    const t = still ? 0 : ms / 1000;
    g.clearRect(0, 0, W, H);
    const s = Math.min(W, H) * 0.29;
    tiltX += ((py > -1e3 ? (py / H - 0.5) * 0.5 : 0) - tiltX) * 0.05;
    tiltY += ((px > -1e3 ? (px / W - 0.5) * 0.8 : 0) - tiltY) * 0.05;
    for (let yy = step / 2; yy < H; yy += step) for (let xx = step / 2; xx < W; xx += step) {
      let r = 0, accent = false;
      if (kind === 'cube') {
        const hit = cube((xx - W / 2) / s, -(yy - H / 2) / s, 0.62 + t * 0.32 + tiltY, -0.66 - tiltX + Math.sin(t * 0.21) * 0.1);
        if (!hit) continue;
        r = hit[1] ? step * 0.1 : step * 0.46 * hit[0];
        // one face in the accent colour only when asked: data-accent="1"
        accent = cv.dataset.accent === "1" && !hit[1] && hit[2] === 3;
      } else if (kind === 'globe') {
        // a turning sphere: meridians and parallels every 30 degrees drawn big, the rest small and shaded
        const X = (xx - W / 2) / (s * 1.25) + tiltY * 0.2, Y = -(yy - H / 2) / (s * 1.25) - tiltX * 0.2, q = X * X + Y * Y;
        if (q > 1) continue;
        const Z = Math.sqrt(1 - q), b = 0.38 + tiltX * 0.4, y2 = Y * Math.cos(b) + Z * Math.sin(b), z2 = -Y * Math.sin(b) + Z * Math.cos(b);
        const lon = Math.atan2(X, z2) + t * 0.35, lat = Math.asin(Math.max(-1, Math.min(1, y2)));
        const near = v => { const f = (v / (Math.PI / 6)) % 1; return Math.min(Math.abs(f), 1 - Math.abs(f)); };
        const lit = 0.3 + 0.7 * Math.max(0, X * -0.35 + Y * 0.55 + Z * 0.76);
        r = (near(lon) < 0.07 || near(lat) < 0.07 ? 0.46 : 0.16) * step * lit;
      } else {
        const a = mask[(Math.floor(yy) * Math.floor(W) + Math.floor(xx)) * 4 + 3] / 255;
        if (a < 0.08) continue;
        r = step * 0.45 * a * (0.72 + 0.28 * Math.sin(t * 1.3 + xx * 0.035 + yy * 0.025));
      }
      // dots lean away from the pointer
      let dx = xx - px, dy = yy - py, dd = Math.hypot(dx, dy), ox = 0, oy = 0;
      if (dd < 90 && !still) { const k = (1 - dd / 90) * 7; ox = dx / (dd || 1) * k; oy = dy / (dd || 1) * k; }
      g.fillStyle = accent ? ACC : INK;
      g.beginPath(); g.arc(xx + ox, yy + oy, Math.max(0.6, r), 0, 6.2832); g.fill();
    }
    if (!still && vis) requestAnimationFrame(frame); else running = false;
  }
  addEventListener('pointermove', e => { const r = cv.getBoundingClientRect(); px = e.clientX - r.left; py = e.clientY - r.top; });
  new ResizeObserver(() => { size(); if (still) frame(0); }).observe(cv);
  // draw only while the hero is on screen: the map below needs the frame budget
  let vis = true, running = true;
  new IntersectionObserver(([e]) => { vis = e.isIntersecting; if (vis && !running && !still) { running = true; requestAnimationFrame(frame); } }).observe(cv);
  size(); requestAnimationFrame(frame);
});
