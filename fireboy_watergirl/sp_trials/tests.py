import unittest
import tempfile
from pathlib import Path
import numpy as np
from .env import Trial, LEVELS, bank, routes, TransferEnv
from .run import train, config, load
from .check import check
from .l04 import role_gae


class Experiments(unittest.TestCase):
    def test_native(self):
        for l in LEVELS:
            native = TransferEnv(l)
            v = {3: "lever", 4: "mixed_hazard", 5: "relay", 6: "full", 7: "full"}[l]
            env = Trial(l, v, training=False)
            native.reset(seed=2)
            env.reset(seed=2)
            for i in range(75):
                a = (2, 2)
                _, r, t, q, info = env.step(a)
                _, x, _, _, raw = native.step(a)
                self.assertEqual(r, x)
                self.assertEqual(info["reward_components"], raw["reward_components"])
                self.assertEqual(env.state, native.state)
                if t or q:
                    break
            env.close()
            native.close()

    def test_gamma(self):
        from .env import LONG_GAMMA

        e = Trial(6, "gamma")
        e.reset(seed=8)
        _, re, _, _, info = e.step((2, 2))
        native = TransferEnv(6)
        native.reset(seed=8)
        direct = []
        for i in range(2):
            r, *_ = native._tick((2, 2))
            direct.append(r + (LONG_GAMMA - 0.995) * native.shaping.phi)
        self.assertAlmostEqual(re, direct[0] + LONG_GAMMA * direct[1])
        self.assertAlmostEqual(info["discount"], LONG_GAMMA**2)

    def test_split(self):
        for v, expected in [("individual", 0.5), ("mixed", 0.25)]:
            env = Trial(4, v)
            env.reset(seed=2)
            for i in range(20):
                env.step((2, 0))
            self.assertAlmostEqual(sum(env.offsets), expected * 0.995)
        z = np.zeros((1, 1, 2), np.float32)
        a, _ = role_gae(
            np.array([[[1.0, -1.0]]]),
            z,
            z,
            np.ones((1, 1), bool),
            np.zeros((1, 1), bool),
            np.ones((1, 1), int),
            np.ones_like(z, bool),
            0.995,
            0.95,
        )
        np.testing.assert_equal(a, [[[1, -1]]])

    def test_lift_empty(self):
        e = Trial(7, "lift")
        e.reset(seed=0)
        for _ in range(48):
            e.step((2, 0))
        for _ in range(40):
            e.step((0, 0))
        self.assertEqual(e.state["elevators"][0]["rect"][1], 863)
        self.assertFalse(any(k.startswith(("assisted", "delivery")) for k in e.events))

    def test_l5(self):
        e = Trial(5, "relay")
        e.reset(seed=0)
        for count, pair in [
            (35, (2, 0)),
            (20, (0, 0)),
            (62, (0, 2)),
            (10, (0, 0)),
            (25, (2, 0)),
        ]:
            for _ in range(count):
                e.step(pair)
        self.assertIn("both_supported", e.events)

    def test_full(self):
        self.assertEqual(check(6), 1369)
        self.assertEqual(check(7), 955)

    def test_curriculum(self):
        for l in (6, 7):
            actions = list(routes.actions(l))
            for start in bank(l):
                e = Trial(l, "curriculum")
                e.prefix = start
                e.reset(seed=5)
                self.assertEqual(e.state["step"], start)
                e.step(actions[start // 2])
                self.assertEqual(bank(l)[start].state["step"], start)
            with self.assertRaises(ValueError):
                e = Trial(l, "curriculum", training=False)
                e.prefix = start
                e.reset(seed=5)

    def test_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a", Path(tmp) / "b"
            for l, v in [(4, "mixed"), (7, "curriculum"), (6, "platform_full")]:
                cfg = config(l, v, 0, "smoke")
                x, y = a / str(l), b / str(l)
                train(cfg, x, stop=4)
                train(cfg, y, stop=2)
                train(cfg, y, resume=True, stop=4)
                left, right = [load(d / "latest.pt") for d in (x, y)]
                for k in left["model"]:
                    self.assertTrue(left["model"][k].equal(right["model"][k]))
