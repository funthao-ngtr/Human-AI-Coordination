"""Research reward shaping. These coefficients are configurable, not intrinsic game rewards."""
from dataclasses import dataclass

@dataclass(frozen=True)
class RewardConfig:
    time_penalty: float = -0.001
    flower: float = 1.0
    button_activation: float = 0.1
    lever_activation: float = 0.1
    death: float = -5.0
    win: float = 20.0


def compute_reward(before, after, config=RewardConfig()):
    events = {"new_flowers": sum(not a["collected"] and b["collected"] for a,b in zip(before["flowers"],after["flowers"])),
              "new_buttons": sum(not a["active"] and b["active"] for a,b in zip(before["buttons"],after["buttons"])),
              "new_levers": sum(not a["active"] and b["active"] for a,b in zip(before["levers"],after["levers"])),
              "deaths": max(0,after["death"]-before["death"]),
              "new_win": bool(after["success"] and not before["success"])}
    terms={"time":config.time_penalty,"flowers":events["new_flowers"]*config.flower,
           "buttons":events["new_buttons"]*config.button_activation,
           "levers":events["new_levers"]*config.lever_activation,
           "death":events["deaths"]*config.death,
           "win":float(events["new_win"])*config.win}
    return float(sum(terms.values())), {"events":events,"terms":terms}
