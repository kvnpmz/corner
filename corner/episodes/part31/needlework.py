"""Part 26's NO PLANS TODAY shirts, fitted to the seated pair."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import art
from ensemble import formal, men, suit


def fit(k, man):
    man.design.update(crown=None, tie=None, ring=False)
    band, cuff = ('262231', '20202c') if k == 'M' else ('f3ecde', 'f8eee2')
    man.design['band'] = dict(man.design['band'], colour=band)
    man.design['cuffs'] = suit.cuffs(cuff)
    if k == 'M':
        # Marv keeps his Part 31 trousers. Only his shirt uses the Part 26 weave.
        man.bind = dict(man.bind, cloth='shirtWeave')


def upload(scope):
    scope.map('shirtWeave', suit.weave(formal.DUTY, art.Painter(men.SEED['M'])))
    font = ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf', 118)
    for k in 'MG':
        bg, fg = ('1e1d29', 'fff4dc') if k == 'M' else ('fffbf0', '2c2230')
        image = Image.new('RGB', (768, 384), '#' + bg)
        ImageDraw.Draw(image).multiline_text(
            (384, 191), 'NO PLANS\nTODAY', font=font, anchor='mm',
            align='center', spacing=14, fill='#' + fg)
        scope.plain('jersey' + k, np.asarray(image))


def clothes(k, pose, mesh):
    pack = mesh.pack()
    front = pack.pop(k + 'front')
    local = (front[:, :3] - pose['S']) @ pose['C']
    # Fit the two lines between the sleeve creases and above the bottom of the push in.
    front[:, 6:8] = local[:, :2] / [.230, .115] + [.5, 1.05]
    # Keep the print on the front when a sleeve crosses the chest.
    front[:, 8] = np.where(front[:, 11] < 17.2, local[:, 2] - .074, -.08)
    front[:, 9] = local[:, 1]
    front[:, 11] = -23
    pack['jersey' + k] = front
    return pack
