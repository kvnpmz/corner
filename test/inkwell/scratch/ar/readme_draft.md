## 6. Follow-up: the same shot with the afterrain man at 7,500 triangles

**Output:** `out/inkwell_afterrain.mp4`. Same kitchen, light, camera, timing and performance;
only the man changed. The first clip, `out/inkwell.mp4`, is untouched. Stills and comparisons
are in `study/afterrain/`.

### The man (7,465 triangles)

| part | triangles |
|---|---|
| head with hair and ears | 3,109 |
| hands | 662 |
| eyes | 239 |
| shirt-jacket | 2,701 |
| turtleneck | 336 |
| trousers and feet (under the table) | 418 |
| **total** | **7,465** |

The first man was about the same size (7,652) but spent it badly for this shot: 4,120 on
the sweater and 1,060 on the eyes, leaving about 1,000 for the head. This one puts three
times as many into the head.

- Same MakeHuman rig and performance. The head is reshaped toward the afterrain portrait
  (larger, wider-set eyes, slimmer jaw, lower forehead) so the painted features land on
  matching forms.
- Clothes: MakeHuman's open-collar shirt (`male_casualsuit03`), repainted as afterrain's
  rust jacket, and a new turtleneck tube bound to the neck that also fills the shirt's V.
- Hair: a fuller, lumpy shell, thicker at the crown and over the ears, with clumps stretched
  front to back so the decimated silhouette breaks into chunky locks.
- Display meshes are Blender quadric decimations of the detailed meshes, one budget per part,
  weighted to keep the eyes, mouth and face. Each display vertex is bound to the detailed mesh
  by barycentric coordinates, so it follows the rig, and the UV layouts match, so the lighting
  baked on the detailed meshes still drops straight onto the display meshes.

### The art

Everything comes from afterrain's `oil.png` sheet (read in place, not copied or changed).

- **Face.** The portrait is fitted to the head with a thin-plate spline through 50 landmark
  pairs (eye corners and lids, brows, nose, mouth, chin, face outline, ears, hairline) and
  projected from the front onto every front-facing texel of the face and hair. Half of its
  broad shading is taken out so the bake can relight it, and its ochre is pulled toward skin
  the way afterrain did. Where the head turns away from the painting's view, the paint fades
  into the painting's own local colour (blurred outward across the UV islands), stubble and hair.
- **Hair.** The wavy locks painting is wrapped over the mass from the crown, mirrored so it
  never seams, and toned to the portrait's hair.
- **Jacket.** The plain rust cloth is wrapped triplanar. The pockets, flaps, buttons, badge and
  placket are cut from the jacket painting and placed at life size (13 cm pockets) on the front
  panels. The collar is brown corduroy and every edge gets a seam and stitches.
- **Turtleneck and eyes.** Navy rib, and painted amber-brown irises.

`src/ar_character.py`, `src/ar_decimate.py`, `src/ar_anim.py`, `src/ar_landmarks.py`,
`src/ar_paint.py`. The bake, painter pass, render and finish are the same scripts as before,
pointed at a separate build tree with `INKWELL_BUILD=build/ar`.

### Findings

(to fill in)

### Reproduce

```
cd /workspace/test/inkwell/src
python ar_character.py rest                  # detailed parts, weights, painting fields
../src/bl ar_decimate.py                     # display meshes (Blender)
python ar_character.py bind                  # display -> detailed bindings
python ar_anim.py                            # poses, performance, camera
python ar_paint.py                           # skin, jacket, knit, eyes
cd ..
INKWELL_BUILD=build/ar src/bl src/scene.py -- bake
INKWELL_BUILD=build/ar python src/make_paint.py
INKWELL_BUILD=build/ar INKWELL_FRAMES=out/ar/frames src/bl src/scene.py -- render 0 150
python src/finish_film.py out/ar/frames out/inkwell_afterrain.mp4
python study/afterrain/make_sheets.py
```
