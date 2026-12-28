"""Separate the inputs of deterministic retiming, staging and the burned picture.

Only a complete pre-render pass can supply answers. Never use development results
or let a narrower match stand in for proof of a finished movie.
"""
import json
import re

from .config import Layout
from .verifycache import _files, _hash

CHECKS = {"direction-ready", "review-direction-verify", "video-normal", "video-deep",
          "review-production-gates", "review-production-models"}


def keys(root, plan, runtime, gpu, extra, declared):
    layout = Layout(root)
    here = layout.next
    if ({s[1] for s in plan} != CHECKS or len(plan) != len(CHECKS) or declared
            or (here / "preflight.py").exists()):
        return {}
    receipt = json.loads((here / "direction.json").read_bytes())
    inputs = dict(receipt["inputs"])
    outputs = dict(receipt["outputs"])
    # sources() already validated every byte of the receipt, compiled files and stems.
    bound = set(inputs) | {f"{layout.relative}/{name}" for name in outputs}
    bound.update(f"{layout.relative}/{name}.json" for name in ("direction", "prepared"))
    bound.update(f"{layout.relative}/audio/{name}.wav"
                 for name in ("dialogue", "atmosphere", "foley", "music", "premix", "mix"))
    other = _files(root, sorted(set(extra) - bound))
    shared = [plan, runtime, gpu, other, {k: receipt[k] for k in
              ("version", "tooling", "actors", "operations", "beats")}]
    inputs.pop(f"{layout.relative}/mix.py", None)
    picture = _hash([shared, inputs, outputs])

    # Retain every take, word time, jaw sample, gesture and shot boundary.
    for name in ("SCRIPT.md", "checks/night/options.json", "take-decisions.json"):
        inputs.pop(f"{layout.relative}/{name}", None)
    outputs.pop("candidate.srt")
    outputs.pop("performance.json")
    events = json.loads((here / "performance.json").read_bytes())
    scene = json.loads((here / "cues.json").read_bytes())
    cues = json.dumps(scene, ensure_ascii=False)
    for event in events:
        if f"word.{event['id']}." not in cues:
            event.pop("text")
        elif event.get("words"):
            # Word anchors use words.plain. Keep the full spelling for estimated onsets.
            event["text"] = [re.sub(r"[\W_]+", "", w.lower()) for w in event["text"].split()]
    staging = _hash([shared, inputs, outputs, events])

    # Static lens coordinates have no part in a hypothetical timing edit.
    # A move, including its start and end references, is still part of the edit.
    for name, camera in scene["cameras"].items():
        if isinstance(camera, list):
            scene["cameras"][name] = []
    inputs.pop(f"{layout.relative}/cues.json")
    outputs.pop("cameras.json")
    timing = _hash([shared, inputs, outputs, events, scene])
    return dict(picture=picture, staging=staging, timing=timing)


def seal(index, scene):
    if not scene:
        return index
    return dict(index, scene=scene, checksum=_hash([index, scene]))


def read(path):
    index = json.loads(path.read_bytes())
    checksum = index.pop("checksum")
    scene = index.pop("scene")
    if (not isinstance(scene, dict) or checksum != _hash([index, scene])
            or index["sha256"] is not None or set(index["passed"]) != CHECKS):
        raise ValueError("damaged pre-render record")
    return index, scene


def matches(root, scene):
    """Pass only the relevant permissions to each production subprocess."""
    from .production import file_hash, receipt
    layout = Layout(root)
    if not scene:
        return {}
    try:
        index, old = read(receipt(root, False))
        if index["episode"] != layout.number():
            return {}
        evidence = index["evidence"]
        prefix = layout.relative + "/checks/"
        for name, digest in evidence.items():
            if name != prefix + "captions.json" and file_hash(root, name) != digest:
                return {}
        poses = layout.checks / "poses"
        for row in json.loads((poses / "source.json").read_bytes()):
            if file_hash(root, prefix + "poses/" + row["name"]) != row["sha256"]:
                return {}
        result = {}
        if scene["timing"] == old["timing"]:
            for name in ("video-normal", "video-deep"):
                result[name] = dict(CORNER_REUSE_TIMING="1")
        if scene["staging"] == old["staging"]:
            result["review-production-gates"] = dict(CORNER_REUSE_CLEARANCE=evidence[prefix + "clearance.json"])
            result["review-production-models"] = dict(
                CORNER_REUSE_POSES=evidence[prefix + "poses/validation.json"],
                CORNER_REUSE_PICTURE="1" if scene["picture"] == old["picture"] else "0")
        return result
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {}
