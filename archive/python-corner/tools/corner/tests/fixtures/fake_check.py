#!/usr/bin/env python3
"""Fixture checker for corner check tests."""
import sys

args = sys.argv[1:]
if '--deep' in args:
    print('PASS video_check deep')
else:
    print('PASS video_check normal')
print('status pass ' + ' '.join(args))
sys.exit(0)
