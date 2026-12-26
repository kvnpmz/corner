"""Compatibility for direct calls. Corner production invokes engine/render_cut.py itself."""
import sys
from render_cut import main

if __name__ == "__main__":
    main(*sys.argv[1:])
