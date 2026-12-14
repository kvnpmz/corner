"""Run python3 -B audit_imports.py from the project root.

Inspect all first-party imports, including lazy branches, then report every
module loaded by the production renderer. --vendored also lists static imports
in bundled third-party source, including optional and platform-specific tests.
"""
import ast
import importlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from functools import cache
from importlib.machinery import BuiltinImporter, FrozenImporter, PathFinder

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
EP = Path("part10")
ENGINE = Path("engine")
RUNTIME = EP / "runtime"
if __name__ == "__main__" and "--runner" not in sys.argv:
    os.execlp("sh", "sh", str(EP / "run"), __file__, "--runner", *sys.argv[1:])

errors = []
pinned = re.compile(r"(?:^|/)part\d+/core(?:/|$)")


def verify(where, path):
    real = Path(path).resolve()
    if pinned.search(str(real)) or real.is_relative_to(ROOT / "shared"):
        errors.append(f"{where} uses historical code at {real}")
    return str(real)


@cache
def locate(name):
    """Find nested modules without executing scripts with build side effects."""
    parent, _, _ = name.rpartition(".")
    search = None
    if parent:
        _, search = locate(parent)
        if not search:
            return (), ()
    module = sys.modules.get(name)
    spec = getattr(module, "__spec__", None)
    if not spec:
        try:
            spec = (BuiltinImporter.find_spec(name) or FrozenImporter.find_spec(name)
                    or PathFinder.find_spec(name, search))
        except KeyError:
            # Namespace package whose parent hasn't been executed.
            dirs = tuple(verify(name, d) for root in search
                         if (d := Path(root) / name.split(".")[-1]).is_dir())
            return dirs, dirs
    if not spec:
        return (), ()
    dirs = tuple(spec.submodule_search_locations or ())
    origin = getattr(module, "__file__", None) or spec.origin
    paths = (origin,) if origin else dirs
    return tuple(p if p in ("built-in", "frozen") else verify(name, p) for p in paths), dirs


@cache
def blender_paths():
    # Asset validation uses Blender's own interpreter.
    expr = ('import bpy, glob, os, json; print("PATHS="+json.dumps('
            '{m.__name__:m.__file__ for m in (bpy, glob, os, json)}))')
    out = subprocess.check_output(["/workspace/tools/blender/current/blender", "-b",
                                   "--factory-startup", "--python-expr", expr], text=True)
    return json.loads(next(s[6:] for s in out.splitlines() if s.startswith("PATHS=")))


def imports(file, vendor):
    base = file.relative_to(RUNTIME) if vendor else file
    package = ".".join(base.parent.parts)
    tree = ast.parse(file.read_bytes(), str(file))
    for node in sorted(ast.walk(tree), key=lambda x: getattr(x, "lineno", 0)):
        if isinstance(node, ast.Import):
            for item in node.names:
                yield node.lineno, item.name
        elif isinstance(node, ast.ImportFrom):
            name = "." * node.level + (node.module or "")
            if node.level:
                name = importlib.util.resolve_name(name, package)
            yield node.lineno, name
            for item in node.names:
                child = f"{name}.{item.name}"
                if item.name != "*" and locate(child)[0]:
                    yield node.lineno, child
        elif isinstance(node, ast.Call) and not vendor:
            call = ast.unparse(node.func).split(".")[-1]
            if call in ("__import__", "import_module"):
                arg = node.args[0]
                if isinstance(arg, ast.Constant):
                    yield node.lineno, arg.value
                elif file == EP / "prepare.py" and ast.unparse(arg) == "file.stem":
                    for engine_file in sorted(ENGINE.glob("*.py")):
                        yield node.lineno, engine_file.stem
                else:
                    errors.append(f"Unverified dynamic import at {file}:{node.lineno}")
            elif call == "run_path":
                if file == ENGINE / "paint.py" and "control" in ast.unparse(node.args[0]):
                    yield node.lineno, "engine.control.paint"
                else:
                    errors.append(f"Unverified run_path at {file}:{node.lineno}")


def main():
    if ENGINE.is_symlink() or Path(os.environ["CORNER_ENGINE"]).resolve() != ROOT / ENGINE:
        sys.exit("Runner does not use the project engine/")
    if (EP / "core").exists() or (EP / "core").is_symlink():
        sys.exit(f"Unexpected episode core at {EP}/core")
    # Exercise the live flat imports, including rig's kit/ insertion, without
    # executing preparation, mixer, render or delivery entry points.
    importlib.import_module("play")
    for file in sorted(ENGINE.glob("*.py")):
        loaded = importlib.import_module(file.stem)
        if Path(loaded.__file__).resolve() != ROOT / file:
            errors.append(f"{file.stem} loaded from {loaded.__file__}, expected {file}")
    for path in sys.path:
        verify("sys.path", path)
    files = [*ENGINE.rglob("*.py"), *EP.rglob("*.py"), Path("audio/mix_part10.py")]
    count = vendor_count = 0
    for file in sorted(files):
        vendor = file.is_relative_to(RUNTIME)
        if vendor and "--vendored" not in sys.argv:
            continue
        verify("source", file)
        for line, name in imports(file, vendor):
            paths, _ = locate(name)
            if file == EP / "validate_assets.py" and name in blender_paths():
                paths = (verify(name, blender_paths()[name]),)
            if vendor:
                vendor_count += 1
            else:
                count += 1
                if not paths:
                    errors.append(f"Unresolved {name} at {file}:{line}")
            print(f"{file}:{line} {name} -> {', '.join(paths) or '[unavailable in this runtime]'}")
    for name, module in sorted(sys.modules.copy().items()):
        path = getattr(module, "__file__", None)
        if path:
            print(f"loaded {name} -> {verify(name, path)}")
    if errors:
        sys.exit("\n".join(errors))
    print(f"PASS {count} project imports, {vendor_count} vendored references, "
          f"{len(sys.modules)} loaded modules. Sole live engine: {ENGINE.resolve()}")


if __name__ == "__main__":
    main()
