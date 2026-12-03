"""Validated access to the shared rebuild dimensional contract.

Every anchor in layout.json carries {value, unit, sources[], derivation}.
Set/actor/camera modules must read anchors through this module, never hardcode
their dimensions. Import `load_layout` and `get` from here.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

LAYOUT_PATH = Path(__file__).with_name("layout.json")

# path -> (unit, low, high); vectors are checked component-wise.
ANCHORS: dict[str, tuple[str, float, float]] = {
    "source_facts.actor_scale": ("m", 1.0, 2.0),
    "source_facts.actor_depth_m": ("m", 2.0, 10.0),
    "source_facts.focal_px": ("px", 500.0, 1500.0),
    "source_facts.camera_yaw_deg": ("deg", -180.0, 180.0),
    "source_facts.camera_pitch_deg": ("deg", -90.0, 90.0),
    "stair.tread_count": ("count", 3, 12),
    "stair.rise": ("m", 0.3, 1.2),
    "stair.going": ("m", 0.2, 1.2),
    "stair.width": ("m", 0.8, 4.0),
    "stair.tread_depth": ("m", 0.35, 1.2),
    "stair.step_face_height": ("m", 0.3, 0.9),
    "stair.rise_over_going": ("ratio", 1.0, 2.0),
    "stair.nosing_overhang": ("m", 0.02, 0.05),
    "stair.stringer_thickness": ("m", 0.05, 0.4),
    "stair.run_length": ("m", 0.6, 10.0),
    "stair.total_rise": ("m", 1.0, 8.0),
    "upper_landing.width_m": ("m", 1.0, 12.0),
    "upper_landing.depth_m": ("m", 0.1, 3.0),
    "upper_landing.floor_z": ("m", 1.0, 8.0),
    "upper_landing.y_start": ("m", 0.0, 10.0),
    "lower_landing.width_m": ("m", 1.0, 12.0),
    "lower_landing.depth_m": ("m", 0.1, 3.0),
    "lower_landing.floor_z": ("m", -0.2, 0.2),
    "lower_landing.y_start": ("m", -3.0, 0.0),
    "courtyard.width_m": ("m", 2.0, 12.0),
    "courtyard.depth_m": ("m", 2.0, 12.0),
    "courtyard.floor_z": ("m", -0.2, 0.2),
    "courtyard.x_range": ("m", -12.0, 12.0),
    "courtyard.y_range": ("m", -12.0, 1.0),
    "alcove.opening_width": ("m", 0.6, 3.0),
    "alcove.opening_height": ("m", 1.2, 3.5),
    "alcove.recess_depth": ("m", 0.1, 2.5),
    "alcove.lintel_height": ("m", 0.05, 1.0),
    "alcove.sill_height": ("m", 0.0, 0.6),
    "alcove.wall_thickness": ("m", 0.5, 3.0),
    "walls.thickness": ("m", 0.5, 3.0),
    "walls.height": ("m", 2.0, 10.0),
    "walls.length": ("m", 2.0, 12.0),
    "parapet_and_roof.parapet_height": ("m", 0.2, 1.5),
    "parapet_and_roof.coping_thickness": ("m", 0.03, 0.5),
    "parapet_and_roof.roof_height": ("m", 1.0, 9.0),
    "parapet_and_roof.roof_thickness": ("m", 0.05, 1.0),
    "sun.azimuth_deg": ("deg", 0.0, 360.0),
    "sun.elevation_deg": ("deg", 15.0, 85.0),
    "sky_lattice.plane_y": ("m", 5.0, 30.0),
    "sky_lattice.plane_z": ("m", 3.0, 15.0),
    "sky_lattice.normal": ("unit", -1.0, 1.0),
    "sky_lattice.step": ("m", 0.4, 2.0),
    "actor.scale": ("m", 1.0, 2.0),
    "actor.eye_height": ("m", 0.9, 1.8),
    "actor.bbox_px_height": ("px", 50.0, 800.0),
    "frame.width": ("px", 320, 3840),
    "frame.height": ("px", 320, 3840),
    "frame.fps": ("fps", 24.0, 60.0),
    "frame.frames": ("count", 1000, 2000),
}
for _shot in (6, 8, 10, 12):
    for _key in ("centre_nx", "centre_ny", "width_m", "height_m"):
        _lo, _hi = (-1.0, 1.0) if _key.startswith("centre") else (0.3, 6.0)
        ANCHORS[f"cover_blocks.shot_{_shot:02d}.{_key}"] = ("m" if _key.endswith("_m") else "normalized", _lo, _hi)


class LayoutError(ValueError):
    pass


def get(doc: dict, dotted: str):
    node = doc
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            raise LayoutError(f"missing anchor {dotted}")
        node = node[part]
    return node


def anchor(doc: dict, dotted: str):
    """Return the numeric value of a validated anchor."""
    item = get(doc, dotted)
    if not isinstance(item, dict) or "value" not in item:
        raise LayoutError(f"{dotted} is not an anchor")
    return item["value"]


def validate(doc: dict, *, check_sources: bool = True) -> list[str]:
    errors: list[str] = []
    if doc.get("schema") != "bunker-rebuild/layout@1":
        errors.append("unexpected schema")
    for path, (unit, low, high) in ANCHORS.items():
        try:
            item = get(doc, path)
        except LayoutError as exc:
            errors.append(str(exc))
            continue
        if not isinstance(item, dict):
            errors.append(f"{path}: not an anchor object")
            continue
        for key in ("value", "unit", "sources", "derivation"):
            if key not in item:
                errors.append(f"{path}: missing {key}")
        if item.get("unit") != unit:
            errors.append(f"{path}: unit {item.get('unit')!r} != {unit!r}")
        if not isinstance(item.get("sources"), list) or not item["sources"]:
            errors.append(f"{path}: sources must be a non-empty list")
        else:
            for s in item["sources"]:
                if not isinstance(s, dict) or not all(k in s for k in ("path", "sha256", "field")):
                    errors.append(f"{path}: malformed source provenance")
                elif check_sources:
                    p = Path("/workspace") / s["path"]
                    if not p.is_file():
                        errors.append(f"{path}: source file absent {p}")
                    elif hashlib.sha256(p.read_bytes()).hexdigest() != s["sha256"]:
                        errors.append(f"{path}: source SHA mismatch {p}")
        value = item.get("value")
        values = value if isinstance(value, list) else [value]
        if not values or any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in values):
            errors.append(f"{path}: value not numeric")
        elif any(not (low <= v <= high) for v in values):
            errors.append(f"{path}: value {value} outside [{low},{high}]")
        if not isinstance(item.get("derivation"), str) or not item["derivation"].strip():
            errors.append(f"{path}: missing derivation")

    # Cross-field plausibility asserts: this class of mislabeling must fail loudly.
    try:
        going = anchor(doc, "stair.going")
        rise = anchor(doc, "stair.rise")
        nosing = anchor(doc, "stair.nosing_overhang")
        tread_depth = anchor(doc, "stair.tread_depth")
        stringer = anchor(doc, "stair.stringer_thickness")
        width = anchor(doc, "stair.width")
        ratio = anchor(doc, "stair.rise_over_going")
        upper_depth = anchor(doc, "upper_landing.depth_m")
        lower_depth = anchor(doc, "lower_landing.depth_m")
        actor = anchor(doc, "actor.scale")
        doorway_h = anchor(doc, "alcove.opening_height")
        wall_h = anchor(doc, "walls.height")
        if not nosing < 0.2 * going:
            errors.append(f"stair.nosing_overhang {nosing} must be < 0.2*going ({0.2 * going:.4f})")
        if tread_depth < 0.25 * actor:
            errors.append(f"stair.tread_depth {tread_depth} must be >= 0.25*actor height ({0.25 * actor:.4f})")
        if not stringer < width:
            errors.append(f"stair.stringer_thickness {stringer} must be < stair.width {width}")
        if upper_depth < going:
            errors.append(f"upper_landing.depth_m {upper_depth} must be >= stair.going {going}")
        if lower_depth < going:
            errors.append(f"lower_landing.depth_m {lower_depth} must be >= stair.going {going}")
        if not doorway_h < wall_h:
            errors.append(f"alcove.opening_height {doorway_h} must be < walls.height {wall_h}")
        if abs(ratio - rise / going) > 1e-3:
            errors.append(f"stair.rise_over_going {ratio} != measured rise/going {rise / going:.6f}")
        if abs(ratio - 42 / 28) > 1e-3:
            errors.append(f"stair.rise_over_going {ratio} != wireboard 42/28 = {42 / 28:.6f}")
    except LayoutError as exc:
        errors.append(f"cross-field assert cannot run: {exc}")
    return errors


def load_layout(path: Path | None = None, *, check_sources: bool = True) -> dict:
    doc = json.loads((path or LAYOUT_PATH).read_text())
    errors = validate(doc, check_sources=check_sources)
    if errors:
        raise LayoutError("\n".join(errors[:20]))
    return doc
