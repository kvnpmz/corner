"""Keep Corner outputs inside the current production tree, including on a restore."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def local(path, root=ROOT):
    root = root.resolve()
    resolved = (root / path).resolve()
    if root.is_relative_to('/mnt') or not resolved.is_relative_to(root):
        raise ValueError(f"Corner files must stay in the local project: {path}")
    return resolved


def output(path, root=ROOT):
    resolved = local(path, root)
    base = root.resolve() / 'out'
    if not resolved.is_relative_to(base) or resolved == base:
        raise ValueError(f"Delivery must be inside this project's out directory: {path}")
    return resolved


if __name__ == "__main__":
    for name in ('out/part8', 'out/part8.mp4', 'audio/part8', 'media/part8',
                 'audio/vo/cache', 'media/cast_part8', 'part8/storyboard'):
        local(name)
    if len(sys.argv) > 1:
        output(sys.argv[1])
