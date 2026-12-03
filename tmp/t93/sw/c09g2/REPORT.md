SWEEP shot=c09 label=c09 candidates=13 workers=6 pass=0/13
GATE two_time best=0.833 (5/6) threshold=0.833 rank1=yaw0_p13
TIMING total=109.82s render=68.67s cache hits=0 misses=39
DET #0 desc_delta=0.000000 ssim=1.0000,1.0000,1.0000 bytes_equal=no ok
FREEZE glb=715e2600b2f7 renderer=55323d0b4204 tol=0.01,0.02,0.02
ARTIFACTS /root/.agentcraft/goose/worktrees/workspace/kit-t93/tmp/t93/sw/c09g2 (generated stills only; reference read-only)
CMD tools/video-pass/sweep_shot.py --shot c09 --candidates tmp/t93/cands/c09_grid2_c.json --params tmp/t89/params_t89.json --project tmp/t82/proj --outdir tmp/t93/sw/c09g2 --workers 6 --glb /root/.agentcraft/goose/worktrees/workspace/kit-t93/shorts/kit3d/out/soldier.glb --profile tools/video-pass/profiles/example-bunker.json
