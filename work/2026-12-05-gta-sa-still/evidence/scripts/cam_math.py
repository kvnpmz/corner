import math

def project(p, cam, yaw_deg, pitch_down_deg, fov_v, W=800, H=600):
    yaw = math.radians(yaw_deg)
    pch = math.radians(pitch_down_deg)
    fwd = (-math.sin(yaw) * math.cos(pch), -math.sin(pch), -math.cos(yaw) * math.cos(pch))
    right = (math.cos(yaw), 0.0, -math.sin(yaw))
    up = (right[1] * fwd[2] - right[2] * fwd[1],
          right[2] * fwd[0] - right[0] * fwd[2],
          right[0] * fwd[1] - right[1] * fwd[0])
    d = (p[0] - cam[0], p[1] - cam[1], p[2] - cam[2])
    xc = d[0] * right[0] + d[1] * right[1] + d[2] * right[2]
    yc = d[0] * up[0] + d[1] * up[1] + d[2] * up[2]
    zc = d[0] * fwd[0] + d[1] * fwd[1] + d[2] * fwd[2]
    if zc <= 0:
        return None
    th = math.tan(math.radians(fov_v / 2))
    tw = th * W / H
    return (0.5 + (xc / zc) / (2 * tw), 0.5 - (yc / zc) / (2 * th))

def trial(h, d, fov, pitch, lat=0.0, head_y=1.80, char_off=(0.0, 0.0)):
    cam = (lat, h, d)
    head = (char_off[0], head_y, char_off[1])
    foot = (char_off[0], 0.0, char_off[1])
    ph = project(head, cam, 0, pitch, fov)
    pf = project(foot, cam, 0, pitch, fov)
    if ph is None or pf is None:
        return None
    return ph, pf, pf[1] - ph[1]

rows = []
for fov in (65, 68, 70, 72, 75):
    for h in (1.65, 1.75, 1.85):
        for d in (2.6, 2.9, 3.2):
            for pitch in (-6, -4, -2, 0, 2, 4, 6, 8, 10):
                r = trial(h, d, fov, pitch)
                if not r:
                    continue
                ph, pf, fh = r
                horizon = 0.5 - math.tan(math.radians(pitch)) / (2 * math.tan(math.radians(fov / 2)))
                if 0.30 <= fh <= 0.45 and pf[1] < 1.0 and 0.52 <= horizon <= 0.58:
                    rows.append((fov, h, d, pitch, ph[1], pf[1], fh, horizon))

for r in rows:
    print("fov%d h%.2f d%.1f pitch%+d: head_row %.3f feet_row %.3f F %.3f horizon %.3f" % r)
print(len(rows), "combinations")
