import sys
from PIL import Image
im = Image.open('/workspace/test/amber_atelier/analysis/marv_base.png')
crop = im.crop((640, 330, 1024, 720)).resize((768, 780))
crop.save('/workspace/test/amber_atelier/analysis/marv_base_crop.png')
r = Image.open('/workspace/test/amber_atelier/analysis/M_uvgl.png').crop((640, 330, 1024, 720)).resize((768, 780))
r.save('/workspace/test/amber_atelier/analysis/M_uvgl_crop.png')
