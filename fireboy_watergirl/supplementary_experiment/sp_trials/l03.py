"""L3: PPO single-factor trials and lever approach."""

VARIANTS = ("baseline", "lr", "entropy", "clip", "epochs", "lever")


def bonus(env, old, new):
    for lever in new["levers"]:
        who = lever["owner"]
        if lever["active"]:
            env.mark("lever_" + who)
        if "lever_" + who not in env.events:
            x = new["players"][who]["rect"][0] + 15
            env.progress(
                "approach_" + who, 1 - abs(x - lever["rect"][0] - 15) / 160, 0.6
            )
    if all(l["active"] for l in new["levers"]):
        env.once("pair", 1.0)
