/* demo2d — deterministic 2D explainer renderer.
   window.__shoot(t) draws the frame for time t (seconds). */

const W = 1080, H = 1920;
const INK = '#F2F6FF';
const DIM = '#8B99B4';
const FAINT = '#5A6780';
const CYAN = '#4CD7F0';
const AMBER = '#FFC24B';
const BG0 = '#0A1120', BG1 = '#05080F';

const canvas = document.getElementById('c');
canvas.width = W; canvas.height = H;
const ctx = canvas.getContext('2d', { alpha: false });

let TL = null, BY = {}, SCENES = [];

/* ---------- utils ---------- */
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = {
  out: t => 1 - Math.pow(1 - t, 3),
  inOut: t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2,
  soft: t => 1 - Math.pow(1 - t, 2),
  back: t => 1 + 2.4 * Math.pow(t - 1, 3) + 1.6 * Math.pow(t - 1, 2),
};
const p = (u, a, b, fn = ease.out) => fn(clamp((u - a) / (b - a)));
const fmt = n => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');

function T(s, x, y, o = {}) {
  const { size = 40, w = 500, color = INK, align = 'left', base = 'alphabetic',
          track = 0, alpha = 1, fam = 'Inter', style = '' } = o;
  if (alpha <= 0.002) return;
  ctx.save();
  ctx.globalAlpha *= alpha;
  ctx.fillStyle = color;
  ctx.textAlign = align;
  ctx.textBaseline = base;
  ctx.letterSpacing = track + 'px';
  ctx.font = `${style} ${w} ${size}px "${fam}"`.trim();
  ctx.fillText(s, x, y);
  ctx.restore();
}
function measure(s, o = {}) {
  const { size = 40, w = 500, track = 0, fam = 'Inter', style = '' } = o;
  ctx.save();
  ctx.letterSpacing = track + 'px';
  ctx.font = `${style} ${w} ${size}px "${fam}"`.trim();
  const r = ctx.measureText(s).width;
  ctx.restore();
  return r;
}
function fitSize(s, maxW, size, o = {}) {
  const w = measure(s, { ...o, size });
  return w > maxW ? (size * maxW) / w : size;
}
function wrapLines(s, maxW, o = {}) {
  const words = String(s).split(' ');
  const out = [];
  let line = '';
  for (const w of words) {
    const t = line ? line + ' ' + w : w;
    if (measure(t, o) > maxW && line) { out.push(line); line = w; }
    else line = t;
  }
  if (line) out.push(line);
  return out;
}
/* mask reveal: text rises into a clipped window */
function rise(s, x, baseY, o = {}, pr = 1, dist = 90) {
  if (pr <= 0.001) return;
  const size = o.size || 40;
  ctx.save();
  ctx.beginPath();
  ctx.rect(x - 40, baseY - size * 1.05, 1200, size * 1.42);
  ctx.clip();
  T(s, x, baseY + (1 - pr) * dist, { ...o, alpha: (o.alpha ?? 1) * clamp(pr * 1.6) });
  ctx.restore();
}

/* ---------- background ---------- */
function drawBackground(t) {
  const g = ctx.createLinearGradient(0, 0, W * 0.4, H);
  g.addColorStop(0, BG0); g.addColorStop(1, BG1);
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

  // warm glow top-left, cool glow bottom-right
  let rg = ctx.createRadialGradient(120, 240, 0, 120, 240, 900);
  rg.addColorStop(0, 'rgba(255,194,75,0.10)');
  rg.addColorStop(1, 'rgba(255,194,75,0)');
  ctx.fillStyle = rg; ctx.fillRect(0, 0, W, H);

  rg = ctx.createRadialGradient(940, 1500, 0, 940, 1500, 820);
  rg.addColorStop(0, 'rgba(76,215,240,0.10)');
  rg.addColorStop(1, 'rgba(76,215,240,0)');
  ctx.fillStyle = rg; ctx.fillRect(0, 0, W, H);

  // dotted grid
  ctx.save();
  ctx.fillStyle = 'rgba(120,150,205,0.10)';
  const step = 72, off = (t * 6) % step;
  for (let y = -step + off; y < H + step; y += step)
    for (let x = 36; x < W; x += step)
      ctx.fillRect(x, y, 2, 2);
  ctx.restore();

  // slow orbit arcs
  ctx.save();
  ctx.strokeStyle = 'rgba(76,215,240,0.07)';
  ctx.lineWidth = 1.5;
  for (let i = 0; i < 3; i++) {
    ctx.beginPath();
    ctx.arc(540, 380, 300 + i * 110, Math.PI * (0.06 + i * 0.02) + t * 0.02,
             Math.PI * (1.02 + i * 0.03) + t * 0.02);
    ctx.stroke();
  }
  ctx.restore();
}

function drawVignette() {
  const rg = ctx.createRadialGradient(W / 2, H * 0.46, H * 0.18, W / 2, H * 0.5, H * 0.78);
  rg.addColorStop(0, 'rgba(0,0,0,0)');
  rg.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = rg; ctx.fillRect(0, 0, W, H);
}

/* film grain — 4 cached tiles, cycled per frame */
const GRAIN = [];
function buildGrain() {
  for (let k = 0; k < 4; k++) {
    const c = document.createElement('canvas'); c.width = 360; c.height = 640;
    const g = c.getContext('2d');
    const img = g.createImageData(360, 640);
    for (let i = 0; i < img.data.length; i += 4) {
      const v = 110 + Math.random() * 90;
      img.data[i] = img.data[i + 1] = img.data[i + 2] = v;
      img.data[i + 3] = 26;
    }
    g.putImageData(img, 0, 0);
    GRAIN.push(c);
  }
}
function drawGrain(t) {
  const k = Math.floor(t * 30) % 4;
  ctx.save();
  ctx.globalAlpha = 0.30;
  ctx.globalCompositeOperation = 'overlay';
  ctx.drawImage(GRAIN[k], 0, 0, W, H);
  ctx.restore();
}

/* ---------- chrome ---------- */
function drawChrome(t, idx, kicker) {
  // top rule
  ctx.fillStyle = 'rgba(140,165,210,0.16)';
  ctx.fillRect(84, 150, W - 168, 1);

  ctx.fillStyle = AMBER;
  ctx.beginPath(); ctx.arc(96, 118, 5, 0, Math.PI * 2); ctx.fill();
  T('GPS', 112, 126, { size: 24, w: 700, color: DIM, track: 5 });
  T('HOW IT FINDS YOU', 112 + measure('GPS', { size: 24, w: 700, track: 5 }) + 16, 126,
    { size: 24, w: 500, color: FAINT, track: 5 });

  T(String(idx + 1).padStart(2, '0') + ' / 08', W - 96, 126,
    { size: 24, w: 500, color: FAINT, fam: 'DejaVu Sans Mono', align: 'right', track: 2 });

  agenda: {
    const n = 8, y = 176, x0 = 84, x1 = W - 84, gap = 10;
    const wSeg = (x1 - x0 - gap * (n - 1)) / n;
    for (let i = 0; i < n; i++) {
      ctx.fillStyle = i < idx ? 'rgba(255,194,75,0.55)'
        : i === idx ? 'rgba(255,194,75,0.95)' : 'rgba(140,165,210,0.22)';
      ctx.fillRect(x0 + i * (wSeg + gap), y, wSeg, 3);
    }
  }

  // kicker
  const a = clamp((t * 1.0) % 1000);
  T(kicker, 84, 292, { size: 27, w: 600, color: DIM, track: 6, alpha: 0.95 });

  // footer progress
  ctx.fillStyle = 'rgba(140,165,210,0.18)';
  ctx.fillRect(0, H - 6, W, 6);
  ctx.fillStyle = AMBER;
  ctx.fillRect(0, H - 6, W * clamp(t / TL.total), 6);
}

/* ---------- motif: pulsing dot ---------- */
function pulseDot(x, y, t, r = 11) {
  ctx.save();
  for (let i = 0; i < 3; i++) {
    const k = ((t * 0.55 + i / 3) % 1);
    ctx.beginPath();
    ctx.arc(x, y, r + k * 96, 0, Math.PI * 2);
    ctx.strokeStyle = `rgba(76,215,240,${0.34 * (1 - k)})`;
    ctx.lineWidth = 2;
    ctx.stroke();
  }
  ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.fillStyle = CYAN; ctx.fill();
  ctx.restore();
}

/* ---------- icons ---------- */
function satIcon(x, y, s, col = 'rgba(140,165,210,0.5)') {
  ctx.save();
  ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.fillStyle = 'rgba(76,215,240,0.14)';
  ctx.beginPath(); ctx.roundRect(x - s / 2, y - s / 2, s, s, s * 0.16); ctx.stroke();
  const pw = s * 0.62, ph = s * 0.55;
  ctx.beginPath(); ctx.roundRect(x - s / 2 - pw, y - ph / 2, pw, ph, 4); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(x + s / 2, y - ph / 2, pw, ph, 4); ctx.fill(); ctx.stroke();
  ctx.restore();
}
function phoneIcon(x, y, s, col = 'rgba(140,165,210,0.5)') {
  const h = s * 1.78;
  ctx.save();
  ctx.strokeStyle = col; ctx.lineWidth = 2;
  ctx.fillStyle = 'rgba(76,215,240,0.10)';
  ctx.beginPath(); ctx.roundRect(x - s / 2, y - h / 2, s, h, s * 0.18); ctx.fill(); ctx.stroke();
  ctx.strokeStyle = 'rgba(140,165,210,0.30)';
  ctx.beginPath(); ctx.roundRect(x - s * 0.36, y - h * 0.42, s * 0.72, h * 0.80, s * 0.06);
  ctx.stroke();
  ctx.restore();
}

/* ---------- scenes ---------- */
function s1(u, d) {
  const sF = fitSize('FOUR', 900, 216, { w: 900, track: -6 });
  const sS = fitSize('SIGNALS', 900, 216, { w: 900, track: -6 });
  rise('FOUR', 84, 630, { size: sF, w: 900, track: -6 }, p(u, 0.15, 0.75));
  rise('SIGNALS', 84, 630 + sS * 0.92, { size: sS, w: 900, track: -6 }, p(u, 0.35, 0.95));

  const rw = p(u, 1.0, 1.6) * 470;
  ctx.fillStyle = AMBER;
  ctx.fillRect(88, 890, rw, 7);

  T('one very cheap clock', 88, 966, { size: 46, w: 400, color: DIM, alpha: p(u, 1.25, 1.75) });

  // signal motif: satellite -> phone
  const sx = 250, sy = 1215, px = 830, py = 1425;
  const ia = p(u, 1.2, 1.7);
  ctx.save(); ctx.globalAlpha = ia;
  satIcon(sx, sy, 86);
  phoneIcon(px, py, 104);
  ctx.restore();
  T('satellite', sx, sy - 96, { size: 26, w: 600, color: FAINT, align: 'center', track: 3, alpha: ia });
  T('your phone', px, py + 156, { size: 26, w: 600, color: FAINT, align: 'center', track: 3, alpha: ia });

  const ax = sx + 78, ay = sy + 34, bx = px - 56, by = py - 52;
  const la = p(u, 1.5, 2.1);
  ctx.save();
  ctx.globalAlpha = la;
  ctx.strokeStyle = 'rgba(76,215,240,0.45)';
  ctx.lineWidth = 2; ctx.setLineDash([9, 12]);
  ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke();
  ctx.restore();

  const kk = (u / 1.8) % 1;
  if (la > 0.5) {
    const qx = lerp(ax, bx, kk), qy = lerp(ay, by, kk);
    ctx.beginPath(); ctx.arc(qx, qy, 8, 0, Math.PI * 2); ctx.fillStyle = CYAN; ctx.fill();
    ctx.beginPath(); ctx.arc(qx, qy, 22, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(76,215,240,0.35)'; ctx.lineWidth = 2; ctx.stroke();
    if (kk > 0.9) {
      const rr = (kk - 0.9) / 0.1;
      ctx.beginPath(); ctx.arc(bx, by, 18 + rr * 56, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(76,215,240,' + (0.5 * (1 - rr)) + ')'; ctx.lineWidth = 3; ctx.stroke();
    }
  }
}

function s2(u, d, sc) {
  const a1 = p(u, 0.1, 0.7);
  rise('31', 84, 470, { size: 150, w: 900, color: AMBER, track: -4 }, a1);
  rise('satellites', 84 + measure('31', { size: 150, w: 900, track: -4 }) + 26, 470,
    { size: 96, w: 700, track: -2 }, p(u, 0.25, 0.85));
  const sub2 = wrapLines('Each one broadcasts the time, and where it is.', 900, { size: 34, w: 500 });
  sub2.forEach((l, i) => T(l, 84, 560 + i * 48, { size: 34, w: 500, color: DIM, alpha: p(u, 0.8 + i * 0.1, 1.2 + i * 0.1) }));

  // earth
  const cx = 540, cy = 1160, er = 244;
  const eg = ctx.createRadialGradient(cx - 70, cy - 90, 20, cx, cy, er);
  eg.addColorStop(0, '#1B2A44'); eg.addColorStop(1, '#0A1220');
  ctx.beginPath(); ctx.arc(cx, cy, er, 0, Math.PI * 2); ctx.fillStyle = eg; ctx.fill();
  ctx.strokeStyle = 'rgba(120,160,220,0.30)'; ctx.lineWidth = 2; ctx.stroke();

  // globe grid
  ctx.save();
  ctx.strokeStyle = 'rgba(120,160,220,0.16)'; ctx.lineWidth = 1.5;
  for (let i = 1; i < 4; i++) {
    ctx.beginPath();
    ctx.ellipse(cx, cy, er * (i / 4), er, 0, 0, Math.PI * 2);
    ctx.stroke();
  }
  for (let i = 1; i < 5; i++) {
    const yy = cy - er + (2 * er) * (i / 5);
    const hw = Math.sqrt(Math.max(0, er * er - Math.pow(yy - cy, 2)));
    ctx.beginPath(); ctx.ellipse(cx, yy, hw, hw * 0.18, 0, 0, Math.PI * 2); ctx.stroke();
  }
  ctx.restore();

  // orbits + satellites
  const orbits = [
    { rx: 430, ry: 128, rot: -0.26, n: 11, ph: 0.0 },
    { rx: 500, ry: 176, rot: 0.12, n: 10, ph: 1.7 },
    { rx: 560, ry: 226, rot: 0.42, n: 10, ph: 3.1 },
  ];
  let idx = 0;
  const app = p(u, 0.5, 1.6);
  orbits.forEach((o, oi) => {
    ctx.save();
    ctx.translate(cx, cy); ctx.rotate(o.rot);
    ctx.beginPath(); ctx.ellipse(0, 0, o.rx, o.ry, 0, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(76,215,240,0.16)'; ctx.lineWidth = 1.4; ctx.stroke();
    ctx.restore();
    for (let i = 0; i < o.n; i++) {
      idx++;
      const sp = 0.16 + oi * 0.03;
      const ang = o.ph + (i / o.n) * Math.PI * 2 + u * sp;
      const ex = o.rx * Math.cos(ang), ey = o.ry * Math.sin(ang);
      const x = cx + ex * Math.cos(o.rot) - ey * Math.sin(o.rot);
      const y = cy + ex * Math.sin(o.rot) + ey * Math.cos(o.rot);
      const hi = idx === 26;
      const al = app * (hi ? 1 : 0.85);
      if (hi) {
        ctx.beginPath(); ctx.arc(x, y, 15 + Math.sin(u * 4) * 3, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(255,194,75,0.18)'; ctx.fill();
      }
      ctx.beginPath(); ctx.arc(x, y, hi ? 8 : 5, 0, Math.PI * 2);
      ctx.fillStyle = hi ? AMBER : `rgba(76,215,240,${0.75 * al})`;
      ctx.globalAlpha = hi ? 1 : 1; ctx.fill();
      if (hi && u > 1.5) {
        const la = p(u, 1.5, 1.9);
        ctx.save();
        ctx.globalAlpha = la;
        ctx.strokeStyle = 'rgba(255,194,75,0.6)'; ctx.lineWidth = 1.4;
        ctx.beginPath(); ctx.moveTo(x + 16, y - 12); ctx.lineTo(x + 96, y - 108); ctx.lineTo(x + 190, y - 108); ctx.stroke();
        T('atomic clock', x + 100, y - 122, { size: 27, w: 600, color: AMBER, track: 1 });
        ctx.restore();
      }
    }
  });

  // stat chips
  const chips = [['20,200', 'km altitude'], ['12 h', 'per orbit'], ['2×', 'a day']];
  const cw = 300, gap = 30, x0 = 90;
  chips.forEach((c, i) => {
    const a = p(u, 1.7 + i * 0.18, 2.2 + i * 0.18);
    const bx = x0 + i * (cw + gap);
    ctx.save();
    ctx.globalAlpha = a;
    ctx.strokeStyle = 'rgba(140,165,210,0.22)'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.roundRect(bx, 1570, cw, 168, 18); ctx.stroke();
    T(c[0], bx + 28, 1642, { size: 54, w: 700, fam: 'DejaVu Sans Mono', color: INK });
    T(c[1], bx + 28, 1694, { size: 27, w: 500, color: DIM, track: 1 });
    ctx.restore();
  });
}

function s3(u, d) {
  rise('The message', 84, 430, { size: 88, w: 800, track: -1 }, p(u, 0.1, 0.6));
  rise('is late', 84, 528, { size: 88, w: 800, track: -1, color: AMBER }, p(u, 0.22, 0.72));

  const topY = 748, botY = 1580, cx = 470;
  // nodes
  const na = p(u, 0.4, 0.9);
  ctx.save();
  ctx.globalAlpha = na;
  // satellite
  ctx.strokeStyle = 'rgba(140,165,210,0.55)'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.roundRect(cx - 46, topY - 46, 92, 92, 12); ctx.stroke();
  ctx.fillStyle = 'rgba(76,215,240,0.16)';
  ctx.fillRect(cx - 116, topY - 26, 62, 52); ctx.fillRect(cx + 54, topY - 26, 62, 52);
  ctx.strokeRect(cx - 116, topY - 26, 62, 52); ctx.strokeRect(cx + 54, topY - 26, 62, 52);
  T('satellite', cx, topY - 84, { size: 30, w: 600, color: DIM, align: 'center', track: 4 });

  phoneIcon(cx, botY - 10, 124);
  T('your phone', cx, botY + 136, { size: 30, w: 600, color: DIM, align: 'center', track: 4 });
  ctx.restore();

  // rail
  ctx.save();
  ctx.strokeStyle = 'rgba(140,165,210,0.20)'; ctx.lineWidth = 2; ctx.setLineDash([10, 14]);
  ctx.beginPath(); ctx.moveTo(cx, topY + 50); ctx.lineTo(cx, botY - 120); ctx.stroke();
  ctx.restore();

  // travelling pulse + live timer
  const cyc = 3.0, k = (u % cyc) / cyc;
  const py = lerp(topY + 50, botY - 120, k);
  ctx.beginPath(); ctx.arc(cx, py, 9, 0, Math.PI * 2);
  ctx.fillStyle = CYAN; ctx.fill();
  ctx.save();
  ctx.globalAlpha = 0.35;
  ctx.beginPath(); ctx.arc(cx, py, 26, 0, Math.PI * 2);
  ctx.strokeStyle = CYAN; ctx.lineWidth = 2; ctx.stroke();
  ctx.restore();
  if (k > 0.86) {
    const rr = (k - 0.86) / 0.14;
    ctx.beginPath(); ctx.arc(cx, botY - 120, 20 + rr * 70, 0, Math.PI * 2);
    ctx.strokeStyle = `rgba(76,215,240,${0.5 * (1 - rr)})`; ctx.lineWidth = 3; ctx.stroke();
  }

  // readout
  const ms = Math.round(67 * k);
  const rx = 700;
  T('flight time', rx, 900, { size: 30, w: 600, color: DIM, track: 3, alpha: p(u, 0.8, 1.2) });
  T(String(ms).padStart(2, '0'), rx, 1050, { size: 132, w: 700, color: AMBER, fam: 'DejaVu Sans Mono', alpha: p(u, 0.8, 1.2) });
  T('ms', rx + measure('00', { size: 132, w: 700, fam: 'DejaVu Sans Mono' }) + 8, 1050,
    { size: 54, w: 600, color: DIM, alpha: p(u, 0.8, 1.2) });
  const ba = p(u, 1.2, 1.7);
  ctx.save();
  ctx.globalAlpha = ba;
  ctx.fillStyle = 'rgba(140,165,210,0.18)';
  ctx.fillRect(rx, 1110, 290, 4);
  ctx.fillStyle = AMBER;
  ctx.fillRect(rx, 1110, 290 * k, 4);
  ctx.restore();
  T('sent at 0.000 s', rx, 1190, { size: 28, w: 500, color: FAINT, fam: 'DejaVu Sans Mono', alpha: ba });
  T('arrives at 0.067 s', rx, 1240, { size: 28, w: 500, color: FAINT, fam: 'DejaVu Sans Mono', alpha: ba });
}

function s4(u, d) {
  rise('Delay becomes', 84, 432, { size: 84, w: 800, track: -1 }, p(u, 0.1, 0.6));
  rise('distance', 84, 526, { size: 84, w: 800, track: -1, color: AMBER }, p(u, 0.22, 0.72));

  const l1 = p(u, 0.5, 0.95);
  T('0.067 s', 108, 790, { size: 112, w: 600, fam: 'DejaVu Sans Mono', color: INK, alpha: l1 });
  T('×', 108, 906, { size: 76, w: 400, color: FAINT, alpha: p(u, 0.75, 1.1) });
  T('300,000 km/s', 190, 912, { size: 76, w: 600, fam: 'DejaVu Sans Mono', color: DIM, alpha: p(u, 0.75, 1.1) });

  const rl = p(u, 1.15, 1.7) * (W - 216);
  ctx.fillStyle = AMBER; ctx.fillRect(108, 990, rl, 3);

  const ce = p(u, 1.35, 2.5);
  const val = 20100 * ce;
  T('=', 108, 1180, { size: 76, w: 400, color: FAINT, alpha: p(u, 1.35, 1.6) });
  T(fmt(val), 190, 1180, { size: 168, w: 800, color: AMBER, alpha: p(u, 1.35, 1.6) });
  const vw = measure(fmt(20100), { size: 168, w: 800 });
  T('km', 190 + measure(fmt(val), { size: 168, w: 800 }) + 18, 1180,
    { size: 62, w: 600, color: DIM, alpha: p(u, 1.9, 2.2) });

  // sphere cross-section
  const ga = p(u, 2.3, 2.9);
  const gx = 540, gy = 1720, gr = 196;
  ctx.save();
  ctx.globalAlpha = ga;
  ctx.beginPath(); ctx.arc(gx, gy, gr, Math.PI, Math.PI * 2);
  ctx.strokeStyle = 'rgba(76,215,240,0.40)'; ctx.lineWidth = 2.5; ctx.setLineDash([12, 10]); ctx.stroke();
  ctx.setLineDash([]);
  ctx.beginPath(); ctx.moveTo(gx, gy); ctx.lineTo(gx + gr * 0.72, gy);
  ctx.strokeStyle = 'rgba(255,194,75,0.75)'; ctx.lineWidth = 2; ctx.stroke();
  ctx.beginPath(); ctx.arc(gx, gy, 7, 0, Math.PI * 2); ctx.fillStyle = AMBER; ctx.fill();
  T('20,100 km', gx + gr * 0.36, gy - 18, { size: 26, w: 600, color: AMBER, fam: 'DejaVu Sans Mono', align: 'center' });
  ctx.restore();

  const cap = wrapLines('One signal gives one distance. That is a sphere of possible places.', 880, { size: 34, w: 500 });
  cap.forEach((l, i) => T(l, 108, 1310 + i * 46, { size: 34, w: 500, color: DIM, alpha: p(u, 2.2, 2.7) }));
}

function circleX(c1, r1, c2, r2) {
  const dx = c2.x - c1.x, dy = c2.y - c1.y;
  const dd = Math.hypot(dx, dy);
  if (dd > r1 + r2 || dd < Math.abs(r1 - r2)) return [];
  const a = (r1 * r1 - r2 * r2 + dd * dd) / (2 * dd);
  const h = Math.sqrt(Math.max(0, r1 * r1 - a * a));
  const mx = c1.x + (a * dx) / dd, my = c1.y + (a * dy) / dd;
  return [
    { x: mx + (h * dy) / dd, y: my - (h * dx) / dd },
    { x: mx - (h * dy) / dd, y: my + (h * dx) / dd },
  ];
}

function s5(u, d) {
  rise('Each sphere cuts', 84, 408, { size: 76, w: 800, track: -1 }, p(u, 0.05, 0.5));
  rise('the answer', 84, 492, { size: 76, w: 800, track: -1 }, p(u, 0.18, 0.62));

  const A = { x: 400, y: 1050, r: 286 };
  const B = { x: 716, y: 1170, r: 286 };
  const ptsAB = circleX(A, A.r, B, B.r);
  const cC = { x: 560, y: 636 };
  let keepI = 0;
  if (ptsAB.length === 2) {
    const d0 = Math.hypot(ptsAB[0].x - cC.x, ptsAB[0].y - cC.y);
    const d1 = Math.hypot(ptsAB[1].x - cC.x, ptsAB[1].y - cC.y);
    keepI = d0 <= d1 ? 0 : 1;
  }
  const youPt = ptsAB.length === 2 ? ptsAB[keepI] : null;
  const C = { x: cC.x, y: cC.y, r: youPt ? Math.hypot(youPt.x - cC.x, youPt.y - cC.y) : 360 };
  const pairs = [
    { c: A, at: 0.35, col: 'rgba(76,215,240,0.42)' },
    { c: B, at: 0.95, col: 'rgba(76,215,240,0.42)' },
    { c: C, at: 1.55, col: 'rgba(255,194,75,0.40)' },
  ];
  pairs.forEach((q, i) => {
    const k = p(u, q.at, q.at + 0.65);
    if (k <= 0) return;
    ctx.save();
    ctx.beginPath();
    ctx.arc(q.c.x, q.c.y, q.c.r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * k);
    ctx.strokeStyle = q.col; ctx.lineWidth = 2.5;
    ctx.setLineDash(i === 2 ? [] : [10, 10]);
    ctx.stroke();
    ctx.restore();
    // satellite marker
    ctx.beginPath(); ctx.arc(q.c.x, q.c.y, 7, 0, Math.PI * 2);
    ctx.fillStyle = i === 2 ? AMBER : CYAN; ctx.fill();
  });

  // intersection points of A and B
  const xs = ptsAB;
  if (u > 2.05 && xs.length === 2) {
    const ka = p(u, 2.05, 2.5);
    xs.forEach((pt, i) => {
      const good = i === keepI;
      const al = ka * (good ? 1 : 1 - p(u, 2.7, 3.3));
      if (al <= 0.01) return;
      ctx.save();
      ctx.globalAlpha = al;
      ctx.beginPath(); ctx.arc(pt.x, pt.y, good ? 16 : 10, 0, Math.PI * 2);
      ctx.fillStyle = good ? AMBER : 'rgba(242,246,255,0.55)';
      ctx.fill();
      if (good) {
        ctx.beginPath(); ctx.arc(pt.x, pt.y, 30 + Math.sin(u * 4) * 4, 0, Math.PI * 2);
        ctx.strokeStyle = 'rgba(255,194,75,0.55)'; ctx.lineWidth = 2; ctx.stroke();
      }
      ctx.restore();
      T(good ? 'you' : 'not you', pt.x + (good ? 40 : -30), pt.y + (good ? 8 : 40),
        { size: 30, w: 600, color: good ? AMBER : FAINT, align: good ? 'left' : 'right', alpha: al, track: 2 });
    });
  }

  // step row
  const steps = [['1', 'sphere'], ['2', 'circle'], ['3', 'two points']];
  const y = 1620;
  steps.forEach((s, i) => {
    const a = p(u, 0.35 + i * 0.6, 0.8 + i * 0.6);
    const on = u > 0.35 + i * 0.6;
    ctx.save();
    ctx.globalAlpha = a;
    ctx.beginPath(); ctx.arc(120 + i * 320, y - 10, 26, 0, Math.PI * 2);
    ctx.fillStyle = on ? 'rgba(255,194,75,0.14)' : 'rgba(140,165,210,0.10)';
    ctx.fill();
    ctx.strokeStyle = on ? AMBER : 'rgba(140,165,210,0.35)'; ctx.lineWidth = 2; ctx.stroke();
    T(s[0], 120 + i * 320, y, { size: 28, w: 700, color: on ? AMBER : FAINT, align: 'center', fam: 'DejaVu Sans Mono' });
    T(s[1], 160 + i * 320, y, { size: 34, w: 600, color: on ? INK : FAINT, track: 1 });
    ctx.restore();
  });
}

function s6(u, d) {
  rise('Four unknowns', 84, 452, { size: 92, w: 800, track: -1 }, p(u, 0.08, 0.55));

  const items = [['x', 'longitude'], ['y', 'latitude'], ['z', 'altitude'], ['t', 'time']];
  items.forEach((it, i) => {
    const a = p(u, 0.5 + i * 0.16, 0.95 + i * 0.16);
    const col = i % 2, row = Math.floor(i / 2);
    const bx = 84 + col * 468, by = 600 + row * 262;
    const isT = it[0] === 't';
    ctx.save();
    ctx.globalAlpha = a;
    ctx.beginPath(); ctx.roundRect(bx, by, 444, 230, 20);
    ctx.fillStyle = isT ? 'rgba(255,194,75,0.10)' : 'rgba(120,150,205,0.06)';
    ctx.fill();
    ctx.strokeStyle = isT ? 'rgba(255,194,75,0.75)' : 'rgba(140,165,210,0.24)';
    ctx.lineWidth = isT ? 2.5 : 1.5; ctx.stroke();
    T(it[0], bx + 36, by + 138, { size: 104, w: 500, color: isT ? AMBER : INK, fam: 'DejaVu Sans Mono', style: 'italic' });
    T(it[1], bx + 36, by + 192, { size: 30, w: 500, color: DIM, track: 2 });
    if (isT) T('4th satellite', bx + 444 - 36, by + 44, { size: 24, w: 600, color: AMBER, align: 'right', track: 2 });
    ctx.restore();
  });

  T('4 satellites  ·  4 equations  ·  1 position',
    84, 1150, { size: 38, w: 600, color: INK, alpha: p(u, 1.5, 2.0) });
  T('x, y, z and t are solved together, every second',
    84, 1204, { size: 30, w: 500, color: FAINT, alpha: p(u, 1.8, 2.3) });

  // four satellites fanning to one point
  const tx = 540, ty = 1772;
  const sats = [[190, 1452], [470, 1382], [750, 1382], [960, 1470]];
  sats.forEach((sp, i) => {
    const a = p(u, 1.9 + i * 0.12, 2.4 + i * 0.12);
    ctx.save();
    ctx.globalAlpha = a;
    ctx.strokeStyle = 'rgba(76,215,240,0.22)'; ctx.lineWidth = 1.6; ctx.setLineDash([8, 10]);
    ctx.beginPath(); ctx.moveTo(sp[0], sp[1] + 34); ctx.lineTo(tx, ty - 26); ctx.stroke();
    ctx.restore();
    ctx.save(); ctx.globalAlpha = a; satIcon(sp[0], sp[1], 52); ctx.restore();
  });
  const ta = p(u, 2.4, 2.9);
  ctx.save(); ctx.globalAlpha = ta;
  ctx.beginPath(); ctx.arc(tx, ty, 12, 0, Math.PI * 2); ctx.fillStyle = AMBER; ctx.fill();
  ctx.beginPath(); ctx.arc(tx, ty, 26 + Math.sin(u * 4) * 3, 0, Math.PI * 2);
  ctx.strokeStyle = 'rgba(255,194,75,0.45)'; ctx.lineWidth = 2; ctx.stroke();
  T('your position', tx, ty + 66, { size: 26, w: 600, color: FAINT, align: 'center', track: 3 });
  ctx.restore();
}

function s7(u, d) {
  const a1 = p(u, 0.1, 0.7);
  T('+38', 84, 470, { size: 138, w: 800, color: INK, fam: 'DejaVu Sans Mono', alpha: a1 });
  T('µs a day', 84 + measure('+38', { size: 138, w: 800, fam: 'DejaVu Sans Mono' }) + 22, 470,
    { size: 70, w: 600, color: DIM, alpha: p(u, 0.3, 0.9) });

  const cards = [
    { x: 84, t: 'SATELLITE CLOCK', s: 'weaker gravity', v: 'runs fast', col: AMBER },
    { x: 552, t: 'YOUR CLOCK', s: 'down here', v: 'runs slow', col: DIM },
  ];
  cards.forEach((c, i) => {
    const a = p(u, 0.6 + i * 0.18, 1.05 + i * 0.18);
    ctx.save();
    ctx.globalAlpha = a;
    ctx.beginPath(); ctx.roundRect(c.x, 560, 444, 250, 20);
    ctx.fillStyle = i === 0 ? 'rgba(255,194,75,0.08)' : 'rgba(120,150,205,0.05)';
    ctx.fill();
    ctx.strokeStyle = i === 0 ? 'rgba(255,194,75,0.55)' : 'rgba(140,165,210,0.22)';
    ctx.lineWidth = 1.8; ctx.stroke();
    T(c.t, c.x + 32, 620, { size: 26, w: 700, color: i === 0 ? AMBER : DIM, track: 3 });
    T(c.s, c.x + 32, 672, { size: 30, w: 500, color: FAINT });
    T(c.v, c.x + 32, 760, { size: 48, w: 700, color: INK });
    ctx.restore();
  });

  // drift line
  const ax0 = 108, ax1 = 972, ay = 940;
  const dl = p(u, 1.2, 2.0);
  ctx.save();
  ctx.strokeStyle = 'rgba(140,165,210,0.25)'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(ax0, ay); ctx.lineTo(ax0 + (ax1 - ax0) * dl, ay); ctx.stroke();
  for (let i = 0; i <= 10; i++) {
    const x = ax0 + (ax1 - ax0) * (i / 10);
    const on = x <= ax0 + (ax1 - ax0) * dl;
    ctx.fillStyle = on ? 'rgba(140,165,210,0.45)' : 'rgba(140,165,210,0.12)';
    ctx.fillRect(x - 1, ay - 8, 2, 16);
  }
  const dk = p(u, 1.4, 3.2, ease.inOut);
  const dx = ax0 + (ax1 - ax0) * dk;
  ctx.beginPath(); ctx.arc(dx, ay, 10, 0, Math.PI * 2); ctx.fillStyle = AMBER; ctx.fill();
  T('day 1', ax0, ay + 56, { size: 24, w: 500, color: FAINT, fam: 'DejaVu Sans Mono' });
  T('day 30', ax1, ay + 56, { size: 24, w: 500, color: FAINT, fam: 'DejaVu Sans Mono', align: 'right' });
  ctx.restore();

  // result
  const ra = p(u, 2.1, 2.7);
  T('uncorrected error', 84, 1180, { size: 30, w: 600, color: DIM, track: 3, alpha: ra });
  T('11 km', 84, 1345, { size: 150, w: 800, color: AMBER, alpha: ra });
  T('every day', 84 + measure('11 km', { size: 150, w: 800 }) + 24, 1345,
    { size: 54, w: 600, color: DIM, alpha: ra });
  T('38 microseconds a day sounds small. It is not.',
    84, 1435, { size: 32, w: 500, color: FAINT, alpha: p(u, 2.4, 2.9) });

  T('38 µs  ×  300,000 km/s  ≈  11 km', 84, 1590,
    { size: 30, w: 500, color: FAINT, fam: 'DejaVu Sans Mono', alpha: p(u, 2.7, 3.2) });
  ctx.fillStyle = p(u, 2.7, 3.1) ? 'rgba(140,165,210,0.20)' : 'rgba(0,0,0,0)';
  ctx.fillRect(84, 1630, 900 * p(u, 2.7, 3.2), 1);
}

function s8(u, d) {
  const sO = Math.min(fitSize('FOUR', 880, 204, { w: 900, track: -6 }),
                      fitSize('UNKNOWNS', 880, 204, { w: 900, track: -6 }));
  rise('FOUR', 84, 630, { size: sO, w: 900, track: -6 }, p(u, 0.1, 0.65));
  rise('UNKNOWNS', 84, 630 + sO * 0.92, { size: sO, w: 900, track: -6 }, p(u, 0.28, 0.85));
  ctx.fillStyle = AMBER;
  ctx.fillRect(88, 892, p(u, 0.85, 1.35) * 520, 7);

  T('solved in under a second', 88, 972, { size: 46, w: 400, color: DIM, alpha: p(u, 1.05, 1.5) });

  pulseDot(540, 1320, u, 16);
  T('you are here', 540, 1450, { size: 28, w: 600, color: FAINT, align: 'center', track: 4, alpha: p(u, 1.4, 1.8) });

  const fa = p(u, 1.8, 2.3);
  ctx.save();
  ctx.globalAlpha = fa;
  ctx.beginPath(); ctx.roundRect(84, 1540, 420, 96, 48);
  ctx.fillStyle = 'rgba(255,194,75,0.10)'; ctx.fill();
  ctx.strokeStyle = 'rgba(255,194,75,0.55)'; ctx.lineWidth = 1.6; ctx.stroke();
  T('≈ 3 m accuracy', 120, 1601, { size: 34, w: 600, color: AMBER, track: 1 });
  ctx.restore();
}

const DRAW = { title: s1, orbit: s2, signal: s3, formula: s4, geometry: s5, unknowns: s6, drift: s7, outro: s8 };

/* ---------- frame ---------- */
function frame(t) {
  drawBackground(t);
  let idx = TL.scenes.length - 1;
  for (let i = 0; i < TL.scenes.length; i++) {
    if (t >= TL.scenes[i].start - 1e-6) idx = i;
  }
  const sc = TL.scenes[idx];
  const u = t - sc.start;
  const fin = clamp((t - sc.start) / 0.55);
  const fout = clamp((sc.start + sc.dur - t) / 0.30);
  const a = Math.min(ease.out(fin), ease.out(fout));

  drawChrome(t, idx, BY[sc.id].kicker || '');

  ctx.save();
  ctx.globalAlpha = a;
  const dy = (1 - ease.out(fin)) * 26;
  ctx.translate(0, dy);
  DRAW[sc.layout](u, sc.dur, BY[sc.id]);
  ctx.restore();

  drawVignette();
  drawGrain(t);
}

window.__ready = (async () => {
  const [tl, sc] = await Promise.all([
    fetch('./timeline.json').then(r => r.json()),
    fetch('./script.json').then(r => r.json()),
  ]);
  TL = tl;
  sc.scenes.forEach(s => { BY[s.id] = s; });
  await document.fonts.load('900 100px "Inter Display"');
  await document.fonts.load('800 100px "Inter Display"');
  await document.fonts.load('800 100px Inter');
  await document.fonts.load('700 100px Inter');
  await document.fonts.load('600 100px Inter');
  await document.fonts.load('500 100px Inter');
  await document.fonts.load('400 100px Inter');
  await document.fonts.load('500 100px "DejaVu Sans Mono"');
  await document.fonts.ready;
  buildGrain();
  frame(0);
  return { w: W, h: H, total: TL.total, scenes: TL.scenes.length };
})();

window.__shoot = (t) => { frame(t); };
