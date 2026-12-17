from play import *
from encode import encode

from storage import output

out = output(sys.argv[1])
w = int(sys.argv[2])
aa = int(sys.argv[3])
a, z = map(int, sys.argv[4:]) if len(sys.argv) > 4 else (0, N)
assert 0 <= a < z <= N
setup(w, aa)
data()
encode(render, out, w, a, z, "audio/part11/mix.wav")
if a == 0 and z == N:
    log()
