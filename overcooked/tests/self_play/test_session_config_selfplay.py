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
    def test_formal_budget(self):
        self.assertEqual(resolve("formal","cramped_room",0)["iterations"],417)
        with self.assertRaises(ValueError):
            resolve("formal","cramped_room",99)
    def test_recovery(self):
        for layout,horizon in (("coordination_ring",3500000),("forced_coordination",2500000),("counter_circuit_o_1order",2500000)):
            for seed in (0,1,2):
                old=resolve("formal",layout,seed)
                new=resolve("shaping_recovery",layout,seed)
                self.assertEqual(new["shaping_horizon"],horizon)
                self.assertEqual(new["iterations"]*new["batch_size"],4003200)
                self.assertEqual(old["shaping_horizon"],600000)
                self.assertEqual({k:v for k,v in old.items() if k not in ("profile","iterations","shaping_horizon")},{k:v for k,v in new.items() if k not in ("profile","iterations","shaping_horizon")})
        with self.assertRaises(ValueError):
            resolve("shaping_recovery","cramped_room",0)
        with self.assertRaises(ValueError):
            resolve("shaping_recovery","coordination_ring",99)
    def test_smoke(self):
        self.assertEqual(resolve("resume_smoke","cramped_room",0)["iterations"],2)
    def test_paper_faithful(self):
        for layout in LAYOUTS:
            for seed in (0, 1, 2):
                c = resolve("paper_faithful", layout, seed)
                old = resolve("formal", layout, seed)
                self.assertEqual(c["lr"], old["lr"])
                self.assertEqual(c["iterations"] * c["batch_size"], 2001600)
                self.assertEqual(c["model_params"]["SIZE_HIDDEN_LAYERS"], 32)
                self.assertEqual(old["model_params"]["SIZE_HIDDEN_LAYERS"], 64)
                self.assertEqual(c["shaping_horizon"], 3500000 if layout == "coordination_ring" else 2500000)
                self.assertEqual(c["kl_coeff"], 0.0)
                self.assertIsNone(c["lr_schedule"])
                self.assertTrue(c["team_shaping"])
                self.assertFalse(c["use_phi"])
                self.assertTrue(c["old_dynamics"])
        with self.assertRaises(ValueError):
            resolve("paper_faithful", "cramped_room", 99)
    def test_unknown_layout(self):
        with self.assertRaises(ValueError):
            resolve("pilot_a","unknown",0)

if __name__=="__main__":
    unittest.main()
