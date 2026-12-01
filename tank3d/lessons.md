# lessons — measured, this build

- **Portrait 9:16 kills horizontal field of view.** hfov ≈ 0.30·d at 30°, so a 9 m tank needs the
  camera about 30 m out. Every "subject cut at the frame edge" bug here came from a 13–20 m camera.
- **Caption cards: 15 characters is the ceiling at 112 px.** A 20-character card gets shrunk by the
  fitter to ~101 px → 3.85 % cap height and fails the 4–6 % gate. Splitting the text is the only
  fix; lowering the type size to fit fails elsewhere. Cost of learning: 2 full VO+render cycles.
- **Cap height is what the gate sees, not font size.** `measureText('H').actualBoundingBoxAscent`
  at 112 px Inter Display = 82 px = 4.27 % of 1920. Anything under 107 px silently fails.
- **A full-width caption scrim dims the readout.** The elliptical pool (720 × 180, peak 0.72,
  centred 30 px above the baseline) measured 10.5:1 worst case and is invisible next to the type.
  Band scrim: 10.2:1 but visibly washed the amber ring and the data row.
- **Additive cone at 0.22 opacity veiled the turret** and a reviewer called it a render artifact.
  Truncating the shell 20 % out from the apex and dropping to 0.13 fixed it; the rays carry the
  shape instead of the fill.
- **loudnorm TP=−1.5 lands at −1.4 after AAC.** `alimiter=limit=0.78:level=false` after loudnorm:
  −2.1 dBFS, loudness unchanged at −16.7. The `level` flag defaults to on and silently re-normalises
  the gain (+1.8 LU) — that cost one encode.
- **Determinism check must pass `IMG=jpg`.** `shoot.mjs` picks its extension from the environment;
  without it the check writes PNGs, finds no JPEG to compare, and reports a false failure.
- **Stillness needs a pixel-count metric, not a mean.** Mean absolute frame difference on a 128×72
  downsample reads 0.13 % for a shot that is plainly moving. Fraction of pixels changed over a 3 s
  span (threshold 10/255) reads 9.2 % at its quietest and 44 % on average — that is the honest one.
- **Chunking with punctuation flush creates one-word cards.** "Closer than that, nothing." splits
  into "…that," / "nothing." and then fights every merge rule. Hand-authored cards in `script.json`
  (2–3 words, ≤ 15 chars) ended the whack-a-mole.
- **A 7.8° slope is invisible in a dark scene** at every camera height tried. A cyan hairline on the
  crest plus two numbers (SLOPE 7.8° DOWN, USABLE DEPRESSION 2.2°) did more than six camera moves.
