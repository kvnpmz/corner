import os, sys, time
from pathlib import Path
root = Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path[:0] = [str(root / 'engine'), str(root / 'src')]
import numpy as np, cv2
from PIL import Image
from art_env import *
from art_props import *

t0 = time.time()
out = root / 'out' / 'preview'; out.mkdir(parents=True, exist_ok=True)

def save(name, arr):
    im = Image.fromarray(arr)
    im.save(out / (name + '.png'))
    return im

tex = {}
tex['stucco'] = paint_stucco()
tex['stone'] = paint_stone()
tex['stoneblocks'] = paint_stoneblocks()
tex['rooftiles'] = paint_rooftiles()
tex['cobble'] = paint_cobble()
tex['parquet'] = paint_parquet()
tex['wood_table'] = paint_wood(base=(128, 82, 46), dark=(52, 30, 20), light=(196, 138, 80), seed=71, planks=4)
tex['wood_green'] = paint_wood(base=(72, 96, 74), seed=72, planks=4, axis='v', paint_edges=(52, 96, 82), dark=(34, 40, 34), light=(140, 170, 130), chunky=2)
tex['wood_dark'] = paint_wood(base=(78, 50, 32), seed=73, planks=3, axis='v', dark=(34, 20, 14), light=(132, 90, 56))
tex['terracotta'] = paint_terracotta()
tex['tablecloth'] = paint_tablecloth()
tex['lace'] = paint_lace()
tex['rug'] = paint_rug()
tex['pinstripe'] = paint_pinstripe()
tex['waistcoat'] = paint_waistcoat()
tex['shirt'] = paint_shirt()
tex['tie'] = paint_tie()
tex['satin'] = paint_satin()
tex['goldtrim'] = paint_goldtrim()
tex['hair_M'] = paint_hair(base=(78, 42, 24), mid=(128, 70, 34), hi=(196, 120, 56), dark=(36, 18, 12), seed=81)
tex['frosting'] = paint_frosting()
tex['cake_side'] = paint_cake_side()
tex['plate'] = paint_plate()
tex['strawberry'] = paint_strawberry()
tex['window'] = paint_window()
tex['sky'] = paint_sky()
tex['sign'] = paint_sign_villa()
tex['label'] = paint_label()
tex['bottle'] = paint_bottle()
tex['card'] = paint_placecard()
tex['leaves'] = paint_leaves()
tex['flowers_red'] = paint_flowers()
tex['flowers_pink'] = paint_flowers(seed=52, petal=(240, 92, 150), petal2=(255, 150, 180), center=(255, 224, 120))
tex['wisteria'] = paint_wisteria()
tex['bulb'] = paint_bulb()
tex['flame'] = paint_flame()
print('painted all in', round(time.time() - t0, 1), 's')

# contact sheets
names = list(tex)
tile = 192
cols = 6
rows = (len(names) + cols - 1) // cols
sheet = np.zeros((rows * (tile + 22), cols * tile, 3), np.uint8)
for i, n in enumerate(names):
    im = tex[n].convert('RGBA') if isinstance(tex[n], Image.Image) else Image.fromarray(tex[n])
    a = np.asarray(im.resize((tile, tile), Image.LANCZOS)).astype(np.float32)
    rgb = a[..., :3]
    if a.shape[2] == 4:
        bg = np.zeros_like(rgb); bg[..., 1] = 60; bg[..., 2] = 110
        rgb = rgb * (a[..., 3:4] / 255) + bg * (1 - a[..., 3:4] / 255)
    r0, c0 = (i // cols) * (tile + 22), (i % cols) * tile
    sheet[r0 + 22:r0 + 22 + tile, c0:c0 + tile] = rgb.astype(np.uint8)
    cv2.putText(sheet, n, (c0 + 4, r0 + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
Image.fromarray(sheet).save(out / 'sheets.jpg', quality=92)
print('sheet saved', sheet.shape)
