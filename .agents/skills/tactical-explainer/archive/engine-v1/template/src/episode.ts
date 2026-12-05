// Episode content only. Geometry, camera, poses, lighting and style live in the other modules.
// `scripts/apply_episode.py` rewrites this file from the project's episode.json.
// Keep this file data-only: six spoken lines, their measured windows in master.wav, and the caption fragments.

export interface EpisodeSpec {
  id: string;
  title: string;
  speech: [number, number][];
  captions: string[][];
}

export const EPISODE: EpisodeSpec = {
  id: "tactical-explainer",
  title: "Why stopping in the open gets you killed",
  speech: [
    [0.22, 3.93],
    [6.51, 9.79],
    [13.04, 17.63],
    [19.55, 23.24],
    [26.09, 29.6],
    [32.65, 36.49],
  ],
  captions: [
    ["If you stop", "in the open", "to take aim", "you give the enemy", "time to aim first"],
    ["Drop to one knee", "the shot steadies", "but you are", "still a target"],
    ["Cover breaks", "the line of fire", "a crate", "a wall", "anything solid"],
    ["Keep moving low", "his rifle stays", "where he last", "saw you standing"],
    ["Wait one second", "then rise", "the other side", "of the crate"],
    ["He aims where you were", "not where you are", "that one second", "saves you"],
  ],
};
