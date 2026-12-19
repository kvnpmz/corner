"""Measure equivalent authoring surface in a Four Stars sandbox. Does not import the episode."""
import argparse
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
TEMPLATES = ROOT/"tools/corner/templates/direct"


def text(paths):
    return "\n".join(p.read_text() for p in sorted(paths))


def measure(root):
    root = root.resolve()
    if not root.is_relative_to("/tmp") or not (root/"next/EPISODE.md").read_text().startswith("# Part 917\n"):
        raise ValueError("use the private Four Stars rehearsal")
    src = ROOT/"archive/corner/part17"
    ep = root/"next"
    # Both already have the directed player, camera and edit. Exclude staging and
    # blocking from both sides, and count the complete new voice bank and hooks.
    common = {"exhaustive.py", "test_preflight.py", "test_coupe.py", "preflight.py",
              "road.py", "grove.py", "riders.py"}
    old = {"audition.py", "readings.py", "roster.py", "mix.py", "listen.py", "export.py",
           "validate_assets.py", "smoke.py", "gates.py", "boundary.py", "opening.py",
           "performance_review.py", "eye_review.py", "sightlines.py", "captions_check.py"}
    before = [src/name for name in common|old]
    after = [ep/name for name in common|{"voices.json", "craft.py", "mix.py"}]
    for name in ("readings.py", "roster.py", "prepare.py", "board.py", "play.py"):
        assert (ep/name).read_bytes() == (TEMPLATES/name).read_bytes()
    sets = {"manual": before, "shared": after, "rig": list((src/"characters").glob("*.py")),
            "audition_manifest": [ep/"checks/night/options.json"]}
    try:
        from tokenizers import Tokenizer
        enc = Tokenizer.from_file(str(ROOT/"tools/ACE-Step-1.5/checkpoints/Qwen3-Embedding-0.6B/tokenizer.json"))
    except ImportError:
        enc = None
    for name, paths in sets.items():
        data = text(paths)
        print(name, len(paths), "files", len(data.splitlines()), "lines", len(data), "characters",
              len(enc.encode(data, add_special_tokens=False).ids) if enc else "unmeasured", "Qwen3 tokens")

    if enc:
        for args in (["takes"], ["take", "four"]):
            data = subprocess.check_output([ROOT/"tools/corner/corner", "--project", root, "direct",
                                            "917", *args], cwd=root, text=True)
            print(*args, len(enc.encode(data, add_special_tokens=False).ids), "Qwen3 tokens")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    measure(parser.parse_args().root)
