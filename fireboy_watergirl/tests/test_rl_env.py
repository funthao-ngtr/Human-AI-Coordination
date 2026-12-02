from environment.legacy.observation import observation
from environment.legacy.reward import compute_reward,RewardConfig

def test_reward_terms():
    a={"flowers":[{"collected":False}],"buttons":[{"active":False}],"levers":[],"death":0,"success":False}
    b={"flowers":[{"collected":True}],"buttons":[{"active":True}],"levers":[],"death":0,"success":False}
    reward,parts=compute_reward(a,b,RewardConfig())
    assert abs(reward-1.099)<1e-8
    assert parts["events"]["new_flowers"]==1

def test_observation_excludes_labels():
    state={"players":{"fire":{}},"done":True,"success":True,"death":1}
    assert list(observation(state))==["players"]

def test_env_smoke():
    from environment.legacy.firewater_env import FireWaterEnv
    env=FireWaterEnv(level_id=1,max_steps=2)
    obs, info=env.reset()
    assert len(info["true_state"]["goals"])==2
    obs,r,term,trunc,info=env.step({"fire":2,"water":0})
    assert isinstance(r,float)
    assert not term and not trunc
    _,_,_,trunc,_=env.step({"fire":0,"water":0})
    assert trunc


def test_one_death_ends_episode_and_reset_restores_level():
    from environment.legacy.firewater_env import FireWaterEnv
    env = FireWaterEnv(level_id=1)
    initial = env.get_true_state()
    hazard = next(h for h in env.level.hazards if h.type == "water")
    env.players["fire"].teleport((hazard.rect.x + 5, hazard.rect.y - 5), lock_input=False)
    _, _, terminated, truncated, info = env.step({"fire": 0, "water": 0})
    assert terminated and not truncated and not env.success
    assert info["true_state"]["death"] >= 1
    assert info["reward_breakdown"]["terms"]["death"] < 0
    _, info = env.reset()
    assert info["true_state"] == initial
