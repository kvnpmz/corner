"""Run a timing series in a fixed order: one fresh gated process per run, every observation kept.

Usage: series.py NAME [--rest SECONDS] CONFIG [CONFIG...]

Without --rest the runs follow one another directly, as the C session's did, and the package
stays near its sustained power limit.  With --rest every run starts after that many seconds
in which this lab renders nothing and no other session's render was seen, so each run begins
with a recovered turbo allowance.  A run that is repeated after a stopped attempt waits the
same time again before it starts.

Configurations
  v4      the untouched V4 copy and the C session's own live.py (asserts V4's reference MP4)
  v5      the V5 copy, 720 x 1280 lit frame, Iris Xe fast paths on
  v5min   the V5 copy with CORNER_UNTILED=1: the plain shader and fragment finishing passes,
          which is what V4's engine does unaided at any size other than 1080 x 1920
  v6      the V6 copy: V5 with the light shader run once per pixel, painted maps read at the
          pixel's four sample points, and the superfast preset
  v6one   the V6 copy with CORNER_SINGLE_TAP=1: its first build, one map read per pixel

The render-and-encode time is the engine encoder's own `Encoded` line, as in the C session's
table.  A run that overlapped another session's render is repeated by lab/run and listed under
`stopped`.  Results append to results/NAME.json.
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
CONFIGS = {
    "v4": ("v4", {}, "out/part15/verification/speed3/live.py", "out/part15/verification/speed3"),
    "v5": ("v5", {}, "../lab/live5.py", "out/part15/verification/v5"),
    "v5min": ("v5", {"CORNER_UNTILED": "1"}, "../lab/live5.py", "out/part15/verification/v5"),
    "v6": ("v6", {}, "../lab/live6.py", "out/part15/verification/v6"),
    "v6one": ("v6", {"CORNER_SINGLE_TAP": "1"}, "../lab/live6.py", "out/part15/verification/v6"),
}
V4_MOVIE = "ececa6c6e7a159cad9ad472fc99bd37cfa658264c52362ca6036d2cd7c61db3e"


def temperature():
    return int(Path("/sys/class/thermal/thermal_zone15/temp").read_text()) / 1000


def rest(seconds, limit=420):
    """Wait for a quiet stretch. Returns the seconds waited and whether the last stretch was clean."""
    sys.path.insert(0, str(LAB / "lab"))
    import gate

    began = quiet = time.monotonic()
    while time.monotonic() - quiet < seconds:
        if gate.renders():
            if time.monotonic() - began > limit:
                return time.monotonic() - began, False
            quiet = time.monotonic()
        time.sleep(1)
    return time.monotonic() - began, True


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
        copy, extra, script, folder = CONFIGS[config]
        base = f"{series}_{index:02d}_{config}"
        env = {k: v for k, v in os.environ.items() if not k.startswith("CORNER_")}
        env.update(extra)
        if pause:
            env["LAB_REPEAT_REST"] = str(int(pause))
        rested = rest(pause) if pause else (0.0, True)
        warm = temperature()
        done = subprocess.run([LAB / "lab/run", copy, base, script, "@"], env=env, capture_output=True, text=True)
        final = re.findall(r"^\[(\w+)\] exit (\d+)", done.stdout, re.M)
        assert final and final[-1][1] == "0", done.stdout + done.stderr
        name = final[-1][0]
        log = (LAB / "results/gate" / f"{name}.log").read_text()
        encoded = re.findall(r"^Encoded \S+ ([0-9.]+)$", log, re.M)
        assert len(encoded) == 1, log
        result = json.loads((LAB / copy / folder / name / "result.json").read_text())
        gate = json.loads((LAB / "results/gate" / f"{name}.json").read_text())
        assert result["frames"] == 300 and result["reused_maps"] and result["mesh"] == "StreamMesh"
        if config == "v4":
            assert result["sha256"] == V4_MOVIE and result["tiled"]
        elif config in ("v6", "v6one"):
            assert result["internal"] == [720, 1280] and result["msaa"] == 4 and result["tiled"]
            assert result["once_per_pixel"] and result["preset"] == "superfast"
            assert result["map_taps"] == (4 if config == "v6" else 1)
            assert result["matches_expected_movie"]
        else:
            assert result["internal"] == [720, 1280] and result["msaa"] == 4
            assert result["tiled"] == (config == "v5") and result["min_sample_shading"] == 1.0
        row = dict(
            index=index, config=config, name=name,
            encoded=float(encoded[0]),
            movie_call=result["elapsed"],
            with_imports_and_checks=result["with_imports_and_gates"],
            movie=result["sha256"],
            tiled=result["tiled"],
            wall=gate["wall_s"], own_cpu=gate["own_cpu_s"], other_cpu=gate["other_cpu_s"],
            other_gpu=gate["other_gpu_render_s"], waited=gate["waited_for_idle_s"],
            package_c_before=warm, package_c_after=temperature(), finished=gate["finished"],
            power_limited_share=gate.get("sensors", {}).get("gpu_pl1", {}).get("mean"),
            gpu_mhz=gate.get("sensors", {}).get("gpu_mhz", {}).get("mean"),
            cpu_mhz=gate.get("sensors", {}).get("cpu_mhz", {}).get("mean"),
            stopped=re.findall(r"^\[(\w+)\] overlapped", done.stderr, re.M),
            rested_s=rested[0], rest_clean=rested[1],
        )
        runs.append(row)
        print(f"{index:2d} {config:6s} encoded {row['encoded']:6.2f}  movie {row['movie_call']:6.2f}  "
              f"total {row['with_imports_and_checks']:6.2f}  other cpu {row['other_cpu'] / row['wall']:.2f} cores  "
              f"{warm:.0f}>{row['package_c_after']:.0f} C  power-limited {100 * (row['power_limited_share'] or 0):3.0f}%  "
              f"stopped {len(row['stopped'])}", flush=True)
        target.with_suffix(".partial.json").write_text(json.dumps(runs, indent=1) + "\n")
    v5 = {r["movie"] for r in runs if r["config"] in ("v5", "v5min")}
    assert len(v5) <= 1, v5
    target.with_suffix(".partial.json").rename(target)


if __name__ == "__main__":
    main()
