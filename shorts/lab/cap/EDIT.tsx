import { AbsoluteFill, Composition, registerRoot, useCurrentFrame } from "raea";
import { Caption } from "./kit/type";

function Shot() {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#20262E" }}>
      <div style={{ position: "absolute", top: 40, left: 20, color: "white" }}>frame {f}</div>
      <Caption beat={{
        t0: 0, t1: 60,
        words: [
          { word: "One", start: 0, end: 10 },
          { word: "barrel,", start: 10, end: 20 },
          { word: "two", start: 20, end: 30 },
          { word: "metres", start: 30, end: 45 },
        ],
      }} />
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="cap" component={Shot} width={360} height={640} fps={15} durationInFrames={60} />
));
