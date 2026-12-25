"""Executable diagnostics for physics and reward design. No learned policy."""

from .env import Trial, routes
from environment.transfer_env import TransferEnv
from collections import Counter


def check(level):
    trial = Trial(level, "full")
    base = TransferEnv(level)
    trial.reset(seed=0)
    base.reset(seed=0)
    added = Counter()
    for pair in routes.actions(level):
        _, r, t, q, i = trial.step(pair)
        _, _, bt, bq, _ = base.step(pair)
        assert trial.state == base.state and (t, q) == (bt, bq)
        added.update(
            {k: v for k, v in i["reward_components"].items() if k.startswith("extra_")}
        )
        if trial.done:
            break
    assert trial.state["success"]
    required = {"front_pass", "rear_pass", "takeover", "both_passed"}
    if level == 7:
        required.update(
            ["delivery_fire", "delivery_water", "reset_lift", "both_landed"]
        )
    else:
        required.update(["floor_fire_6", "floor_water_6", "last_lever"])
    assert required <= trial.events.keys(), trial.events
    assert all("extra_" + k in added for k in required)
    print("SCRIPT ONLY", level, trial.state["step"], trial.events)
    trial.close()
    base.close()
    return trial.state["step"]


if __name__ == "__main__":
    check(6)
    check(7)
