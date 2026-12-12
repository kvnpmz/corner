"""Tiny offline stand-in for the pytest helpers used by these tests.

The sandbox has no pytest installed and no network access. With real pytest
present, test_sculta_check.py imports it normally; this shim is only for the
bundled `python3 tests/run_tests.py` runner.
"""

from __future__ import annotations

import math


class approx:
    def __init__(self, expected, rel=1e-6, abs=1e-9):
        self.expected = expected
        self.rel = rel
        self.abs = abs

    def __eq__(self, other):
        if isinstance(self.expected, (list, tuple)):
            return len(other) == len(self.expected) and all(
                math.isclose(float(a), float(b), rel_tol=self.rel, abs_tol=self.abs)
                for a, b in zip(other, self.expected)
            )
        return math.isclose(float(other), float(self.expected), rel_tol=self.rel, abs_tol=self.abs)

    def __repr__(self):
        return f"approx({self.expected!r})"


def fail(message=""):
    raise AssertionError(message)


def skip(message=""):
    raise RuntimeError(f"SKIP: {message}")
