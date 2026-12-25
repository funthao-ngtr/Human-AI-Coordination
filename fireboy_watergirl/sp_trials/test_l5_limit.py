import unittest
import numpy as np
from .env import Trial
from .l05 import SHORT
from .run import config


class TrialLimit(unittest.TestCase):
    def test_limits(self):
        cfg = config(5, SHORT, 0, "5m")
        self.assertEqual((cfg["horizon"], cfg["evaluation_horizon"]), (900, 3600))
        self.assertEqual(cfg["learning_rate"], 1e-4)
        for training, limit in [(True,900),(False,3600)]:
            e = Trial(5, SHORT, training)
            e.reset(seed=0)
            for i in range(limit//2):
                _,_,terminal,cut,info = e.step((0,0))
                self.assertFalse(terminal)
                self.assertEqual(cut, i == limit//2-1)
            self.assertEqual(info["termination_reason"], "timeout")
            self.assertEqual(info["physics_ticks"], limit)
            e.close()

    def test_same_task(self):
        a,b = [Trial(5, v) for v in ("relay_complete_lr", SHORT)]
        for e in (a,b):
            e.reset(seed=123)
        for count, act in [(35,(2,0)),(62,(0,2)),(24,(2,0)),(35,(2,2))]:
            for _ in range(count):
                x,r,*_,i = a.step(act)
                y,s,*_,j = b.step(act)
                self.assertEqual(r,s)
                self.assertEqual(i["reward_components"],j["reward_components"])
                self.assertEqual(a.events,b.events)
                for k in x:
                    np.testing.assert_equal(x[k],y[k])
                if a.done:
                    break
        self.assertTrue(b.state["success"])
        self.assertIn("both_supported", b.events)
        a.close()
        b.close()

    def test_eval_diagnostics(self):
        e = Trial(5, SHORT, False)
        e.reset(seed=1)
        for count, act in [(35,(2,0)),(62,(0,2)),(24,(2,0)),(45,(2,0)),(45,(0,2))]:
            for _ in range(count):
                info = e.step(act)[-1]
                self.assertFalse(any(k.startswith("extra_") for k in info["reward_components"]))
        self.assertIn("left_goal_fire", e.events)
        self.assertIn("both_visited_goals", e.events)
        self.assertFalse(e.done)
        e.close()
