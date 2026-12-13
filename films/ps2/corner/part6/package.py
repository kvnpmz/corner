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
    P(k) for k in ["build_part6.sh", "media/part5/textures/LICENSE.txt", "out/part6/workprint.mp4"]
]
for k in ["part6", "part5/lib", "shared", "out/part6/wp_source"]:
    files.extend(below(k))
files.extend(
    p
    for p in map(
        P,
        [
            "AUDIT.md",
            "FILMMAKING.md",
            "PLAN_NEXT.md",
            "out/part6/production_report.md",
            "out/part6/source_hashes.json",
            "out/part6/verification/reproduction.json",
            "out/part6/verification/checks.json",
            "out/part6/contact_sheet.jpg",
            "out/part6/blender_import.json",
            "out/part6/captions.srt",
        ],
    )
    if p.is_file()
)
for p in ["out/part6/comparisons", "out/part6/refs", "workflow"]:
    files.extend(below(p))
archive = P(sys.argv[1])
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
