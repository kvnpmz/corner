"""The 300 frames of whichever copy this runs in, as they reach the encoder, kept in frames.rgb.

Usage, through lab/run COPY NAME ../lab/frames.py @

The copy's own render_movie draws them, so each copy's defaults apply: V4 lights at 1080 x 1920,
V5 at 720 x 1280 with the light shader run per sample, V6 at 720 x 1280 with it run per pixel.
The encoder is replaced by a writer of the raw RGB frames and nothing else changes.
"""
import hashlib
import json
import sys
from pathlib import Path

import table_render as t
from storage import output

name = sys.argv[1]
assert name.isidentifier()
dest = output(t.OUT / "verification" / Path.cwd().name / name)
dest.mkdir(parents=True)
before = t.sources()
t.verify()
digests = []


def dump(render, out, w, first, end, mix):
    with open(out, "wb") as handle:
        for f in range(first, end):
            image = render(f)
            assert image.size == (w, w * 16 // 9)
            data = image.tobytes()
            digests.append(hashlib.sha256(data).hexdigest())
            handle.write(data)


s, mins, w = t.render_movie(dest / "frames.rgb", 720, 4, count=300, encoder=dump, packed_rgb=True)
assert len(digests) == len(mins) == 300 and s.ctx.error == "GL_NO_ERROR" and t.sources() == before
record = dict(copy=Path.cwd().name, internal=[s.w, s.h], msaa=s.samples, once_per_pixel=getattr(s, "once", False),
              frames=digests, bytes=(dest / "frames.rgb").stat().st_size)
(dest / "frames.json").write_text(json.dumps(record))
print({k: v for k, v in record.items() if k != "frames"}, dest / "frames.rgb")
