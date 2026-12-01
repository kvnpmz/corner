// Type: word-synced captions, kickers, badges, leader labels, watermark.
// Every size is a fraction of the frame, so 360x640 and 720x1280 both look right.
import { useCurrentFrame, useVideoConfig } from "raea";
import { C, F, FONT } from "./theme";

export type W = { word: string; start: number; end: number };  // frames

const EMPH = /^(not|never|only|drop|drops|spin|spins|late|low|snap|backspin|magic|wrong|right|every|one|two|three|four|five|half)$/i;

function wordsOf(beat: { words?: W[]; text?: string; t0: number; t1: number }): W[] {
  if (beat.words && beat.words.length) return beat.words;
  const w = String(beat.text || "").split(/\s+/).filter(Boolean);
  const span = Math.max(1, beat.t1 - beat.t0);
  return w.map((word, i) => ({
    word,
    start: beat.t0 + (span * i) / w.length,
    end: beat.t0 + (span * (i + 1)) / w.length,
  }));
}

export function Caption({ beat, y }: {
  beat: { words?: W[]; text?: string; t0: number; t1: number };
  y?: number;
}) {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const words = wordsOf(beat);
  if (!words.length) return null;

  const lines: W[][] = [];
  for (let i = 0; i < words.length; i += 5) lines.push(words.slice(i, i + 5));
  const shown = lines.filter((ln) => f >= ln[0].start - 1).slice(-1)[0] || lines[0];
  const t0 = shown[0].start;
  const rise = Math.min(1, Math.max(0, (f - t0) / 6));
  const top = y ?? Math.round(height * F.captionY);
  const size = Math.round(height * F.captionSize);

  return (
    <div style={{ position: "absolute", left: 0, top: 0, width, height }}>
      <div style={{
        position: "absolute", left: 0, top: Math.round(height * (F.captionY - 0.13)),
        width, height: Math.round(height * 0.36),
        background: "linear-gradient(to bottom, rgba(6,10,16,0), rgba(6,10,16,0.62))",
      }} />
      <div style={{
        position: "absolute", left: Math.round(width * F.pad),
        width: Math.round(width * (1 - F.pad * 2)), top,
        fontFamily: FONT, fontSize: size, fontWeight: 700,
        lineHeight: 1.24, letterSpacing: -0.3, color: C.ink,
        opacity: rise, transform: `translateY(${(1 - rise) * size * 0.3}px)`,
        textShadow: "0 2px 14px rgba(0,0,0,0.55)",
      }}>
        {shown.map((w, i) => {
          const live = f >= w.start - 0.5;
          const now = f >= w.start - 0.5 && f <= w.end + 1.5;
          const emph = EMPH.test(w.word.replace(/[^A-Za-z]/g, ""));
          return (
            <span key={i} style={{
              opacity: live ? 1 : 0.001,
              color: now || emph ? C.amber : C.ink,
              marginRight: Math.round(size * 0.24),
            }}>
              {w.word}
            </span>
          );
        })}
      </div>
    </div>
  );
}

export function Kicker({ children, y }: { children: string; y?: number }) {
  const { width, height } = useVideoConfig();
  return (
    <div style={{
      position: "absolute", left: Math.round(width * F.pad),
      top: y ?? Math.round(height * 0.035), fontFamily: FONT,
      fontSize: Math.round(height * F.kickerSize), fontWeight: 600,
      letterSpacing: Math.round(height * 0.004), color: C.dim,
      textTransform: "uppercase",
    }}>
      {children}
    </div>
  );
}

export function Watermark({ children }: { children: string }) {
  const { width, height } = useVideoConfig();
  return (
    <div style={{
      position: "absolute", right: Math.round(width * F.pad),
      bottom: Math.round(height * 0.035), fontFamily: FONT,
      fontSize: Math.round(height * F.markSize), fontWeight: 600,
      letterSpacing: Math.round(height * 0.003), color: C.faint,
      textTransform: "uppercase",
    }}>
      {children}
    </div>
  );
}

// A label with a thin leader line, placed as a fraction of the frame.
export function Callout({ x, y, dx, dy, text, colour = C.ink, align = "left" }: {
  x: number; y: number; dx: number; dy: number; text: string;
  colour?: string; align?: "left" | "right";
}) {
  const { width, height } = useVideoConfig();
  const px = x * width, py = y * height;
  const ddx = dx * width, ddy = dy * height;
  const size = Math.round(height * F.labelSize);
  const tx = px + ddx, ty = py + ddy;
  return (
    <>
      <div style={{
        position: "absolute", left: Math.min(px, tx), top: Math.min(py, ty),
        width: Math.abs(ddx) || 1, height: Math.abs(ddy) || 1, overflow: "hidden",
      }}>
        <div style={{
          position: "absolute",
          left: ddx >= 0 ? 0 : Math.abs(ddx), top: ddy >= 0 ? 0 : Math.abs(ddy),
          width: Math.hypot(ddx, ddy), height: 1.5, background: colour, opacity: 0.55,
          transformOrigin: "left center", transform: `rotate(${Math.atan2(ddy, ddx)}rad)`,
        }} />
      </div>
      <div style={{
        position: "absolute", left: align === "right" ? tx - 4 : tx + 12,
        top: ty - size, transform: align === "right" ? "translateX(-100%)" : "none",
        fontFamily: FONT, fontSize: size, fontWeight: 700,
        letterSpacing: Math.round(size * 0.12), color: colour,
        textTransform: "uppercase", whiteSpace: "nowrap",
      }}>
        {text}
      </div>
    </>
  );
}

export function Badge({ x, y, text, colour = C.amber, ink = "#1A1F26" }: {
  x?: number; y?: number; text: string; colour?: string; ink?: string;
}) {
  const { width, height } = useVideoConfig();
  const size = Math.round(height * F.badgeSize);
  return (
    <div style={{
      position: "absolute",
      left: x ?? Math.round(width * F.pad),
      top: y ?? Math.round(height * 0.085),
      padding: `${Math.round(size * 0.35)}px ${Math.round(size * 0.6)}px ${Math.round(size * 0.4)}px`,
      background: colour, color: ink, fontFamily: FONT, fontSize: size,
      fontWeight: 800, letterSpacing: Math.round(size * 0.1), textTransform: "uppercase",
    }}>
      {text}
    </div>
  );
}
