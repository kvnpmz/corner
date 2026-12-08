import sys
sys.path.insert(0, 'kit')
src = open('scratch/p82.py').read()
src = src.replace("""    print('err %.3f th %d sh %d | hip %.3f crown %.3f (over hip %.3f) ankle_fwd %.3f knee_fwd %.3f flat %.3f' % r)""",
"""    e, th, sh, hy, cr, af, kf, fl = r
    print('err %.3f th %d sh %d | hip %.3f crown %.3f (over hip %.3f) ankle_fwd %.3f knee_fwd %.3f flat %.3f' % (e, th, sh, hy, cr, cr - hy, af, kf, fl))""")
open('scratch/p82b.py', 'w').write(src)
print('ok')
