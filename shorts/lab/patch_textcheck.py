import ast
from pathlib import Path

p = Path("/workspace/shorts/scripts/textcheck.py")
s = p.read_text()

old = '''    models = look.get("models") or {}
    actor_scene = not models.get("hero") and not models.get("support")'''
new = '''    models = look.get("models") or {}
    # v2 diorama looks frame each beat with look.beats[i].cam, so the old
    # actor-shot list does not apply to them.
    v2 = bool(look.get("v2"))
    actor_scene = not models.get("hero") and not models.get("support")'''
assert s.count(old) == 1
s = s.replace(old, new, 1)

old2 = '''        if actor_scene and actor_shots and sc["shot"] not in actor_shots:'''
new2 = '''        if actor_scene and actor_shots and not v2 and sc["shot"] not in actor_shots:'''
assert s.count(old2) == 1
s = s.replace(old2, new2, 1)

ast.parse(s)
p.write_text(s)
print("textcheck v2 ok")
