// overlay.js — the interface layer: chrome, label, caption cards, readout,
// footer, grain, vignette. Everything is driven by theme.json, nothing by subject.
import { clamp, pr, mulberry32 } from './rig.js';

export function makeOverlay(ctx, theme) {
  const T = theme.type, C = theme.color;
  const W = theme.width, H = theme.height;
  const cap = theme.caption;

  const text = (s, x, y, o = {}) => {
    const { size = 24, w = 500, color = C.ink, align = 'left', base = 'alphabetic',
            track = 0, alpha = 1, fam = T.family, style = '' } = o;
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
  };

  const measure = (s, o = {}) => {
    const { size = 24, w = 500, track = 0, fam = T.family } = o;
    ctx.save();
    ctx.letterSpacing = track + 'px';
    ctx.font = `${w} ${size}px "${fam}"`;
    const r = ctx.measureText(s).width;
    ctx.restore();
    return r;
  };

  const fitSize = (s, maxW, size, o = {}) => {
    const wd = measure(s, { ...o, size });
    return wd > maxW ? Math.floor(size * maxW / wd) : size;
  };

  // grain tile, seeded
  const tile = document.createElement('canvas');
  tile.width = tile.height = 256;
  {
    const g = tile.getContext('2d'), img = g.createImageData(256, 256), rnd = mulberry32(778899);
    for (let i = 0; i < img.data.length; i += 4) {
      const v = 118 + rnd() * 132;
      img.data[i] = img.data[i + 1] = img.data[i + 2] = v;
      img.data[i + 3] = 13 + rnd() * 15;
    }
    g.putImageData(img, 0, 0);
  }
  const grain = ctx.createPattern(tile, 'repeat');

  function draw(shot, u, t, idx, shots) {
    ctx.clearRect(0, 0, W, H);

    // ---- top chrome ----
    ctx.fillStyle = C.rule;
    ctx.fillRect(84, 150, W - 168, 1);
    ctx.fillStyle = C.accent;
    ctx.beginPath(); ctx.arc(96, 118, 5, 0, Math.PI * 2); ctx.fill();
    text(theme.header.title, 112, 126, { size: 26, w: 700, color: C.dim, track: 5 });
    if (theme.header.kicker) {
      text(theme.header.kicker, 112 + measure(theme.header.title, { size: 26, w: 700, track: 5 }) + 16,
        126, { size: 26, w: 500, color: C.faint, track: 5 });
    }
    text(String(idx + 1).padStart(2, '0') + ' / ' + String(shots.length).padStart(2, '0'),
      W - 96, 126, { size: 26, w: 500, color: C.faint, fam: T.mono, align: 'right', track: 2 });

    // ---- shot ticks ----
    {
      const n = shots.length, y = 176, x0 = 84, x1 = W - 84, gap = 8;
      const seg = (x1 - x0 - gap * (n - 1)) / n;
      for (let i = 0; i < n; i++) {
        ctx.globalAlpha = i < idx ? 0.55 : i === idx ? 0.95 : 0.20;
        ctx.fillStyle = C.accent;
        ctx.fillRect(x0 + i * (seg + gap), y, seg, 3);
      }
      ctx.globalAlpha = 1;
    }

    // ---- shot label ----
    if (shot.label) {
      const a = pr(u, 0.04, 0.30);
      const size = fitSize(shot.label, 720, theme.label.size, { w: 800, track: 1 });
      text(shot.label, 84, 288 + (1 - a) * 18, { size, w: 800, color: C.accent, alpha: a, track: 1 });
    }

    // ---- readout rows ----
    if (shot.ro && shot.ro.length) {
      const a = pr(u, 0.10, 0.40);
      ctx.save();
      ctx.globalAlpha = a;
      const scrim = ctx.createLinearGradient(0, 1320, 0, 1580);
      scrim.addColorStop(0, 'rgba(5,9,16,0)');
      scrim.addColorStop(0.45, 'rgba(5,9,16,0.52)');
      scrim.addColorStop(1, 'rgba(5,9,16,0.28)');
      ctx.fillStyle = scrim;
      ctx.fillRect(0, 1320, W, 260);
      ctx.fillStyle = C.rule;
      ctx.fillRect(84, 1372, W - 168, 1);
      if (shot.ro.length > 1) ctx.fillRect(W / 2 - 1, 1386, 1, 130);
      shot.ro.slice(0, 2).forEach(([lab, val], i) => {
        const x = i === 0 ? 84 : W / 2 + 28;
        text(lab, x, 1414, { size: 22, w: 600, color: C.faint, track: 4 });
        text(val, x, 1484, { size: 54, w: 700, color: i === 0 ? C.ink : C.accent, fam: T.mono });
      });
      ctx.restore();
    }

    // ---- caption pool: soft shade so white type holds over any background ----
    ctx.save();
    ctx.translate(W / 2, cap.y - 30);
    ctx.scale(1, 0.25);
    const pool = ctx.createRadialGradient(0, 0, 60, 0, 0, 720);
    pool.addColorStop(0, 'rgba(3,6,11,0.80)');
    pool.addColorStop(0.60, 'rgba(3,6,11,0.72)');
    pool.addColorStop(0.86, 'rgba(3,6,11,0.30)');
    pool.addColorStop(1, 'rgba(3,6,11,0)');
    ctx.fillStyle = pool;
    ctx.fillRect(-W, -900, 2 * W, 1800);
    ctx.restore();

    // ---- captions ----
    for (const c of shot.chunks) {
      if (t >= c.t0 - 0.02 && t <= c.t1 + 0.06) {
        const size = fitSize(c.w, cap.maxW, cap.size, { w: cap.weight, fam: cap.family });
        ctx.save();
        ctx.font = `${cap.weight} ${size}px "${cap.family}"`;
        ctx.textAlign = 'center';
        ctx.shadowColor = 'rgba(2,4,9,0.92)';
        ctx.shadowBlur = 26;
        ctx.shadowOffsetY = 4;
        ctx.fillStyle = C.ink;
        ctx.fillText(c.w, W / 2, cap.y);
        ctx.shadowBlur = 12;
        ctx.fillText(c.w, W / 2, cap.y);
        ctx.restore();
        break;
      }
    }

    // ---- footer strip ----
    ctx.fillStyle = C.rule;
    ctx.fillRect(84, 1596, W - 168, 1);
    text(theme.footer.left, 84, 1640, { size: 20, w: 600, color: C.faint, track: 4 });
    const tc = Math.floor(t);
    text('T+ 00:' + String(tc).padStart(2, '0') + '.' + Math.floor((t - tc) * 10),
      W - 96, 1640, { size: 20, w: 500, color: C.faint, fam: T.mono, align: 'right', track: 2 });

    // ---- progress ----
    ctx.fillStyle = C.rule;
    ctx.fillRect(0, H - 8, W, 8);
    ctx.fillStyle = C.accent;
    ctx.fillRect(0, H - 8, W * clamp(t / theme.total), 8);

    // ---- grain + vignette ----
    ctx.save();
    ctx.globalAlpha = 0.5;
    ctx.translate(-(t * 61) % 256, -(t * 97) % 256);
    ctx.fillStyle = grain;
    ctx.fillRect(0, 0, W + 256, H + 256);
    ctx.restore();

    const vg = ctx.createRadialGradient(W / 2, H * 0.46, H * 0.26, W / 2, H * 0.5, H * 0.8);
    vg.addColorStop(0, 'rgba(0,0,0,0)');
    vg.addColorStop(1, 'rgba(3,5,10,0.62)');
    ctx.fillStyle = vg;
    ctx.fillRect(0, 0, W, H);
  }

  return { draw, text, measure, fitSize, cap };
}
