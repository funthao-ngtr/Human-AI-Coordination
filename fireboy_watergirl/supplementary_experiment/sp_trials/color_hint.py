"""Colour equality only. No button-to-door wiring, roles or traversal order."""
from environment.transfer_features import CAPS, GROUPS, ROW, encode
from environment.transfer_reward import H1NHistory

VARIANTS = ("platform_color", "platform_blind")
START = 24 + ROW * sum(CAPS[g] for g in GROUPS[:GROUPS.index("buttons")])


def masked(s):
    # Do not mutate the simulator. Only it should execute the true wiring.
    return dict(s, buttons=[dict(b, targets=[]) for b in s["buttons"]])


class Shaping(H1NHistory):
    def __init__(self, s):
        super().__init__(masked(s))

    def update(self, old, new):
        # No privileged setup potential or wired-button activation bonus.
        return super().update(masked(old), masked(new))


def order(objects, player):
    # Mirror H1N's dynamic row order including original-index tie breaking.
    x, y, w, h = player["rect"]
    def distance(i):
        u, v, a, b = objects[i]["rect"]
        return ((u+a/2-x-w/2)**2 + (v+b/2-y-h/2)**2, i)
    return sorted(range(len(objects)), key=distance)


def observe(s, history, level, show):
    # true_state and live render objects have the same native iteration order.
    data = encode(masked(s), history, "general")
    out = dict(zip(("fire", "water"), data))
    if show:
        for role, row in out.items():
            player = s["players"][role]
            doors = order(s["doors"], player)
            for slot, i in enumerate(order(s["buttons"], player)):
                color = level.buttons[i].color_name
                # Reuse button on_direction + target dx,dy,present columns.
                start = START + slot * ROW + 11
                row[start:start+4] = 0
                for j, k in enumerate(doors):
                    row[start+j] = bool(color) and color == level.doors[k].color_name
    return out


def record(env, s):
    # Diagnostics only. These events do not feed the actor or shaping.
    for i, plate in enumerate(s["buttons"]):
        if plate["active"]:
            env.mark(f"button_{i}_active")
    for i, door in enumerate(s["doors"]):
        if door["open_fraction"] > 0:
            env.mark(f"door_{i}_moving_or_open")
    for event in env.native.tracker.events:
        if event.kind == "cooperation" and event.id.startswith("door:"):
            env.mark("supported_" + event.id)
