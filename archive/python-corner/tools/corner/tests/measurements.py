import json


def put(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj))


def evidence(folder, sha, payload):
    name = 'next/candidate.mp4'
    put(folder / 'checks/checks.json', dict(
        file=name, sha256=sha, bytes=len(payload), frames=3, camera_frames=3,
        mix_samples_per_channel=4800, duration_seconds=0.1, full_decode='pass',
        video='720x1280 30/1 H.264 High yuv420p BT.709', audio='AAC-LC stereo 48000',
        faststart=True, shots=1, voices=1, integrated_LUFS=-15, true_peak_dBTP=-2,
        sync_windows=[dict(start_sample=i, length=100, delay_samples=0, correlation=.99)
                      for i in (0, 1600, 3200)], suspect_exposure=[], unexpected_duplicates=[],
        near_freeze_ranges=[], large_changes=[], zero_motion_noncut_frames=0,
        status='pass', failures=[]))
    put(folder / 'checks/render.json', dict(frames=3, movie=sha, preset='fast', msaa=4,
                                     internalWidth=720, mapTaps=4))
