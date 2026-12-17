#!/usr/bin/env python3
"""Fixture video_check for verify/preflight tests.

Called as: video_check.py partN --root . --force [--deep], from the project root.
out/partN/fake-check-mode may hold 'nopass' (exit 0, no PASS line) or 'fail'.
"""
import sys
from pathlib import Path

args = sys.argv[1:]
part = args[0] if args else ''
mode_file = Path('out') / part / 'fake-check-mode'
mode = mode_file.read_text().strip() if mode_file.is_file() else 'pass'
deep = '--deep' in args
if mode == 'nopass':
    print('video_check finished without a verdict')
    sys.exit(0)
if mode == 'fail':
    print('Traceback (most recent call last):')
    print('  File "tools/video_check.py", line 3, in <module>')
    print('AssertionError: synthetic caption overlap')
    sys.exit(1)
print(f"PASS {part} video_check {'deep' if deep else 'normal'} " + ' '.join(args[1:]))
