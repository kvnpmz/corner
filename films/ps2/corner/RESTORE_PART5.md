# Restore Something Borrowed

Keep an independent copy of `/mnt/data/Part-5-production.zip`. The source checkout alone lacks the original cast, set, car, texture maps, voice takes, radio and historical comparison material. The archive contains the locked source plus these inputs. Its SHA-256 is `cbbc27a3d9d7e717bf3d4ee60dea6038f18e1491cd365e712996c7829fa5f80c`.

Use a fresh directory on the production machine. A rebuild writes directly to its own `out/part5.mp4`, regenerates the animation curves, cameras and artwork and replaces verification files. The known-good master and Git checkout stay untouched.

```sh
set -eu
archive=/mnt/data/Part-5-production.zip
printf '%s  %s\n' cbbc27a3d9d7e717bf3d4ee60dea6038f18e1491cd365e712996c7829fa5f80c "$archive" | sha256sum -c -
work=$(mktemp -d)
cd "$work"
python3 -m zipfile -e "$archive" .
python3 -c 'import json; print("\n".join(h+"  "+p for p,h in json.load(open("out/part5/verification/reproduction.json"))["sha256"].items()))' > baseline.sha256
bash build_part5.sh
sha256sum -c baseline.sha256
```

See `part5/README.md` for the original environment. The historical hash comparison assumes the same graphics driver, encoder, fonts and Python dependencies. The MP4 reference digest is `292084e4d90765b7b008e4184a676db2ce28a019c2f79456ba5a86102ca89cf1`.

Git keeps the human board, locked shot data and performance manifest alongside the script, mixer and build tools. The build regenerates a second copy of the shot data under `part5/storyboard/`. The local graphics libraries live in `part5/lib`. The comment ratchet records the eight annotations in the exact archived source and excludes only that vendored dependency directory for this episode.

Keep `part5/evidence` and `out/part5/workprint.mp4` together for the comparison plates. The full packaging script also needs historical snapshots, the verification folder and the original reports. If the ZIP is lost while the production workspace is intact, run `python3 part5/package.py /path/to/new-production.zip` from the project root. Verify the fresh package separately and record its own checksum. Archive contents are for local restoration. Public distribution rights to the radio track remain unconfirmed.
