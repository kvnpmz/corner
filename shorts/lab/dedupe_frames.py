import ast
import re
from pathlib import Path

p = Path("/workspace/shorts/scripts/frames.py")
s = p.read_text()

# keep the first def render_raea ... up to def server_up (or def main)
parts = s.split("def render_raea(proj: Path, look: dict, comp: Path) -> int:")
print("copies:", len(parts) - 1)
if len(parts) > 2:
    # rebuild: head + first copy + tail after last copy's end
    head = parts[0]
    first = parts[1]
    # the first copy ends where the next top-level def starts
    m = re.search(r"\ndef (?!render_raea)", "\ndef" + first)
    first_body = ("def render_raea(proj: Path, look: dict, comp: Path) -> int:" + first[:m.start()])
    tail = ("\ndef" + first[m.start():]) if m else ""
    # drop the later copies entirely: find the second copy's end
    rest = ("def render_raea(proj: Path, look: dict, comp: Path) -> int:" + parts[2]).split("\ndef ", 1)
    after = "\ndef " + rest[1] if len(rest) > 1 else ""
    s = head + first_body + after

# collapse the doubled dispatch lines
dup = """    comp = proj / "scene" / "EDIT.tsx"
    if comp.exists():
        return render_raea(proj, look, comp)
    comp = proj / "scene" / "EDIT.tsx"
    if comp.exists():
        return render_raea(proj, look, comp)
"""
one = """    comp = proj / "scene" / "EDIT.tsx"
    if comp.exists():
        return render_raea(proj, look, comp)
"""
if dup in s:
    s = s.replace(dup, one)

ast.parse(s)
p.write_text(s)
print("defs:", s.count("def render_raea"), "dispatch:", s.count("EDIT.tsx"))
