# COMMANDS.md — rebuild and verify the master

Everything here is run from the project folder:

    cd /workspace/work/2026-12-05-gta-sa-machinima

## One command

    ./build.sh

It runs, in order: `pose_chars.py` (clips from the GLB rigs) → `bake_atlas.py` (256² atlas
+ UVs) → `forma` (set and car) → `raea render -o out/eng` (900 PNG frames at 540x960) →
lanczos 540→720 → `src/grade_dir.py` (#FFB877 at 12 %) → one h264 encode → three
verification checks. A master is only moved into `out/master.mp4` after it decodes clean,
holds exactly 900 frames, and has its moov in front of its mdat.

## The steps by hand

    # 1. characters: LBS maths over JOINTS_0/WEIGHTS_0, then the clips
    python3 pose_chars.py            # -> media/pilot_stand.glb, media/pilot_step.glb,
                                     #    media/driver.glb  (animations "Stand", "Step", "Drive")
    python3 bake_atlas.py            # -> same GLBs + TEXCOORD_0 + baseColorTexture,
                                     #    media/atlas-pilot.png, media/atlas-driver.png

    # 2. set and car (forma)
    /workspace/tools/forma/target/release/forma eval --scene --out media/set.glb set.forma
    /workspace/tools/forma/target/release/forma eval --scene --out media/car.glb car.forma

    # 3. the engine frames, LOSSLESS (never an mp4 intermediate: it costs a whole
    #    generation of h264 and REPRO-1 then fails at ~6 %)
    rm -rf out/eng && mkdir -p out/eng
    /workspace/tools/raea-dist/raea/bin/raea render edit.tsx -o out/eng \
        --w 540 --h 960 --fps 30 --frames 900 --quality master
    # raea exits non-zero after printing "APPLIED 900 frames" (a post-render goal step
    # fails with "Cannot find package 'react'" in this install); the frames are written.

    # 4. raea names frames frame-00000.png .. frame-00899.png; ffmpeg's image2 demuxer
    #    wants f0000.png .. f0899.png
    rm -rf out/eng2 && mkdir -p out/eng2
    for i in $(seq 0 899); do
      ln -sf "../eng/frame-$(printf %05d $i).png" "out/eng2/f$(printf %04d $i).png"
    done

    # 5. upscale: this step IS the era read (POST-1), so it is a real 540->720 resample
    ffmpeg -y -loglevel error -framerate 30 -i out/eng2/f%04d.png \
        -vf "scale=720:1280:flags=lanczos" out/up/f%04d.png

    # 6. the warm grade
    python3 src/grade_dir.py out/up out/graded

    # 7. encode.  faststart is ffmpeg's own flag: it was re-tested on this build and came
    #    out 900/900 decode-clean, so the hand-written moov relocation this chain used to
    #    carry is gone (see REPORT.md 1b).
    ffmpeg -y -loglevel error -framerate 30 -i out/graded/f%04d.png \
        -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p \
        -movflags +faststart -an out/master.tmp.mp4
    mv out/master.tmp.mp4 out/master.mp4
    ffmpeg -y -loglevel error -i out/graded/f0480.png -frames:v 1 out/poster.png

## Verification (all must pass)

    # decodes with no errors at all (prints nothing)
    ffmpeg -v error -i out/master.mp4 -f null -

    # 900 frames
    ffprobe -v error -count_frames -select_streams v:0 \
        -show_entries stream=nb_read_frames -of csv=p=0 out/master.mp4

    # 720x1280 / h264 / yuv420p / 30/1 / 30.000 s / one stream / no audio
    ffprobe -v error -show_entries format=duration,nb_streams \
        -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt \
        -of default=nw=1 out/master.mp4
    ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 out/master.mp4

    # faststart: moov before mdat
    python3 -c "d=open('out/master.mp4','rb').read(300000); \
      print(d.find(b'moov'), d.find(b'mdat'))"

## Evidence

    python3 evidence/palette_report.py   > pal/regions.txt      # PAL-1
    python3 evidence/light_report.py     > light/histogram.txt  # LIGHT-1
    python3 evidence/char_report.py      > evidence/char.md     # CHAR-1
    python3 evidence/shots_report.py     > shots.md             # CAM-1
    python3 evidence/era_compare.py                             # ERA-1, era/compare-100.png
    python3 evidence/repro_diff.py                              # REPRO-1, repro/DIFF.txt

## A single frame, for looking

    /workspace/tools/raea-dist/raea/bin/raea render edit.tsx --frame 620 -o /tmp/f620.png
    python3 src/grade.py /tmp/f620.png /tmp/f620g.png
    /workspace/tools/agent-vision-toolkit/bin/glance /tmp/f620g.png -q "..."
