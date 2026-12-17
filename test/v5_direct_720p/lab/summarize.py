"""Best, median and spread per configuration for one or more series, every observation listed.

Usage: summarize.py SERIES [SERIES...] [--skip-first]
--skip-first drops run 1 of each series (the warm-up that brings the package to a working state).
"""
import json
import statistics as stats
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    skip = "--skip-first" in sys.argv
    runs = []
    for name in names:
        rows = json.loads((LAB / "results" / f"{name}.json").read_text())
        runs.extend(dict(r, series=name) for r in rows if not (skip and r["index"] == 1))
    report = {}
    for config in dict.fromkeys(r["config"] for r in runs):
        part = [r for r in runs if r["config"] == config]
        entry = dict(runs=len(part))
        for key in ("encoded", "movie_call", "with_imports_and_checks"):
            values = [r[key] for r in part]
            entry[key] = dict(best=min(values), median=stats.median(values), mean=stats.mean(values),
                              worst=max(values), values=values)
        entry["power_limited_share"] = stats.mean(r.get("power_limited_share") or 0 for r in part)
        entry["other_cpu_cores"] = stats.mean(r["other_cpu"] / r["wall"] for r in part)
        report[config] = entry
        e = entry["encoded"]
        print(f"{config:6s} n={len(part)}  encoded best {e['best']:.2f}  median {e['median']:.2f}  mean {e['mean']:.2f}  "
              f"worst {e['worst']:.2f}   {[round(v, 2) for v in e['values']]}")
    target = LAB / "results" / ("summary_" + "_".join(names) + ".json")
    target.write_text(json.dumps(dict(series=names, skipped_first=skip, configs=report, runs=runs), indent=1) + "\n")


if __name__ == "__main__":
    main()
