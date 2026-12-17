import sys
import bpy
import numpy as np
for f in sys.argv[sys.argv.index("--") + 1:]:
    im = bpy.data.images.load(f, check_existing=False)
    w, h = im.size
    px = np.array(im.pixels[:]).reshape(h, w, im.channels)
    row = px[h // 2, ::max(1, w // 8), 0]
    print("BLREAD", f.split("/")[-1], im.size, im.channels, "colorspace", im.colorspace_settings.name, "is_float", im.is_float,
          "mid-row R", row.round(3), "mean", px[..., :3].mean().round(4), flush=True)
