import json
import tempfile
import unittest
from pathlib import Path
from overcooked.training.self_play.logger import export
from overcooked.training.self_play.checkpoint_manager import index

class PipelineTests(unittest.TestCase):
    def test_export_and_index(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); trial = root/'trial'; trial.mkdir()
            result = {'training_iteration':1,'timesteps_total':800,'episode_reward_mean':3,'info':{'learner':{'ppo':{'learner_stats':{'policy_loss':0.2,'vf_loss':0.5}}}}}
            (trial/'result.json').write_text(json.dumps(result)+'\n')
            (trial/'config.pkl').touch(); ck = trial/'checkpoint_000001'; ck.mkdir(); (ck/'algorithm_state.pkl').touch()
            rows = export(root,'self_play','cramped_room',0)
            self.assertEqual(rows[0]['policy_loss'],0.2); self.assertEqual(rows[0]['value_loss'],0.5); self.assertIsNone(rows[0]['bc_loss'])
            self.assertEqual(index(root)[0]['iteration'],1)
            self.assertTrue((root/'learning_curves.csv').is_file())
    def test_empty_fails(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(RuntimeError): export(d,'self_play','cramped_room',0)
            with self.assertRaises(RuntimeError): index(d)

if __name__=='__main__': unittest.main()
