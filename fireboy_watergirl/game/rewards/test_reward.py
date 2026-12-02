import unittest
from rewards import RewardEngine, Snapshot, LevelSpec, Milestone, load_config

A=('fire','water')
def snap(t=0,p=(0,0),ex=(False,False),alive=(True,True),g=(),events=(),retry=False):
    return Snapshot(t,dict(zip(A,alive)),dict(zip(A,ex)),dict(zip(A,p)),frozenset(g),tuple(events),retry)

class TestReward(unittest.TestCase):
    def setUp(self):
        self.r=RewardEngine(); self.spec=LevelSpec(False,{'r':'red','b':'blue'},{'gate':'cooperation','box':'interaction','cross':'subgoal'})
        self.r.reset(self.spec,snap())
    def test_idle(self): self.assertEqual(self.r.step(snap(1)).total,0)
    def test_progress(self): self.assertAlmostEqual(self.r.step(snap(1,p=(.5,.2))).total,.7)
    def test_backtrack_loop(self):
        self.r.step(snap(1,p=(.5,0)))
        self.assertEqual(self.r.step(snap(2)).total,0)
        self.assertEqual(self.r.step(snap(3,p=(.5,0))).total,0)
        self.assertAlmostEqual(self.r.step(snap(4,p=(.7,0))).total,.2)
    def test_shared(self):
        x=self.r.step(snap(1,p=(.5,0))); self.assertEqual(x.rewards,{'fire':.5,'water':.5})
    def test_gem_once(self):
        self.assertEqual(self.r.step(snap(1,g=('r',))).total,1)
        self.assertEqual(self.r.step(snap(2,g=('r',))).total,0)
    def test_exit_once(self):
        self.assertEqual(self.r.step(snap(1,ex=(True,False))).total,3)
        self.r.step(snap(2)); self.assertEqual(self.r.step(snap(3,ex=(True,False))).total,0)
    def test_not_simultaneous_exit(self):
        self.r.step(snap(1,ex=(True,False))); self.assertFalse(self.r.step(snap(2,ex=(False,True))).done)
    def test_good(self):
        x=self.r.step(snap(1,ex=(True,True))); self.assertEqual((x.total,x.grade),(36,'Good'))
    def test_perfect(self):
        x=self.r.step(snap(1,ex=(True,True),g=('r','b'))); self.assertEqual((x.total,x.grade),(43,'Perfect'))
    def test_death_priority(self):
        x=self.r.step(snap(1,alive=(False,True),ex=(True,True),g=('r','b'))); self.assertEqual((x.total,x.grade),(-30,'Retry'))
    def test_both_dead_once(self): self.assertEqual(self.r.step(snap(1,alive=(False,False))).total,-30)
    def test_retry(self): self.assertEqual(self.r.step(snap(1,retry=True,p=(1,1))).total,-10)
    def test_hard_missing_gray(self):
        self.r.reset(LevelSpec(True,{'g':'gray'}),snap()); self.assertEqual(self.r.step(snap(1,ex=(True,True))).total,-10)
    def test_hard_perfect(self):
        self.r.reset(LevelSpec(True,{'g':'gray','g2':'gray','r':'red'}),snap()); x=self.r.step(snap(1,ex=(True,True),g=('g',))); self.assertEqual(x.grade,'Perfect'); self.assertAlmostEqual(x.total,44+2/3)
    def test_gray_once(self):
        self.r.reset(LevelSpec(True,{'g':'gray','g2':'gray'}),snap()); self.assertEqual(self.r.step(snap(1,g=('g',))).total,4); self.assertEqual(self.r.step(snap(2,g=('g','g2'))).total,1)
    def test_interactions(self):
        es=(Milestone('cooperation','gate',A),Milestone('interaction','box',('fire',)),Milestone('subgoal','cross',('water',)))
        self.assertEqual(self.r.step(snap(1,events=es+es)).total,3.5); self.assertEqual(self.r.step(snap(2,events=es)).total,0)
    def test_unproductive_toggle(self):
        for t in range(1,21): self.assertEqual(self.r.step(snap(t)).total,0)
    def test_unknown_event(self):
        with self.assertRaises(ValueError): self.r.step(snap(1,events=(Milestone('interaction','fake',A),)))
    def test_cooperation_requires_two(self):
        with self.assertRaises(ValueError): self.r.step(snap(1,events=(Milestone('cooperation','gate',('fire',)),)))
    def test_terminal_guard_reset(self):
        self.r.step(snap(1,retry=True))
        with self.assertRaises(RuntimeError): self.r.step(snap(2))
        self.r.reset(self.spec,snap()); self.assertEqual(self.r.step(snap(1)).total,0)
    def test_invalid_progress(self):
        with self.assertRaises(ValueError): self.r.step(snap(1,p=(1.2,0)))
    def test_duplicate_tick(self):
        self.r.step(snap(1))
        with self.assertRaises(ValueError): self.r.step(snap(1))
    def test_gem_disappears(self):
        self.r.step(snap(1,g=('r',)))
        with self.assertRaises(ValueError): self.r.step(snap(2))
    def test_initial_credit(self):
        self.r.reset(self.spec,snap(p=(.5,0),g=('r',))); self.assertEqual(self.r.step(snap(1,p=(.5,0),g=('r',))).total,0)

if __name__=='__main__': unittest.main(verbosity=2)
