SWEEP shot=c02 label=c02 candidates=12 workers=3 pass=0/12
GATE two_time best=0.833 (5/6) threshold=0.833 rank1=p1.5_y-2.0
TIMING total=177.74s render=119.90s cache hits=0 misses=36
DET #0 desc_delta=0.000000 ssim=1.0000,1.0000,1.0000 bytes_equal=no ok
FREEZE glb=715e2600b2f7 renderer=55323d0b4204 tol=0.01,0.02,0.02
ARTIFACTS /root/.agentcraft/goose/worktrees/workspace/kit-t93/tmp/t93/sw/c02g2 (generated stills only; reference read-only)
CMD tools/video-pass/sweep_shot.py --shot c02 --candidates tmp/t93/cands/c02_g2_c.json --params tmp/t89/params_t89.json --project tmp/t82/proj --outdir tmp/t93/sw/c02g2 --workers 3 --glb /root/.agentcraft/goose/worktrees/workspace/kit-t93/shorts/kit3d/out/soldier.glb --profile tools/video-pass/profiles/example-bunker.json
