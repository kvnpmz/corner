p = 'kit/animate.py'
s = open(p).read()
i = s.index('def sit_key(')
j = s.index('def seated_world(')
new = '''def sit_key(breath=0.0, head_turn=0.0, hands=0.0):
    """seated, the era's low car, and the era's seat: the thigh LEVEL off the hips, the shin
    hanging DOWN to the feet on the floor pan, the tread flat.  The numbers are 1990s-video-game
    seat constants (SIT), not a solved two-bone chain, because this cast's own knee is not a
    human knee (measured: scan of the rig, scratch/p104.py - +shin swings the shin UP-FORWARD
    from the thigh's line and -shin DOWN-BACKWARD, so a thigh at 90 and a shin at -90 hang the
    leg exactly as a seated man's).  The hips are the scene's (0.27 over the floor pan: the
    seated body is lifted rigidly by seated_world)."""
    th = SIT["thigh"]
    sh = SIT["shin"]
    ft = SIT["foot"]
    key = {
        "hips": (SIT["lean"], 0.0, 0.0),
        "spine": (2.0 + breath, 0.0, 0.0),
        "chest": (SIT["torso"] + breath, 0.0, 0.0),
        "neck": (-2.0, head_turn * 0.5, 0.0),
        "head": (-SIT["torso"] * 0.8, head_turn, 0.0),
        "hips_y": 0.0,
        "footL": (0.0, 0.0, 0.0, "flat"), "footR": (0.0, 0.0, 0.0, "flat"),
        "armL": -40.0 - 45.0 * hands, "armR": -40.0 - 45.0 * hands,
        "bend": 55.0 + 30.0 * hands,
        "shoulderL": 4.0, "shoulderR": 4.0,
    }
    b = bones_of(key)
    for side in ("L", "R"):
        b["thigh." + side] = (th, 0.0, 0.0)               # 90: level off the hips
        b["shin." + side] = (sh, 0.0, 0.0)                # -90: hangs straight down from the knee
        b["foot." + side] = (ft, 0.0, 0.0)                # measured: the sole flat on the pan
    del b["__hip_y"]                                      # the seat is seated_world's
    return b


'''
s = s[:i] + new + s[j:]
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok')
