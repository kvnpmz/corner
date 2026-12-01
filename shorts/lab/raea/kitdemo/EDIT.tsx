// Kit demo: a prop on the studio stage, a ground ring, a measure bar, a lift
// arrow, a word-synced caption. This is the shape a /shs composition takes.
import { AbsoluteFill, Composition, registerRoot, useCurrentFrame } from "raea";
import { Stage } from "../../kit/stage";
import { Prop, PropMeta } from "../../kit/prop";
import { Bar, Ring, Arrow } from "../../kit/marks";
import { Badge, Callout, Caption, Kicker } from "../../kit/type";
import { Push } from "../../kit/rig";
import { C } from "../../kit/theme";

const BARREL: PropMeta = {
  id: "Barrel_01",
  glb: "Barrel_01/Barrel_01.glb",
  size_m: [0.563, 0.88, 0.563],
  tags: ["barrel", "containers", "industrial"],
  licence: "CC0-1.0",
};

const BEAT = {
  t0: 0,
  t1: 60,
  words: [
    { word: "One", start: 0, end: 10 },
    { word: "barrel,", start: 10, end: 20 },
    { word: "two", start: 20, end: 30 },
    { word: "metres", start: 30, end: 42 },
    { word: "of", start: 42, end: 48 },
    { word: "space.", start: 48, end: 60 },
  ],
};

function Shot() {
  const f = useCurrentFrame();
  const t = f / 60;
  return (
    <AbsoluteFill style={{ background: C.backdrop }}>
      <Stage rig="studio">
        <Prop meta={BARREL} at={[0, 0]} />
        <Ring at={[0, 0]} r={0.62} colour={C.amber} />
        <Bar from={[-1.0, 1.0]} to={[1.0, 1.0]} colour={C.ink} />
        <Arrow from={[0.75, 0.2, 0]} to={[0.75, 1.15, 0]} colour={C.amber} />
      </Stage>
      <Push at={[0, 0.44, 0]} from={[1.5, 1.15, 2.6]} to={[1.1, 0.95, 2.0]} fov={32} t={t} />
      <Kicker y={44}>Short #04</Kicker>
      <Badge x={44} y={96} text="2 m" />
      <Callout x={430} y={620} dx={-70} dy={-60} text="Barrel" colour={C.ink} align="right" />
      <Caption beat={BEAT} />
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="kit" component={Shot} width={720} height={1280} fps={30} durationInFrames={60} />
));
