import unittest
from overcooked.training.self_play.session_config import resolve, fingerprint, LAYOUTS

class ConfigTests(unittest.TestCase):
    def test_pilot_budget(self):
        for layout in LAYOUTS:
            for profile in ("pilot_a","pilot_b","pilot_c","pilot_d"):
                c=resolve(profile,layout,0)
                self.assertEqual(c["iterations"]*c["batch_size"],96000)
                self.assertEqual(c["batch_size"]//c["minibatch_size"],6)
                self.assertEqual(fingerprint(c),fingerprint(resolve(profile,layout,0)))
    def test_formal_locked(self):
        with self.assertRaises(ValueError):
            resolve("formal","cramped_room",0)
    def test_smoke(self):
        self.assertEqual(resolve("resume_smoke","cramped_room",0)["iterations"],2)
    def test_unknown_layout(self):
        with self.assertRaises(ValueError):
            resolve("pilot_a","unknown",0)

if __name__=="__main__":
    unittest.main()
