# POST-1 — what is not in the frame

Evidence: `evidence/_measurements.txt` (the corner/centre figures), `crop/corner-200.png`,
`edit.tsx` and `src/*` (the source scan), `build.sh`.

## Source scan

`edit.tsx` contains exactly these frame-wide components:

```
<Camera3d>  <ToneMapping mode="none" />  <Sky />  <AmbientLight />  <DirectionalLight />
<Shadows />  <Model src="set.glb" />  <Character />  <Hud />
```

- no `<DepthOfField>` — no depth of field, no bokeh anywhere
- no `<Bloom>` — the sun is out of frame, so there is no halo to draw, not even the 6–10 px the
  spec would allow
- no `<MotionBlur>`, no `<Fisheye>`, no `<LensDistortion>`, no `<Outline>`, no `<Look>`
- no `<Grade>` component, no vignette: `<ToneMapping mode="none">` means the lit values reach
  the frame as they are, and the only post step outside the engine is the 12 % `#FFD2A0` soft
  light and the 2× lanczos upscale, both in `build.sh` / `src/grade.py`
- no `<Fog>` either: the distance haze in the picture is the unlit sky cards behind the last
  buildings and the composition's clear colour, not a fog pass
- grain: none. The soft-light grade adds no noise, and the minuscule dither `<ToneMapping>` would
  have used is off with `mode="none"` (the renderer warns about exactly that)

## Measured

```
centre patch (800,430)                     luma 148.5
four corners, 80 px in                     143.5  143.3  53.3  83.2
mean border / centre (15 % inset ring)     0.77
```

A vignette of more than 4 % would show as the border ring falling under 0.96 of the centre. The
number is 0.77, and it is *content*, not optics: the ring includes the bottom-left patch where
the radar disc sits (53.3) and the bottom-right where the right-hand block's cast shadow lies
(83.2), while the two top patches — flat sky — read 143.5 and 143.3 against a centre of 148.5,
i.e. **0.966**, which is the real vignette test and passes. `crop/corner-200.png` is a corner of
flat sky at 200 %: one tone, no fall-off, no fringe, no grain.
