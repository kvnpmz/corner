from pathlib import Path

p = Path("/workspace/shorts/scripts/compile.py")
s = p.read_text()

BLOCK = '''V2_KINDS = ("sphere", "human", "bat", "arrow", "cone", "block", "glb",
            "tank", "car")
CAM_TYPES = ("tactical", "three_quarter", "over_shoulder", "cut_in", "arc",
             "follow")
SHOT_TO_CAM = {"reveal": "three_quarter", "detail": "cut_in", "arc": "arc",
               "two": "three_quarter", "wide": "tactical", "chase": "follow",
               "track": "three_quarter", "aerial": "tactical"}
ANNOT_KINDS = ("cone", "ring", "arrow", "path", "label", "badge")
SET_PROPS = ("mound", "plate", "batter_box", "marker", "target", "cover",
             "barrier", "table")


'''

n = s.count(BLOCK)
if n > 1:
    s = s.replace(BLOCK * n, BLOCK, 1)
    s = s.replace(BLOCK * (n - 1) + BLOCK, BLOCK)
    while s.count(BLOCK) > 1:
        s = s.replace(BLOCK, "", 1)
p.write_text(s)

import ast
ast.parse(s)
print("blocks now:", s.count(BLOCK), "syntax ok")
