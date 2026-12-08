
import hashlib, glob, sys
files = sorted(glob.glob(sys.argv[1] + "/frame-*.png"))
h = {}
for f in files:
    h[f.split("/")[-1]] = hashlib.sha256(open(f,"rb").read()).hexdigest()[:16]
uniq = {}
for k,v in h.items(): uniq.setdefault(v, []).append(k)
print("frames:", len(files), "distinct pixel payloads:", len(uniq))
for v,ks in uniq.items(): print(" ", v, len(ks), ks[:4], "..." if len(ks)>4 else "")
