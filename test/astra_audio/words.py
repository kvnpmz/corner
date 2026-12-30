"""Word timings from the workspace Nano launcher, used only to build answer keys."""

import json
import subprocess
import sys
from pathlib import Path

HEAR = Path('/workspace/tools/nano/hear')


def timings(paths):
    done = subprocess.run([str(HEAR), *map(str, paths)], check=True, capture_output=True, text=True).stdout
    out = {}
    for line in done.splitlines():
        if not line.startswith('{'):
            continue
        row = json.loads(line)
        out[row.pop('file')] = row
    return out


if __name__ == '__main__':
    print(json.dumps(timings(sys.argv[1:]), indent=1)[:4000])
