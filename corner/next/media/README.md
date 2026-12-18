# The Corner · Part 17 · Pink coupe

Use **`coupe.py`** with the live `engine/model.py` and `engine/look.py`. The car, brown cabin, painted maps and both seated men are baked here. Running the car needs no previous episode on the import path. [Watch the 11-second motion check](checks/motion.mp4) or inspect the [exterior](checks/exterior_4views.png), [headlight close-ups](checks/headlights_4views.png), [doors and boot](checks/controls_4views.png), [wheel motion](checks/wheels_4views.png), [cabin](checks/cabin_4views.png) and [seating](checks/seating_4views.png).

## Place it

The root sits at ground level at the centre of the closed car's footprint. **+Z points through the nose, +X is car left, +Y is up.** Every tyre touches y = 0. Front and rear axle stations are +1.170 and −1.255 m, giving a 2.425 m wheelbase. Allow 4.00 m across both open doors and 2.11 m to the tip of the raised liftback at the tested limits.

| Dimension in metres | Old wedge | Part 17 | Change |
|---|---:|---:|---:|
| Length | 4.650 | 4.650 | 0.000 |
| Overall width including mirrors | 1.940 reference | 2.300 | +0.360 |
| Height | 1.220 | 1.423 | +0.203 |

The new fixed body measures **2.162 m** across without mirrors, 0.222 m wider than the supplied old width. The old width's mirror convention is unspecified. Recheck curb gaps, roof lines and camera clearances before reusing wedge blocking.

The input was `car/decimation_tests/no_spoiler/white_mesh_no_spoiler_2500_vertices.glb`, a single welded component with 2,500 vertices and 5,276 triangles. I matched length to retain longitudinal staging. Subtract source origin (−0.0192311704, −0.3199670017, −0.0184766799), map (x, y, z) to (−z, y, x) and multiply every axis by **2.37360797074611 m per source unit**. [rig.json](rig.json) records the full precision transform, input hash, joints, material IDs and triangle counts.

## Draw it

Run Python from `/workspace/corner` with `PYTHONPATH=engine:next/media:.` and `/workspace/venv/bin/python -B`.

```python
import coupe
import look

scope = look.Look(720, samples=4, once=True, episode=coupe.shader(), samplers=coupe.SAMPLERS)
coupe.upload(scope)
camera = ((0, 1.72, 3.2), (0, 1.01, 0), 63)
pose = coupe.Controls(door_left=18, front_steer=8)
rgb = coupe.through_glass(scope, camera, pose, transmission=0.85)
```

- `coupe.make(pose)` returns an unoccupied `model.Mesh`. `coupe.draw(mesh, pose)` appends under the current `mesh.at` transform. Use `.pack()` for the normal engine map batches.
- `scope.render(coupe.layers(pose), camera)` gives the single-pass painted dark glass look with Gus and Marv inside. Use `cast=""`, `"G"` or `"M"` to select occupants. `pos` and `rot` move every layer together. `cabin=False` drops all cabin geometry, `exterior=False` isolates the cabin, and `omit=("headliner", "card_L")` removes named parts for cutaways. Specify `cast=""` separately for empty layers.
- `glass=False` removes the panes and retains their gaskets. `through_glass` uses two live Look passes for dialogue. Pass the same set layers in `scene` and uniforms in `common`. The second pass mixes the first lit view with the painted reflections on the nearest pane. This is a single layer of transmission, so it does not accumulate tint through multiple panes.
- To integrate with an existing episode shader, include `coupe.glsl` and route IDs 40–59 to `coupePaint(id,c,n,v)`. The packaged hook includes the men's face and suit functions in `actors.glsl`. Reserve the `key` and `coupeView` samplers. The review promenade is enabled only by `shader(studio=True)`.

| Controls field | Units and tested use |
|---|---|
| `wheel_spin` | Degrees about local X on all four wheels. Positive rolls forward. |
| `travel` | Optional signed distance in metres added to spin using 0.367 m front and 0.378 m rear radii. Supply the root translation separately. |
| `front_steer` | −24° to +24°. Positive turns toward +X. The front knuckles yaw before the wheels spin in their local frames. Brake calipers follow steering only. The cabin wheel turns at 3× for screen readability. |
| `door_left`, `door_right` | 0–62° independently. Positive opens outward. The door skin, mirror, glazing and card share each hinge. |
| `boot_angle` | 0–48° about X at the roof hinge. Zero leaves the liftback shut. |

The controls accept degrees without clamping. Use the tested ranges for shots. The seated figures are fixed poses in the available Part 16 wardrobe. Gus sits at x = +0.370 m with both hands at the rim and Marv at −0.370 m. The wheel slides through Gus's stationary grip as it steers. For acted takes, replace the cast layers or use `seat_cast.pose` with the character sources at build time.

## Geometry and paint

`shell.py` clips the original triangles and interpolates the original normals at the seams. The door and liftback openings are real. Side and rear glass travel with their panels. The fused wheels and softened spokes were cut out, the wells lined, and separate tyres, split spokes, discs, hubs and calipers fitted around the measured axles. A small contact correction on the bottom of each 32-sided tyre keeps it grounded between angular samples. The original no-wing deck, fastback crown, haunches, recesses and body asymmetry remain. Of the original positions, 1,163 survive in the posed exterior within 2 micrometres. The 2,500 count describes the input. After cutting, retriangulation and detailing, the exterior has 19,451 triangles, the cabin 14,568 and the two optional figures 15,052 together.

The round front lamps sit in openings cut into the fenders. Each mount moved 90 mm back and 40 mm down to (±0.671, 0.699, 1.936) m. The short pink lip curves into the existing panel at the outer edge. The rolled chrome bezels and 219 mm domed, fluted lenses lean back 38° to follow the nose. The front edge of the glass reaches z = 2.024 m. The hood ducts and door returns use the body pink. Only the recessed faces inside each rear intake use the dark cavity material. The window gaskets and mirror trim remain dark.

The mirrors, hood ducts, fascia corners and rear glass/deck crease retain soft or uneven contours from decimation. A slight pinch remains near the old wing cap. Use the separate lamp shapes, grille, wheels and interior for close inserts. The car is a collection of render surfaces with shared shut lines and overlapping upholstery. It is suitable for shots, with no collision solid or suspension simulation.

The Part 15 `../archive/corner/experiments/car/gt3.py` and `look.glsl` study informed the material families, sky reflections, warm highlights and cooler fill. IDs are offset by 20 to leave room for cast tags. Paint ID 40 carries **RGB (0.960, 0.571, 0.582)** before lighting and the finish pass. The glass, trim, rubber, rims, lamps, chrome and underbody have distinct classes. `cabin.py` adapts the Part 8 `part8/coupe.py` seating arrangement with brown stitched cushions, pads, headrests, fitted cards, dashboard, wheel, headliner, shelf and carpeted load well. The rear plate keeps Part 8's NO PLNS registration.

## Files and verification

- `exterior.npz`, `cabin.npz` and `cast.npz` hold pivot-local float32 triangle corners keyed by `part__map`. Each row carries position (3), normal (3), UV (2), colour or paint data (3), tag (1). `maps.npz` contains 22 upload-ready RGB maps.
- [pink_coupe.glb](pink_coupe.glb) is the unoccupied car and cabin for interchange. The nodes carry pivots, with glass and cards parented to their panels. Vertex tints and the plate travel with it. Use the Python asset for the cast, motion controls, ground correction and exact shader look.
- [checks/validation.json](checks/validation.json) reports load, fit, movement and decode results plus file hashes. [checks/renders.json](checks/renders.json) records all 24 cameras and their options. Sheets use centre crops of 720 × 1280 frames from the live 4× MSAA light, contact and finish passes. The 330-frame motion check is silent.
- The fit check measures hair-to-liner gaps of 59 mm for Gus and 95 mm for Marv. Both pairs of shoes rest on the 0.203 m floor. The driver's sampled trouser vertices clear the wheel rim by 41 mm. The check expects seat compression and hand contact. It tests non-coplanar triangle crossings at 14 poses, skips shared closed seams, and separately samples ground contact at 73 roll angles. Measurements apply to these poses.

Run from the corner directory. The first three commands regenerate the package and review media. The last command checks the saved package on its own.

```sh
sh next/media/run bake
sh next/media/run sheets
sh next/media/run motion
sh next/media/run check
```

The wrapper uses the project venv and root engine with bytecode writes disabled. Baking reads the original mesh, `kit/glb.py`, the archived Part 16 character modules with the shared rigs in `library/cast/` and cast data. It does not run an earlier episode. Review requires EGL, ModernGL, Inter Display, FFmpeg and ffprobe. The check also uses SciPy and trimesh for independent geometry measurements. All generated files stay in this directory.
