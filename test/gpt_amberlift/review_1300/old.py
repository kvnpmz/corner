import subprocess,time
t=time.monotonic()
r=subprocess.run('sh part12/run part12/print.py out/part12/review.mp4 720 4'.split())
print('EXIT',r.returncode,'wall',time.monotonic()-t)
raise SystemExit(r.returncode)
