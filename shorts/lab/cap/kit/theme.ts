// House style for every /shs video. Sizes are fractions of the frame, so the
// same numbers hold at 360x640 (test) and 720x1280 (ship).

export const C = {
  ink: "#F2F6FF",
  dim: "#B9C4D4",
  faint: "#7C8A9E",
  amber: "#FFC24B",
  red: "#FF4B4B",
  green: "#57D98A",
  cyan: "#4CD7F0",
  ground: "#8A9099",
  backdrop: "#1B2129",
  paper: "#EDE8DF",
};

export const FONT = "Inter, 'DejaVu Sans', sans-serif";

// fractions of the frame
export const F = {
  pad: 0.06,          // side margin
  captionY: 0.755,    // top of the caption block
  captionSize: 0.036, // of frame height
  kickerSize: 0.016,
  labelSize: 0.015,
  badgeSize: 0.018,
  markSize: 0.013,
  bottomSafe: 0.12,   // platform UI lives below this
};

export const TYPE = {
  caption: 46, kicker: 20, label: 18, badge: 22, watermark: 16,
};

// A camera distance that keeps a subject of `size` metres filling `fill` of the
// frame height at `fov` degrees.
export function distanceFor(size: number, fill = 0.35, fov = 32) {
  return (size / fill) / (2 * Math.tan((fov * Math.PI) / 360));
}
