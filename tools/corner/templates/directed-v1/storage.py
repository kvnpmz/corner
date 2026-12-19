"""Keep Corner outputs inside the current production tree, including on a restore."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]


def local(path, root=ROOT):
    root = root.resolve()
    raw = root / path
    if not raw.is_relative_to(root) or ".." in raw.parts:
        raise ValueError(f"Unsafe production path {path}")
    target = root
    for component in raw.relative_to(root).parts:
        target = target / component
        if target.is_symlink():
            raise ValueError(f"Refusing symlink {target}")
    resolved = raw.resolve()
    if root.is_relative_to("/mnt") or not resolved.is_relative_to(root):
        raise ValueError(f"Corner files must stay in the local project: {path}")
    return resolved


def output(path, root=ROOT):
    resolved = local(path, root)
    base = root.resolve() / "episodes/part@N@"
    if not resolved.is_relative_to(base) or resolved == base:
        raise ValueError(f"Delivery must be inside this episode directory: {path}")
    return resolved


if __name__ == "__main__":
    for name in ("episodes/part@N@", "library/vo/cache", "library/cast"):
        local(name)
    for child in local("episodes/part@N@").rglob("*"):
        if child.is_symlink():
            raise ValueError(f"Refusing symlink {child}")
    if len(sys.argv) > 1:
        output(sys.argv[1])
