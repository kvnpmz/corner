#!/usr/bin/env python3
"""Run the test functions without pytest installed: python3 tests/run_tests.py."""

from __future__ import annotations

import sys
import tempfile
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_sculta_check as suite  # noqa: E402

TESTS = [obj for name, obj in vars(suite).items() if name.startswith("test_") and callable(obj)]


def main():
    failed = 0
    for test in TESTS:
        with tempfile.TemporaryDirectory(prefix="sculta-check-test-") as tmp:
            try:
                test(Path(tmp))
            except Exception:
                failed += 1
                print(f"FAIL {test.__name__}")
                traceback.print_exc()
            else:
                print(f"PASS {test.__name__}")
    print(f"{len(TESTS) - failed}/{len(TESTS)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
