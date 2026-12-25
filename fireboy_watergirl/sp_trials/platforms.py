"""Static stepping stones for L6/L7. No action selection, spawn edits or goal coordinates."""

from bisect import bisect_left
from functools import lru_cache
from types import SimpleNamespace
import pygame
from environment.mechanics import Mechanics
from environment.transfer_features import deadly
from game_engine.player import Player

VARIANTS = ("platform_obs", "platform_reward", "platform_full")
ROLES = ("fire", "water")


@lru_cache(None)
def geometry(level, role):
    from environment.levels import read_level

    spec = read_level(level)
    w = spec["world"]["width"]
    g = spec["world"]["ground_y"]
    surfaces = [pygame.Rect(*p) for p in spec["platforms"]] + [pygame.Rect(0, g, w, 1)]
    hazards = [pygame.Rect(*h["rect"]) for h in spec["hazards"] if deadly(role, h)]
    obstacles = [pygame.Rect(*d["rect"]) for d in spec["doors"]]
    obstacles += [pygame.Rect(*e["rect"]) for e in spec["elevators"]]
    engine = Mechanics()
    engine.level = SimpleNamespace(
        width=w,
        ground_y=g,
        doors=[],
        elevators=[],
        crates=[],
        platforms=[SimpleNamespace(rect=r) for r in surfaces[:-1] + obstacles],
    )
    probe = Player(0, 0, (0, 0, 0), role, role)
    speed = probe.speed
    velocity = probe.jump_power
    height = 0
    while velocity < 0:
        velocity += probe.gravity
        height -= round(velocity)
    links = {}
    for src, a in enumerate(surfaces):
        for dst, b in enumerate(surfaces[:-1]):
            if not 0 < a.y - b.y <= height:
                continue
            # Only narrow bridges and adjoining jump edges qualify.
            if min(a.w, b.w) * 2 > max(a.w, b.w):
                continue
            direction = 1 if b.centerx > a.centerx else -1
            # A broad landing may extend past the launch point.
            good = []
            for x in range(
                max(0, a.left - 25, b.left - 300),
                min(w - 30, a.right - 1, b.right + 300) + 1,
                speed,
            ):
                p = Player(x, a.y - 42, (0, 0, 0), role, role)
                p.on_ground = True
                if p.rect.collidelist(hazards + surfaces[:-1] + obstacles) >= 0:
                    continue
                for tick in range(55):
                    engine._move(p, direction, tick < 2)
                    if p.rect.collidelist(hazards) >= 0:
                        break
                    if p.on_ground:
                        if (
                            p.rect.bottom == b.top
                            and min(p.rect.right, b.right) - max(p.rect.left, b.left)
                            >= 10
                        ):
                            good.append(x)
                        break
            if good:
                links[src, dst] = (direction, tuple(good))
    # A bridge has a reachable surface below and above. No route indices are provided.
    bridges = {
        m
        for i, m in links
        for j, k in links
        if m == j
        and surfaces[m].w < min(surfaces[i].w, surfaces[k].w)
        and surfaces[i].y - surfaces[k].y > height
    }
    return (
        surfaces,
        bridges,
        {k: v for k, v in links.items() if bridges.intersection(k)},
    )


def surface(s, role):
    p = s["players"][role]
    if not p["on_ground"]:
        return None
    x, y, w, h = p["rect"]
    if y + h == s["world"]["ground_y"]:
        return len(s["platforms"])
    for i, (u, v, b, _) in enumerate(s["platforms"]):
        if y + h == v and x + w > u and x < u + b:
            return i
    return None


def nearest(zone, x):
    i = bisect_left(zone, x)
    return min(zone[max(0, i - 1) : i + 1], key=lambda z: abs(z - x))


class Steps:
    def __init__(self, level):
        self.level = level
        self.flight = {}
        self.visited = set()

    def tick(self, env, old, new):
        for role in ROLES:
            surfaces, bridges, links = geometry(self.level, role)
            src = surface(old, role)
            dst = surface(new, role)
            p = new["players"][role]
            x = old["players"][role]["rect"][0]
            nx = p["rect"][0]
            if src is not None:
                self.flight.pop(role, None)
                for (a, b), (direction, zone) in links.items():
                    if a != src:
                        continue
                    key = f"{role}_{a}_{b}"
                    gap = nearest(zone, x) - x
                    if gap == 0:
                        env.mark("zone_" + key)
                    if dst == a:
                        score = (
                            lambda v: 1
                            - abs(nearest(zone, v) - v) / new["world"]["width"]
                        )
                        tag = "approach_" + key
                        env.best.setdefault(tag, score(x))
                        env.progress(tag, score(nx), 1.0)
                    if not p["on_ground"] and p["vy"] < 0:
                        self.flight[role] = (a, b)
                        if (
                            gap == 0
                            and (nx - x) * direction > 0
                            and not old["players"][role]["jump_held"]
                        ):
                            env.once("takeoff_" + key, 0.5)
            elif dst is not None:
                a, b = self.flight.pop(role, (None, None))
                if dst == b:
                    label = "step" if b in bridges else "upper"
                    env.once(f"{label}_{role}_{a}_{b}", 2.0 if b in bridges else 3.0)
                    if a in bridges:
                        self.visited.add((role, b))
                        if all((r, b) in self.visited for r in ROLES):
                            env.once(f"pair_upper_{b}", 2.0)

    def features(self, s, role):
        surfaces, bridges, links = geometry(self.level, role)
        p = s["players"][role]
        x, y, w, h = p["rect"]
        src = surface(s, role)
        if src is None:
            src = self.flight.get(role, (None, None))[0]
        vals = [
            src in bridges,
            src is not None,
            role in self.flight,
            not p["jump_held"],
        ]
        for (a, b), (direction, zone) in links.items():
            if a == src:
                gap = nearest(zone, x) - x
                t = surfaces[b]
                return vals + [
                    1,
                    b in bridges,
                    direction,
                    (t.centerx - x - w / 2) / 1750,
                    (y + h - t.y) / 150,
                    t.w / 1750,
                    gap / 1750,
                    max(-1, min(1, gap / 100)),
                    gap == 0 and p["on_ground"],
                    (zone[0] - x) / 1750,
                    (zone[-1] - x) / 1750,
                    p["on_ground"] and not p["jump_held"] and gap == 0,
                ]
        return vals + [0] * 12
