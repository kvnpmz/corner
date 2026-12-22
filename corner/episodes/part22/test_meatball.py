"""Regression tests on the drawn poses and the locked frame clock."""
import unittest
import numpy as np
import play,tabby,house,blocking as b
from model import Mesh
import mesh_checks
from ensemble import hands

class TestLane(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        play.data()
        play.make_cast(reuse_maps=True)
        cls.run_in=next(e['end'] for e in play.events if e['id']=='insist')+80

    def test_landing(self):
        # No drifting planted feet, including the rolling settle and tail.
        for leg,plant in enumerate((11,14)):
            for foot in (0,1):
                positions=np.array([tabby.track(t)[3][foot][leg] for t in range(plant+foot,180)])
                self.assertLess(np.ptp(positions,axis=0).max(),1e-7)
                self.assertAlmostEqual(positions[0,1],.017)
        for t in (8,9):
            animal=Mesh()
            tabby.cat(animal,t)
            self.assertGreater(mesh_checks.triangles(animal)[:,:,1].min(),.009)

    def test_sit_back(self):
        # The knees keep their order and follow a continuous arc as he sits.
        # Once his weight is down, neither heel should drift during the offer.
        start=next(s['start'] for s in play.shots if s['set']=='kitchen')
        poses=[play.pose('M',f)['P'] for f in range(start,play.N)]
        for side,sign in [('R',-1),('L',1)]:
            knee=np.array([p['lowerleg01.'+side] for p in poses])
            hip=np.array([p['upperleg01.'+side] for p in poses])
            shoe=np.array([p['foot.'+side] for p in poses])
            self.assertGreater(np.min(sign*(knee-hip)[:,0]),-.01)
            self.assertLess(np.abs(knee[:,0]-shoe[:,0]).max(),.14)
            self.assertLess(np.linalg.norm(np.diff(knee,axis=0),axis=1).max(),.06)
            self.assertLess(np.ptp(shoe[:,:2],axis=0).max(),1e-6)
            self.assertGreaterEqual(np.diff(shoe[:,2]).min(),-1e-6)
            self.assertLess(np.ptp(shoe[self.run_in+26-start:,2]),1e-6)

    def test_silhouette(self):
        # Before the pop there is no mesh, even outside the viewing frustum.
        def present(f):
            return any(np.any(v[:,11]==-25) for l in play.prepare(f) for v in l['mesh'].values())
        self.assertFalse(present(self.run_in-1))
        self.assertTrue(present(self.run_in))
        def animal(t,turn=0):
            m=Mesh()
            tabby.cat(m,t,turn)
            return mesh_checks.triangles(m)
        still=animal(40)
        self.assertTrue(np.array_equal(still,animal(170)))
        self.assertTrue(np.max(abs(still-animal(177,1)))>.035)
        self.assertLess(len(still),7500)

    def test_clearance(self):
        bowl=mesh_checks.triangles(house.room('kitchen'))
        bowl=bowl[(bowl[:,:,1].min(1)>=-.00001)&(bowl[:,:,1].max(1)<.072)&(bowl[:,:,0].min(1)>.18)]
        self.assertGreater(len(bowl),30)
        for t in [*range(30),42,70,109,171,177]:
            p,actor=play.person('M',self.run_in+t)
            animal,food=Mesh(),Mesh()
            tabby.cat(animal,t,tabby.s(t,171,177))
            house.supper(food,p['c'])
            cat=mesh_checks.triangles(animal)
            self.assertGreater(cat[:,:,2].min()-mesh_checks.triangles(actor)[:,:,2].max(),.035)
            mesh_checks.separate(cat,food,t,'lid and cat',include_edges=True)
            mesh_checks.separate(cat,bowl,t,'bowl and cat',include_edges=True)
        # A deliberate overlap must fail.
        with self.assertRaises(AssertionError):
            mesh_checks.separate(cat,cat+[.007,0,0],t,'control')

    def test_contact(self):
        frames=[302,519,659,800,1136,1247,1353,1380,1390,1409,1484,1554]
        mesh_checks.audit(play,frames)
        for f in [*range(1336,1357),1378,1380,1391,1409,1483,1554]:
            p=play.pose('M',f)
            c=p['c']
            self.assertLess(np.linalg.norm(hands.grip(p,'R')-b.tin(c)),.076)
            tin=Mesh()
            house.supper(tin,c)
            actor=play.person('M',f)[1]
            mesh_checks.separate(actor,tin,f,'hand and tin',include_edges=True)
            if f>=1344:
                # From engagement the actual skin must be within 1 mm of
                # the pull, even as the angle of the tab and lid change.
                pad=mesh_checks.triangles(actor.batches['flesh'][:2])
                ring=mesh_checks.triangles(tin.batches['metal'][-1])
                inward=b.metal(c)[4][:,1]*.001
                self.assertGreater(mesh_checks.hits(pad+inward,ring),0,f)

if __name__=='__main__':unittest.main()
