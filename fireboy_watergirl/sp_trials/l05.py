"""Keep the two original L5 arms. relay also tracks the second approach."""

from supplementary_experiment.failure_analysis.level_05.relay import Relay, on_plate, ROLES

VARIANTS = (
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
