#!/usr/bin/env python3
"""scene.json is the authored structure (and what the novelty gate reads). The composition cannot import
JSON, so this writes src/sceneData.ts from it — one source, two readers. Run after editing scene.json."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent
data = json.loads((root / "scene.json").read_text())
(root / "src" / "sceneData.ts").write_text(
    "// Generated from ../scene.json by sync_scene.py. Do not hand-edit: edit scene.json and re-run.\n"
    "export const SCENE = " + json.dumps(data, indent=2) + " as const;\n"
)
print("wrote src/sceneData.ts")
