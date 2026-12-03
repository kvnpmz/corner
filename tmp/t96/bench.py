import sys, time, numpy as np
sys.path.insert(0, "/workspace/venv/lib/python3.12/site-packages")
from kokoro_onnx import Kokoro
k = Kokoro("/workspace/voices/kokoro-v1.0.int8.onnx", "/workspace/voices/voices-v1.0.bin")
lines = ["the steps",
         "inside the door",
         "everyone goes down into a bunker like this one, single file",
         "the enemy is inside, way in, down below",
         "he is inside this little slit, aimed right down the stairs. you cannot see him from out there, but he can see every step you take"]
for s in (1.0, 0.9):
    for t in lines:
        t0=time.time(); a, sr = k.create(t, "am_michael", speed=s, lang="en-us"); dt=time.time()-t0
        print("%.2f %.3fs sr=%d words=%d w/s=%.2f rtf=%.2f :: %s" % (s, len(a)/sr, sr, len(t.split()), len(t.split())/(len(a)/sr), dt/(len(a)/sr), t[:40]))
