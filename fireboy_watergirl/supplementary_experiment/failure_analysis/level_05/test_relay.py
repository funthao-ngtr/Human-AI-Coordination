"""Includes temporary PPO smoke updates. Run with python -m unittest supplementary_experiment.failure_analysis.level_05.test_relay."""
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from environment.transfer_env import TransferEnv
from training.common.contract import load_config
from training.common.checkpoint import load
from .evaluate import metrics
from .relay import Relay, RelayEnv, ROLES, WEIGHTS, HOLD_TICKS
from .train import train


def state(t, x, y):
    return dict(step=t, death=False,
        players={k: dict(rect=[v,578,30,42]) for k,v in zip(ROLES,(x,y))},
        doors=[dict(id='REF1_GATE', closed_rect=[600,460,30,160])],
        buttons=[dict(id='REF1_'+name+'_PLATE', rect=[left,612,58,8],
                      active=any(left-30 < v < left+58 for v in (x,y)))
                 for name,left in [('FRONT',420),('BACK',745)]])


def replay(pairs, flip=False):
    old = state(0,80,140)
    relay = Relay(old)
    total = Counter()
    for i, pair in enumerate(pairs, 1):
        new = state(i, *(pair[::-1] if flip else pair))
        total.update(relay.tick(old, new))
        old = new
    return total, relay.events


class TestRelay(unittest.TestCase):
    def test_switch_roles(self):
        path = [(430,x) for x in range(500,755,5)] + [(x,750) for x in range(430,650,5)]
        for flip in (False, True):
            scores, events = replay(path+path, flip)
            for key in ('first_pass','takeover','return_pass'):
                self.assertEqual(scores[key], WEIGHTS[key])
            self.assertLess(events['first'], events['takeover'])
            self.assertLess(events['takeover'], events['both'])

    def test_release_and_coast(self):
        path = [(430,x) for x in range(500,755,5)] + [(x,750) for x in range(430,605,5)]
        scores, events = replay(path+[(x,810) for x in range(605,635,5)])
        self.assertIn('both', events)
        self.assertIn('takeover', scores)
        self.assertNotIn('return_pass', scores)

    def test_cannot_farm(self):
        once = [(430,180),(430,200)]
        self.assertGreater(replay(once)[0]['front_progress'], 0)
        self.assertEqual(replay(once)[0], replay(once*50)[0])
        self.assertFalse(replay([(100,430)]*100)[0])
        s, ev = replay([(430,640),(440,750)]*(HOLD_TICKS+5))
        self.assertNotIn('takeover',ev)

    def test_undefined_rate(self):
        row = dict(first=None,both=None,takeover=None,return_pass=None,outcome='timeout',raw_return=0)
        self.assertIsNone(metrics([row])['second_given_first'])

    def test_baseline_parity_and_reset(self):
        envs = [TransferEnv(5), RelayEnv(), RelayEnv(variant='rear'), RelayEnv(variant='full')]
        try:
            for e in envs:
                e.reset(seed=8)
            for _ in range(85):
                results = [e.step([2,2]) for e in envs]
                a, b = results[:2]
                self.assertEqual(a[1:], b[1:])
                for obs, _, _, _, info in results:
                    self.assertEqual(a[4]['true_state'], info['true_state'])
                    for k in ROLES:
                        np.testing.assert_array_equal(obs[k], a[0][k])
            envs[-1].reset(seed=1)
            self.assertEqual(envs[-1].relay.events, {})
        finally:
            for e in envs:
                e.close()

    def test_smoke(self):
        import torch
        torch.set_num_threads(1)
        cfg = load_config('smoke','self_play',5,0)
        with TemporaryDirectory() as tmp:
            for variant in ('rear','full'):
                dest = Path(tmp)/variant
                train(cfg, variant, dest, 'smoke')
                saved = load(dest/'final.pt')
                self.assertGreaterEqual(saved['ticks'], cfg['budget'])
                train(cfg, variant, dest, 'smoke')
                self.assertEqual(saved['model_sha256'], load(dest/'final.pt')['model_sha256'])


if __name__ == '__main__':
    unittest.main()
