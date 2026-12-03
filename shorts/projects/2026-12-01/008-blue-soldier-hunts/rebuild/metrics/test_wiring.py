#!/usr/bin/env python3
"""v2 verdict-wiring tests: target coverage, helper evaluate, hard edge bands.

Uses only numbers derived from the frozen contract targets. No reference frame
or generated render is read; no file is written outside rebuild/metrics/.
Exit 0 when every check passes, 1 otherwise.
"""

import sys

sys.dont_write_bytecode = True

import argparse
import contextlib
import importlib.util
import io
import json
from pathlib import Path

METRICS_DIR = Path(__file__).resolve().parent
REBUILD = METRICS_DIR.parent
REPO = REBUILD.parents[4]
CONTRACT = REBUILD / "visual_contract.json"
HELPER = REPO / "shorts/scripts/visual_contract.py"
MEASURE = METRICS_DIR / "measure.py"

spec_module = importlib.util.spec_from_file_location("measure_under_test", MEASURE)
measure = importlib.util.module_from_spec(spec_module)
spec_module.loader.exec_module(measure)


def load_spec() -> dict:
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    return json.loads(contract["note"])


def synthetic_values(spec: dict) -> dict:
    targets = spec["targets"]["helper_targets"]
    values = {key: float(value) + 0.01 for key, value in targets.items()}
    values["internal_min_sample_ssim"] = 0.50
    values["internal_max_chroma_distance"] = 0.05
    values["internal_mean_gradient_ratio"] = 1.0
    return values


def synthetic_observations(spec: dict) -> tuple[list[dict], dict]:
    targets = spec["targets"]["helper_targets"]
    per_shot = []
    for shot in range(1, 15):
        prefix = f"shot_{shot:02d}_"
        per_shot.append({
            "shot": shot,
            "ssim_min": targets[prefix + "ssim_min"] + 0.01,
            "edge_agreement_min": 1.0,
            "actor_iou_min": targets[prefix + "actor_iou_min"] + 0.01,
            "thumbnail_min": targets[prefix + "thumbnail_min"] + 0.01,
        })
    overall = {
        "mean_ssim": 0.60,
        "edge_density_ratio": 1.0,
        "two_time_ssim": 0.92,
        "actor_iou_mean": 0.55,
        "chroma_hist_distance": 0.05,
        "thumbnail_edge_retention": 0.72,
    }
    return per_shot, overall


def write_metrics(name: str, values: dict) -> Path:
    path = METRICS_DIR / name
    path.write_text(json.dumps(values, sort_keys=True, indent=1) + "\n", encoding="utf-8")
    return path


def run_helper(metrics_path: Path) -> tuple[int, dict]:
    """Run the real helper evaluate logic with only frozen-path check stubbed.

    An unrelated preset file appeared in /workspace/tools/thirdparty/keep-warm/
    after the v2 preflight, so the full CLI would return BLOCKED before it ever
    compares metrics. Stubbing only check_frozen_paths isolates the target
    coverage/verdict wiring this test is meant to prove; read_contract and
    command_evaluate are the unmodified helper functions.
    """
    helper_spec = importlib.util.spec_from_file_location("vc_under_test", HELPER)
    helper = importlib.util.module_from_spec(helper_spec)
    helper_spec.loader.exec_module(helper)
    helper.check_frozen_paths = lambda contract: {
        "ok": True, "changed_paths": [], "missing_paths": [], "not_present_at_freeze": [],
        "checked_paths": 0,
    }
    args = argparse.Namespace(contract=str(CONTRACT), metrics=str(metrics_path))
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        code = helper.command_evaluate(args)
    try:
        payload = json.loads(buffer.getvalue().strip().splitlines()[-1])
    except (ValueError, IndexError):
        payload = {"status": "UNREADABLE"}
    return code, payload


def main() -> int:
    spec = load_spec()
    results: dict = {}
    ok = True

    per_shot, overall = synthetic_observations(spec)
    emitted = measure.metric_values(spec, per_shot, overall)
    contract_keys = set(spec["targets"]["helper_targets"])
    missing = sorted(contract_keys - set(emitted))
    coverage_ok = not missing and len(contract_keys) == 64
    results["coverage"] = {
        "contract_target_keys": len(contract_keys),
        "emitted_keys": len(set(emitted)),
        "missing_metrics": missing,
        "ok": coverage_ok,
    }
    ok &= coverage_ok

    pass_values = synthetic_values(spec)
    pass_path = write_metrics(".wiring_pass.json", pass_values)
    pass_ec, pass_payload = run_helper(pass_path)
    results["frozen_path_check_stubbed"] = True
    results["helper_pass"] = {
        "exit_code": pass_ec, "status": pass_payload.get("status"),
        "missing_metrics": pass_payload.get("missing_metrics"),
        "failures": pass_payload.get("failures"),
    }
    ok &= pass_ec == 0 and pass_payload.get("status") == "PASS" and pass_payload.get("missing_metrics") == []

    hold_values = synthetic_values(spec)
    bad_key = "shot_04_ssim_min"
    hold_values[bad_key] = spec["targets"]["helper_targets"][bad_key] - 0.05
    hold_path = write_metrics(".wiring_hold.json", hold_values)
    hold_ec, hold_payload = run_helper(hold_path)
    internal_pass, internal_failures = measure.internal_verdict(spec, hold_values)
    results["helper_hold_and_agreement"] = {
        "key": bad_key,
        "evaluate_exit_code": hold_ec,
        "evaluate_status": hold_payload.get("status"),
        "missing_metrics": hold_payload.get("missing_metrics"),
        "evaluate_failure": [f for f in hold_payload.get("failures", []) if bad_key in f],
        "measure_internal_pass": internal_pass,
        "measure_internal_failures": internal_failures,
        "agreed": (not internal_pass) and hold_ec == 2,
    }
    ok &= (hold_ec == 2 and hold_payload.get("status") == "HOLD"
           and hold_payload.get("missing_metrics") == []
           and not internal_pass and results["helper_hold_and_agreement"]["agreed"])

    cases = [
        ("shot_ratio_0.74", 0.74, 0.75, 1.35, False),
        ("shot_ratio_0.76", 0.76, 0.75, 1.35, True),
        ("shot_ratio_1.34", 1.34, 0.75, 1.35, True),
        ("shot_ratio_1.40", 1.40, 0.75, 1.35, False),
        ("overall_ratio_0.89", 0.89, 0.90, 1.20, False),
        ("overall_ratio_1.21", 1.21, 0.90, 1.20, False),
    ]
    band_results = []
    for label, ratio, low, high, expect_pass in cases:
        score = measure.edge_agreement(ratio, low, high)
        passed = score >= 0.60
        band_results.append({
            "case": label, "ratio": ratio, "band": [low, high],
            "agreement": score, "passes": passed, "expected": expect_pass,
            "ok": passed == expect_pass,
        })
        ok &= passed == expect_pass
    results["band_tests"] = band_results

    for path in (pass_path, hold_path):
        try:
            path.unlink()
        except OSError:
            pass

    results["all_ok"] = bool(ok)
    print(json.dumps(results, sort_keys=True, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
