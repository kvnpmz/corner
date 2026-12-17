import play as p, preflight as pf, unittest
from unittest.mock import patch
from storage import output
from test_registry import Contract,Dispatch
class Shots(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p.setup(180,0);p.data()
    def test_clock(self):pf.clock(p)
    def test_eyes(self):
        for w in p.cast:pf.cast_eyes(w)
    def test_hook(self):
        with patch.object(p,'events',p.events[:1]+p.events):
            with self.assertRaises(AssertionError):pf.clock(p)
    def test_prop(self):
        with patch.object(p,'owners',lambda f:dict(bag="G",single="D",double="G",receipt="M",bouquet="D",ring="trunk",bagSingles=2)):
            with self.assertRaises(AssertionError):pf.blocking(p,0)
    def test_path(self):
        for path in ['/mnt/data/master','out/../master','part11']:
            with self.assertRaises(ValueError):output(path)
    def test_random_access(self):
        for f in [8,408,p.load,1472]:
            first=p.render(f).tobytes()
            p.render(1095)
            self.assertEqual(p.render(f).tobytes(),first)
    def test_seats(self):
        for f in [p.touch,p.load,p.release,p.rest,p.N-1]:pf.blocking(p,f)
    def test_clothes(self):
        for w in "MGDXTS":pf.costume(p,w,930)
if __name__=="__main__":unittest.main()
