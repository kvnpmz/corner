"""Shared job assembly for the c08 loop (worktree-local)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "shorts" / "scripts"))

BASE_KEYS = ("az", "az1", "rad", "rad1", "dy", "dy1", "fov", "fov1")


def merge_base(job, base):
    """t83/t84 base re-solve: params["base"] overrides each scene camera."""
    job = json.loads(json.dumps(job))
    for sc in job.get("scenes") or []:
        patch = (base or {}).get(str(sc.get("id"))) or {}
        cam = sc.setdefault("camera", {})
        for k in BASE_KEYS:
            if k in patch:
                cam[k] = float(patch[k])
        if "at" in patch:
            cam["at"] = [float(v) for v in patch["at"]]
    return job


def build(proj, params_path, drop_base=(), anchor_u=False):
    import shot_samples

    job = json.loads((Path(proj) / "scene" / "blender.json").read_text())
    params = json.loads(Path(params_path).read_text())
    base = dict(params.get("base") or {})
    for sid in drop_base:
        base.pop(sid, None)
    job = merge_base(job, base)
    rows = shot_samples.gate_times(proj, job)
    job = shot_samples.apply_params(job, params, rows if anchor_u else None)
    rows = shot_samples.gate_times(proj, job)
    return job, params, rows
