# Gus painted look (scratch copy of characters/gus, live Gus untouched)
Same code as Marv, so kit/hero.py and kit/post.py were copied from ../marv-s2 (new knobs, defaults unchanged).
build.sh now honours SKINSAT, HAIRCOL, TEECOL and PRINTMUL from the environment (defaults are Gus's old values).
Run   FR=0 PC=1.0 PS=1.3 ./runv.sh g2 BLOTCLOTH=1 DECAL=1 BROW=0.85 FOLD=0.1 TEEFOLD=0.15 PRINTFOLD=0 BAKEAMP=0.55 SKINGRAIN=0.012 BEARD=0 PRINTMUL=0.08 TEECOL="#cdc9c0"
Result whole frame run 6.64, edge 0.023, brightness spread 55.1, saturation 0.314 (was 7.26, 0.024, 71.5, 0.238).
Left as is no beard, blond hair HAIRCOL #b98a3f, his own skin settings.
Open print reads mid grey not dark on the white tee, faint beige speckle on the tee, hair still glossy and flat.

Marv loose tee, shells and soft finish applied (g3)
Copied kit/hero.py and kit/post.py from ../marv-s2 (backups *.pre_marv2). Run FR=0 PC=1.0 PS=1.3 SOFTBLUR=0.8 SOFTJPEG=60 ./runv.sh g3 BLOTCLOTH=1 DECAL=1 BROW=0.85 FOLD=0.6 TEEFOLD=0.3 PRINTFOLD=0 BAKEAMP=0.55 SKINGRAIN=0 BEARD=0 PRINTMUL=0.08 TEECOL=#cdc9c0 SHELLS=1 SHAPE=1 JEANR=0.62 RIMT=0.05 DECALGAP=0.03 TEESMOOTH=10 CLEANCUT=1 SLEEVETC=0.42 TEEOFF=0.30 TEEA=1.58 TEEC=1.1 SLEEVEW=0.30 SLEEVEDROP=0.30 HEMY=0.92 JEANFILL=1 JEANTOP=1.8 CLIP=1 COLLARY=6.5 COLLARDROP=0.15
Per vertex light not applied. Compare v/g3_cmp.jpg.
