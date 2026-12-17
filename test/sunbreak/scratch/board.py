"""Still comparison board: Afterrain vs Sunbreak at matched frames, plus references."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

root = '/workspace/test/sunbreak'
F = ImageFont.truetype(f'{root}/data/DejaVuSans-Bold.ttf', 22)
f2 = ImageFont.truetype(f'{root}/data/DejaVuSans.ttf', 18)
W, H = 360, 640


def tile(path, crop=None):
    im = Image.open(path).convert('RGB')
    if crop:
        im = im.crop(crop)
    return im.resize((W, H), Image.LANCZOS)


rows = [
    ('Frame 37', [('/tmp/sb_board/aft_d_1.png', 'Afterrain'), ('/tmp/sb_board/sb_d_1.png', 'Sunbreak'),
                  ('/tmp/sb_board/aft_c_1.png', 'Afterrain close'), ('/tmp/sb_board/sb_c_1.png', 'Sunbreak close')]),
    ('Frame 98', [('/tmp/sb_board/aft_d_2.png', 'Afterrain'), ('/tmp/sb_board/sb_d_2.png', 'Sunbreak'),
                  ('/tmp/sb_board/aft_c_2.png', 'Afterrain close'), ('/tmp/sb_board/sb_c_2.png', 'Sunbreak close')]),
    ('References', [(f'{root}/study/ref/pjB_9.0.png', 'proudly.jobless'), (f'{root}/study/ref/pjA_6.55.png', 'proudly.jobless'),
                    (f'{root}/study/ref/frC_5.0.png', 'fragtoons'), ('/tmp/sb_ink/ink_2.5.png', 'Inkwell (shoulders)')]),
]
pad = 46
board = Image.new('RGB', (W * 4, (H + pad) * len(rows)), '#15191f')
d = ImageDraw.Draw(board)
for r, (title, tiles) in enumerate(rows):
    y = r * (H + pad)
    d.text((12, y + 12), title, font=F, fill='#e5ac74')
    for c, (path, label) in enumerate(tiles):
        board.paste(tile(path), (c * W, y + pad))
        d.text((c * W + 12, y + pad + 10), label, font=f2, fill='white', stroke_width=2, stroke_fill='black')
board.save(sys.argv[1], quality=93)
