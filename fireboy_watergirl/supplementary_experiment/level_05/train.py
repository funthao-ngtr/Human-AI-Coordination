"""Independent PPO-SP runs with the formal collector, optimizer and schedule."""
import random
from functools import partial

import numpy as np
import torch

from evaluation.native_eval import evaluate as screen
from training.common.checkpoint import save, load, state_digest
from training.common.contract import write_json
from training.common.logging import append, trim
from training.common.models import ActorCritic
from training.common.ppo import update
from training.common.rollout import Collector
from .formal import require
from .relay import RelayEnv


def train(cfg, variant, folder, identity):
    seed = cfg['seed']
    torch.manual_seed(seed)
    np.random.seed(seed)
    random.seed(seed)
    rng = np.random.default_rng(seed)
    model = ActorCritic()
    opt = torch.optim.Adam(model.parameters(), lr=cfg['learning_rate'], eps=cfg['adam_eps'])
    latest = folder/'latest.pt'
    logs = [folder/(k+'.jsonl') for k in ('updates','episodes','screens')]
    step = 0
    interval = cfg['checkpoint_interval']
    next_save = interval
    old = load(latest) if latest.exists() else None
    if old:
        require(old['identity'] == identity and old['variant'] == variant, 'Wrong resume state')
        model.load_state_dict(old['model'])
        require(state_digest(model) == old['model_sha256'], 'Corrupt model')
        opt.load_state_dict(old['optimizer'])
        step, next_save = old['update'], old['next_save']
    for path in logs:
        trim(path, step)
    col = Collector(cfg, rng, restore=old['collector'] if old else None,
                    env_factory=partial(RelayEnv, variant=variant))
    if old:
        rng.bit_generator.state = old['numpy']
        torch.set_rng_state(old['torch'])
        random.setstate(old['python'])
        v = old['global_numpy']
        np.random.set_state((v[0], np.asarray(v[1], dtype=np.uint32), *v[2:]))
    try:
        while col.ticks < cfg['budget']:
            model.train()
            batch, ended = col.collect(model)
            scores = update(model, opt, batch, cfg, rng)
            step += 1
            append(logs[0], [dict(update=step, ticks=col.ticks, **scores)])
            append(logs[1], [dict(e, update=step) for e in ended])
            if col.ticks < next_save and col.ticks < cfg['budget']:
                continue
            while next_save <= col.ticks:
                next_save += interval
            if cfg['screen_n']:
                m, _ = screen(model, 5, cfg['screen_n'], 505000+seed*100, 'stochastic')
                append(logs[2], [dict(update=step, ticks=col.ticks, **m)])
            nr = np.random.get_state()
            save(latest, dict(kind='supplementary_relay', identity=identity, variant=variant,
                              model=model.state_dict(), model_sha256=state_digest(model),
                              optimizer=opt.state_dict(), collector=col.snapshot(),
                              update=step, next_save=next_save, numpy=rng.bit_generator.state,
                              torch=torch.get_rng_state(), python=random.getstate(),
                              global_numpy=(nr[0], nr[1].tolist(), *nr[2:])))
            print(variant, 'ticks', col.ticks, flush=True)
        save(folder/'final.pt', dict(kind='supplementary_relay', identity=identity,
             variant=variant, config=cfg, model=model.state_dict(),
             model_sha256=state_digest(model), ticks=col.ticks))
        write_json(folder/'training.json', dict(variant=variant, ticks=col.ticks, updates=step,
                                               model_sha256=state_digest(model)))
        return model
    finally:
        col.close()
