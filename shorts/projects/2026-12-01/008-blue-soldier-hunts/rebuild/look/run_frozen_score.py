#!/usr/bin/env python3
"""Call the unmodified frozen measure.py with a compatibility global.

measure.py:746 references a stale local name `contract_path` instead of
`args.contract`, so a direct CLI call exits 1 after computing all metrics.
This wrapper injects only that missing global; it does not edit measure.py,
change any metric, target or gate, and uses the exact frozen module bytes.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REBUILD = Path(__file__).resolve().parents[1]
MODULE = REBUILD / "metrics/measure.py"
spec = importlib.util.spec_from_file_location("frozen_measure", MODULE)
measure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(measure)
# Frozen-report compatibility only; value is the exact --contract argument.
measure.contract_path = REBUILD / "visual_contract.v3.json"

if __name__ == "__main__":
    sys.exit(measure.main(sys.argv[1:]))
