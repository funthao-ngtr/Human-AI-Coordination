"""L4: redistribute H1N activation/cross/exit credit, keeping the team mean."""

VARIANTS = ("baseline", "individual", "mixed", "hazard", "mixed_hazard", "jump_pulse", "hazard_dense")


def claims(env):
    return (set(env.history.crossed), set(env.history.exits), set(env.shaping.claimed))


def split(env, before, new):
    # For each new claim, move half (mixed) or all of the other role's
    # credit to the responsible role. Team success and potentials stay shared.
    crossed, exits, controls = [a - b for a, b in zip(claims(env), before)]
    earned = dict(fire=0.0, water=0.0)
    for who, _ in crossed:
        earned[who] += 3
    for who in exits:
        earned[who] += 3
    for lever in new["levers"]:
        if "levers:" + lever["id"] in controls:
            earned[lever["owner"]] += 0.5
    return (earned["fire"] - earned["water"]) * (
        1 if env.variant == "individual" else 0.5
    )


def bonus(env, old, new):
    for lever in new["levers"]:
        if lever["active"]:
            env.mark("lever_" + lever["owner"])
    for who, kind in [("water", "lava"), ("fire", "water")]:
        u, _, w, _ = next(o["rect"] for o in new["hazards"] if o["type"] == kind)
        p = new["players"][who]
        x = p["rect"][0]
        dense = env.variant == "hazard_dense"
        if dense and p["on_ground"] and u - 110 <= x <= u - 30:
            env.once("zone_" + who, 0.5)
        if old["players"][who]["on_ground"] and not p["on_ground"] and p["vy"] < 0:
            env.launch[who] = u - 110 <= x <= u - 25 and p["vx"] > 0
            if env.launch[who] and dense:
                env.once("takeoff_" + who, 1.0)
        if env.launch.get(who) and not p["on_ground"]:
            env.progress("flight_" + who, (x + 30 - u) / (w + 30), 1.0 if dense else 0.5)
        if p["on_ground"]:
            if env.launch.get(who) and x >= u + w:
                env.once("safe_" + who, 2.0 if dense else 1.0)
            env.launch[who] = False


def role_gae(
    reward, value, next_value, terminated, truncated, duration, trainable, gamma, lam
):
    """Use the original duration-aware GAE independently on each reward stream."""
    import numpy as np
    from training.common.gae import compute_gae

    if reward.shape != value.shape:
        raise ValueError("Expected one return per role")
    a = np.empty_like(value)
    r = np.empty_like(value)
    for i in range(2):
        adv, ret = compute_gae(
            reward[:, :, i],
            value,
            next_value,
            terminated,
            truncated,
            duration,
            trainable,
            gamma,
            lam,
        )
        a[:, :, i] = adv[:, :, i]
        r[:, :, i] = ret[:, :, i]
    return a, r
