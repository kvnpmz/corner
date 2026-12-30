"""Validate the wrapper's fixed slot before importing engine or episode code."""
from pathlib import Path
import os
import re
import sys
from .contracts import insist, select, validate


def current():
    root=Path.cwd()
    m=re.fullmatch(r'episodes/part([1-9][0-9]*)',os.environ.get('CORNER_SLOT',''))
    insist(m and __debug__, 'launch through the managed episode runner with assertions')
    n=int(m[1])
    slot=select(root,n)
    validate(root,n)
    return slot.relative_to(root)


if __name__=='__main__':
    insist(current().name=='part'+sys.argv[1], 'slot mismatch')
