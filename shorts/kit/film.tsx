// The film template. One composition that builds a whole short from spec.json:
// a stage, a camera per shot, props that enter on their word, ground marks, text.
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "raea";
import { Actors, Actor, actorPosition } from "./actor";
import { Arrow, Bar, Disc, Ring } from "./marks";
import { Prop, PropMeta } from "./prop";
import { FieldRadio } from "./radio";
import { Low, Macro, Orbit, Push, Top } from "./rig";
import { Rig, Stage } from "./stage";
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
export type CameraSpec = {
  at?: [number, number, number];
  fov?: number;
  distance?: number;
  rad?: number;
  rad1?: number;
  az?: number;
  az1?: number;
  dy?: number;
  dy1?: number;
  type?: string;
  target?: string;
  cuts?: { u: number; type: "wide" | "close"; target?: string }[];
};
export type Scene = {
  id: string;
  t0: number; t1: number;
  shot?: string;
  rig?: Rig;
  actor_states?: Record<string, Partial<Actor>>;
  text?: string;
  words?: Word[];
  props?: PropMeta[];
  marks?: Mark[];
  camera?: CameraSpec;
  cuts?: Cut[];
  badge?: string;
  callout?: { text: string; x: number; y: number; dx: number; dy: number };
};
export type Spec = {
  id: string;
  format: { width: number; height: number; fps: number; dur: number };
  rig?: Rig;
  kicker?: string;
  watermark?: string;
  actors?: Actor[];
  scenes: Scene[];
};

const PROP_ACTS: Record<string, string> = {
  field_radio: "pop",
  boombox: "pop",
  ammo_box: "pop",
  metal_toolbox: "pop",
  wooden_crate_01: "slide",
  bolt_action_rifle_7_62: "rise",
};
const PROP_WORDS: Record<string, RegExp> = {
  field_radio: /radio|static|signal/i,
  boombox: /radio|static|signal/i,
  ammo_box: /four|signal|way/i,
  metal_toolbox: /goal|case|radio/i,
  wooden_crate_01: /wall|crate|stack|foot/i,
  bolt_action_rifle_7_62: /rifle|gun|machine/i,
};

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

function cueFor(scene: Scene, p: PropMeta, i: number, n: number): number | undefined {
  const words = scene.words || [];
  if (!words.length) return undefined;
  const rx = PROP_WORDS[p.id];
  const hit = rx ? words.find((w) => rx.test(String(w.word))) : undefined;
  if (hit) return hit.start;
  if (PROP_ACTS[p.id]) {
    const idx = Math.min(words.length - 1, Math.floor((i * words.length) / Math.max(1, n)));
    return words[idx].start;
  }
  return undefined;
}

type V3 = [number, number, number];
type Cut = { u: number; type: "wide" | "close"; target?: string };

function activeCut(scene: Scene, t: number): Cut | undefined {
  const list = scene.camera?.cuts || scene.cuts || [];
  return list.filter((k) => t >= k.u).slice(-1)[0];
}

function Camera({ scene, t, actors, now }: {
  scene: Scene; t: number; actors: Actor[]; now: number;
}) {
  const { h, w } = subject(scene);
  const c = scene.camera || {};
  const shot = (scene.shot || "product").toLowerCase();
  const fov = Number(c.fov ?? (shot === "macro" || shot === "detail" ? 38 : 36));
  const at: V3 = c.at ?? [0, h * 0.45, 0];
  const rad = Number(c.rad ?? c.distance ?? distanceFor(Math.max(h, w), 0.42, fov));
  const rad1 = Number(c.rad1 ?? rad);
  const az = Number(c.az ?? 1.1);
  const az1 = Number(c.az1 ?? az);
  const dy = Number(c.dy ?? rad * 0.32);
  const dy1 = Number(c.dy1 ?? dy);
  const from: V3 = [at[0] + Math.sin(az) * rad, at[1] + dy, at[2] + Math.cos(az) * rad];
  const to: V3 = [at[0] + Math.sin(az1) * rad1, at[1] + dy1, at[2] + Math.cos(az1) * rad1];

  const cut = activeCut(scene, t);
  if (cut?.type === "close") {
    const id = cut.target || "man";
    const a = actors.find((x) => x.id === id);
    const p: V3 = a ? actorPosition(a, now) : [0, 0, 0];
    const s = a?.scale ?? 1;
    const near: V3 = [p[0], p[1] + 1.0 * s, p[2] + 0.02];
    const side = id === "woman" ? -0.18 : 0.18;
    const closeFrom: V3 = [near[0] + side + 0.08, near[1] + 0.1, near[2] + 1.6];
    const closeTo: V3 = [near[0] + side * 0.5, near[1] + 0.04, near[2] + 1.5];
    return <Push at={near} from={closeFrom} to={closeTo} fov={40} t={t} />;
  }
  if (cut?.type === "wide") {
    return <Push at={at} from={from} to={to} fov={fov} t={t} />;
  }

  if (shot === "top" || shot === "aerial" || shot === "diagram") {
    return <Top at={at} height={Math.max(2, rad * 0.95)} fov={fov + 4} t={t} />;
  }
  if (shot === "macro" || shot === "detail") {
    return <Macro at={at} distance={Math.max(0.6, rad * 0.45)} fov={fov} t={t} />;
  }
  if (shot === "orbit" || shot === "turntable") {
    return <Orbit at={at} radius={rad} height={at[1] + dy} fov={fov} t={t} />;
  }
  if (shot === "wide" || shot === "low" || shot === "establish") {
    return <Low at={at} distance={rad * 1.1} fov={fov + 2} />;
  }
  return <Push at={at} from={from} to={to} fov={fov} t={t} />;
}

function grow2(from: [number, number], to: [number, number], k: number) {
  const mx = (from[0] + to[0]) / 2, mz = (from[1] + to[1]) / 2;
  return [
    [mx + (from[0] - mx) * k, mz + (from[1] - mz) * k] as [number, number],
    [mx + (to[0] - mx) * k, mz + (to[1] - mz) * k] as [number, number],
  ] as [[number, number], [number, number]];
}

function grow3(from: [number, number, number], to: [number, number, number], k: number) {
  const m: V3 = [(from[0] + to[0]) / 2, (from[1] + to[1]) / 2, (from[2] + to[2]) / 2];
  return [
    [m[0] + (from[0] - m[0]) * k, m[1] + (from[1] - m[1]) * k, m[2] + (from[2] - m[2]) * k] as V3,
    [m[0] + (to[0] - m[0]) * k, m[1] + (to[1] - m[1]) * k, m[2] + (to[2] - m[2]) * k] as V3,
  ] as [V3, V3];
}

function Marks({ scene, u }: { scene: Scene; u: number }) {
  const marks = scene.marks || [];
  const k = Math.min(1, Math.max(0, (u - 0.12) / 0.28));
  if (k <= 0) return null;
  return (
    <>
      {marks.map((m, i) => {
        const colour = m.colour || C.amber;
        if (m.kind === "ring" && m.at) {
          return <Ring key={i} at={m.at} r={(m.r ?? 0.5) * k} colour={colour} />;
        }
        if (m.kind === "disc" && m.at) {
          return <Disc key={i} at={m.at} r={(m.r ?? 0.5) * k} colour={colour} />;
        }
        if (m.kind === "bar" && m.from && m.to) {
          const [a, b] = grow2(m.from as [number, number], m.to as [number, number], k);
          return <Bar key={i} from={a} to={b} colour={colour} />;
        }
        if (m.kind === "arrow" && m.from && m.to) {
          const f = m.from as [number, number, number];
          const t2 = m.to as [number, number, number];
          const [a, b] = grow3([f[0], f[1] ?? 0, f[2] ?? 0], [t2[0], t2[1] ?? 1, t2[2] ?? 0], k);
          return <Arrow key={i} from={a} to={b} colour={colour} />;
        }
        return null;
      })}
    </>
  );
}

// Put a bunker actor on the surface, not inside a wall or the solid block.
function bunkerSupport(x: number, z: number): number {
  if (x >= -2.1 && x <= 2.3 && z >= -1.65 && z <= 0.7) return 1.06;
  if (x >= -1.05 && x <= 0.4 && z > 0.7 && z <= 2.5) {
    const t = Math.max(0, Math.min(1, (2.45 - z) / 1.85));
    return 0.075 + t * 0.92 + 0.07;
  }
  return 0;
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
  const cut = activeCut(scene, u);
  const speaker = cut?.type === "close" ? (cut.target || "man") : undefined;
  const baseActors = (spec.actors || []).map((a) => {
    const state = scene.actor_states?.[a.id] || {};
    const merged = { ...a, ...state };
    if (Object.prototype.hasOwnProperty.call(state, "at")) {
      delete merged.path;
      if (spec.rig === "bunker" && merged.at?.length === 3) {
        const p = merged.at as V3;
        merged.at = [p[0], bunkerSupport(p[0], p[2]), p[2]];
      }
    }
    return merged;
  });
  const activeActors = baseActors.filter(
    (a) => (a.t0 ?? -1e9) <= t && t < (a.t1 ?? 1e9));
  const props = scene.props || [];
  const rig: Rig = scene.rig || spec.rig || "studio";
  const sky = rig === "field" ? "#3E7FAE"
    : rig === "room" ? "#2E5F91"
    : rig === "bunker" ? "#C8A76A" : C.backdrop;

  return (
    <AbsoluteFill style={{ background: sky }}>
      <Stage rig={rig} backdrop={rig !== "field"}>
        {props.map((p, i) => (
          p.id === "field_radio" ? (
            <FieldRadio key={i} at={p.at || [0, 0]} yaw={p.yaw || 0} />
          ) : (
            <Prop key={i} meta={p} now={t}
              act={p.act || PROP_ACTS[p.id]}
              cue={cueFor(scene, p, i, props.length)} />
          )
        ))}
        <Actors items={activeActors} now={t} speaker={speaker} />
        <Marks scene={scene} u={u} />
      </Stage>
      <Camera scene={scene} t={u} actors={baseActors} now={t} />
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
