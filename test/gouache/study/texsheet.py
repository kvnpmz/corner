"""Contact sheet of the procedural painted maps (2D study only)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import numpy as np
from PIL import Image, ImageDraw
import art_world

OUT = Path(__file__).resolve().parent / "texsheet.jpg"
maps = art_world.make()
cell = 256
names = list(maps)
cols = 4
rows = (len(names) + cols - 1) // cols
board = Image.new("RGB", (cols * cell, rows * (cell + 22)), (24, 22, 22))
d = ImageDraw.Draw(board)
for i, n in enumerate(names):
    im = np.clip(maps[n], 0, 1)
    pil = Image.fromarray(np.uint8(im * 255 + 0.5))
    pil.thumbnail((cell, cell), Image.LANCZOS)
    x, y = (i % cols) * cell, (i // cols) * (cell + 22)
    board.paste(pil, (x + (cell - pil.width) // 2, y + 22 + (cell - pil.height) // 2))
    d.text((x + 6, y + 4), f"{n} {maps[n].shape[1]}x{maps[n].shape[0]}", fill=(240, 230, 200))
board.save(OUT, quality=92)
print(OUT, board.size)
