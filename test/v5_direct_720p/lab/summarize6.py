"""Summarise a trial series: best and median render-and-encode seconds per configuration.

Usage: summarize6.py NAME [--skip-first]   --skip-first drops the series' first run, which
starts rested while every later run starts at the sustained power limit.
"""
import json
import sys
from pathlib import Path
from statistics import median

LAB = Path(__file__).resolve().parents[1]
runs = json.loads((LAB / "results" / f"{sys.argv[1]}.json").read_text())
rows = runs[1:] if "--skip-first" in sys.argv else runs
base = median(r["encoded"] for r in rows if r["config"] == "v5")
for config in dict.fromkeys(r["config"] for r in runs):
    times = [r["encoded"] for r in rows if r["config"] == config]
    size = next(r["bytes"] for r in runs if r["config"] == config)
    print(f"{config:10s} n {len(times)}  best {min(times):5.2f}  median {median(times):5.2f}  "
          f"against v5 {100 * (median(times) / base - 1):+6.1f}%  MB {size / 1e6:.2f}  runs {times}")
