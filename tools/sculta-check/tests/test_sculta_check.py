"""Offline pytest coverage for sculta_check.py.

Every test runs the real Sculta binary on a tiny .sculta file created in tmp_path.
No Blender, no network, no writes under /workspace/work.
"""

from __future__ import annotations

import json
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np

try:
    import pytest
except ImportError:  # sandbox without pytest: bundled offline shim
    import pytest_shim as pytest

TOOL = Path(__file__).resolve().parents[1] / "sculta_check.py"
sys.path.insert(0, str(TOOL.parent))
import sculta_check  # noqa: E402

CLEAN = """\
body = box(2, 4, 1)
"""

COSMETIC = """\
# tag/colour edit only: geometry is deliberately unchanged
body = box(2, 4, 1) | mat("paint", color=(0.2, 0.4, 0.9), roughness=0.7)
"""

REAL_EDIT = """\
body = box(2, 4, 2)
"""

FLOATING = """\
base = box(2, 2, 0.5)
island = box(1, 1, 1) | move(12, 0, 0)
"""


def run_check(path, *args):
    proc = subprocess.run(
        [sys.executable, str(TOOL), str(path), *map(str, args)],
        capture_output=True,
        text=True,
        check=False,
    )
    return proc


def report_of(path, tmp_path, name="report.json", *args):
    out = tmp_path / name
    proc = run_check(path, "--out", out, *args)
    assert out.is_file(), proc.stderr + proc.stdout
    return proc, json.loads(out.read_text())


def test_passing_case_clean_exit_zero(tmp_path):
    file = tmp_path / "clean.sculta"
    file.write_text(CLEAN)
    proc, report = report_of(file, tmp_path)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert report["exit_code"] == 0
    assert report["summary"]["error"] == 0
    assert report["metrics"]["overall"]["parts"] == 1
    assert report["metrics"]["overall"]["volume"] == pytest.approx(8.0, rel=1e-6)
    assert all(f["code"] != "EXPECTED_CHANGE_NOT_DETECTED" for f in report["findings"])
    # contract: every finding is numeric with a code, severity, delta and tolerance
    for f in report["findings"]:
        assert {"code", "severity", "measured", "expected", "delta", "tolerance"} <= f.keys()


def test_failing_case_dimension_assertion_exit_three(tmp_path):
    file = tmp_path / "wrong_dims.sculta"
    file.write_text(CLEAN)
    spec = tmp_path / "spec.json"
    spec.write_text(json.dumps({"overall": {"dims": [9.0, 9.0, 9.0], "tol": 0.001}}))
    proc, report = report_of(file, tmp_path, "dims.json", "--spec", spec)
    assert proc.returncode == 3, proc.stdout + proc.stderr
    assert report["exit_code"] == 3
    codes = [f["code"] for f in report["findings"]]
    assert "DIM_MISMATCH" in codes
    bad = next(f for f in report["findings"] if f["code"] == "DIM_MISMATCH")
    assert bad["subject"] == "Overall size.X"
    assert bad["measured"] == pytest.approx(2.0, rel=1e-6)
    assert bad["expected"] == pytest.approx(9.0, rel=1e-6)
    assert bad["delta"] == pytest.approx(-7.0, rel=1e-6)
    assert bad["tolerance"] == pytest.approx(0.001)


def test_silent_no_op_edit_detected_then_real_edit_passes(tmp_path):
    """Regression for the 6.922 volume that never moved after an arch edit."""
    first = tmp_path / "before.sculta"
    first.write_text(CLEAN)
    _, baseline = report_of(first, tmp_path, "baseline.json")
    assert baseline["metrics"]["overall"]["volume"] == pytest.approx(8.0, rel=1e-6)

    # Cosmetic rewrite: tag/colour changes, identical volume and bbox.
    cosmetic = tmp_path / "cosmetic.sculta"
    cosmetic.write_text(COSMETIC)
    proc, report = report_of(
        cosmetic, tmp_path, "cosmetic.json",
        "--baseline", tmp_path / "baseline.json", "--expect-change", "volume",
    )
    assert proc.returncode == 4, proc.stdout + proc.stderr
    assert report["expected_change_failures"] == ["volume"]
    finding = next(f for f in report["findings"] if f["code"] == "EXPECTED_CHANGE_NOT_DETECTED")
    assert finding["measured"] == pytest.approx(finding["expected"])
    assert abs(finding["delta"]) <= finding["tolerance"]

    # Real edit: volume changes by 8 -> exit 0 (no other errors).
    edited = tmp_path / "edited.sculta"
    edited.write_text(REAL_EDIT)
    proc2, report2 = report_of(
        edited, tmp_path, "edited.json",
        "--baseline", tmp_path / "baseline.json", "--expect-change", "volume",
    )
    assert proc2.returncode == 0, proc2.stdout + proc2.stderr
    assert report2["metrics"]["overall"]["volume"] == pytest.approx(16.0, rel=1e-6)
    assert any(f["code"] == "EXPECTED_CHANGE_DETECTED" for f in report2["findings"])


def test_floating_part_is_an_error(tmp_path):
    file = tmp_path / "floating.sculta"
    file.write_text(FLOATING)
    proc, report = report_of(file, tmp_path, "floating.json")
    assert proc.returncode == 3, proc.stdout + proc.stderr
    finding = next(f for f in report["findings"] if f["code"] == "FLOATING_PART")
    assert finding["subject"] in {"base", "island"}
    assert finding["measured"] > finding["tolerance"]
    assert finding["expected"] == 0


def test_declared_shell_count_mismatch_is_an_error(tmp_path):
    """Sculta parts can be multi-shell; the declared shell count is a hard contract."""
    file = tmp_path / "shells.sculta"
    file.write_text(CLEAN)
    spec = tmp_path / "spec.json"
    spec.write_text(json.dumps({"parts": {"body": {"solids": 2}}}))
    proc, report = report_of(file, tmp_path, "shells.json", "--spec", spec)
    assert proc.returncode == 3, proc.stdout + proc.stderr
    assert report["parts"]["body"]["components"] == 1
    finding = next(f for f in report["findings"] if f["code"] == "MULTI_SHELL")
    assert finding["severity"] == "error"
    assert finding["measured"] == 1
    assert finding["expected"] == 2
    assert finding["delta"] == -1


def test_json_mode_and_usage_errors(tmp_path):
    file = tmp_path / "clean.sculta"
    file.write_text(CLEAN)
    proc = subprocess.run(
        [sys.executable, str(TOOL), str(file), "--json"],
        capture_output=True, text=True, check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout)["summary"]["error"] == 0

    bad = subprocess.run(
        [sys.executable, str(TOOL), str(file), "--expect-change", "volume"],
        capture_output=True, text=True, check=False,
    )
    assert bad.returncode == 2


def _write_two_primitive_glb(path):
    """Minimal GLB: one named mesh, two triangle primitives, 6 vertices total."""
    positions = np.array([
        [0, 0, 0], [1, 0, 0], [0, 1, 0],
        [2, 2, 0], [3, 2, 0], [2, 3, 0],
    ], dtype=np.float32)
    indices = np.array([0, 1, 2], dtype=np.uint16)
    blob = positions.tobytes() + indices.tobytes() + indices.tobytes()
    js = json.dumps({
        "asset": {"version": "2.0"},
        "buffers": [{"byteLength": len(blob)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": 36, "target": 34962},
            {"buffer": 0, "byteOffset": 36, "byteLength": 36, "target": 34962},
            {"buffer": 0, "byteOffset": 72, "byteLength": 6, "target": 34963},
            {"buffer": 0, "byteOffset": 78, "byteLength": 6, "target": 34963},
        ],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3"},
            {"bufferView": 1, "componentType": 5126, "count": 3, "type": "VEC3"},
            {"bufferView": 2, "componentType": 5123, "count": 3, "type": "SCALAR"},
            {"bufferView": 3, "componentType": 5123, "count": 3, "type": "SCALAR"},
        ],
        "meshes": [{"primitives": [
            {"attributes": {"POSITION": 0}, "indices": 2, "mode": 4},
            {"attributes": {"POSITION": 1}, "indices": 3, "mode": 4},
        ]}],
        "nodes": [{"name": "multi", "mesh": 0}],
        "scenes": [{"nodes": [0]}],
    }, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    blob += b"\x00" * (-len(blob) % 4)
    length = 12 + 8 + len(js) + 8 + len(blob)
    path.write_bytes(
        b"glTF" + struct.pack("<II", 2, length)
        + struct.pack("<I", len(js)) + b"JSON" + js
        + struct.pack("<I", len(blob)) + b"BIN\x00" + blob
    )


def test_defect1_multi_primitive_triangle_offset(tmp_path):
    glb = tmp_path / "two_prims.glb"
    _write_two_primitive_glb(glb)
    mesh = sculta_check.parse_glb(glb, {"multi"})["multi"]
    assert len(mesh["coords"]) == 6
    assert mesh["tris"].tolist() == [[0, 1, 2], [3, 4, 5]]
    assert int(mesh["tris"].max()) < len(mesh["coords"])
    # the old base = len(coords) gave [[0,1,2],[1,2,3]]


def _fake_part():
    return {
        "bbox_min": [-1, -1, -1], "bbox_max": [1, 1, 1],
        "size": [2, 2, 2], "volume": 8.0, "components": 1, "tags": {},
    }


def test_defect2_aabb_overlap_is_only_a_prefilter(tmp_path):
    parts = {n: _fake_part() for n in ("far_a", "far_b", "near_a", "near_b")}
    geom = {
        "far_a": {"coords": np.array([[-10., -10., -10.]])},
        "far_b": {"coords": np.array([[10., 10., 10.]])},
        "near_a": {"coords": np.array([[0., 0., 0.]])},
        "near_b": {"coords": np.array([[0., 0., 0.]])},
    }
    findings = []
    contacts, adjacency = sculta_check.check_contacts(
        findings, parts, geom, {"lint": {"contacts": []}}, {}, 1e-4,
    )
    # All six bboxes overlap, but only one pair is geometrically proximate.
    assert {(c["a"], c["b"]) for c in contacts} == {("near_a", "near_b")}
    assert contacts[0]["basis"] == "vertex_sample"
    assert contacts[0]["min_distance"] <= 1e-4
    assert "far_a" not in adjacency and "far_b" not in adjacency
    assert all(c["min_distance"] <= 1e-4 for c in contacts)
    # the old code recorded six FLUSH contacts, including a 34.6 m "contact"


def test_declared_embedded_pair_must_be_present(tmp_path):
    parts = {n: _fake_part() for n in ("a", "b")}
    geom = {
        "a": {"coords": np.array([[0., 0., 0.]])},
        "b": {"coords": np.array([[10., 10., 10.]])},
    }
    findings = []
    sculta_check.check_contacts(
        findings, parts, geom, {"lint": {"contacts": []}},
        {"expect_embedded": [["a", "b"]]}, 1e-4,
    )
    missing = [f for f in findings if f["code"] == "EMBEDDED_PAIR_MISSING"]
    assert len(missing) == 1 and missing[0]["severity"] == "error"
    assert missing[0]["subject"] == "a<->b"


STRICT_BAD = "body = box(1,1,1) | sub(box(1,1,1))\n"


def test_defect3_strict_failure_beats_no_change(tmp_path):
    file = tmp_path / "strict.sculta"
    file.write_text(STRICT_BAD)
    _, base = report_of(file, tmp_path, "strict_base.json")
    assert base["exit_code"] == 5
    assert base["sculta"]["strict_returncode"] == 3
    proc, report = report_of(
        file, tmp_path, "strict_noop.json",
        "--baseline", tmp_path / "strict_base.json", "--expect-change", "volume",
    )
    assert proc.returncode == 5, proc.stdout + proc.stderr
    assert report["exit_code"] == 5
    assert report["expected_change_failures"] == ["volume"]
    assert any(f["code"] == "STRICT_MANIFOLD_FAIL" for f in report["findings"])
    assert any(f["code"] == "EXPECTED_CHANGE_NOT_DETECTED" for f in report["findings"])


def test_defect4_part_selector_and_tag_identity(tmp_path):
    first = tmp_path / "before.sculta"
    first.write_text(CLEAN)
    _, baseline = report_of(first, tmp_path, "base.json")
    baseline_path = tmp_path / "base.json"

    noop, noop_report = report_of(
        first, tmp_path, "noop.json", "--baseline", baseline_path,
        "--expect-change", "part:body:volume",
    )
    assert noop.returncode == 4, noop.stdout + noop.stderr
    finding = next(f for f in noop_report["findings"] if f["code"] == "EXPECTED_CHANGE_NOT_DETECTED")
    assert finding["subject"] == "body.volume"

    edited = tmp_path / "edited.sculta"
    edited.write_text(REAL_EDIT)
    changed, changed_report = report_of(
        edited, tmp_path, "changed.json", "--baseline", baseline_path,
        "--expect-change", "part:body:volume",
    )
    assert changed.returncode == 0, changed.stdout + changed.stderr
    assert any(f["code"] == "EXPECTED_CHANGE_DETECTED" and f["subject"] == "body.volume"
               for f in changed_report["findings"])

    absent, absent_report = report_of(
        first, tmp_path, "absent.json", "--baseline", baseline_path,
        "--expect-change", "part:ghost:volume",
    )
    assert absent.returncode == 4, absent.stdout + absent.stderr
    assert any(f["code"] == "BASELINE_PART_MISSING" for f in absent_report["findings"])

    bad = run_check(first, "--baseline", baseline_path, "--expect-change", "bogus")
    assert bad.returncode == 2
    missing_file = subprocess.run(
        [sys.executable, str(TOOL), str(tmp_path / "no_such.sculta")],
        capture_output=True, text=True, check=False,
    )
    assert missing_file.returncode == 2  # documented: missing input is usage

    # Swapping tag identities with the same total is a real change.
    before = {"metrics": {"parts": {"body": {"tags": {"a": 2, "b": 3}}}, "overall": {}}}
    after = {"metrics": {"parts": {"body": {"tags": {"a": 3, "b": 2}}}, "overall": {}}}
    findings = []
    failures = sculta_check.check_baseline(findings, before, after, ["part:body:tags"], 1e-4)
    assert failures == []
    tag_finding = next(f for f in findings if f["subject"] == "body.tags")
    assert tag_finding["code"] == "EXPECTED_CHANGE_DETECTED"
    assert tag_finding["measured"] == {"a": 3, "b": 2}


def test_up_axis_selects_the_grounded_part(tmp_path):
    parts = {
        "z_low": {"bbox_min": [0, 5, 0], "bbox_max": [1, 6, 1], "size": [1, 1, 1]},
        "y_low": {"bbox_min": [0, 0, 9], "bbox_max": [1, 1, 10], "size": [1, 1, 1]},
    }
    z_findings, y_findings = [], []
    sculta_check.check_floating(z_findings, parts, {}, {}, 1e-4, 2)
    sculta_check.check_floating(y_findings, parts, {}, {}, 1e-4, 1)
    assert [f["subject"] for f in z_findings] == ["y_low"]  # default Z-up
    assert [f["subject"] for f in y_findings] == ["z_low"]  # Y-up flips root
    assert not [f for f in z_findings if f["subject"] == "z_low"]


def test_up_axis_also_selects_the_ground_check_axis(tmp_path):
    spec = {"ground": True}
    overall = {"bbox_min": [0, 2, 0], "bbox_max": [1, 3, 1]}
    z_findings, y_findings = [], []
    sculta_check.check_spec(z_findings, {}, spec, overall, 1e-4, 2)
    sculta_check.check_spec(y_findings, {}, spec, overall, 1e-4, 1)
    assert [f["code"] for f in z_findings] == []
    assert [f["code"] for f in y_findings] == ["OFF_GROUND"]
    assert y_findings[0]["measured"] == 2


def test_min_distance_is_one_source_and_depth_cap_is_reported(tmp_path):
    parts = {n: _fake_part() for n in ("a", "b", "c")}
    tri = np.array([[0, 1, 2]], dtype=int)
    corner = np.array([[0., 0., 0.], [1., 0., 0.], [0., 1., 0.]])
    geom = {n: {"coords": corner, "tris": tri} for n in parts}
    obs = {"lint": {"contacts": [
        {"a": "a", "b": "b", "kind": "Intersecting", "min_distance": 0.01},
        {"a": "a", "b": "c", "kind": "Intersecting", "min_distance": 0.02},
    ]}}
    findings = []
    contacts, _ = sculta_check.check_contacts(
        findings, parts, geom, obs, {}, 1e-4, depth_pair_cap=1,
    )
    embedded = [c for c in contacts if c["classification"] == "embedded"]
    assert [c["min_distance"] for c in embedded] == [0.01, 0.02]
    assert [c["min_distance_basis"] for c in embedded] == ["sculta", "sculta"]
    capped = [f for f in findings if f["code"] == "PENETRATION_DEPTH_CAPPED"]
    assert len(capped) == 1 and capped[0]["severity"] == "info"
    assert capped[0]["measured"] == 1  # one embedded pair left at depth 0
    assert [c["penetration_depth_est"] for c in embedded].count(0.0) == 2


def test_cli_up_and_depth_pairs_flags(tmp_path):
    file = tmp_path / "flags.sculta"
    file.write_text(CLEAN)
    proc, report = report_of(file, tmp_path, "flags.json", "--up", "y", "--depth-pairs", "0")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert report["exit_code"] == 0
    assert run_check(file, "--up", "x").returncode == 2
    assert run_check(file, "--depth-pairs", "-1").returncode == 2


def _touch_box(x, y, z):
    """Eight-vertex box plus all 12 triangles, no shared coordinates."""
    v = np.array([
        [x, y, z], [x + 1, y, z], [x + 1, y + 1, z], [x, y + 1, z],
        [x, y, z + 1], [x + 1, y, z + 1], [x + 1, y + 1, z + 1], [x, y + 1, z + 1],
    ], dtype=float)
    f = np.array([
        [0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7],
        [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5],
        [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7],
    ], dtype=np.int64)
    return {"coords": v, "tris": f}


def test_defect2_face_contact_with_no_shared_vertices(tmp_path):
    """A resting face contact must be found even with no vertex pair nearby."""
    from scipy.spatial import cKDTree

    va, vb = _touch_box(0.0, 0.0, 0.0), _touch_box(0.3, 0.3, 1.0)
    parts = {
        "a": {"bbox_min": [0, 0, 0], "bbox_max": [1, 1, 1],
              "size": [1, 1, 1], "volume": 1.0, "components": 1, "tags": {}},
        "b": {"bbox_min": [0.3, 0.3, 1], "bbox_max": [1.3, 1.3, 2],
              "size": [1, 1, 1], "volume": 1.0, "components": 1, "tags": {}},
    }
    geom = {"a": va, "b": vb}
    findings = []
    contacts, adjacency = sculta_check.check_contacts(
        findings, parts, geom, {"lint": {"contacts": []}}, {}, 1e-4,
    )
    nearest_vertex = float(cKDTree(va["coords"]).query(vb["coords"])[0].min())
    assert nearest_vertex > 0.4  # old vertex sampling missed this contact
    assert {(c["a"], c["b"]) for c in contacts} == {("a", "b")}
    assert contacts[0]["basis"] == "trimesh_proximity"
    assert contacts[0]["min_distance"] <= 1e-4
    assert "b" in adjacency["a"] and "a" in adjacency["b"]
    assert not any(f["severity"] == "error" for f in findings)


def test_json_with_a_path_is_accepted_as_out(tmp_path):
    """`--json report.json` must write the file, not die with 'unrecognized arguments'.

    Two live sessions hit that argparse error, so the spelling is accepted outright.
    """
    model = tmp_path / "m.sculta"
    model.write_text(CLEAN)
    report = tmp_path / "r.json"
    proc = subprocess.run(
        [sys.executable, str(TOOL), str(model), "--json", str(report)],
        capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert "unrecognized arguments" not in proc.stderr
    assert report.is_file(), "--json <path> did not write the report"
    assert json.loads(report.read_text())["exit_code"] == 0
    assert json.loads(proc.stdout)["exit_code"] == 0  # still printed


def test_second_bare_path_is_rejected_with_a_hint(tmp_path):
    """A stray second path must exit 2 and say to use --out, not stay cryptic."""
    model = tmp_path / "m.sculta"
    model.write_text(CLEAN)
    proc = subprocess.run(
        [sys.executable, str(TOOL), str(model), "--strict-typo", "x"],
        capture_output=True, text=True,
    )
    assert proc.returncode == 2
    assert "unrecognized arguments" in proc.stderr
    bad = subprocess.run(
        [sys.executable, str(TOOL), str(model), str(tmp_path / "extra.json")],
        capture_output=True, text=True,
    )
    assert bad.returncode == 2
    assert "--out" in bad.stderr
