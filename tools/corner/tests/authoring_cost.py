"""Reproducible text proxies for the matched Four Stars beat. No generated curves."""
import json
import re
from pathlib import Path

src = Path(__file__).resolve().parents[3] / 'archive/corner/part17'
acting = (src/'acting.py').read_text()
board = (src/'board.py').read_text()
first = [line for line in board.splitlines() if line.startswith("('peace',")][0].rstrip(']')
keys = re.findall(r'\((?:1525|1542|1556|1577|1533|1549|1576),[^()]+\)', acting)
assert len(keys) == 7
step = acting.split('step=', 1)[1].split(')\n', 1)[0]
blinks = re.findall(r',(?:1550|1558)(?=\])', acting)
legacy = first + ','.join(keys) + ''.join(blinks) + ',step=' + step
shot = dict(id='peace', at='line.stop.end-3', camera='car', visible=['M','G'],
            action='A16 He very nearly speaks. Gus settles.', set='expressway')
actions = json.loads(Path(__file__).with_name('fixtures').joinpath('ending.json').read_text())
compact = lambda value: json.dumps(value, separators=(',', ':'))
directed = compact(shot) + compact(actions)
changes = re.findall(r'\b15\d\d\b', legacy)
assert len(changes) == 12
print('Characters, excluding shared scaffolding and generated data')
print('Old ending:', len(legacy), 'matched cues:', len(directed))
print('Of the matched cues, the answer, blink and settle alone:',
      len(compact([actions[i] for i in (0,1,4)])), 'characters')
fixture = Path(__file__).with_name('four_stars.py').read_text()
bridge = 'def lead_in' + fixture.split('def lead_in', 1)[1].split('"""', 1)[0]
print('Extra Python bridging the archived lead-in to these cues:', len(bridge), 'characters')
print('Revision sites including the one gap:', len(changes)+1, 'vs', 1)
print('Revised timing digits written:', sum(map(len, changes))+2, 'vs', 2)
print('Changed reactions:', changes)
print('Common edit: 25 -> 31 in the gap before stop.')
play = (src/'play.py').read_text()
glue = ((src/'prepare.py').read_text() + board[board.index('def compose'):] +
        play[play.index('def data'):play.index('def make_cast')] + (src/'table_render.py').read_text())
print('Legacy setup now supplied at fork:',len(glue),'characters of source')
