"""Shadow-run a copy of kit/car_audit.py against patched/unpatched glbmesh, parse the
printed PASS/FAIL table. Nothing in the repo is touched.

  python3 harness.py ROOT WHICH GLB   ->  prints JSON {check: pass_bool}, plus detail
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT, WHICH, GLB = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))

sandbox = tempfile.mkdtemp(prefix="shadow_")
shutil.copytree(os.path.join(ROOT, "kit"), os.path.join(sandbox, "kit"))
os.makedirs(os.path.join(sandbox, "media"), exist_ok=True)

if WHICH in ("gm", "both"):
    shutil.copy(os.path.join(HERE, "glbmesh_patched.py"), os.path.join(sandbox, "kit", "glbmesh.py"))
if WHICH in ("ca", "both"):
    src = "car_audit_patched.py" if WHICH == "both" else "car_audit_ca_only.py"
    shutil.copy(os.path.join(HERE, src), os.path.join(sandbox, "kit", "car_audit.py"))

env = dict(os.environ)
env["PYTHONPATH"] = os.path.join(sandbox, "kit")
res = subprocess.run([sys.executable, os.path.join(sandbox, "kit", "car_audit.py"), GLB],
                     capture_output=True, text=True, env=env, cwd=sandbox)

out = res.stdout
checks = {}
for m in re.finditer(r"^(PASS|FAIL)\s+(\S+)\s*$", out, re.M):
    checks[m.group(2)] = (m.group(1) == "PASS")

islands = {}
for line in out.splitlines():
    p = line.split()
    if len(p) == 7 and p[0].startswith("car_"):
        try:
            int(p[2]); int(p[3])
        except ValueError:
            continue
        islands[p[0]] = dict(tris=int(p[2]), edges=int(p[3]), open=int(p[4]),
                             nonmanifold=int(p[5]), islands=int(p[6]))

contact = {}
for m in re.finditer(r"^\s{2}(\S+)\s+([\d.]+) m from (\S+)(\s+<-- FLOATING)?\s*$", out, re.M):
    contact[m.group(1)] = dict(dist=float(m.group(2)), near=m.group(3),
                               floating=bool(m.group(4)))

ends = {}
for m in re.finditer(r"nose parts beyond body: (\[.*?\])+\s+tail parts beyond body: (\[.*?\])", out):
    ends["nose"] = m.group(1)
    ends["tail"] = m.group(2)

json.dump(dict(checks=checks, islands=islands, contact=contact, ends=ends,
               stderr=res.stderr[-400:] if res.stderr else ""),
          open(os.path.join(HERE, "res_%s.json" % WHICH), "w"), indent=1, sort_keys=True)

print("=== %s -> %d/%d pass" % (WHICH, sum(checks.values()), len(checks)))
for k in sorted(checks):
    print("  %-34s %s" % (k, "PASS" if checks[k] else "FAIL"))
shutil.rmtree(sandbox, ignore_errors=True)
