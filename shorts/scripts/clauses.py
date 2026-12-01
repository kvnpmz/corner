#!/usr/bin/env python3
"""story.json scenes -> clauses.json. Split narration into 8-12 word clauses.

Agent a. See CONTRACT.md. The voice becomes the clock: one clause = one beat.
"""
import json
import sys
from pathlib import Path

LO, HI, TARGET = 8, 12, 8


def _sizes(n):
    """Pick a clause count k so every clause is LO..HI words."""
    if n <= HI:
        return [n] if n >= LO else [n]
    k = max(1, n // TARGET)
    while k > 1 and n / k < LO:
        k -= 1
    while n / k > HI:
        k += 1
    base, rem = divmod(n, k)
    return [base + 1] * rem + [base] * (k - rem)


def _chunk(words):
    joins = {"and", "but", "so", "because", "while", "then"}
    count = len(_sizes(len(words)))
    memo = {}

    def plan(i, left):
        if left == 0:
            return (0, []) if i == len(words) else None
        if len(words) - i < left * LO:
            return None
        key = (i, left)
        if key in memo:
            return memo[key]
        best = None
        for j in range(i + LO, min(len(words), i + HI) + 1):
            tail = plan(j, left - 1)
            if tail is None:
                continue
            last = words[j - 1].lower().strip(".!?;,")
            cut = j == len(words) or last in joins or words[j - 1][-1:] in ".!?;,"
            cost = abs(j - i - TARGET) + (0 if cut else 2) + tail[0]
            if best is None or cost < best[0]:
                best = (cost, [words[i:j]] + tail[1])
        memo[key] = best
        return best

    result = plan(0, count)
    if result is None:
        return [words[i:i + TARGET] for i in range(0, len(words), TARGET)]
    for clause in result[1]:
        clause[-1] = clause[-1].rstrip(".!?;,")
    return result[1]


def split(scenes):
    out, n = [], 0
    for sc in scenes:
        words = str(sc.get("text", "")).split()
        if not words:
            continue
        for cw in _chunk(words):
            n += 1
            item = {"id": "c%02d" % n, "scene": sc.get("id", ""),
                    "text": " ".join(cw), "shot": sc.get("shot", "")}
            for key in ("visual_prompt", "motion"):
                if sc.get(key):
                    item[key] = sc[key]
            out.append(item)
    return out


def main(proj: Path) -> int:
    story = json.loads((proj / "story.json").read_text())
    clauses = split(story.get("scenes") or [])
    if not clauses:
        print("STEP fail clauses no clauses")
        return 1
    (proj / "clauses.json").write_text(json.dumps({"clauses": clauses}, indent=1))
    print("STEP ok clauses %d clauses" % len(clauses))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
