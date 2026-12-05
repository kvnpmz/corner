// 011 — "Why you clear a corner before you take it". One continuous camera over a walled yard with a
// perpendicular blue grid room, two toy soldiers and one orange line of sight zeroed on the corner's mouth.
// Picture only: audio/master.wav is muxed at encode time on the same 30 fps clock as src/timing.ts.

import { AbsoluteFill, Composition, registerRoot, useCurrentFrame } from "raea";
import { Canvas3D } from "raea/3d";
import { AmbientOcclusion } from "raea/pbr";
import { Camera3d } from "raea/camera";
import { cameraProps } from "./src/film.ts";
import { C } from "./src/set.ts";
import { Beam, Lighting, Rifle, Set, Soldier } from "./src/scene.tsx";
import { shotState } from "./src/film.ts";
import { TOTAL_FRAMES, TOTAL_SECONDS } from "./src/timing.ts";

const MAX_W = 800;
const BASE = 104;
const MIN = 82;
const BASELINE = 1400;

/** Lay a fragment out in one or two lines, sized so it never runs into the frame's margins. */
function layout(text: string): { lines: string[]; size: number } {
  const width = (s: string, size: number) => s.length * size * 0.56;
  let size = BASE;
  let lines = [text];
  if (width(text, size) > MAX_W) {
    const words = text.split(" ");
    let best = words;
    let bestW = Infinity;
    for (let i = 1; i < words.length; i++) {
      const a = words.slice(0, i).join(" ");
      const b = words.slice(i).join(" ");
      const w = Math.max(width(a, size), width(b, size));
      if (w < bestW) {
        bestW = w;
        best = [a, b];
      }
    }
    lines = best;
  }
  while (size > MIN && lines.some((l) => width(l, size) > MAX_W)) size -= 2;
  return { lines, size };
}

function Caption({ text }: { text: string | null }) {
  if (!text) return null;
  const { lines, size } = layout(text);
  const lineHeight = Math.round(size * 1.2);
  const first = lines.length === 1 ? BASELINE : BASELINE - Math.round(lineHeight / 2);
  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", left: 0, top: 0 }}>
      {lines.map((line, i) => (
        <text
          key={i}
          x={540}
          y={first + i * lineHeight}
          textAnchor="middle"
          fill="#FFFFFF"
          stroke="#000000"
          strokeWidth={Math.max(8, size * 0.105)}
          strokeLinejoin="round"
          paintOrder="stroke"
          style={{
            fontFamily: "Inter, DejaVu Sans, sans-serif",
            fontWeight: 800,
            fontSize: size,
            letterSpacing: "0.005em",
          }}
        >
          {line}
        </text>
      ))}
    </svg>
  );
}

function Film() {
  const frame = useCurrentFrame();
  const st = shotState(frame);
  const cam = cameraProps(frame);

  return (
    <AbsoluteFill style={{ backgroundColor: C.sky }}>
      <Canvas3D layered>
        <Camera3d {...cam} />
        <Lighting />
        <AmbientOcclusion quality="medium" thickness={0.22} />
        <Set />
        <Beam from={st.beam.from} end={st.beam.end} />
        <Soldier rig={st.blue} color={C.blue} name="blue-soldier" />
        <Rifle rig={st.blue} name="blue-rifle" />
        <Soldier rig={st.red} color={C.red} name="red-soldier" />
        <Rifle rig={st.red} name="red-rifle" />
      </Canvas3D>

      <div data-allow-overlap style={{ position: "absolute", inset: 0 }}>
        <Caption text={st.caption ? st.caption.text : null} />
      </div>
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="why-you-clear-a-corner" component={Film} width={1080} height={1920} fps={30} durationInFrames={TOTAL_FRAMES} />
));

export const FILM_SECONDS = TOTAL_SECONDS;
export { FRAME_FACTS, CAMERA_FACTS } from "./src/film.ts";
