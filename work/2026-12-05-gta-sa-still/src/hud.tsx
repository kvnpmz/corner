// The HUD, drawn as page over the 3D at 800x600 and burned into the frame by the render.
// Radar disc 104 px = 13 % of the frame width, centre 7 % in from the left and 7 % up from
// the bottom (its lower edge runs off the bottom of the frame, as the era's did); health bar
// 68 px = 65 % of the disc; armour bar above it, empty; money top-right.
const INK = "#0A0A0A";
const S = 104; // radar diameter at 800 wide

export function Hud() {
  return (
    <>
      <div
        style={{
          position: "absolute",
          left: 4,
          top: 506,
          width: S,
          height: S,
          borderRadius: "50%",
          border: `4px solid ${INK}`,
          background: "#2E2B26",
          boxSizing: "border-box",
          overflow: "hidden",
        }}
      >
        <div style={{ position: "absolute", left: 0, top: 43, width: S, height: 12, background: "#7A756A" }} />
        <div style={{ position: "absolute", left: 37, top: 0, width: 10, height: S, background: "#7A756A" }} />
        <div style={{ position: "absolute", left: 0, top: 16, width: 47, height: 8, background: "#6B665C", transform: "rotate(-14deg)" }} />
        <div style={{ position: "absolute", left: 63, top: 74, width: 43, height: 8, background: "#6B665C" }} />
        <div style={{ position: "absolute", left: 0, top: 0, width: S, height: S, background: "rgba(20,18,16,0.28)" }} />
        <div
          style={{
            position: "absolute",
            left: 44,
            top: 41,
            width: 0,
            height: 0,
            borderLeft: "8px solid transparent",
            borderRight: "8px solid transparent",
            borderBottom: `14px solid #F2EEE4`,
          }}
        />
      </div>

      <div style={{ position: "absolute", left: 22, top: 497, width: 68, height: 6, background: "#241C18" }}>
        <div style={{ width: "78%", height: "100%", background: "#B23A2A" }} />
      </div>
      <div style={{ position: "absolute", left: 22, top: 490, width: 68, height: 5, background: "#241C18" }} />

      <div
        style={{
          position: "absolute",
          right: 12,
          top: 9,
          fontFamily: "Inter",
          fontWeight: 800,
          fontSize: 14,
          letterSpacing: 2,
          lineHeight: 1,
          color: "#FFFFFF",
          textShadow: `1px 0 0 ${INK}, -1px 0 0 ${INK}, 0 1px 0 ${INK}, 0 -1px 0 ${INK}`,
        }}
      >
        $004820
      </div>
    </>
  );
}
