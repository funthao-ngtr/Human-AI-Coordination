"""Integration tests using the real map snapshots, physics and reward code."""

import unittest
import numpy as np
from .platforms import geometry, VARIANTS
from .env import Trial, routes, bank


class PlatformTests(unittest.TestCase):
    def test_graph(self):
        for role in ("fire", "water"):
            for level, expected in ((6, {3, 4, 5}), (7, {3})):
                _, bridges, edges = geometry(level, role)
                self.assertEqual(bridges, expected)
                self.assertEqual(len(edges), 2 * len(expected))

    def test_ablation(self):
        for level in (6, 7):
            prefix = 268 if level == 6 else 550
            results = {}
            for variant in ("curriculum", *VARIANTS):
                e = Trial(level, variant)
                e.prefix = prefix
                obs, _ = e.reset(seed=0)
                self.assertEqual(e.variant, variant)
                score = 0.0
                for act in list(routes.actions(level))[prefix // 2 : prefix // 2 + 40]:
                    _, r, *_ = e.step(act)
                    score += r
                results[variant] = (obs["fire"], score)
                e.close()
            base, obs, rew, full = results.values()
            np.testing.assert_equal(base[0], rew[0])
            np.testing.assert_equal(obs[0], full[0])
            self.assertFalse(np.array_equal(base[0], obs[0]))
            self.assertAlmostEqual(base[1], obs[1])
            self.assertAlmostEqual(rew[1], full[1])
            self.assertGreater(full[1], base[1])

    def test_native_evaluation(self):
        for level in (6, 7):
            a, b = Trial(level, "platform_full", False), Trial(level, "baseline", False)
            a.reset(seed=2)
            b.reset(seed=2)
            for act in routes.actions(level):
                _, r, t, q, _ = a.step(act)
                _, rr, tt, qq, _ = b.step(act)
                self.assertEqual((r, t, q), (rr, tt, qq))
            self.assertTrue(a.state["success"])
            self.assertEqual(
                sum(k.startswith("pair_upper_") for k in a.events),
                3 if level == 6 else 1,
            )
            a.close()
            b.close()
