"""rewrite kit/blocking_trace.py for the 330/540/300 blocking (1170 frames, shot 2 = 330..869)."""
import io
import re

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking_trace.py"
s = io.open(p).read()
rep = [
    ("if durs != [330, 390, 300] or n != 1020:", "if durs != [330, 540, 300] or n != 1170:"),
    ("if any(f < 330 or f >= 720 for f in man_frames):",
     "if any(f < 330 or f >= 870 for f in man_frames):"),
    ("fS = 719", "fS = 869"),
    ("    for f in range(331, 720):", "    for f in range(331, 869):"),
    ('for f in range(330, 720) if abs(door[f]) < 1e-6 and',
     'for f in range(330, 869) if abs(door[f]) < 1e-6 and'),
    ('for f in range(330, 720) if d["man"][f]["clip"] == "Drive"',
     'for f in range(330, 869) if d["man"][f]["clip"] == "Drive"'),
    ('w0 = next(f for f in range(330, 720) if d["man"][f]["clip"] == "Walk")',
     'w0 = next(f for f in range(330, 869) if d["man"][f]["clip"] == "Walk")'),
    ('w1 = next(f for f in range(719, 330, -1) if d["man"][f]["clip"] == "Walk")',
     'w1 = next(f for f in range(869, 330, -1) if d["man"][f]["clip"] == "Walk")'),
    ("for f in list(range(0, 1020, 30))", "for f in list(range(0, 1170, 30))"),
    ("330, 350, 480, 540, 600, 645, 660, 719, 720, 750, 900,",
     "330, 350, 480, 600, 660, 720, 780, 820, 830, 869, 870, 900, 1100,"),
    ("if 351 <= f < 720 and", "if 351 <= f < 870 and"),
    ('next((f for f in range(hand or 0, 1020)', 'next((f for f in range(hand or 0, 1170)'),
]
for a, b in rep:
    assert s.count(a) == 1, (a[:50], s.count(a))
    s = s.replace(a, b)

old_move = '''        vx, vz = b["pos"][0] - a["pos"][0], b["pos"][2] - a["pos"][2]
        if math.hypot(vx, vz) < 0.005:
            continue
        moving += 1
        bearing = math.atan2(vx, -vz)'''
new_move = '''        if f + 3 >= 870:
            break
        c = d["man"][min(f + 3, 869)]
        if c["clip"] != "Walk":
            continue
        vx, vz = c["pos"][0] - a["pos"][0], c["pos"][2] - a["pos"][2]
        if math.hypot(vx, vz) < 0.02:
            continue
        moving += 1
        bearing = math.atan2(vx, -vz)'''
assert s.count(old_move) == 1
s = s.replace(old_move, new_move)

# drop the leftover dead lines (drv_off, f0/f1)
s = re.sub(r"    drv_off = .*\n", "", s)
s = re.sub(r"    f0 = d\[\"man\"\]\[480\]\[\"pos\"\]\n    f1 = d\[\"man\"\]\[600\]\[\"pos\"\]\n", "", s)
io.open(p, "w").write(s)
print("ok")
