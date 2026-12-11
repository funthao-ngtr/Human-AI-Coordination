"""Verified smoke adapter, currently scoped to Coordination Ring seed 0, 5M."""
import os, pathlib, dill
from human_aware_rl.rllib import rllib as rl
from human_aware_rl.imitation.behavior_cloning_tf2 import BehaviorCloningPolicy
p=pathlib.Path(os.environ['PPO_BC_ORIGINAL_CHECKPOINT'])
s=pathlib.Path(os.environ['PPO_BC_STAGED_CHECKPOINT'])
a=pathlib.Path(os.environ['PPO_BC_ADAPTER_DIR'])
with (p/'config.pkl').open('rb') as f:
    params=dill.load(f)
assert params['environment_params']['mdp_params']['layout_name']=='coordination_ring'
assert params['environment_params']['mdp_params']['old_dynamics'] is True
assert params['training_params']['seed']==0
assert params['training_params']['train_batch_size']==12000
assert params['model_params']['SIZE_HIDDEN_LAYERS']==64
assert params['shared_policy'] is True
ma=params['environment_params']['multi_agent_params']
expected=[[0,0],[1248000,0],[3756000,1],[5004000,1]]
observed=[list(x) for x in ma['bc_schedule']]
assert observed in (expected, expected+[[float('inf'),1]]), repr(observed)
print('Verified serialized BC schedule:', observed, flush=True)
ma['bc_schedule']=[x.copy() for x in expected]
params['training_params'].update(num_workers=0,num_gpus=0)
params['training_params']['extra_python_environs_for_worker']={'PPO_BC_RESUME_TIMESTEP':'5004000'}
params['bc_params']['bc_config']['model_dir']=os.environ['PPO_BC_RING_BC']
params['bc_params']['bc_policy_cls']=BehaviorCloningPolicy
params['results_dir']=str(a/'ray_logs')
params['ray_params']['temp_dir']='/tmp/ppo_bc_eval_'+str(os.getpid())
params['resume_checkpoint_path']=None
with (s.parent/'config.pkl').open('wb') as f:
    dill.dump(params,f)
print('PASS: config layout, schedule, seed and CPU path relocation')
