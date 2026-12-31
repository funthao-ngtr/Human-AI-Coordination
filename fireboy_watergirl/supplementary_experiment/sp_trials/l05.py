"""Keep the two original L5 arms. relay also tracks the second approach."""

from supplementary_experiment.failure_analysis.level_05.relay import Relay, on_plate, ROLES

SHORT = "relay_complete_lr_900"
TRAIN_LIMIT = 900
COMPLETE = ("relay_complete", "relay_complete_lr", SHORT)

VARIANTS = (
    *COMPLETE,
    "baseline",
    "rear",
    "full",
    "relay",
    "lr",
    "entropy",
    "clip",
    "epochs",
    "relay_lr",
)


def advance(env, old, new):
    r = env.relay
    first = r.first
    was_done = "both" in r.events
    extra = r.tick(old, new)
    for k, t in r.events.items():
        env.events.setdefault(k, t)
    for k, v in extra.items():
        if env.variant != "rear" or k in ("takeover", "return_pass"):
            env.pay(k, v)
    if env.variant in ("full", "rear") or was_done or new["death"]:
        return
    if env.variant in COMPLETE and "both" not in r.events:
        if "front" not in r.events:
            front = new["buttons"][r.front]["rect"][0]
            best = max((new["players"][a]["rect"][0] - start) /
                       (front - 30 - start) for a, start in zip(ROLES, r.start))
            env.progress("front_approach", best, 0.5)
        else:
            env.progress("front_approach", 1.0, 0.5)
        if r.first is not None:
            rear = new["buttons"][r.rear]
            x = new["players"][ROLES[r.first]]["rect"][0]
            # First crosser only. Pay for new best progress to plate center.
            target = rear["rect"][0] + rear["rect"][2] / 2 - 15
            env.progress("rear_approach", (x - r.right) / (target - r.right), 1.5)
            if on_plate(new["players"][ROLES[r.first]]["rect"], rear):
                env.once("rear_contact", 0.5)
    if first is not None:
        rear = old["buttons"][r.rear]
        helper = old["players"][ROLES[first]]["rect"]
        other = ROLES[1 - first]
        x = old["players"][other]["rect"][0]
        nx = new["players"][other]["rect"][0]
        if on_plate(helper, rear) and nx > x:
            env.progress(
                "second_progress",
                (nx - old["buttons"][r.front]["rect"][0])
                / (r.right - old["buttons"][r.front]["rect"][0]),
                1.0,
            )
        if "return_pass" in extra:
            env.once("both_supported", 1.0)


def diagnostics(env, old, new):
    """Evaluation only. No observation, reward or action changes."""
    gate = new["doors"][0]
    left = gate["closed_rect"][0]
    for who in ROLES:
        p = new["players"][who]
        x, _, w, _ = p["rect"]
        if p["at_goal"]:
            env.mark("goal_" + who)
        elif old["players"][who]["at_goal"]:
            env.mark("left_goal_" + who)
        if x < old["players"][who]["rect"][0] - 5:
            env.mark("backward_displacement_" + who)
        if x + w >= left:
            env.mark("gate_edge_" + who)
    if all(new["players"][a]["rect"][0] + new["players"][a]["rect"][2] == left
           for a in ROLES) and not gate["open_fraction"]:
        env.mark("both_at_closed_gate")
    if all("goal_" + a in env.events for a in ROLES):
        env.mark("both_visited_goals")
