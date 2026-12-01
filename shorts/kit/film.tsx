// The film template. One composition that builds a whole short from spec.json:
// a stage, a camera per shot, props at true size, ground marks, word-synced text.
// The agent writes the spec, not this file.
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "raea";
import { Actors, Actor } from "./actor";
import { Arrow, Bar, Disc, Ring } from "./marks";
import { Prop, PropMeta } from "./prop";
import { Low, Macro, Orbit, Push, Top } from "./rig";
import { Stage } from "./stage";
import { Badge, Callout, Caption, Kicker, Watermark } from "./type";
import { C, distanceFor } from "./theme";

export type Word = { word: string; start: number; end: number };
export type Mark = {
  kind: "ring" | "disc" | "bar" | "arrow";
  at?: [number, number];
  r?: number;
  from?: [number, number] | [number, number, number];
  to?: [number, number] | [number, number, number];
  colour?: string;
};
export type Scene = {
  id: string;
  t0: number; t1: number;
  shot?: string;
  text?: string;
  words?: Word[];
  props?: PropMeta[];
  marks?: Mark[];
  camera?: { at?: [number, number, number]; fov?: number; distance?: number; height?: number };
  badge?: string;
  callout?: { text: string; x: number; y: number; dx: number; dy: number };
};
export type Spec = {
  id: string;
  format: { width: number; height: number; fps: number; dur: number };
  rig?: "studio" | "overcast" | "night" | "table";
  kicker?: string;
  watermark?: string;
  actors?: Actor[];
  scenes: Scene[];
};

// The tallest prop is what the camera frames; 0.35 of frame height is the target.
function subject(scene: Scene) {
  const props = scene.props || [];
  let h = 0.4;
  let widest = 0.4;
  for (const p of props) {
    const s = p.size_m || [0.4, 0.4, 0.4];
    h = Math.max(h, s[1]);
    widest = Math.max(widest, Math.max(s[0], s[2]));
  }
  return { h, w: widest, n: props.length || 1 };
}

function Camera({ scene, t }: { scene: Scene; t: number }) {
  const { h, w } = subject(scene);
  const shot = (scene.shot || "product").toLowerCase();
  const c = scene.camera || {};
  const fov = c.fov ?? (shot === "macro" || shot === "detail" ? 38 : 32);
  const dist = c.distance ?? distanceFor(Math.max(h, w), 0.42, fov);
  const at: [number, number, number] = c.at ?? [0, h * 0.45, 0];

  if (shot === "macro" || shot === "detail") {
    return <Macro at={at} distance={dist * 0.55} fov={fov} t={t} />;
  }
  if (shot === "top" || shot === "aerial" || shot === "diagram" || shot === "map") {
    return <Top at={at} height={c.height ?? dist * 1.9} fov={fov + 4} t={t} />;
  }
  if (shot === "orbit" || shot === "turntable") {
    return <Orbit at={at} radius={dist} height={at[1] + dist * 0.35} fov={fov} t={t} />;
  }
  if (shot === "wide" || shot === "low" || shot === "establish") {
    return <Low at={at} distance={dist * 1.15} fov={fov + 4} />;
  }
  return (
    <Push
      at={at}
      from={[dist * 0.45, at[1] + dist * 0.55, dist]}
      to={[dist * 0.35, at[1] + dist * 0.45, dist * 0.82]}
      fov={fov}
      t={t}
    />
  );
}

function Marks({ scene }: { scene: Scene }) {
  const marks = scene.marks || [];
  return (
    <>
      {marks.map((m, i) => {
        const colour = m.colour || C.amber;
        if (m.kind === "ring" && m.at) {
          return <Ring key={i} at={m.at} r={m.r ?? 0.5} colour={colour} />;
        }
        if (m.kind === "disc" && m.at) {
          return <Disc key={i} at={m.at} r={m.r ?? 0.5} colour={colour} />;
        }
        if (m.kind === "bar" && m.from && m.to) {
          return <Bar key={i} from={m.from as [number, number]} to={m.to as [number, number]} colour={colour} />;
        }
        if (m.kind === "arrow" && m.from && m.to) {
          const f = m.from as [number, number, number];
          const t2 = m.to as [number, number, number];
          return <Arrow key={i} from={[f[0], f[1] ?? 0, f[2] ?? 0]}
                        to={[t2[0], t2[1] ?? 1, t2[2] ?? 0]} colour={colour} />;
        }
        return null;
      })}
    </>
  );
}

export function Film({ spec }: { spec: Spec }) {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const scenes = spec.scenes || [];
  const scene = scenes.find((s) => t >= s.t0 && t < s.t1) || scenes[scenes.length - 1];
  if (!scene) return <AbsoluteFill style={{ background: C.backdrop }} />;

  const beat = {
    t0: Math.round(scene.t0 * fps),
    t1: Math.round(scene.t1 * fps),
    words: (scene.words || []).map((w) => ({
      word: w.word,
      start: Math.round(w.start * fps),
      end: Math.round(w.end * fps),
    })),
    text: scene.text,
  };
  const u = (t - scene.t0) / Math.max(0.001, scene.t1 - scene.t0);
  const activeActors = (spec.actors || []).filter(
    (a) => (a.t0 ?? -1e9) <= t && t < (a.t1 ?? 1e9));

  return (
    <AbsoluteFill style={{ background: C.backdrop }}>
      <Stage rig={spec.rig || "studio"}>
        {(scene.props || []).map((p, i) => <Prop key={i} meta={p} />)}
        <Actors items={activeActors} now={t} />
        <Marks scene={scene} />
      </Stage>
      <Camera scene={scene} t={u} />
      <Kicker>{spec.kicker || "SHORT"}</Kicker>
      {scene.badge ? <Badge text={scene.badge} /> : null}
      {scene.callout ? (
        <Callout x={scene.callout.x} y={scene.callout.y} dx={scene.callout.dx}
                 dy={scene.callout.dy} text={scene.callout.text} colour={C.ink} align="right" />
      ) : null}
      <Caption beat={beat} />
      {spec.watermark ? <Watermark>{spec.watermark}</Watermark> : null}
    </AbsoluteFill>
  );
}
