from pathlib import Path
import zipfile
p=Path('README.md');s=Path('../README.md').read_text().replace('# Cedar Pass','# Cedar Pass • 7,500-triangle character').replace('Cedar_Pass.mp4','Cedar_Pass_7500.mp4')
s=s.replace('## Reproduce the shot','''## Character budget

The renderer draws 7,500 non-degenerate character triangles per frame, down from 15,484 submitted triangles. The head and neck use 3,468. The remaining 4,032 include eyes, hat, clothes, arms and hands. The mug, props and snow are separate.

- Run `/workspace/venv/bin/python audit.py` to check all 150 frames.
- Run `/workspace/venv/bin/python export_glb.py 0` to write a static, textured GLB of the waist-up character in frame 0, with no mug. Choose any frame from 0 through 149. The GLB uses standard materials. The animation, lighting and grading are in the Python renderer.
- The offline simplifier evaluates collapses in three poses, locks UV seams and weights the eyes and lips. Small round details use fewer sides and the mesh builder omits zero-area triangles at sphere poles and tube ends.

## Reproduce the shot''')
s=s.replace('Procedural diffuse maps, UV-space beard and brow painting, handmade graphic motifs','Procedural diffuse maps, baked facial paint and graphic motifs').replace('skin.png','face.png').replace('Running it from the project container inside the source folder rebuilds the head and diffuse inputs.', 'To rebuild from the original workspace assets, run `prepare.py` and then `simplify.py` from the source directory with the project Python interpreter. The high-resolution intermediate is only used offline.')
p.write_text(s)
with zipfile.ZipFile('Cedar_Pass_7500_source.zip','w',zipfile.ZIP_DEFLATED) as z:
 for pattern in ['README.md','requirements.txt','run','prepare.py','simplify.py','audit.py','export_glb.py','src/*.py','src/*.glsl','data/*']:
  for file in sorted(Path('.').glob(pattern)):
   if file.name not in ['head_input.npz','skin.png']:z.write(file,'Cedar_Pass_7500/'+str(file))
with zipfile.ZipFile('Cedar_Pass_7500_source.zip') as z:
 assert z.testzip() is None
 z.extractall('proofs/test')
