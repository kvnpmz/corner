// rig.js — camera math and easing, no subject knowledge.
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const lerp = (a, b, t) => a + (b - a) * t;

export const ease = {
  out: t => 1 - Math.pow(1 - t, 3),
  in: t => t * t * t,
  inOut: t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  soft: t => 1 - Math.pow(1 - t, 2),
  back: t => 1 + 2.4 * Math.pow(t - 1, 3) + 1.6 * Math.pow(t - 1, 2),
};

// progress of u through [a,b], eased
export const pr = (u, a, b, fn = ease.out) => fn(clamp((u - a) / (b - a)));

/* ---------- framing ----------
   A vertical frame is narrow: horizontal fov is much smaller than vertical.
   Put the subject's on-screen width into distFor() and get the camera distance
   that fits it. This is the one formula worth not rediscovering per project. */
export const ASPECT = 9 / 16;

export function hfovDeg(fovDeg, aspect = ASPECT) {
  return 2 * Math.atan(Math.tan((fovDeg * Math.PI) / 360) * aspect) * 180 / Math.PI;
}

export function distForWidth(width, fovDeg = 40, aspect = ASPECT, margin = 1.18) {
  return (width * margin) / 2 / Math.tan((hfovDeg(fovDeg, aspect) * Math.PI) / 360);
}

export function distForHeight(height, fovDeg = 40, margin = 1.18) {
  return (height * margin) / 2 / Math.tan((fovDeg * Math.PI) / 360);
}

/* camera on a circle around (cx,cy,cz) at azimuth a, radius r, height y */
export function orbit(cx, cy, cz, r, y, a) {
  return [cx + Math.sin(a) * r, cy + y, cz + Math.cos(a) * r];
}

/* hand-held style wobble; deterministic in t */
export function drift(t, amp = 0.5, sp = 0.33) {
  return [Math.sin(t * sp + 1.3) * 0.20 * amp, Math.sin(t * sp * 0.77) * 0.10 * amp];
}

/* aim a little under the subject so it sits above the caption band */
export function lift(pos, look, k = 0.05) {
  const d = Math.hypot(pos[0] - look[0], pos[1] - look[1], pos[2] - look[2]);
  return [look[0], look[1] - k * d, look[2]];
}

/* seeded rng so every run is identical */
export function mulberry32(a) {
  return function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
