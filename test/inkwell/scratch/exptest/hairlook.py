import sys
sys.path.insert(0, "/workspace/test/inkwell/src")
import bl_util as U  # noqa: E402
import headtest as H  # noqa: E402
for tag, cam in (("front", H.CAM), ("side", ((-0.95, -0.55, 0.86), (0.0, 0.0, 0.78), 60))):
    scn, obs = H.scene()
    U.camera(cam[0], cam[1], lens=cam[2])
    U.cycles(scn, samples=16, w=360, h=640)
    scn.view_settings.exposure = -2.5
    H.show(obs, {"body_lo", "eyes_lo", "cloth_hi", "wall"})
    U.render(f"/workspace/test/inkwell/scratch/hair_{tag}.png")
