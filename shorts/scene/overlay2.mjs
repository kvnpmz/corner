export function makeOverlay({ W, H, look, project, anchor }) {
  let ui = document.getElementById('ui');
  if (!ui) {
    ui = document.createElement('canvas');
    ui.id = 'ui';
    document.body.appendChild(ui);
  }
  ui.width = W; ui.height = H;
  ui.style.width = W + 'px'; ui.style.height = H + 'px';
  ui.style.position = 'absolute'; ui.style.left = '0'; ui.style.top = '0';
  ui.style.pointerEvents = 'none';
  const g = ui.getContext('2d');

  const INK = '#F2F6FF', DIM = '#8B99B4', FAINT = '#5A6780';
  const AMBER = '#FFC24B', CYAN = '#4CD7F0', RED = '#FF4B4B', GREEN = '#57D98A';
  const CAP = look.caption || {};
  const CAP_SIZE = Math.round(H * (CAP.size ?? 0.044));
  const CAP_Y = Math.round(H * (CAP.y ?? 0.795));
  const CAP_W = Math.round(W * 0.84);
  const EMPH = (CAP.emphasis || []).map((s) => String(s).toUpperCase());
  const IDNO = (String(look.id || '').match(/\d+/) || ['00'])[0].slice(-2).padStart(2, '0');
  const cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const eOut = (u) => 1 - Math.pow(1 - u, 3);
  const span = (u, a, b) => eOut(cl((u - a) / (b - a)));

  function FONT(size, weight = 700, fam = 'Inter') {
    return `${weight} ${size}px "${fam}", "Inter", sans-serif`;
  }
  function txt(s, x, y, o = {}) {
    const { size = 40, weight = 700, color = INK, align = 'left',
            track = 0, alpha = 1, fam = 'Inter', shadow = true } = o;
    if (alpha <= 0.004) return;
    g.save();
    g.globalAlpha *= alpha;
    g.font = FONT(size, weight, fam);
    g.textAlign = align;
    g.textBaseline = 'alphabetic';
    g.letterSpacing = track + 'px';
    if (shadow) {
      g.shadowColor = 'rgba(0,0,0,0.55)';
      g.shadowBlur = Math.round(size * 0.16);
      g.shadowOffsetY = Math.round(size * 0.06);
    }
    g.fillStyle = color;
    g.fillText(s, x, y);
    g.restore();
  }
  function measure(s, o = {}) {
    const { size = 40, weight = 700, track = 0, fam = 'Inter' } = o;
    g.save();
    g.font = FONT(size, weight, fam);
    g.letterSpacing = track + 'px';
    const w = g.measureText(s).width;
    g.restore();
    return w;
  }
  function wrap(s, maxW, o) {
    const out = []; let line = '';
    for (const word of String(s).split(/\s+/).filter(Boolean)) {
      const t = line ? line + ' ' + word : word;
      if (measure(t, o) > maxW && line) { out.push(line); line = word; }
      else line = t;
    }
    if (line) out.push(line);
    return out;
  }

  const V3 = (p) => ({ x: p[0], y: p[1] ?? 0, z: p[2] ?? 0 });

  function poly(pts, colour, alpha, width, dash) {
    const scr = pts.map(project);
    if (scr.filter((p) => p.vis).length < 2) return;
    g.save();
    g.globalAlpha *= alpha;
    g.strokeStyle = colour;
    g.lineWidth = width;
    g.lineJoin = 'round'; g.lineCap = 'round';
    if (dash) g.setLineDash(dash);
    g.beginPath();
    scr.forEach((p, i) => (i ? g.lineTo(p.x, p.y) : g.moveTo(p.x, p.y)));
    g.stroke();
    g.restore();
  }
  function fillPoly(pts, colour, alpha) {
    const scr = pts.map(project);
    if (scr.filter((p) => p.vis).length < 2) return;
    g.save();
    g.globalAlpha *= alpha;
    g.fillStyle = colour;
    g.beginPath();
    scr.forEach((p, i) => (i ? g.lineTo(p.x, p.y) : g.moveTo(p.x, p.y)));
    g.closePath();
    g.fill();
    g.restore();
  }
  function groundRing(c, r, n = 56) {
    const pts = [];
    for (let i = 0; i <= n; i++) {
      const a = (i / n) * Math.PI * 2;
      pts.push([c.x + Math.cos(a) * r, c.y, c.z + Math.sin(a) * r]);
    }
    return pts;
  }
  function arrowHead(p0, p1, colour, alpha, size) {
    const dx = p1.x - p0.x, dy = p1.y - p0.y;
    const len = Math.hypot(dx, dy) || 1;
    const ux2 = dx / len, uy2 = dy / len;
    const s = size;
    g.save();
    g.globalAlpha *= alpha;
    g.fillStyle = colour;
    g.beginPath();
    g.moveTo(p1.x, p1.y);
    g.lineTo(p1.x - ux2 * s - uy2 * s * 0.55, p1.y - uy2 * s + ux2 * s * 0.55);
    g.lineTo(p1.x - ux2 * s + uy2 * s * 0.55, p1.y - uy2 * s - ux2 * s * 0.55);
    g.closePath(); g.fill();
    g.restore();
  }
  function anchorOf(v, beatId) {
    if (typeof v === 'string' && anchor) {
      const p = anchor(v);
      if (p) return { x: p.x, y: p.y, z: p.z };
      return null;
    }
    if (Array.isArray(v)) return V3(v);
    return null;
  }

  function drawAnnot(item, t, beat) {
    const t0 = item.t0 ?? beat.t0, t1 = item.t1 ?? beat.t1;
    if (t < t0 || t > t1) return;
    const u = cl((t - t0) / Math.max(t1 - t0, 1e-6));
    const col = item.colour || AMBER;
    const al = item.alpha ?? 1;
    const kind = item.kind;

    if (kind === 'ring') {
      const c = anchorOf(item.at, item.atId);
      if (!c) return;
      const r = (item.r0 ?? 0.2) + ((item.r1 ?? 1.2) - (item.r0 ?? 0.2)) * eOut(u);
      const fade = 1 - cl((u - 0.75) / 0.25);
      poly(groundRing(c, r), col, al * (0.25 + 0.75 * fade), item.px ?? 4);
      if (item.ticks !== false && u < 0.5)
        poly(groundRing(c, r * 0.55), col, al * 0.35, item.px ?? 3, [10, 12]);
      return;
    }
    if (kind === 'cone') {
      const c = anchorOf(item.from ?? item.at, item.fromId);
      if (!c) return;
      const d = item.dir || [0, 0, 1];
      const dl = Math.hypot(d[0], d[1], d[2]) || 1;
      const dx = d[0] / dl, dy = d[1] / dl, dz = d[2] / dl;
      const rx = dz * 1 - 0, ry = 0, rz = -dx * 1;
      const rl = Math.hypot(rx, ry, rz) || 1;
      const R1 = [rx / rl, ry / rl, rz / rl];
      const U2 = [dz * R1[2] - dy * R1[1], dx * R1[2] - dz * R1[0], dx * R1[1] - dy * R1[0]];
      const ang = item.angle ?? 0.35, range = (item.range ?? 5) * eOut(u);
      const pts = [[c.x, c.y, c.z]];
      for (let i = 0; i <= 20; i++) {
        const a = -ang + (2 * ang * i) / 20;
        const ca = Math.cos(a), sa = Math.sin(a);
        const vx = dx * ca + U2[0] * sa, vy = dy * ca + U2[1] * sa, vz = dz * ca + U2[2] * sa;
        pts.push([c.x + vx * range, c.y + vy * range, c.z + vz * range]);
      }
      fillPoly(pts, col, al * 0.22);
      poly(pts, col, al * 0.75, item.px ?? 3);
      return;
    }
    if (kind === 'arrow') {
      const a = anchorOf(item.from, item.fromId);
      const b = anchorOf(item.to, item.toId);
      if (!a || !b) return;
      const pa = project(a), pb = project(b);
      if (!pa.vis || !pb.vis) return;
      const k = span(u, 0.05, 0.55);
      const end = { x: pa.x + (pb.x - pa.x) * k, y: pa.y + (pb.y - pa.y) * k };
      g.save();
      g.globalAlpha *= al;
      g.strokeStyle = col; g.lineWidth = item.px ?? 5; g.lineCap = 'round';
      if (item.dash) g.setLineDash(item.dash);
      g.beginPath(); g.moveTo(pa.x, pa.y);
      g.lineTo(end.x, end.y); g.stroke();
      g.restore();
      if (k > 0.5) arrowHead(pa, pb, col, al, item.head ?? 18);
      if (item.label) {
        txt(item.label, (pa.x + pb.x) / 2 + (item.dx ?? 18), (pa.y + pb.y) / 2 + (item.dy ?? -14), {
          size: Math.round(H * (item.size ?? 0.019)), weight: 700, color: col,
          alpha: al * span(u, 0.35, 0.7), track: 2 });
      }
      return;
    }
    if (kind === 'path') {
      const pts = (item.points || []).map((p) => V3(p));
      if (pts.length < 2) return;
      const seg = []; let total = 0;
      for (let i = 1; i < pts.length; i++) {
        const d = Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y, pts[i].z - pts[i - 1].z);
        seg.push(d); total += d;
      }
      const pr = item.prog || [0, 1];
      const a0 = (pr[0] + (pr[1] - pr[0]) * 0) * total;
      const a1 = (pr[0] + (pr[1] - pr[0]) * eOut(u)) * total;
      const out = [pts[0]]; let acc = 0;
      for (let i = 1; i < pts.length; i++) {
        const d0 = acc, d1 = acc + seg[i - 1];
        acc = d1;
        if (d1 <= a1) out.push(pts[i]);
        else if (d0 < a1) {
          const k = (a1 - d0) / Math.max(seg[i - 1], 1e-6);
          out.push([pts[i - 1].x + (pts[i].x - pts[i - 1].x) * k,
                    pts[i - 1].y + (pts[i].y - pts[i - 1].y) * k,
                    pts[i - 1].z + (pts[i].z - pts[i - 1].z) * k]);
          break;
        }
      }
      poly(out, col, al, item.px ?? 5, item.dash || [14, 12]);
      if (item.head !== false && out.length > 1) {
        const n = out.length;
        arrowHead(project(out[n - 2]), project(out[n - 1]), col, al, item.headpx ?? 16);
      }
      return;
    }
    if (kind === 'label') {
      const c = anchorOf(item.at, item.atId);
      if (!c) return;
      const p = project(c);
      if (!p.vis) return;
      const k = span(u, 0.04, 0.4);
      const size = Math.round(H * (item.size ?? 0.022));
      const x = p.x + (item.dx ?? 40), y = p.y + (item.dy ?? -40);
      const s = String(item.text || '').toUpperCase();
      const w = measure(s, { size, weight: 700, track: 2 });
      let bx = item.align === 'right' ? x - w : x;
      const padL = Math.round(W * 0.07);
      bx = Math.max(padL, Math.min(bx, W - padL - w));
      g.save();
      g.globalAlpha *= al * k;
      g.strokeStyle = col; g.globalAlpha *= 0.55;
      g.lineWidth = 1.5;
      g.beginPath(); g.moveTo(p.x, p.y);
      g.lineTo(item.align === 'right' ? bx + w : bx, y + size * 0.32);
      g.stroke();
      g.restore();
      txt(s, bx, y, { size, weight: 700, color: col, track: 2, alpha: al * k });
      if (item.sub) txt(String(item.sub).toUpperCase(), bx, y + size * 1.18,
        { size: Math.round(size * 0.7), weight: 500, color: DIM, track: 2, alpha: al * k });
      return;
    }
    if (kind === 'badge') {
      const k = span(u, 0.02, 0.25);
      const size = Math.round(H * (item.size ?? 0.020));
      const pad = Math.round(W * 0.055);
      const text = String(item.text || '').toUpperCase();
      const w = measure(text, { size, weight: 700, track: 3 }) + size * 1.6;
      const x = item.corner === 'tr' ? W - pad - w : pad;
      const y = Math.round(H * 0.055);
      g.save();
      g.globalAlpha *= al * k;
      g.fillStyle = col;
      g.beginPath();
      g.roundRect(x, y, w, size * 1.9, size * 0.35);
      g.fill();
      g.restore();
      txt(text, x + w / 2, y + size * 1.30,
        { size, weight: 800, color: '#0b1220', align: 'center', track: 3,
          alpha: al * k, shadow: false });
      return;
    }
  }

  const CAPO = { size: CAP_SIZE, weight: 700, track: -0.5 };
  function captionLines(beat) {
    if (beat.__lines) return beat.__lines;
    const words = beat.words && beat.words.length ? beat.words : null;
    let lines = [];
    if (words) {
      let cur = [];
      for (const w of words) {
        cur.push(w);
        const s = cur.map((q) => q.word).join(' ');
        if (measure(s, CAPO) > CAP_W) {
          if (cur.length > 1) { lines.push(cur.slice(0, -1)); cur = [w]; }
          else { lines.push(cur); cur = []; }
        }
      }
      if (cur.length) lines.push(cur);
    } else if (beat.text) {
      const raw = wrap(beat.text, CAP_W, CAPO);
      lines = raw.map((s) => s.split(' ').map((word) => ({ word, start: beat.t0, end: beat.t1 })));
    }
    beat.__lines = lines;
    return lines;
  }
  function drawCaption(beat, t) {
    const lines = captionLines(beat);
    if (!lines.length) return;
    const lh = Math.round(CAP_SIZE * 1.18);
    let active = 0;
    for (let i = 0; i < lines.length; i++) {
      if (t >= (lines[i][0].start ?? beat.t0) - 0.01) active = i;
    }
    const show = lines.slice(Math.max(0, active - 1), active + 1);
    const base = CAP_Y;
    show.forEach((line, li) => {
      const y = base - (show.length - 1 - li) * lh;
      let x = Math.round(W * 0.08);
      const rise = span(t - (line[0].start ?? beat.t0), 0, 0.18);
      g.save();
      g.globalAlpha = rise;
      g.translate(0, (1 - rise) * CAP_SIZE * 0.55);
      for (const w of line) {
        const started = t >= (w.start ?? beat.t0) - 0.02;
        if (!started) { x += measure(w.word + ' ', CAPO); continue; }
        const isNow = t <= (w.end ?? w.start + 0.3) + 0.06;
        const emph = EMPH.includes(String(w.word).replace(/[^A-Za-z0-9]/g, '').toUpperCase());
        const colour = (isNow || emph) ? AMBER : INK;
        const size = Math.round(CAP_SIZE * (isNow ? 1.0 : 0.97));
        txt(w.word, x, y, { size, weight: 700, color: colour, track: -0.5 });
        x += measure(w.word + ' ', CAPO);
      }
      g.restore();
    });
  }

  const GRAIN = [];
  (function buildGrain() {
    for (let k = 0; k < 3; k++) {
      const c = document.createElement('canvas');
      c.width = 180; c.height = 320;
      const x2 = c.getContext('2d');
      const img = x2.createImageData(180, 320);
      for (let i = 0; i < img.data.length; i += 4) {
        const v = 110 + Math.random() * 90;
        img.data[i] = img.data[i + 1] = img.data[i + 2] = v;
        img.data[i + 3] = 22;
      }
      x2.putImageData(img, 0, 0);
      GRAIN.push(c);
    }
  })();

  function chrome(t, idx, n, total) {
    const pad = Math.round(W * 0.072);
    const top = Math.round(H * 0.052);
    const bs = Math.max(16, Math.round(H * 0.019));
    g.save();
    g.fillStyle = AMBER;
    g.beginPath(); g.arc(pad + bs * 0.3, top - bs * 0.30, bs * 0.26, 0, Math.PI * 2); g.fill();
    g.restore();
    txt('SHORT #' + IDNO, pad + bs * 1.0, top, { size: bs, weight: 700, color: DIM, track: 3 });
    txt(String(idx + 1).padStart(2, '0') + ' / ' + String(n).padStart(2, '0'),
      W - pad, top, { size: bs, weight: 500, color: FAINT, align: 'right', track: 1,
                      fam: 'DejaVu Sans Mono' });
    g.save();
    g.fillStyle = 'rgba(150,175,215,0.16)';
    g.fillRect(pad, top + bs * 0.85, W - pad * 2, 1);
    const bh = Math.max(4, Math.round(H * 0.0042));
    g.fillStyle = 'rgba(150,175,215,0.18)';
    g.fillRect(0, H - bh, W, bh);
    g.fillStyle = AMBER;
    g.fillRect(0, H - bh, W * cl(t / Math.max(total, 1e-6)), bh);
    g.restore();
  }
  function vignette() {
    const rg = g.createRadialGradient(W / 2, H * 0.46, H * 0.20, W / 2, H * 0.5, H * 0.80);
    rg.addColorStop(0, 'rgba(0,0,0,0)');
    rg.addColorStop(1, 'rgba(0,0,0,0.42)');
    g.fillStyle = rg; g.fillRect(0, 0, W, H);
  }
  function grain(t) {
    if (!GRAIN.length) return;
    const k = Math.floor(t * 24) % GRAIN.length;
    g.save();
    g.globalAlpha = 0.16;
    g.globalCompositeOperation = 'overlay';
    g.drawImage(GRAIN[k], 0, 0, W, H);
    g.restore();
  }

  return {
    draw({ t, beat, idx = 0, n = 1, total = 1 }) {
      g.clearRect(0, 0, W, H);
      const band = g.createLinearGradient(0, H * 0.58, 0, H);
      band.addColorStop(0, 'rgba(6,10,18,0)');
      band.addColorStop(1, 'rgba(6,10,18,0.55)');
      g.fillStyle = band; g.fillRect(0, H * 0.58, W, H * 0.42);
      for (const it of (beat.annot || [])) drawAnnot(it, t, beat);
      drawCaption(beat, t);
      chrome(t, idx, n, total);
      vignette();
      grain(t);
    }
  };
}
