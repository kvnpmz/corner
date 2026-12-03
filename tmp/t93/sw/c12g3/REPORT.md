SWEEP shot=c12 label=c12 candidates=11 workers=6 pass=2/11
GATE two_time best=0.833 (5/6) threshold=0.833 rank1=r4.6_m0.050
TIMING total=56.75s render=46.77s cache hits=0 misses=33
DET #0 desc_delta=0.000000 ssim=1.0000,1.0000,1.0000 bytes_equal=no ok
FREEZE glb=715e2600b2f7 renderer=55323d0b4204 tol=0.01,0.02,0.02
ARTIFACTS /root/.agentcraft/goose/worktrees/workspace/kit-t93/tmp/t93/sw/c12g3 (generated stills only; reference read-only)
CMD tools/video-pass/sweep_shot.py --shot c12 --candidates tmp/t93/cands/c12_g3_c.json --params tmp/t93/params_t93.json --project tmp/t82/proj --outdir tmp/t93/sw/c12g3 --workers 6 --glb /root/.agentcraft/goose/worktrees/workspace/kit-t93/shorts/kit3d/out/soldier.glb --profile tools/video-pass/profiles/example-bunker.json
