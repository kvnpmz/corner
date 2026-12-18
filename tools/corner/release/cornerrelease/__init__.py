"""The Corner standard release tool."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

VERSION = "1.2"

STEPS = ("approve", "promote", "verify", "guides", "deliver")
