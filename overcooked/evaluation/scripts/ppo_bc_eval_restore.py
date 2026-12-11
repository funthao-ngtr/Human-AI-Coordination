"""Restore wrapper verified on Ring seed 0. Run only after provenance checks and isolated patch preparation."""
import os, sys, runpy, pathlib, json
import numpy as np
from human_aware_rl.rllib import rllib as rl
from evaluation_human_models import load_human_policy
assert pathlib.Path(rl.__file__).resolve().is_relative_to(pathlib.Path(os.environ['PPO_BC_WORKTREE']).resolve())
original=pathlib.Path(os.environ['PPO_BC_ORIGINAL_CHECKPOINT'])
load_human_policy(os.environ['PPO_BC_RING_BC'],'coordination_ring','TRAIN')
load_human_policy(os.environ['PPO_BC_RING_HPROXY'],'coordination_ring','TEST')
original_loader=rl.load_trainer

def verified_loader(save_path,*args,**kwargs):
    trainer=original_loader(save_path,*args,**kwargs)
    try:
        cfg=trainer.config.to_dict() if hasattr(trainer.config,'to_dict') else trainer.config
        assert set(cfg['multiagent']['policies'])=={'ppo','bc'}
        assert set(cfg['multiagent']['policies_to_train'])=={'ppo'}
        assert cfg['multiagent'].get('count_steps_by','env_steps')=='env_steps'
        with np.load(original/'ppo_weights.npz',allow_pickle=False) as ref:
            restored=trainer.get_policy('ppo').get_weights()
            assert set(restored)==set(ref.files),'PPO weight keys mismatch'
            for k in ref.files:
                np.testing.assert_array_equal(restored[k],ref[k],err_msg=k)
        with np.load(pathlib.Path(os.environ['PPO_BC_RING_BC'])/'frozen_mlp.npz',allow_pickle=False) as ref:
            restored=trainer.get_policy('bc').get_weights()
            assert set(restored)==set(ref.files),'BC weight keys mismatch'
            for k in ref.files:
                np.testing.assert_array_equal(restored[k],ref[k],err_msg=k)
        print('PASS: PPO-BC restore verified exact PPO and frozen BC weights',flush=True)
        return trainer
    except BaseException:
        trainer.stop()
        raise
rl.load_trainer=verified_loader
script=os.environ['PPO_BC_EVAL_SCRIPT']
sys.argv[0]=script
runpy.run_path(script,run_name='__main__')
