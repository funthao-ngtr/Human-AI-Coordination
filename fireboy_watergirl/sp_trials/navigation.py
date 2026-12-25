"""Geometry plus explicit routes for levels 6 and 7. No action overrides."""

from . import l06, l07


def next_surface(env, s, who, node):
    i, land, launch = node
    x = s["players"][who]["rect"][0]
    y = s["platforms"][i][1]
    if abs(x - launch) > 25 and s["players"][who]["on_ground"]:
        return launch, y, 1 if land > launch else -1
    return land, y, 1 if land > launch else -1


def floors(env, old, s):
    spec = l06 if env.level_id == 6 else l07
    for a in env.stage:
        k = env.stage[a]
        surface = env.surface(s, a)
        if k < len(spec.ROUTE) and (
            surface == spec.ROUTE[k][0]
            if spec.ROUTE[k][0] is not None
            else surface in (0, 1)
        ):
            env.stage[a] += 1
            env.once(f"floor_{a}_{k+1}", 1.0)
        if (
            env.level_id == 6
            and env.stage[a] == 6
            and s["players"][a]["rect"][0] <= 1170
        ):
            env.mark("left_of_lever_" + a)
        waypoint = spec.target(env, s, a)
        if waypoint is None:
            continue
        x, y, d = waypoint
        # Bounded, non-repeatable approach credit for each waypoint.
        p = s["players"][a]["rect"]
        if k == env.stage[a]:
            oldp = old["players"][a]["rect"]
            dist = lambda q: abs(q[0] - x) + abs(q[1] + q[3] - y)
            key = f"route_{a}_{k}_{x}"
            env.best.setdefault(key, 1 - min(1.0, dist(oldp) / 1600))
            env.progress(key, 1 - dist(p) / 1600, 2.0)
    if env.level_id == 6 and s["levers"][0]["active"]:
        env.once("last_lever", 1.0)


def features(env, s, a, b):
    spec = l06 if env.level_id == 6 else l07
    waypoint = spec.target(env, s, a)
    if waypoint is None:
        return [0] * 8 + [env.riding(s, a), env.riding(s, b)] + [0] * 6
    x, y, d = waypoint
    p = s["players"][a]
    u, v, _, h = p["rect"]
    surf = env.surface(s, a)
    front, rear = (env.handoff.pair.front, env.handoff.pair.rear) if env.handoff else (0, 1)
    common = [
        (surf + 1) / 8,
        env.stage[a] / 6,
        env.stage[b] / 6,
        (x - u) / 1600,
        (y - v - h) / 600,
        max(-1, min(1, (x - u) / 120)),
        abs(x - u) <= 25,
        d,
        env.riding(s, a),
        env.riding(s, b),
    ]
    if env.color_trial:
        return common + [0] * 6
    return common + [
        env.passed(a),
        env.passed(b),
        env.on_button(s, a, front),
        env.on_button(s, a, rear),
        env.on_button(s, b, front),
        env.on_button(s, b, rear),
    ]
