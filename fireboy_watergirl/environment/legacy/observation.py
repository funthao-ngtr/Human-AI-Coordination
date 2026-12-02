"""Observation functions; by default both agents share all public game state."""
import copy


def observation(state, mode="shared"):
    if mode == "shared":
        # Exclude terminal labels from policy input; retain all public geometry.
        return {k:copy.deepcopy(v) for k,v in state.items() if k not in ("success", "death", "done")}
    if mode == "individual":
        base = observation(state, "shared")
        return {p: {**copy.deepcopy(base), "self": p} for p in ("fire", "water")}
    raise ValueError("mode must be shared or individual")
