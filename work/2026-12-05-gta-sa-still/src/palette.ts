// src/palette.ts - the frame's colours in one place.
//
// TONES are the ten the spec asks for, as they must appear in the finished PNG (after the
// warm grade).  Everything that is drawn is solved backwards from these: the unlit sky
// cards carry the pre-grade value of a tone, and every lit material's albedo is that tone
// divided by the measured response of its surface (evidence/scripts/palette_solve.py,
// correct.py) - never a colour picked by eye.
export const TONES = {
  asphalt: "#55524B",
  pavement: "#9C9384",
  dirt: "#B99A63",
  foliage: "#4E6A33",
  stucco: "#D8C7A6",
  skyUpper: "#5C8FC4",
  skyHorizon: "#C6D3D6",
  skin: "#8A5A3B",
  shirt: "#E4DFD2",
  denim: "#3F5675",
} as const;

/** the era's orange cast: #FFD2A0 soft-lit over the whole frame, 12 % of the way */
export const GRADE = { tint: "#FFD2A0", strength: 0.12 };

/** what the unlit sky cards carry so that they land on the tones once the grade is on */
export const SKY_PRE_GRADE = {
  upper: "#558BC3", // -> #5C8FC4
  mid: "#779CC3", //    a step between the two
  low: "#A1BCC8", //    a step between the two
  horizon: "#C3D1D5", // -> #C6D3D6
};
