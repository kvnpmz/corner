// Type: word-synced captions, kickers, badges, leader labels, watermark.
// Captions are words with frame times, so the accent follows the voice.
import { useCurrentFrame } from "raea";
import { C, CAPTION_Y, FONT, PAD, TYPE, W } from "./theme";

export type W = { word: string; start: number; end: number };  // frames

const EMPH = /^(not|never|only|drop|drops|spin|spins|late|low|snap|backspin|magic|wrong|right|every|no)$/i;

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

// Two lines at most, one phrase on screen, the current word in amber.
export function Caption({ beat, y = CAPTION_Y }: {
  beat: { words?: W[]; text?: string; t0: number; t1: number };
  y?: number;
}) {
  const f = useCurrentFrame();
  const words = wordsOf(beat);
  if (!words.length) return null;
  // group into lines of at most 5 words
  const lines: W[][] = [];
  for (let i = 0; i < words.length; i += 5) lines.push(words.slice(i, i + 5));
  const shown = lines.filter((ln) => f >= ln[0].start - 1).slice(-1)[0] || lines[0];
  const t0 = shown[0].start;
  const rise = Math.min(1, Math.max(0, (f - t0) / 6));
  return (
    <div style={{
      position: "absolute", left: PAD, width: W - PAD * 2, top: y,
      fontFamily: FONT, fontSize: TYPE.caption, fontWeight: 700,
      lineHeight: 1.24, letterSpacing: -0.4, color: C.ink,
      opacity: rise, transform: `translateY(${(1 - rise) * 14}px)`,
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
            marginRight: 11,
          }}>
            {w.word}
          </span>
        );
      })}
    </div>
  );
}

export function Kicker({ children, y = 46 }: { children: string; y?: number }) {
  return (
    <div style={{
      position: "absolute", left: PAD, top: y, fontFamily: FONT,
      fontSize: TYPE.kicker, fontWeight: 600, letterSpacing: 5,
      color: C.dim, textTransform: "uppercase",
    }}>
      {children}
    </div>
  );
}

export function Watermark({ children }: { children: string }) {
  return (
    <div style={{
      position: "absolute", right: PAD, bottom: 46, fontFamily: FONT,
      fontSize: TYPE.watermark, fontWeight: 600, letterSpacing: 3,
      color: C.faint, textTransform: "uppercase",
    }}>
      {children}
    </div>
  );
}

// A label with a thin leader line to a point on screen.
export function Callout({ x, y, dx, dy, text, colour = C.ink, align = "left" }: {
  x: number; y: number; dx: number; dy: number; text: string;
  colour?: string; align?: "left" | "right";
}) {
  const tx = x + dx, ty = y + dy;
  return (
    <>
      <div style={{
        position: "absolute", left: Math.min(x, tx), top: Math.min(y, ty),
        width: Math.abs(dx) || 1, height: Math.abs(dy) || 1, overflow: "hidden",
      }}>
        <div style={{
          position: "absolute",
          left: dx >= 0 ? 0 : Math.abs(dx), top: dy >= 0 ? 0 : Math.abs(dy),
          width: Math.hypot(dx, dy), height: 1.5,
          background: colour, opacity: 0.55,
          transformOrigin: "left center",
          transform: `rotate(${Math.atan2(dy, dx)}rad)`,
        }} />
      </div>
      <div style={{
        position: "absolute", left: align === "right" ? tx - 4 : tx + 12,
        top: ty - 12, transform: align === "right" ? "translateX(-100%)" : "none",
        fontFamily: FONT, fontSize: TYPE.label, fontWeight: 700,
        letterSpacing: 2, color: colour, textTransform: "uppercase",
        whiteSpace: "nowrap",
      }}>
        {text}
      </div>
    </>
  );
}

// A boxed measurement, like "10 YARDS" in the reference.
export function Badge({ x, y, text, colour = C.amber, ink = "#1A1F26" }: {
  x: number; y: number; text: string; colour?: string; ink?: string;
}) {
  return (
    <div style={{
      position: "absolute", left: x, top: y, padding: "8px 14px 9px",
      background: colour, color: ink, fontFamily: FONT,
      fontSize: TYPE.badge, fontWeight: 800, letterSpacing: 2.4,
      textTransform: "uppercase",
    }}>
      {text}
    </div>
  );
}
