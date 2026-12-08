
import re
p='kit/seat_margin.py'
s=open(p).read()
s=s.replace('    hy = FLOOR_PAN + base','    hy = base')
s=s.replace('"    [seat] hips 0.270 above the soles -> hip_y %.3f; soles %.3f" % (hy, probe[:, 1].min())',
            '"    [seat] hips over the soles -> hip_y %.3f (soles -> %.3f, pan %.2f)" % (hy, probe[:, 1].min(), FLOOR_PAN)')
open(p,'w').write(s)
