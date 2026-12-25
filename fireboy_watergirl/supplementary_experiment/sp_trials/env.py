"""Independent, instrumented Self-play environments. No changes to formal modules."""

from copy import deepcopy
from functools import lru_cache
from environment.transfer_env import TransferEnv
from environment.transfer_features import GAMMA
from . import platforms, button_pair, color_hint
from . import l03, l04, l05, l06, l07, navigation, routes

LEVELS = {3: l03, 4: l04, 5: l05, 6: l06, 7: l07}
ROLES = ("fire", "water")
LONG_GAMMA = 0.999
PLATFORM = (*platforms.VARIANTS, button_pair.VARIANT, *color_hint.VARIANTS)
CURRICULA = ("curriculum", *PLATFORM)
SPLIT = ("individual", "mixed", "mixed_hazard")


class Trial(TransferEnv):
    def __init__(self, level_id, variant, training=True):
        if variant not in LEVELS[level_id].VARIANTS:
            raise ValueError((level_id, variant))
        super().__init__(level_id)
        self.variant = variant
        self.color_trial = variant in color_hint.VARIANTS
        self.training = training
        if training and variant == l05.SHORT:
            # Native timeout sets truncated, so the PPO critic still bootstraps.
            self.native.max_steps = self.max_steps = l05.TRAIN_LIMIT
        self.prefix = 0
        self.offsets = []
        self.finished = []
        self.extra = (
            variant in ("features", "path_features", "full", *CURRICULA)
            and level_id >= 6
        )

    def reset(self, **kw):
        if self.prefix:
            if not self.training or self.variant not in CURRICULA:
                raise ValueError("Only training curriculum can use a prefix")
            offsets = self.offsets
            restored = deepcopy(bank(self.level_id, self.variant)[self.prefix])
            self.__dict__.update(
                restored.__dict__,
                prefix=self.prefix,
                offsets=offsets,
                finished=self.finished,
            )
            return self.observe(), dict(
                true_state=self.state, duration=0, physics_ticks=self.prefix
            )
        self.steps_detector = (
            platforms.Steps(self.level_id)
            if self.variant in PLATFORM
            else None
        )
        self.events = {}
        self.best = {}
        self.launch = {}
        self.stage = dict(fire=0, water=0)
        self.trips = {}
        self.last_ride = {}
        self.first = None
        self.hold = 0
        self.support = {a: False for a in ROLES}
        self.ready = False
        super().reset(**kw)
        if self.color_trial:
            self.shaping = color_hint.Shaping(self.state)
        if self.level_id == 5:
            self.relay = l05.Relay(self.state)
        self.handoff = button_pair.Handoff(self.state) if self.variant == button_pair.VARIANT else None
        self.ready = True
        return self.observe(), dict(true_state=self.state, duration=0, physics_ticks=0)

    def observe(self):
        if self.color_trial:
            o = color_hint.observe(self.state, self.history, self.native.level,
                                   self.variant == "platform_color")
        else:
            o = super().observe()
        if self.extra and self.ready:
            # The last platform slot is padding for both maps (6 and 4 platforms).
            if len(self.state["platforms"]) >= 8:
                raise ValueError("No spare platform slot")
            for a, b in (ROLES, ROLES[::-1]):
                if self.variant in ("platform_obs", "platform_full", button_pair.VARIANT, *color_hint.VARIANTS):
                    if len(self.state["platforms"]) > 6:
                        raise ValueError("No spare observation slot")
                    o[a][120:136] = self.steps_detector.features(self.state, a)
                if self.handoff:
                    # Unused third row of the button group (24 + 8*16 + 4*16 + 2*16).
                    o[a][248:264] = self.handoff.features(self, self.state, a, b)
                o[a][136:152] = navigation.features(self, self.state, a, b)
        return o

    def mark(self, key):
        self.events.setdefault(key, self.state["step"])

    def pay(self, key, value):
        if self.enabled and self.training and value:
            self.parts["extra_" + key] = float(value)

    def once(self, key, value):
        if key not in self.events:
            self.mark(key)
            self.pay(key, value)

    def progress(self, key, fraction, cap):
        prev = self.best.get(key, 0.0)
        now = min(1.0, max(prev, fraction))
        if now > prev:
            self.pay(key, (now - prev) * cap)
            self.best[key] = now

    @staticmethod
    def surface(s, a):
        p = s["players"][a]
        x, y, w, h = p["rect"]
        if p["on_ground"]:
            for i, (u, v, b, _) in enumerate(s["platforms"]):
                if y + h == v and x + w > u and x < u + b:
                    return i
        return -1

    @staticmethod
    def riding(s, a):
        if not s["elevators"]:
            return False
        x, y, w, h = s["players"][a]["rect"]
        u, v, b, _ = s["elevators"][0]["rect"]
        return abs(y + h - v) <= 4 and x + w > u and x < u + b

    def passed(self, a):
        return "through_" + a in self.events

    @staticmethod
    def on_button(s, a, i):
        return l05.on_plate(s["players"][a]["rect"], s["buttons"][i])

    def button_target(self, s, a):
        front, rear = s["buttons"]
        if self.first or any(self.on_button(s, b, 0) for b in ROLES if b != a):
            return rear["rect"][0] + 10
        return front["rect"][0] + 10

    def must_hold(self, who):
        return self.first == who and not all(self.passed(a) for a in ROLES)

    def exit_target(self, s, a):
        x, y, _, h = next(g["rect"] for g in s["goals"] if g["owner"] == a)
        return x, y + h, 0

    def relay_tick(self, old, s):
        # Only count passage inside the aperture, not running below the gate.
        pair = self.handoff.pair if self.handoff else None
        door, front, rear = (pair.door, pair.front, pair.rear) if pair else (0, 0, 1)
        u, v, w, h = s["doors"][door]["closed_rect"]
        right = u + w
        first = self.first
        if first and not all(self.passed(a) for a in ROLES):
            self.hold = self.hold + 1 if self.on_button(old, first, rear) else 0
            if self.hold >= 10:
                self.once("takeover", 0.5)
        for a, b in (ROLES, ROLES[::-1]):
            if self.passed(a):
                continue
            x, y, width, height = s["players"][a]["rect"]
            ox, oy, _, _ = old["players"][a]["rect"]
            inside = v <= y <= v + h - height and v <= oy <= v + h - height
            idx = rear if first else front
            help_ok = self.on_button(old, b, idx) and not self.on_button(old, a, idx)
            phase = "rear" if first else "front"
            if inside and help_ok and x > ox:
                self.progress(phase + "_progress", (x - u + 250) / (250 + w), 1.0)
            if not inside or x + width <= u:
                self.support[a] = False
            elif ox + width <= u:
                self.support[a] = help_ok
            else:
                self.support[a] &= help_ok
            if inside and ox < right <= x:
                self.mark("through_" + a)
                if not self.first:
                    self.first = a
                if self.support[a]:
                    self.once(phase + "_pass", 1.0 if not first else 1.5)
        if all(self.passed(a) for a in ROLES):
            self.once("both_passed", 1.0)

    def _tick(self, action):
        old = self.state
        l, v = self.level_id, self.variant
        # Repeat horizontal motion, release the jump bit on tick two.
        if v == "jump_pulse" and self.substep == 1:
            action = tuple(int(a) % 3 for a in action)
        if l == 4:
            before = l04.claims(self)
        base, t, q, info = super()._tick(action)
        s = self.state
        self.parts = info["reward_components"]
        if self.training and v == "gamma":
            # Keep the potential difference and the action repeat consistent with GAE.
            self.parts["subgoal_progress"] += (LONG_GAMMA - GAMMA) * self.shaping.phi
            self.adjusted += LONG_GAMMA**self.substep * sum(self.parts.values())
        if l == 4 and v in SPLIT and self.training:
            self.delta += GAMMA**self.substep * l04.split(self, before, s)
        self.substep += 1
        if not s["death"]:
            if l == 3:
                self.enabled = v == "lever"
                l03.bonus(self, old, s)
            if l == 4:
                self.enabled = v in ("hazard", "mixed_hazard", "hazard_dense")
                l04.bonus(self, old, s)
            if l == 5:
                self.enabled = v in ("rear", "full", "relay", "relay_lr", *l05.COMPLETE)
                l05.advance(self, old, s)
                if not self.training and v in ("relay_complete_lr", l05.SHORT):
                    l05.diagnostics(self, old, s)
            if l >= 6:
                full = v in ("full", *CURRICULA)
                if l == 7:
                    self.enabled = full or v == "lift"
                    l07.lift(self, old, s)
                self.enabled = full or v == "relay"
                if self.color_trial:
                    color_hint.record(self, s)
                elif self.handoff:
                    self.handoff.tick(self, old, s)
                else:
                    self.relay_tick(old, s)
                self.enabled = full or v in ("path", "path_features")
                if self.training and (self.enabled or v == "no_nav"):
                    self.parts["navigation_progress"] = 0.0
                navigation.floors(self, old, s)
                if self.steps_detector:
                    self.enabled = v in ("platform_reward", "platform_full", button_pair.VARIANT, *color_hint.VARIANTS)
                    self.steps_detector.tick(self, old, s)
        return (float(sum(self.parts.values())) if self.training else base), t, q, info

    def step(self, action):
        self.adjusted = 0.0
        self.delta = 0.0
        self.substep = 0
        obs, re, t, q, info = super().step(action)
        if self.training and self.variant == "gamma":
            re = self.adjusted
            info.update(
                discount=LONG_GAMMA ** info["duration"],
                trace_discount=(LONG_GAMMA * 0.95) ** info["duration"],
            )
        if self.level_id == 4 and self.training and self.variant in SPLIT:
            self.offsets.append(self.delta)
        if self.training and (t or q):
            self.finished.append(
                {k: t - self.prefix for k, t in self.events.items() if t > self.prefix}
            )
        return obs, re, t, q, info


@lru_cache(maxsize=2)
def bank(level, variant="curriculum"):
    """Materialize exact native histories once, with no demonstration gradients."""
    env = Trial(level, variant)
    env.reset(seed=0)
    states = {}
    for pair in routes.actions(level):
        env.step(pair)
        tick = env.state["step"]
        if tick in LEVELS[level].STARTS:
            states[tick] = deepcopy(env)
        if env.done:
            break
    if not env.state["success"] or len(states) != len(LEVELS[level].STARTS):
        raise RuntimeError(
            "Native trajectory changed. Check the level snapshot and physics."
        )
    env.close()
    return states
