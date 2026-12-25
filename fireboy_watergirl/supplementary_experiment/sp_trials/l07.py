"""Central Lift: two independent lever switches, OR activation."""

VARIANTS = (
    "baseline",
    "no_nav",
    "lift",
    "features",
    "path",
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
STARTS = (72, 116, 208, 240, 284, 362, 480, 550, 630, 842, 934)
ROUTE = ((None, 0, 0), (3, 190, 350), (2, 370, 190))


def target(env, s, who):
    from .navigation import next_surface

    k = env.stage[who]
    x = s["players"][who]["rect"][0]
    if k == 0:
        if env.riding(s, who):
            if s["elevators"][0]["rect"][1] <= 880:
                return 980, 875, 1
            return 850, 863, 0
        other = "water" if who == "fire" else "fire"
        if env.riding(s, other):
            return 740, 1085, 0
        if s["levers"][0]["active"]:
            return 650, 1085, -1
        if x < 600 and s["players"][who]["on_ground"]:
            return 620, 1085, 1
        return 840, 1073, 1
    if k == 1:
        other = "water" if who == "fire" else "fire"
        if x > 900 and not env.stage[other]:
            return (1010 if env.riding(s, other) else 940), 875, 0
        if x > 900:
            if x >= 1050 or not s["players"][who]["on_ground"]:
                return 840, 863, -1
            return 1070, 875, -1
        if x > 630:
            return 670, 875, -1
    if k == 3:
        if env.color_trial:
            return None
        if env.handoff and not env.passed(who):
            return env.handoff.target(env, s, who), env.handoff.pair.floor, 0
        if not env.passed(who):
            return env.button_target(s, who), 665, 0
        if env.must_hold(who):
            if env.handoff:
                return env.handoff.target(env, s, who), env.handoff.pair.floor, 0
            return 1200, 665, 0
        return env.exit_target(s, who)
    return next_surface(env, s, who, ROUTE[k])


def lift(env, old, s):
    lift = s["elevators"][0]
    y = lift["rect"][1]
    prev = old["elevators"][0]["rect"][1]
    start, end = lift["start_y"], lift["end_y"]
    if prev != start and y == start and sum(k > 0 for k in env.stage.values()) == 1:
        env.once("reset_lift", 0.5)
    for a, b in [("fire", "water"), ("water", "fire")]:
        if env.stage[a]:
            continue
        x, foot, w, h = s["players"][a]["rect"]
        foot += h
        if env.riding(s, a) and y == start:
            env.once("board_" + a, 0.5)
        # Reconstruct riders using the same tolerance as Mechanics.advance.
        if (
            y < prev
            and not env.riding(s, a)
            and s["step"] - env.last_ride.get(a, -100) > 55
        ):
            env.trips.pop(a, None)
        if y < prev and env.riding(s, a):
            if prev == start:
                env.trips[a] = False
            helper = env.native.tracker._support(lift["id"], env.native.players, a)
            if helper:
                env.trips[a] = True
                env.once("assisted_" + a, 1.0)
                env.progress("carried_" + a, (start - y) / (start - end), 1.0)
            env.last_ride[a] = s["step"]
        if (y > prev and env.riding(s, a)) or foot >= 1085:
            env.trips.pop(a, None)
            env.last_ride.pop(a, None)
        if env.surface(s, a) in (0, 1):
            if env.trips.get(a) and s["step"] - env.last_ride[a] <= 55:
                env.once("delivery_" + a, 2.0)
            env.once("land_" + a, 0.5)
    if all(env.surface(s, a) in (0, 1) for a in env.stage):
        env.once("both_landed", 2.0)
