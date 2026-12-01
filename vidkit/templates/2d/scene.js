// scene.js — 2D variant. Same project shape, no three.js: draw into a canvas.
// Use this for diagrams, charts, kinetic type, anything that is not a 3D set.
export const mode = '2d';

const INK = '#F2F6FF', DIM = '#8B99B4', AMBER = '#FFC24B', CYAN = '#4CD7F0';

export function build({ W, H }) {
  // replace with your own geometry; keep the (shot, u, t) signature
  const bars = [
    { label: 'DISTANCE', v: 0.62 },
    { label: 'CLOCK', v: 0.31 },
    { label: 'GEOMETRY', v: 0.88 },
  ];

  function draw(g, shot, u, t) {
    g.fillStyle = '#070b13';
    g.fillRect(0, 0, W, H);

    // soft grid
    g.strokeStyle = 'rgba(90,130,175,0.10)';
    g.lineWidth = 1;
    for (let x = 0; x <= W; x += 90) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); }
    for (let y = 0; y <= H; y += 90) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }

    // three growing bars
    const x0 = 120, y0 = 980;
    bars.forEach((b, i) => {
      const k = Math.min(1, Math.max(0, (u - 0.08 - i * 0.08) / 0.4));
      const breathe = 1 + 0.035 * Math.sin(t * 1.6 + i);   // keeps the frame alive
      const h = 420 * b.v * k * breathe;
      const x = x0 + i * 280;
      g.fillStyle = 'rgba(255,194,75,0.85)';
      g.fillRect(x, y0 - h, 150, Math.max(1, h));
      g.fillStyle = DIM;
      g.font = '600 24px "Inter Display"';
      g.fillText(b.label, x, y0 + 44);
      g.fillStyle = INK;
      g.font = '700 44px "DejaVu Sans Mono"';
      g.fillText(Math.round(300 * b.v * k) + '', x, y0 + 100);
    });

    // a scanning band, so no 3 s stretch is ever still
    const sy = ((t * 240) % (H + 400)) - 200;
    const band = g.createLinearGradient(0, sy - 120, 0, sy + 120);
    band.addColorStop(0, 'rgba(76,215,240,0)');
    band.addColorStop(0.5, 'rgba(76,215,240,0.10)');
    band.addColorStop(1, 'rgba(76,215,240,0)');
    g.fillStyle = band;
    g.fillRect(0, sy - 120, W, 240);

    // a sweep that keeps the frame alive
    const a = (t * 1.1) % (Math.PI * 2);
    g.strokeStyle = CYAN;
    g.lineWidth = 3;
    g.beginPath();
    g.arc(W / 2, 560, 220, a, a + 1.4);
    g.stroke();
  }

  return {
    draw,
    presence() { return { bars: true, sweep: true }; },
    facts() { return { bars: bars.length }; },
  };
}
