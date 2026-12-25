"""Loopback. Each (surface index, preferred landing x, launch x) is map-specific."""

VARIANTS = (
    "baseline",
    "no_nav",
    "gamma",
    "path",
    "features",
    "path_features",
    "relay",
    "full",
    "curriculum",
    "platform_obs",
    "platform_reward",
    "platform_full",
    "platform_button",
    "platform_color",
    "platform_blind",
)
ROUTE = (
    (3, 1580, 1430),
    (0, 1420, 1580),
    (4, 160, 310),
    (1, 320, 160),
    (5, 1580, 1470),
    (2, 1420, 1580),
)
# Tick offsets from a physically replayed trajectory, excluding terminal.
STARTS = (268, 346, 580, 654, 848, 976, 1116, 1200, 1256, 1340)


def target(env, s, who):
    from .navigation import next_surface

    p = s["players"][who]
    k = env.stage[who]
    if k == 2:
        for edge in (1260, 660):
            if p["rect"][0] > edge - 30:
                return edge, 925, -1
    if k == 4:
        if env.color_trial:
            return None
        if env.handoff and not env.passed(who):
            return env.handoff.target(env, s, who), env.handoff.pair.floor, 0
        if not env.passed(who):
            return env.button_target(s, who), 715, 0
        if env.must_hold(who):
            if env.handoff:
                return env.handoff.target(env, s, who), env.handoff.pair.floor, 0
            return 1070, 715, 0
        if p["rect"][0] < 1310:
            return 1260, 715, 1
    if k == 6:
        if not s["levers"][0]["active"]:
            return (1360 if "left_of_lever_" + who in env.events else 1150), 505, 0
        if p["rect"][0] > 1310:
            return 1350, 505, -1
        return env.exit_target(s, who)
    return next_surface(env, s, who, ROUTE[k])
