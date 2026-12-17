"""Time the part of a movie build that comes before render_movie: imports and input checks.

The same statements as the head of the C session's live.py, on either copy.  Nothing is drawn.
"""
from time import perf_counter as now
start=now()
import sys
import json
from pathlib import Path
import table_render as t
from storage import output
from benchmark import TEN_MOVIE,MASTER
imported=now()
original=t.sources()
t.verify()
print('Startup', round(now()-start,3), 'imports', round(imported-start,3))
