# Marv face and shirt pass (scratch copy, live Marv untouched)

Scorer: ../marv-score/score.py (regions), ../noise/floor.py (six clip spread), ../marv-score/variants.py.
Runner: ./runv.sh NAME ENV=VAL ... builds, then grades with finish6 (1 0.15 0.0) and post (1 1.08 1.3).

New knobs in kit/hero.py (defaults reproduce the old build exactly)
BEARD (0), BROW (0.52), BAKEAMP (0.55), FOLD (1), TEEFOLD (1), PRINTFOLD (1), SKINFLAT (0), NOHAIRPAINT.

Keep    BLOTCLOTH=1 DECAL=1 PRINTMUL=1.15 BEARD=0.6 BROW=0.85 BAKEAMP=0.30 FOLD=0.1 TEEFOLD=0.15 PRINTFOLD=0, grade m1.
Reject  SKINMUL darkening (q1 red brown, q2 too orange), grade g1 (shirt floor lifted to 40).
SOLVED  grey cheek smudge was the BLOT noise multiplied into the whole texture (round grey blobs on skin).
        Fix BLOTCLOTH=1 limits it to tee and jeans. Found by painting marker squares into the texture (TEXMARK=1).
        Wavy print was the UV projection. Fix DECAL=1 builds a separate print mesh on the posed chest (kit/hero.py).
Old     grey cheek smudge (not AO, shadows, bake, skin image, hair paint, hair shell, beard;
        cheekbone morph targets add to it), wavy print letters (not fold geometry or fold texture).

APPROVED 2026-12-10 painted look (variant t4, user said it looks a lot better)
  FR=0 PC=1.0 PS=1.05 ./runv.sh t4 BLOTCLOTH=1 DECAL=1 PRINTMUL=1.15 BROW=0.85 FOLD=0.1 TEEFOLD=0.15 PRINTFOLD=0 \
    BEARD=0.8 BAKEAMP=0.55 HAIRCOL=#2a1f18 SKINGRAIN=0.012 SKINSAT=0.85
  FR is the finish6 brush radius (0 = sharp), PC and PS are post contrast and saturation.
  SATURATION FIXED use PS=1.3 (whole frame 0.328, cheek 0.547 vs reference 0.581). PS=1.2 gives 0.308, too close to the 0.30 edge.
  Rendered as v/u1.3.png from v/t4_raw.png with FR=0 PC=1.0.
  Not done beard shape (chinstrap band down the neck), hair strands, expression, framing.

BEARD SHAPE FIXED 2026-12-10 (variant w4, v/w4.png)
  New knobs BEARDTOP (raises the top edge, default 0), BEARDFADE (front fade width, default 0.14), BEARDLIFT (raises the lower edge, default 0, keep 0).
  Lifting the lower edge cut the beard to a thin line, so it is not used. A taller beard is what reads right.
  FR=0 PC=1.0 PS=1.3 ./runv.sh w4 BLOTCLOTH=1 DECAL=1 PRINTMUL=1.15 BROW=0.85 FOLD=0.1 TEEFOLD=0.15 PRINTFOLD=0 \
    BAKEAMP=0.55 HAIRCOL=#2a1f18 SKINGRAIN=0.012 SKINSAT=0.85 BEARDFADE=0.35 BEARDTOP=0.35 BEARD=1.0
  Whole frame run 4.72, edge 0.026, grad 10.3, brightness spread 60.9, saturation 0.331. BEARD 1.2 goes solid black, too heavy.

CHINSTRAP AND MUSTACHE 2026-12-10 (variant z2, v/z2.png) at the user's request, replaces the full beard w4 as the current look
  New knobs MUSTACHE (strength, 0 off), MUSTW (half width), MUSTLO and MUSTHI (band above the lip seam line).
  FR=0 PC=1.0 PS=1.3 ./runv.sh z2 BLOTCLOTH=1 DECAL=1 PRINTMUL=1.15 BROW=0.85 FOLD=0.1 TEEFOLD=0.15 PRINTFOLD=0 \
    BAKEAMP=0.55 HAIRCOL=#2a1f18 SKINGRAIN=0.012 SKINSAT=0.85 BEARDFADE=0.35 BEARD=0.9 MUSTACHE=0.7 MUSTW=0.30 MUSTLO=0.13 MUSTHI=0.32
  MUSTACHE=1.0 renders a hard black bar, 0.7 keeps the stipple. Mustache at LO 0.03 to 0.17 sits on the lips, too low.
  Whole frame run 4.78, edge 0.025, brightness spread 60.4, saturation 0.329.

GARMENT SHELLS 2026-12-10 (user said the tee and jeans looked like body paint)
  New knobs SHELLS=1 (on), TEEOFF (0.18 default, 0.25 used), JEANOFF (0.12), DECALOFF (must exceed TEEOFF, 0.25 used), FOLD back up to 1.0.
  kit/hero.py make_shell() copies the masked faces (tee minus jeans, jeans) off the body along normals as separate meshes with
  their own material (double sided, same atlas texture) and a rim quad strip on every boundary edge, so sleeves, hem and ankles have thickness.
  Run   FR=0 PC=1.0 PS=1.3 ./runv.sh sh5 <z2 settings> SHELLS=1 DECALOFF=0.25 FOLD=1.0 TEEFOLD=0.3 TEEOFF=0.25 TEECOL=#040406
  Pose check ./kit hero.py stand_door with the same env, then raea render pose_stand_door.tsx (v/stand_shell_raw.png).
  Open the lounge tee still reads mid grey even at TEECOL #040406 (lighting or sheen, not texture), pale rim fringe at sleeve tips,
       sleeve and hem edges follow the body mesh so they are blocky, jeans lighter than the old painted denim.

SHAPE 2026-12-10 (user asked for a better shirt shape and straight cut pants), variant sp1, v/shape2.jpg
  SHAPE=1 reshapes the garment shells only. It computes a rest space displacement, then poses it with the same skinning
  (rig.pose of the displaced rest mesh minus the original), so it works in every pose (lounge, stand_door, sit_car checked).
  Tee   torso pushed out to an ellipse (TEEA 1.74, TEEC 1.2) below the chest so it hangs straight, fully by y 4.4. Sleeves widen about the arm axis (SLEEVEW 0.35).
  Pants radius held at JEANR from the knee down (ramp t 0.30 to 0.55 along hip to ankle), thigh unchanged, JEANFLARE adds hem flare (default 0).
  Measured body dims used leg radius about 0.64 at knee and 0.30 at ankle, chest half width 1.7, waist 1.41. JEANR 0.68 looked wide, 0.62 used.
  Open dark underside shows at lounge sleeve ends, sleeve edges still follow the body mesh, shirt tone still grey in the lounge, Gus not updated.

SHIRT FIX 2026-12-10 (user said pants better, shirt strange), variant sp2, v/shape3.jpg and v/shirt_close4.png
  Causes found abs and pecs showing through (shell copied body anatomy), black holes (body under shirt was still painted black and metallic),
  print buried by a bulging shell, ragged hem from dropping waistband overlap verts, sleeve cut ragged (horizontal mask cut vs tilted arm axis).
  New knobs TEESMOOTH (Taubin iterations, 20, outward only so it never goes inside the body), CLEANCUT=1 (rest space clamp of hem HEMY 1.15,
  sleeve end SLEEVETC 0.38, collar COLLARY 6.20 and COLLARDROP 0.40), RIMT (hem thickness 0.05), DECALGAP (print above the smoothed shell, 0.03),
  SHELLDARK (no visible effect, the shirt colour is dominated by lighting, not albedo).
  With SHELLS=1 the body texture under the shirt is filled with nearby skin (normalized convolution) and the tee metallic is off.
  Run   FR=0 PC=1.0 PS=1.3 ./runv.sh sp2 <z2 look> SHELLS=1 TEEFOLD=0.3 TEEOFF=0.25 TEECOL=#040406 SHAPE=1 JEANR=0.62 CLEANCUT=1 TEESMOOTH=20 RIMT=0.05 FOLD=0.3 SLEEVETC=0.38
  Tone check mean shirt colour reference (75,66,63), ours (49,48,46). Ours is darker, not lighter. It reads grey because it is cool and low contrast.
  Open sleeve ends, collar and the centre of the hem are still ragged up close (they follow mesh edges, a true plane slice with skin weights would fix it).

USER FEEDBACK 2026-12-10 the sp2 shirt "looks worse". Cause the torso push (TEEA 1.74) widened the waist about 23 percent and the reclined pose made a bloated belly,
  plus SLEEVEW 0.35 made bat wing sleeves. The reference tee is fitted. Candidates v/compare_shirts2.jpg (E gentle, F fitted).
  F fitted is the best looking, TEEA=0.1 SLEEVEW=0.0 TEEOFF=0.14 FOLD=0.6 TEESMOOTH=10, with SHELLS=1 SHAPE=1 JEANR=0.62 (pants straight cut kept).
  Keep TEEA and SLEEVEW as per character knobs, only use them for a deliberately loose shirt.

LOOSE TEE 2026-12-10 (user wants a loose tee, sleeves loose and hanging, cloth more texel-y; fitted rejected)
  Cause of the earlier bloat the waist push at 1.74. Loose now means TEEOFF 0.30, TEEA 1.58, TEEC 1.1, SLEEVEW 0.30.
  New knobs SLEEVEDROP (underside of sleeve sags in rest space, 0.30), TEEBLOCK (texel size in atlas texels, 8), TEEBLOCKADD (brightness step, 5),
  TEEWEAVEADD (checker weave, 3). Texel variation must be additive, a percentage change is invisible on near black cloth. 14 was camouflage, 5 is right.
  HEMY 0.92 closes the bare skin gap between hem and jeans (hem was 1.15, jeans top is 1.12).
  Run FR=0 PC=1.0 PS=1.3 ./runv.sh q1 <z2 look> SHELLS=1 TEEFOLD=0.3 SHAPE=1 JEANR=0.62 RIMT=0.05 DECALGAP=0.03 FOLD=0.6 TEESMOOTH=10 CLEANCUT=1 SLEEVETC=0.42 TEEOFF=0.30 TEEA=1.58 TEEC=1.1 SLEEVEW=0.30 SLEEVEDROP=0.30 TEECOL=#08080b TEEBLOCK=8 TEEBLOCKADD=5 TEEWEAVEADD=3 HEMY=0.92

Hem gap fix
JEANFILL=1 extends jeans mask over the hips (y -1.6 to JEANTOP, ax<2.4). JEANTOP=1.8 lets the jeans reach under the hem so no skin shows. RIMUV alone did not remove the sliver. Checked standing, lounge and sit_car (v/hem_final.jpg).

Clean edge cut (CLIP=1)
make_shell now slices triangles at a rest space scalar field with interpolated position, uv and normal, then builds the rim from the new boundary. Tee field is the min of hem (HEMY), collar (COLLARY, COLLARDROP) and sleeve end (SLEEVETC). Jeans field is the ankle (JEANHEM -7.15). Use COLLARY=6.5 COLLARDROP=0.15. CLEANCUT vertex snapping is skipped when CLIP is set. Backup kit/hero.py.pre_clip. Renders v/clip2.jpg, v/clip3.jpg.

Soft finish
post.py honours SOFTBLUR (gaussian sigma) and SOFTJPEG (quality roundtrip). SOFTBLUR=0.8 SOFTJPEG=60 with no TEEBLOCK settings and SKINGRAIN=0 scores hard edges 0.001, ramp 0.32, flat 0.50, all inside the six clip range (noise/soft.py). Dropping the cloth blocks and grain alone did not move flat share (0.12). Render v/sf1.png, compare v/soft_cmp.jpg.

Per vertex (Gouraud) light experiment
kit/addcolor.py adds COLOR_0 = amb + dif*max(n.L,0) to every glb primitive (args amb dif Lx Ly Lz). Raea honours vertex colour on unlit materials. In the glb only body (mat 0) and hair were unlit, the shell materials (decal 1, tee and jeans 2) were lit by the scene lights per pixel, so lighting was mixed. kit/unlit.py file 1 2 makes shells unlit too. With all unlit, amb 0.42 dif 0.75 and BAKEAMP=0 the shirt (TEECOL #08080b) renders pure black and jeans flatter and bluer, so the shirt base colour needs lifting to about #2b2b2f before judging. Not tuned and not scored. Renders v/g_flat.png, g_strong.png, g_allunlit.png, comparisons v/gour_cmp*.jpg.
