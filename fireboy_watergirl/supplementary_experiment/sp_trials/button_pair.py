"""Same-colour pressure-plate handoff for rightward crossings on L6/L7."""
from dataclasses import dataclass
from functools import lru_cache
from environment.levels import read_level

ROLES = ("fire", "water")
VARIANT = "platform_button"


@dataclass(frozen=True)
class Pair:
    door: int
    front: int
    rear: int
    floor: int
    color: str


def detect(layout, state):
    # Native true_state omits colour. Match metadata by ID, never by array order.
    colors = {g: {o["id"]: o.get("color") for o in layout[g]}
              for g in ("buttons", "doors")}
    pairs = []
    for j, door in enumerate(state["doors"]):
        key = door["id"]
        color = colors["doors"].get(key)
        if not color or state["target_modes"].get(key) != "any":
            continue
        x, y, w, h = door["closed_rect"]
        plates = [(i, b) for i, b in enumerate(state["buttons"])
                  if key in b["targets"]]
        if len(plates) != 2:
            continue
        if any(colors["buttons"].get(b["id"]) != color or
               b["required_players"] != 1 or b["owner"] != "any" or
               b["rect"][1] + b["rect"][3] != y + h for _, b in plates):
            continue
        (front, left), (rear, right) = sorted(plates, key=lambda t: t[1]["rect"][0])
        if left["rect"][0] + left["rect"][2] <= x and right["rect"][0] >= x + w:
            pairs.append(Pair(j, front, rear, y + h, color))
    return pairs


@lru_cache(None)
def metadata(level):
    return read_level(level)


class Handoff:
    def __init__(self, s):
        pairs = detect(metadata(s["level_id"]), s)
        if len(pairs) != 1 or len(s["buttons"]) > 2:
            raise ValueError("Expected one unambiguous colour-matched button pair")
        self.pair = pairs[0]
        self.keeper = None
        self.ready = False
        self.streak = 0

    def together(self, s):
        def here(p):
            _, y, _, h = p["rect"]
            return p["on_ground"] and y + h == self.pair.floor
        return all(here(p) for p in s["players"].values())

    def target(self, env, s, a):
        # A plate holder waits until the other player has taken over.
        p = self.pair
        if env.first:
            rear = a == env.first or env.on_button(s, env.first, p.rear)
        else:
            rear = self.keeper is not None and self.keeper != a
        x, _, w, _ = s["buttons"][p.rear if rear else p.front]["rect"]
        if env.first and a != env.first and rear:
            gate = s["doors"][p.door]["closed_rect"]
            return gate[0] + gate[2] + 30
        return x + (w - s["players"][a]["rect"][2]) / 2

    def tick(self, env, old, s):
        p = self.pair
        if not self.ready and self.together(s):
            self.ready = True
            env.mark("pair_ready")
        if not self.ready or "both_passed" in env.events:
            return
        if not env.first:
            holders = [a for a in ROLES if env.on_button(s, a, p.front)]
            if self.keeper not in holders:
                self.streak = 0
                self.keeper = holders[0] if holders else None
            if self.keeper:
                env.once("front_held", .5)
                self.streak += 1
                if self.streak >= 10:
                    env.once("front_wait", .5)
            else:
                self.streak = 0
        elif not env.passed("water" if env.first == "fire" else "fire"):
            a = env.first
            gate = s["doors"][p.door]["closed_rect"]
            start = gate[0] + gate[2]
            x, y, w, h = s["players"][a]["rect"]
            bx, _, bw, _ = s["buttons"][p.rear]["rect"]
            if y + h == p.floor and s["players"][a]["on_ground"]:
                env.progress("rear_approach", (x-start)/(bx+(bw-w)/2-start), 1.5)
            if env.on_button(s, a, p.rear):
                env.once("rear_held", .5)
                if self.keeper and env.on_button(s, self.keeper, p.front):
                    env.once("handoff_overlap", .5)
        env.relay_tick(old, s)
        if "both_passed" in env.events and all(
            k in env.events for k in ("front_pass", "takeover", "rear_pass")
        ):
            env.once("supported_relay", 1.)

    def features(self, env, s, a, b):
        p = self.pair
        x, y, w, h = s["players"][a]["rect"]
        gate = s["doors"][p.door]
        def delta(i):
            u, _, width, _ = s["buttons"][i]["rect"]
            return (u + width/2 - x - w/2) / s["world"]["width"]
        return [
            1, self.ready, (p.floor-y-h)/s["world"]["height"],
            delta(p.front), delta(p.rear), gate["open_fraction"],
            env.on_button(s, a, p.front), env.on_button(s, b, p.front),
            env.on_button(s, a, p.rear), env.on_button(s, b, p.rear),
            self.keeper == a, self.keeper == b, env.first == a, env.first == b,
            min(env.hold / 10, 1), "both_passed" in env.events,
        ]
