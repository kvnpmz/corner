import unittest,preflight as pf, json
from pathlib import Path
from storage import output
from board import compose
class Clock(unittest.TestCase):
    def test_bounds(self):
        for n in (1499,1801):
            with self.assertRaises(AssertionError):pf.duration(n)
        for n in (1500,1800):pf.duration(n)
    def test_path(self):
        for s in ('/mnt/data/test','out/../part11','engine/encode.py'):
            with self.assertRaises(ValueError):output(s)
    def test_edit(self):
        edit=json.loads(Path('part13/shots.json').read_text())
        self.assertEqual(edit,compose(json.loads(Path('part13/performance.json').read_text())))
        pf.duration(edit['frames'])
        self.assertEqual(edit['shots'][-1]['end'],1794)
    def test_lock(self):
        import hashlib
        takes=json.loads(Path('part13/approved.json').read_text())
        self.assertEqual(len(takes),25)
        for k,(_,path,sha) in takes.items():
            self.assertEqual(hashlib.sha256(Path(path).read_bytes()).hexdigest(),sha)
if __name__=='__main__':unittest.main()
