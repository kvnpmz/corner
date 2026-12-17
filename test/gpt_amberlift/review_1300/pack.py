"""Make a separate runtime bundle from the verified live optimization, leaving both inputs alone."""
import os,hashlib,zipfile
from pathlib import Path
src=Path(os.environ['OPT'])
target=Path('Cedar_Pass_7500_optimized_verified.zip')
r='Cedar_Pass_7500_optimized/'
files=[*sorted((src/'src').glob('*.py')),*sorted((src/'src').glob('*.glsl')),*sorted(p for p in (src/'data').iterdir() if p.is_file() and p.name not in ('head_input.npz','skin.png'))]
files += [src/f for f in ['audit.py','prepare.py','simplify.py','export_glb.py','run','README.md','requirements.txt']]
notes="""# Cedar Pass optimized source

This is the five second Cedar Pass scene from low7500_opt with its live renderer and precomputed assets. It includes the optimized fast.py module. The original project and its archives are unchanged.

Run sh run from the unpacked folder in the project container. The result is Cedar_Pass_7500.mp4 at 720 by 1280 and 30 frames per second. On the verified host the SHA256 of the video was b3e92e2aa782a49afd2cd871d7818e35430b78a05c8aa2069e71d674e1b81e8e. The exact encoded bytes may depend on the system libraries and graphics drivers.

Use /workspace/venv/bin/python audit.py to check the character triangle count across the entire shot.

The character and lighting are specific to this diner scene. The separate crowd timing harness is part of the workstation review. See README.md for the original asset credits and regeneration steps.
"""
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
    for p in files:
        if (Path('fast')/p.relative_to(src)).exists():
            assert (Path('fast')/p.relative_to(src)).read_bytes()==p.read_bytes()
        z.write(p,r+str(p.relative_to(src)))
    z.writestr(r+'VERIFICATION.md',notes)
    z.writestr(r+'SHA256SUMS', ''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(src))+'\n' for p in files))
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None and r+'src/fast.py' in z.namelist()
    z.extractall('ziptest')
    for p in files:
        assert (Path('ziptest')/r/p.relative_to(src)).read_bytes()==p.read_bytes()
print(target.name, target.stat().st_size, len(files),'verified inputs')
