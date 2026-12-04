#!/usr/bin/env python3
"""Call the UNMODIFIED frozen measure.py module with its stale-report global fixed.

No metric, target, threshold or source byte is edited: the module is loaded from
rebuild/metrics/measure.py exactly as frozen. The global is only the report's
display path for ``--contract`` (g1's own run_frozen_score.py did the same).
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
MODULE = PROJECT / "rebuild/metrics/measure.py"
spec = importlib.util.spec_from_file_location("frozen_g2_measure", MODULE)
measure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(measure)
# --contract is passed on the CLI; mirror it into the stale report global.
for i, arg in enumerate(sys.argv):
    if arg == "--contract" and i + 1 < len(sys.argv):
        measure.contract_path = Path(sys.argv[i + 1])

if __name__ == "__main__":
    sys.exit(measure.main(sys.argv[1:]))
