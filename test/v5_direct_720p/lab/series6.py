"""Trial series on the V5 copy: one fresh gated process per run, every observation kept.

Usage: series6.py NAME [--rest SECONDS] CONFIG [CONFIG...]

A configuration is a label from CONFIGS.  Runs follow one another directly unless --rest is
given, as in series.py.  The time is the engine encoder's own `Encoded` line.  Results go to
results/NAME.json.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from series import LAB, rest, temperature

CONFIGS = {
    "v5": [],
    "px": ["pixel"],
    "vf": ["preset=veryfast"],
    "sf": ["preset=superfast"],
    "t18": ["taps18"],
    "px_vf": ["pixel", "preset=veryfast"],
    "px_sf": ["pixel", "preset=superfast"],
    "vf13": ["preset=veryfast", "crf=13"],
    "px_vf13": ["pixel", "preset=veryfast", "crf=13"],
    "px_t18_vf": ["pixel", "taps18", "preset=veryfast"],
    "px_t18_sf": ["pixel", "taps18", "preset=superfast"],
}


def main():
    series, *order = sys.argv[1:]
    pause = 0
    if order[0] == "--rest":
        pause, order = float(order[1]), order[2:]
    assert series.isidentifier() and order and all(k in CONFIGS for k in order)
    target = LAB / "results" / f"{series}.json"
    assert not target.exists(), "series name already used"
    runs = []
    for index, config in enumerate(order, 1):
        base = f"{series}_{index:02d}_{config}"
        env = {k: v for k, v in os.environ.items() if not k.startswith("CORNER_")}
        rested = rest(pause) if pause else (0.0, True)
        warm = temperature()
        done = subprocess.run([LAB / "lab/run", "v5", base, "../lab/trial6.py", "@", *CONFIGS[config]],
                              env=env, capture_output=True, text=True)
        final = re.findall(r"^\[(\w+)\] exit (\d+)", done.stdout, re.M)
        assert final and final[-1][1] == "0", done.stdout + done.stderr
        name = final[-1][0]
        log = (LAB / "results/gate" / f"{name}.log").read_text()
        encoded = re.findall(r"^Encoded \S+ ([0-9.]+)$", log, re.M)
        assert len(encoded) == 1, log
        result = json.loads((LAB / "v5/out/part15/verification/v5" / name / "result.json").read_text())
        gate = json.loads((LAB / "results/gate" / f"{name}.json").read_text())
        assert result["frames"] == 300 and result["reused_maps"] and result["tiled"]
        row = dict(index=index, config=config, name=name, encoded=float(encoded[0]),
                   movie_call=result["elapsed"], with_imports_and_checks=result["with_imports_and_gates"],
                   movie=result["sha256"], bytes=result["bytes"], wall=gate["wall_s"],
                   own_cpu=gate["own_cpu_s"], other_cpu=gate["other_cpu_s"],
                   other_gpu=gate["other_gpu_render_s"], package_c_before=warm,
                   package_c_after=temperature(), finished=gate["finished"],
                   power_limited_share=gate.get("sensors", {}).get("gpu_pl1", {}).get("mean"),
                   stopped=re.findall(r"^\[(\w+)\] overlapped", done.stderr, re.M),
                   rested_s=rested[0], rest_clean=rested[1])
        runs.append(row)
        print(f"{index:2d} {config:10s} encoded {row['encoded']:6.2f}  movie {row['movie_call']:6.2f}  "
              f"MB {row['bytes'] / 1e6:5.2f}  other cpu {row['other_cpu'] / row['wall']:.2f} cores  "
              f"{warm:.0f}>{row['package_c_after']:.0f} C  stopped {len(row['stopped'])}", flush=True)
        target.with_suffix(".partial.json").write_text(json.dumps(runs, indent=1) + "\n")
    for config in set(order):
        assert len({r["movie"] for r in runs if r["config"] == config}) == 1, config
    target.with_suffix(".partial.json").rename(target)


if __name__ == "__main__":
    main()
