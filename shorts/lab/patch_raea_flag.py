import pathlib

# compile: a project that asks for the raea renderer writes a v2 look
p = pathlib.Path("/workspace/shorts/scripts/compile.py")
s = p.read_text()
old = '''    look["lookHash"] = hashlib.sha256('''
new = '''    if str(p.get("renderer") or "").lower() == "raea":
        look["v2"] = True
    look["lookHash"] = hashlib.sha256('''
assert s.count(old) == 1
s = s.replace(old, new, 1)
p.write_text(s)
print("compile: renderer raea -> v2 look")

# textcheck: the word floor scales down with the smoke profile
p = pathlib.Path("/workspace/shorts/scripts/textcheck.py")
s = p.read_text()
old2 = '''    min_w, max_w = int(W.get("min_words", 8)), int(W.get("max_words", 24))'''
new2 = '''    min_w, max_w = int(W.get("min_words", 8)), int(W.get("max_words", 24))
    if str(story.get("runtime") or "") == "smoke":
        min_w = 3      # 3 short beats, 6-9 s total'''
assert s.count(old2) == 1
s = s.replace(old2, new2, 1)
p.write_text(s)
print("textcheck: smoke word floor")
