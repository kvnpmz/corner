// Generated entry point. frames.py writes this file next to spec.json, then
// renders it. Do not edit by hand: change spec.json or kit/film.tsx instead.
import { Composition, registerRoot } from "raea";
import specJson from "./spec.json" with { type: "json" };
import { Film, Spec } from "./kit/film";

const spec = specJson as unknown as Spec;
const fps = Number(spec.format.fps) || 30;
const durationInFrames = Math.round((Number(spec.format.dur) || 30) * fps);

registerRoot(() => (
  <Composition
    id={spec.id}
    component={() => <Film spec={spec} />}
    width={Number(spec.format.width) || 720}
    height={Number(spec.format.height) || 1280}
    fps={fps}
    durationInFrames={durationInFrames}
  />
));
