# Stella

An independent look test under `test/afterrain`. A skipper on the stern of a ferry turns as a bell sounds. The deck and portrait takes are two renders of the same six seconds. Each is 180 frames at 30 fps, 720 × 1280, H.264 BT.709 with stereo 48 kHz AAC. The viewer starts muted.

## What to look for

Open `Stella_Review.html` locally or play `Stella.mp4` and `Stella_Close.mp4`. In Compare, choose a pose and switch one control at a time. The two Light and paint boards show the same comparisons together. They use full-resolution crops before the video encode.

My choice is the lower right in both boards. In the three-quarter view, watch the line from the ear to the chin. During the smile, look at the brow, the soft shape under the lower lip and the left edge of the jacket. The graphic marks follow the turn. Perspective, overlapping forms and the moving background do most of the work of describing depth.

## Reading the sources

I sampled all four original files in `ref/profiles/fragtoons` and `ref/profiles/proudly.jobless`, then looked at native frames, Cedar Pass and Vespro. The observations concern the appearance of the footage. The creators’ actual techniques are unknown.

| Footage | Evidence and implication |
| --- | --- |
| fragtoons, Dg0PuBao4FV, 1.2 s | The check on the blanket buckles over knees with quite straight outlines. The wall carries a large orange glow. The mug, steam and wood have different scales of coarse detail. Let each material have its own size of mark. |
| fragtoons, Dgp3WcjuRX4, 0.5–5.3 s | A door frame travels much faster than the musicians and wall. Warm light joins the plaster and flowers while the boots remain dark shapes. Separate important planes in space and limit the number of bright areas. |
| proudly.jobless, DgBLQElotpo, 9.3 and 12.5 s | The office worker's hair has sharp changes of outline and broad patches of value. The driver's forearm reads almost as a single color. The eyes and taper of the beard are more legible than the form of the nose. Put contrast into chosen features. |
| proudly.jobless, DgJUaPMIT9f, 6.55 and 8.4 s | The boy’s cuff, the teacher's elbow and the corners of the lapels are angular. Fabric variation continues through them without a bright band around each fold. Keep a few deliberate bends in the contour. |
| Amberlift, Cedar Pass, 0.5 s | The warm booth and cool window tie the composition together. Round sleeve ridges and individually shaded fingers give away the construction. |
| Copperline, Vespro, 3.45 s | The hair silhouette, glance and stubble work well. Strong changes of value around the arm, eye socket, cat muzzle and paw joints compete with the facial cues. The foreground is much sharper than the tower. |

## What the controls establish

At frames 37 and 98, each set of four uses identical geometry, performance, lens, set, contact pass and finishing. The left column uses the Vespro face and hair maps and a tinted version of its twill. These are material controls on the new character, not frames from that film. The right uses painted features blended into the base UVs and fitted artwork on the hair, sleeves and jacket. The top row uses diffuse and specular shading from a directional key on the character. The lower row uses a restrained normal response, broad color fields and local painted shadows. The directional treatment is a control made for this test.

The artwork makes the largest difference to identity and the cut of the clothing. On the upper right it still looks like a lit model, particularly across the shoulders and forehead. On the lower left the forms are quieter but the jacket loses its structure. The combination lets the seams and pockets carry the form. Some geometry work mattered too. I changed the shoulder slope, folded the sleeves against the rail, adjusted the jaw transition and built the fingers around the opposite forearm. Those changes came from reviewing intermediate poses and were held fixed for the comparison.

The closest part is the face against the sky during the turn. The ring hand is still stiff, the neck join shows at certain angles and the shoreline is more painterly than the references. This is a shot-specific study. The distant port and water share one painted plane with animated glints and beacon. The character, clothing, lantern, wheelhouse, woodwork, life ring, rigging and birds are geometry. The hand and collar are built for this pose. A reverse view or dialogue performance needs separate testing.

For a future production trial I would keep the production camera, timing and acting fixed, give one existing character a fitted painted diffuse map, then reduce only the directional response on that character. Review both angles and a blink before changing the rest of the cast.

## Reproduction

Use the project container or set `PYTHON` to an interpreter with `requirements.txt`. Requires EGL OpenGL 3.3 and FFmpeg with ffprobe, libx264 and AAC. There are no network dependencies at render time. Tested on the workspace Intel Mesa driver. Run commands from the unpacked directory. Outputs stay there.

```sh
sh run all
```

For a single shot or selected frames, use these commands.

```sh
sh run
CLOSE=1 sh run
sh run 720 0 37 51 98 123 179
sh run controls
sh run verify
sh run viewer
```

The still command takes a width then zero-based frames. Proofs use a mode prefix. Set `MODE=1` for the upper left, 2 for upper right, 3 for lower left and 0 for the chosen lower right. Final renders use 1080 pixels horizontally before reduction. Verification decodes the films, checks clocks, audio and image changes, extracts stills and builds sequence sheets. The viewer packs both films and eight stills. The workspace study folder with working comparisons and reference excerpts is separate from the runnable source.

## Provenance

- Adapted the mesh builder, camera projection, contact shading and rendering conventions from `test/gpt_amberlift`. The scene, posing, wardrobe, material fitting, lighting, viewer and synthesized harbour sounds were made for Stella.
- `renzo.npz`, `base.png` (face), `twill.png` and `curl.png` come from `test/copperline`. The sculpt, expression targets and underlying skin use MakeHuman CC0 data. Concrete, plank and jersey swatches use the workspace Poly Haven CC0 library. See `data/CC0.md`.
- `oil.png` and `gulf.png` are original imagegen outputs made for this experiment. The former supplies texture swatches on the 3D actor. The latter supplies the distant backdrop. No footage, sound or pixels from either reference creator appear in the animation. The separate reference sheet contains labelled stills for review.
- DejaVu fonts and their license are under `data/`.
