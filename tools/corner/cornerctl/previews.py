"""Preview sidecars and sparse rehearsals. Run inside the selected episode job."""
import io
import json
import sys

from . import movie, motion
from .util import sha256_file


def sidecars(path, first, end, shots):
    """Produce adjacent files in the staged movie's directory, labelled in edit frames."""
    frames = sorted({first + round((end-first-1)*i/11) for i in range(12)})
    sheet = movie.extract_png(path, movie.sheet_filter(frames, offset=first))
    rows = motion.scan(path, shots, first, end)
    report = dict(sha256=sha256_file(path), first=first, end=end, selected=frames, motion=rows)
    return sheet, json.dumps(report, indent=2).encode() + b'\n'


def rehearse(spec):
    """Use the compiled player and stage, without mixing or encoding a movie."""
    import directed
    import play
    import subtitles
    from PIL import Image, ImageDraw, ImageFont

    play.data()
    frames = [int(f) for f in spec.split(',')]
    if not 1 <= len(frames) <= 12 or not all(0 <= f < play.N for f in frames):
        raise ValueError(f'choose 1–12 frames in 0..{play.N-1}')
    play.setup(360, 0)
    track = subtitles.load(directed.HERE)
    cols = min(4, len(frames))
    sheet = Image.new('RGB', (cols*360, 666*((len(frames)+cols-1)//cols)), '#171a20')
    labels = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=17)
    for i, frame in enumerate(frames):
        image = track.burn(play.render(frame), frame)
        x, y = (i%cols)*360, (i//cols)*666
        sheet.paste(image, (x, y))
        labels.text((x+5, y+643), f"{frame}   {play.cut[frame]['id']}", fill='white', font=font)
    directed.load()
    folder = directed.local(directed.HERE/'work/detail')
    folder.mkdir(parents=True, exist_ok=True)
    name = f'rehearse-{spec}.png'
    data = io.BytesIO()
    sheet.save(data, format='PNG')
    directed.publish(folder, {name: data.getvalue()})
    print('PASS rehearsal', folder/name)


if __name__ == '__main__':
    rehearse(sys.argv[1])
