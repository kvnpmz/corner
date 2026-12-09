# assets — the binding layer and the chain

These are the files a new film edits. They are not library code; they are where the film is
decided.

| file | what you change |
|---|---|
| `scene.ts` | the shots, the cameras, the lens, the sun, the sky, the cast's blocking. Every framing decision here is a number. |
| `textures.tsx` | the material binding: `TEX` map, `Surface`, `Card`, `SkyMaterial` |
| `edit.tsx` | the composition: `Sky`, `Lights`, `Street`, the actors, the three `Sequence`s |
| `grade.py` | the one warm grade (soft light, 12 %, `#FFB877`) |
| `grade_dir.py` | the same grade batched over 900 frames |
| `build.sh` | the whole chain, and the frame-count / encode verification |

## Rules the chain enforces, and why

- **Composition is 540x960, delivered 720x1280.** Lanczos upscale *is* the era read. A native 720
  render looks modern however the surfaces are painted.
- **Nothing is derived from a lossy intermediate.** `raea -o DIR` writes PNGs. An early master was
  derived from an h264 intermediate and 6 % of its pixels differed by more than 8/255 from a fresh
  render.
- **Frame numbering is `f0001..f0900` for the whole chain.** raea writes `frame-00000.png`;
  ffmpeg's image2 muxer numbers its *output* from `f0001` whatever `-start_number` says. The
  symlink loop and every later step are written in that numbering.
- **The encode is verified and retried.** `nb_read_frames == 900`, `ffmpeg -v error -i … -f null -`
  silent, and only then `mv` into place. This encoder drops frames on some runs ("partial file").
- **`staticFile()` resolves beside `edit.tsx`.** `tex/*.png` must be copied to `media/tex/`, and the
  manifest's `file` fields are `tex/NAME.png`, or raea fails at render with a bare *"No such file
  or directory (os error 2)"*.
- **Foliage is its own GLB.** `Model cards.glb` is drawn `receiveShadow={false} shadow={false}
  flat`. Cards in a shadow map stipple a dotted lattice across every wall behind them.
- **No `unlit` inside a `<Model>`, and no "skip if the output exists" in the chain.** Both fail
  silently and both present as a colour problem. `flat` on the Model is how a card is painted;
  `rm -rf out/graded` before grading is how a master is guaranteed to match its frames. Details in
  `references/MEASUREMENT.md` §3.

## `scene.ts` in particular

The shots are data, and the two helpers that matter are:

```ts
lensFov(mm)              // 2·atan(12/mm)·180/π — the vertical fov of a full-frame lens
rowOffset(shot, r, d)    // (0.5 - r)·2·tan(fov/2)·d — the world height of screen row r at depth d
```

`rowOffset` is what makes the sky card's image rows *be* frame rows: size the card from the
frustum at its own distance and the horizon lands on the composition's `horizonRow` with no
rotation involved.

Keep `horizonRow` and the cameras as **numbers with a comment naming what they are for**. "Camera
7.4 m back, 1.60 m up, looking down the street at 24 mm" is re-derivable; "looks good" is not, and
it is what makes a framing fault unfixable six hours later.
