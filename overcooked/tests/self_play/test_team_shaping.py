import unittest
from overcooked.training.self_play.team_shaping import patched_source, OLD, NEW


class TeamShapingTests(unittest.TestCase):
    def test_team_reward(self):
        original = 'def reward(info):\n    if True:\n        if True:\n' + OLD + '\n    return dense_reward\n'
        namespace = {}
        exec(patched_source(original), namespace)
        self.assertEqual(namespace["reward"]({"shaped_r_by_agent": (3, 0)}), (3, 3))
        self.assertEqual(namespace["reward"]({"shaped_r_by_agent": (3, 5)}), (8, 8))
        self.assertEqual(namespace["reward"]({"shaped_r_by_agent": (0, 0)}), (0, 0))

    def test_invalid_anchor(self):
        with self.assertRaises(ValueError):
            patched_source("pass")
