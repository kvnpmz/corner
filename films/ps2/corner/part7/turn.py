from wardrobe import *

S = Screen(240, 360, 4)
out = Image.new("RGB", (8 * 240, 2 * 360))
for j, w in enumerate("MG"):
    actor = Actor(w)
    for i, (az, alt) in enumerate([(0, 0), (40, 0), (90, 0), (180, 0), (270, 0), (315, 0), (0, 29), (0, -18)]):
        b = Batch()
        H = A([0.0, 1.0, 0])
        actor.head(
            b, H + [0, 0.027, 0], rot(14 if i == 6 else 0), 0.6 if i == 1 else 0, 0.79 if i in (1, 5) else 0
        )
        torso(b, actor, H, rot(), w == "M")
        shadow.cast(b, H)
        S.start()
        camera(H + rot(-alt, az) @ [0, 0.04, 0.795], H + [0, 0.046, 0], 33, 2 / 3)
        b.draw()
        out.paste(S.read(), (240 * i, 360 * j))
        b.release()
out.save("out/part7/comparisons/" + sys.argv[1] + ".jpg", quality=97)

# Comparable head angles for the three seated reference moments.
out = Image.new("RGB", (720, 360))
actor = Actor("M")
for i, (pitch, yaw, roll) in enumerate([(-12, 41, 8), (-3, 52, 2), (-13, 47, 13)]):
    b = Batch()
    actor.head(
        b,
        H + [0, 0.027, 0],
        rot(pitch, yaw, roll),
        [0.22, 0.26, 0.05][i],
        0.04,
        0.98 if i == 2 else 0.11,
        0.16,
        (12, 3),
    )
    torso(b, actor, H, rot(), True)
    shadow.cast(b, H)
    S.start()
    camera(H + [0, 0.066, 0.76], H + [0, 0.061, 0], 32, 2 / 3)
    b.draw()
    out.paste(S.read(), (240 * i, 0))
    b.release()
out.save("out/part7/comparisons/angles-" + sys.argv[1] + ".jpg", quality=97)
