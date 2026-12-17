"""Comparison sheets and stills for the afterrain-art man (run after finish_film.py).

  python study/afterrain/make_sheets.py
writes study/afterrain/{still_*.png, compare_versions*.png, compare_afterrain.png, metrics.txt}
"""
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PY = sys.executable
FRAMES = (0, 45, 75, 149)


def main():
    new = ROOT / "out/ar/final"
    old = ROOT / "out/final"
    for f in FRAMES:
        shutil.copy(new / f"f_{f:04d}.png", HERE / f"still_{f:04d}.png")
    compose = str(ROOT / "study/compose.py")
    args = []
    for f in FRAMES:
        args += [f"{old}/f_{f:04d}.png=before, {f}", f"{new}/f_{f:04d}.png=afterrain man, {f}"]
    subprocess.run([PY, compose, str(HERE / "compare_versions.png"), "640"] + args[:4], check=True)
    subprocess.run([PY, compose, str(HERE / "compare_versions_end.png"), "640"] + args[4:], check=True)
    ar = Path("/workspace/test/afterrain")
    subprocess.run([PY, compose, str(HERE / "compare_afterrain.png"), "720",
                    f"{ar}/Stella_Close.png=afterrain Stella render",
                    f"{new}/f_0149.png=kitchen, frame 149",
                    f"{new}/f_0075.png=kitchen, frame 75"], check=True)
    # Same statistics as section 3 of the README, without touching study/measure.json.
    keep = (ROOT / "study/measure.json").read_bytes()
    out = subprocess.run([PY, str(ROOT / "study/measure.py"), f"inkwell={old}/f_0[01][0-9]0.png", f"inkwell_ar={new}/f_0[01][0-9]0.png"],
                         capture_output=True, text=True, check=True).stdout
    (ROOT / "study/measure.json").write_bytes(keep)
    (HERE / "metrics.txt").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
