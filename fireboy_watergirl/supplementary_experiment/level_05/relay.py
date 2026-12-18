"""Level 5 relay events, evaluated once per physics tick for either role."""
from environment.transfer_env import TransferEnv

ROLES = ('fire', 'water')
VARIANTS = ('baseline', 'rear', 'full')
# Pre-specified exploratory values, not tuned against evaluation results.
WEIGHTS = dict(front_progress=1., first_pass=0.5, takeover=0.5, return_pass=1.)
HOLD_TICKS = 10


def on_plate(rect, button):
    # Same contact region as the native button detector, including its 8px margin.
    x, y, w, h = rect
    u, v, a, b = button['rect']
    return (button['active'] and x + w > u and x < u + a
            and y + h > v - 8 and y < v + b)


class Relay:
    def __init__(self, state):
        gate, = state['doors']
        plates = {b['id']: i for i, b in enumerate(state['buttons'])}
        self.front = plates['REF1_FRONT_PLATE']
        self.rear = plates['REF1_BACK_PLATE']
        if gate['id'] != 'REF1_GATE':
            raise ValueError('Expected Level 5 relay gate')
        self.left, _, width, _ = gate['closed_rect']
        self.right = self.left + width
        self.start = [state['players'][a]['rect'][0] for a in ROLES]
        self.best_x = self.start.copy()
        self.progress_paid = 0.
        self.first = None
        self.streak = 0
        self.support = [False, False]
        self.events = {}

    def tick(self, old, new):
        """Return new, bounded bonuses. Credit actions using pre-movement support."""
        if new['death'] or 'both' in self.events:
            return {}
        before = [old['players'][a]['rect'] for a in ROLES]
        after = [new['players'][a]['rect'] for a in ROLES]
        now = new['step']
        bonus = {}
        for key, k in [('front', self.front), ('rear', self.rear)]:
            if new['buttons'][k]['active']:
                self.events.setdefault(key, now)
        first = self.first
        plate = old['buttons'][self.front if first is None else self.rear]
        holding = [on_plate(r, plate) for r in before]
        passed = [r[0] >= self.right for r in after]
        if first is not None:
            # Reward a real handoff only while the second agent still needs the gate.
            usable = holding[first] and before[1-first][0] < self.right
            self.streak = self.streak + 1 if usable else 0
            if self.streak >= HOLD_TICKS and 'takeover' not in self.events:
                self.events['takeover'] = now
                bonus['takeover'] = WEIGHTS['takeover']

        # Per-role distance records with a shared cap prevents repeated payment for walking back and forth.
        best_gain = 0.
        for j in range(2):
            if j == first:
                continue
            x, _, w, _ = before[j]
            nx = after[j][0]
            helped = holding[1-j] and not holding[j]
            if first is None and helped and nx > x:
                span = self.right - self.start[j]
                gain = (min(nx, self.right) - self.best_x[j]) / span
                best_gain = max(best_gain, min(gain, 1. - self.progress_paid))
            self.best_x[j] = max(self.best_x[j], nx)
            if nx + w <= self.left:
                self.support[j] = False
            elif x + w <= self.left:
                self.support[j] = helped
            else:
                self.support[j] = self.support[j] and helped
        if best_gain > 0:
            self.progress_paid += best_gain
            bonus['front_progress'] = WEIGHTS['front_progress'] * best_gain
        if first is None:
            if any(passed):
                self.events['first'] = now
                if not all(passed):
                    self.first = passed.index(True)
                    if self.support[self.first]:
                        self.events['first_pass'] = now
                        bonus['first_pass'] = WEIGHTS['first_pass']
                    self.support = [False, False]
        if all(passed):
            self.events['both'] = now
            if (first is not None and self.support[1-first]
                    and 'takeover' in self.events and self.streak >= HOLD_TICKS):
                self.events['return_pass'] = now
                bonus['return_pass'] = WEIGHTS['return_pass']
        return bonus


class RelayEnv(TransferEnv):
    def __init__(self, level_id=5, *, variant='baseline'):
        if level_id != 5 or variant not in VARIANTS:
            raise ValueError('Expected Level 5 and baseline, rear or full')
        super().__init__(level_id)
        self.variant = variant

    def reset(self, **kwargs):
        result = super().reset(**kwargs)
        self.relay = Relay(self.state)
        return result

    def _tick(self, action):
        old = self.state
        reward, term, trunc, info = super()._tick(action)
        bonuses = self.relay.tick(old, self.state)
        for key, amount in bonuses.items():
            if self.variant == 'full' or (self.variant == 'rear' and key in ('takeover', 'return_pass')):
                info['reward_components']['relay_' + key] = amount
                reward += amount
        return reward, term, trunc, info
