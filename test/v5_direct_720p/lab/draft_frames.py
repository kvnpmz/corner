"""One digest over every RGB frame of the 360-wide draft render, to show a change left the draft alone.

    sh part15/run PATH/draft_frames.py      prints the digest for the tree it runs in
"""
import hashlib

import table_render as table

table.verify()
total = hashlib.sha256()
count = 0


def hashed(render, out, w, first, end, mix):
    global count
    for f in range(first, end):
        im = render(f)
        assert im.size == (w, w * 16 // 9)
        total.update(im.tobytes())
        count += 1


scope, lows, workers = table.render_movie("unused.mp4", 360, 0, encoder=hashed, packed_rgb=True)
print("DRAFT", count, scope.w, scope.h, scope.samples, total.hexdigest(), hashlib.sha256(bytes(lows)).hexdigest()[:16])
