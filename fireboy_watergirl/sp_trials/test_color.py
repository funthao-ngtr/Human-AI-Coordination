import unittest
from copy import deepcopy
from types import SimpleNamespace
import numpy as np
from .env import Trial, routes
from . import color_hint as ch


class Colors(unittest.TestCase):
    def test_no_wiring(self):
        e = Trial(6, "platform_color")
        obs, _ = e.reset(seed=0)
        altered = deepcopy(e.state)
        for b in altered["buttons"]:
            b["targets"] = [altered["doors"][1]["id"]]
        original = e.state
        e.state = altered
        other = e.observe()
        e.state = original
        for a in obs:
            np.testing.assert_equal(obs[a], other[a])
        self.assertEqual(ch.Shaping(e.state).phi, ch.Shaping(altered).phi)
        self.assertTrue(e.state["buttons"][0]["targets"])
        e.close()

    def test_ambiguous_and_cross_floor(self):
        e = Trial(6, "platform_color")
        e.reset(seed=0)
        s = deepcopy(e.state)
        # Three switches on one side, different floors, same colour doors.
        s["buttons"].append(deepcopy(s["buttons"][0]))
        for i, b in enumerate(s["buttons"]):
            b["rect"][:2] = [100, 300+i*200]
        level = SimpleNamespace(buttons=[SimpleNamespace(color_name="blue") for _ in range(3)],
                                doors=[SimpleNamespace(color_name="blue") for _ in range(2)])
        for a, row in ch.observe(s, e.history, level, True).items():
            for i in range(3):
                k = ch.START + 16*i + 11
                np.testing.assert_equal(row[k:k+4], [1,1,0,0])
        level.doors[0].color_name = "red"
        for a, row in ch.observe(s, e.history, level, True).items():
            j = ch.order(s["doors"],s["players"][a]).index(1)
            self.assertEqual(row[ch.START+11+j],1)
            self.assertEqual(row[ch.START+12-j],0)
        e.close()

    def test_identical_rewards_and_physics(self):
        for l in (6,7):
            x,y = [Trial(l,v) for v in ch.VARIANTS]
            a,b = x.reset(seed=0)[0], y.reset(seed=0)[0]
            for role in a:
                diff = np.flatnonzero(a[role]!=b[role])
                self.assertEqual(len(diff),2)
                self.assertTrue(all((k-ch.START)%16 in range(11,15) for k in diff))
            for act in routes.actions(l):
                a,r,*_,info=x.step(act)
                b,t,*_=y.step(act)
                self.assertEqual(r,t)
                self.assertFalse(any("pass" in k or "takeover" in k for k in x.events))
                self.assertIsNone(x.first)
                for role in a:
                    np.testing.assert_equal(a[role][146:152],0)
                    if x.stage[role] == (4 if l==6 else 3):
                        np.testing.assert_equal(a[role][136:144],0)
            self.assertTrue(x.state["success"] and y.state["success"])
            self.assertTrue(any(k.startswith("supported_door") for k in x.events))
            x.close()
            y.close()
