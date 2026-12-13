"""Save the render inputs, historic workprint and optional review material."""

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
    P(k) for k in ["build_part7.sh", "media/part5/textures/LICENSE.txt", "out/part7/workprint.mp4"]
]
for k in ["part7", "part5/lib", "shared", "out/part7/wp_source", "media/part7"]:
    files.extend(below(k))
files.extend(
    p
    for p in map(
        P,
        [
            "part7/README.md",
            "FILMMAKING.md",
            "PLAN_NEXT.md",
            "out/part7/production_report.md",
            "out/part7/source_hashes.json",
            "out/part7/mixcheck.json",
            "out/part7/verification/checks.json",
            "out/part7/contact_sheet.jpg",
            "out/part7/blender_import.json",
            "out/part7/captions.srt",
        ],
    )
    if p.is_file()
)
for p in ["out/part7/comparisons", "out/part7/refs", "out/part7/draft", "out/part7/checker"]:
    files.extend(below(p))
files.extend(P("out/part7").glob("*.txt"))
files.extend(P("out/part7").glob("*reads.json"))
files.extend(P("out/part7").glob("audition.*"))
reads = P("out/part7/yeah-reads.json")
if reads.exists():
    files.extend(P(entry["path"]) for entry in json.loads(reads.read_text()))
    files.append(P("out/part7/yeah-auditions.wav"))
# The cut in the archived workprint can contain different approved recordings.
draft = P("out/part7/wp_source/part7/approved.json")
if draft.exists():
    files.extend(P(path) for _, path, _ in json.loads(draft.read_text()).values())
archive = P(sys.argv[1])
if archive.exists():
    raise FileExistsError("Use a fresh path to protect prior archives")
temp = archive.with_suffix(".partial.zip")
with ZipFile(temp, "w", ZIP_DEFLATED, compresslevel=3) as z:
    manifest = {}
    for k in sorted(set(files)):
        z.write(k)
        manifest[str(k)] = digest(k)
    z.writestr("input-manifest.json", json.dumps(manifest, indent=1))
with ZipFile(temp) as z:
    assert z.testzip() is None
temp.replace(archive)
print(len(manifest), archive, archive.stat().st_size, digest(archive))
