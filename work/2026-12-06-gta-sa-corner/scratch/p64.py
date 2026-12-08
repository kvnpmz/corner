p = 'kit/animate.py'
s = open(p).read()
old = s[s.index('def sit_key('):s.index('def seated_world(')]
new = '''def sit_key(breath=0.0, head_turn=0.0, hands=0.0):
    """seated, the era's low car: the thigh comes FORWARD and LEVEL off the hips (pitch +thigh,
    knee 0.43 m ahead of the hip joint and just under it), the shin hangs down-forward to the
    feet on the floor pan (flare +SIT['shin'], which swings the ankle forward of the knee - a
    knee is a hinge that folds backward), and the foot is the shin's angle undone so the sole
    lies flat.  The hands go to the wheel with `hands` 1.  The hips are the scene's (C1: 0.27 over
    the floor pan, seated_world's lift)."""
    th = SIT["thigh"]
    sh = SIT["shin"]
    key = {
        "hips": (SIT["lean"], 0.0, 0.0),
        "spine": (2.0 + breath, 0.0, 0.0),
        "chest": (SIT["torso"] + breath, 0.0, 0.0),
        "neck": (-2.0, head_turn * 0.5, 0.0),
        "head": (-6.0 - SIT["torso"] + 2.0, head_turn, 0.0),
        "hips_y": 0.0,
        "footL": (0.0, 0.0, 0.0, "flat"), "footR": (0.0, 0.0, 0.0, "flat"),
        "armL": -40.0 - 45.0 * hands, "armR": -40.0 - 45.0 * hands,
        "bend": 55.0 + 30.0 * hands,
        "shoulderL": 4.0, "shoulderR": 4.0,
    }
    b = bones_of(key)
    for side in ("L", "R"):
        b["thigh." + side] = (th, 0.0, 0.0)
        b["shin." + side] = (sh, 0.0, 0.0)                 # + flares the shin forward: the knee
        b["foot." + side] = (-(th + sh), 0.0, 0.0)         # folds back, the sole stays flat
    del b["__hip_y"]                                      # the seat is seated_world's
    return b


'''
s = s.replace(old, new)
s = s.replace('SIT = dict(hip_y=0.92, thigh=100.0, knee=30.0, torso=8.0)  # relative to the body as it stands:\n'
              '# the hip joint 0.27 over a 0.24 pan (plan-hero-coupe §4.1), the sole on the floor pan at 0.69.\n'
              '# Measured (scratch/sitgeom.py): with the sole put on the pan the hip lands 0.27-0.28 and the\n'
              '# crown 1.76 at thigh 100 / knee 30 (knee 0.22 above the pan, 0.42 ahead); 84/88 - the clip\'s old\n'
              '# pair, read as IK bends - was +84/+88 on top of the hips\' own rotation and folded the legs\n'
              '# under the seat.',
              'SIT = dict(hip_y=0.92, thigh=98.0, shin=40.0, torsion=6.0, lean=2.0, torso=8.0)')
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok', 'shin=40.0' in s)
