import unittest
from collections import Counter
from .env import Trial
from .run import config


class RoundTwo(unittest.TestCase):
    def test_pulse(self):
        for training in (True, False):
            env = Trial(4, "jump_pulse", training)
            env.reset(seed=0)
            env.step((4, 5))
            fire, water = env.state["players"].values()
            self.assertEqual((fire["rect"][0], water["rect"][0]), (70, 150))
            self.assertFalse(fire["jump_held"] or water["jump_held"])
            info = env.step((4, 5))[-1]
            self.assertEqual(info["takeoff"], 2)
            env.close()

    def play(self, level, variant, training=True):
        env = Trial(level, variant, training)
        env.reset(seed=0)
        parts = Counter()
        for i in range(110):
            if level == 4:
                action = (5 if i == 35 else 2, 5 if i == 5 else 2)
            else:
                action = (2 if i < 35 or i >= 66 else 0, 2 if i < 62 else 0)
            parts.update(env.step(action)[-1]["reward_components"])
            if env.done:
                break
        env.close()
        return env.events, parts

    def test_hazard(self):
        events, parts = self.play(4, "hazard_dense")
        for who in ("fire", "water"):
            for key, amount in zip(("zone", "takeoff", "flight", "safe"), (.5, 1, 1, 2)):
                self.assertAlmostEqual(parts[f"extra_{key}_{who}"], amount)
        self.assertEqual(parts["success"], 30)

    def test_relay(self):
        for variant in ("relay_complete", "relay_complete_lr"):
            events, parts = self.play(5, variant)
            self.assertLess(events["first"], events["rear_contact"])
            self.assertLess(events["rear_contact"], events["return_pass"])
            self.assertAlmostEqual(parts["extra_front_approach"], .5)
            self.assertAlmostEqual(parts["extra_rear_approach"], 1.5)
            self.assertAlmostEqual(parts["extra_rear_contact"], .5)
        self.assertEqual(self.play(5, "relay_lr")[1]["extra_rear_approach"], 0)
        self.assertEqual(config(5, "relay_complete_lr", 0, "5m")["learning_rate"], 1e-4)
        self.assertEqual(config(5, "relay_complete", 0, "5m")["learning_rate"], 3e-4)

    def test_eval(self):
        for level, variant in [(4, "hazard_dense"), (5, "relay_complete")]:
            events, parts = self.play(level, variant, False)
            self.assertTrue(events)
            self.assertFalse(any(k.startswith("extra_") for k in parts))
