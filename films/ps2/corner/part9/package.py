"""Save the render inputs, current review render and optional review material."""

import sys
from zipfile import ZipFile, ZIP_DEFLATED
from prepare import P, inputs, digest
from sound import dump
import json


def below(name):
    return [
        p
        for p in P(name).rglob("*")
        if p.is_file() and not {"__pycache__", ".ruff_cache"}.intersection(p.parts) and p.suffix != ".pyc"
    ]


files = inputs() + [
    P(k) for k in ["build_part9.sh", "media/part5/textures/LICENSE.txt", "out/part9/review.mp4"]
]
for k in ["part9", "part5/lib", "media/part9"]:
    files.extend(below(k))
files.extend(
    p
    for p in map(
        P,
        [
            "part9/README.md",
            "AGENTS.md",
            "out/part9/Picture-notes.pdf",
            "FILMMAKING.md",
            "PLAN_NEXT.md",
            "out/part9/production_report.md",
            "out/part9/source_hashes.json",
            "out/part9/mixcheck.json",
            "out/part9/verification/checks.json",
            "out/part9/contact_sheet.jpg",
            "out/part9/blender_import.json",
            "out/part9/captions.srt",
        ],
    )
    if p.is_file()
)
for folder in ("comparisons", "checker", "verification", "early", "detail"):
    files.extend(
        p
        for p in below("out/part9/" + folder)
        if p.name not in ["reproduction.json", "restore.log", "input-manifest.json"]
    )
for pat in ("*.log", "*.txt", "*.json", "*.wav"):
    files.extend(P("out/part9").glob(pat))
files.extend(P(entry["path"]) for entry in json.loads(P("out/part9/audition.json").read_text()))
files.extend(below("media/cast_part9"))
files.extend(below("audio/part9"))
from storage import output, local

archive = output(sys.argv[1])
if archive.suffix != ".zip":
    raise ValueError("Expected a new .zip file in out/")
if archive.exists():
    raise FileExistsError("Use a fresh path to protect prior archives")
temp = output(archive.with_suffix(".partial.zip"))
with ZipFile(temp, "x", ZIP_DEFLATED, compresslevel=3) as z:
    manifest = {}
    for k in sorted(set(files)):
        local(k)
        z.write(k)
        manifest[str(k)] = digest(k)
    z.writestr("input-manifest.json", json.dumps(manifest, indent=1))
with ZipFile(temp) as z:
    assert z.testzip() is None
# Do not replace another completed archive in a concurrent run.
import os

os.link(temp, archive)
temp.unlink()
print(len(manifest), archive, archive.stat().st_size, digest(archive))
