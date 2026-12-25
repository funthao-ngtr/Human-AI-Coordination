"""L4 only. Local copy of training.common.ppo with role-specific GAE."""

import numpy as np
import torch
from .l04 import role_gae as compute_gae


def update(model, opt, batch, cfg, rng):
    adv, ret = compute_gae(
        batch["reward"],
        batch["value"],
        batch["next_value"],
        batch["terminated"],
        batch["truncated"],
        batch["duration"],
        batch["trainable"],
        cfg["gamma_tick"],
        cfg["lambda_tick"],
    )
    mask = batch["trainable"]
    if not np.any(mask):
        raise ValueError("A rollout must contain PPO samples")
    obs = torch.from_numpy(batch["obs"][mask])
    actions = torch.from_numpy(batch["actions"][mask]).long()
    old = torch.from_numpy(batch["old_logp"][mask])
    returns = torch.from_numpy(ret[mask])
    advantage = torch.from_numpy(adv[mask])
    advantage = (advantage - advantage.mean()) / (advantage.std(unbiased=False) + 1e-8)
    records = []
    for _ in range(cfg["epochs"]):
        # Fixed minibatch size, final short minibatch retained; no BC samples.
        for start in range(0, len(actions), cfg["minibatch"]):
            # permutation once per epoch below
            if start == 0:
                perm = rng.permutation(len(actions))
            ids = perm[start : start + cfg["minibatch"]]
            logit, v = model(obs[ids])
            dist = torch.distributions.Categorical(logits=logit)
            lp = dist.log_prob(actions[ids])
            lr = lp - old[ids]
            ratio = lr.exp()
            pg = -torch.minimum(
                ratio * advantage[ids],
                ratio.clamp(1 - cfg["ppo_clip"], 1 + cfg["ppo_clip"]) * advantage[ids],
            ).mean()
            vf = (v - returns[ids]).square().mean()
            ent = dist.entropy().mean()
            loss = pg + cfg["value_loss_coef"] * vf - cfg["entropy"] * ent
            if not torch.isfinite(loss):
                raise FloatingPointError("Nonfinite PPO loss")
            opt.zero_grad(set_to_none=True)
            loss.backward()
            norm = torch.nn.utils.clip_grad_norm_(
                model.parameters(), cfg["gradient_clip"], error_if_nonfinite=True
            )
            opt.step()
            with torch.no_grad():
                records.append(
                    dict(
                        loss=float(loss),
                        policy_loss=float(pg),
                        value_loss=float(vf),
                        entropy=float(ent),
                        approx_kl=float(((ratio - 1) - lr).mean()),
                        clip_fraction=float(
                            ((ratio - 1).abs() > cfg["ppo_clip"]).float().mean()
                        ),
                        grad_norm=float(norm),
                    )
                )
    return dict(
        {k: float(np.mean([r[k] for r in records])) for k in records[0]},
        gradient_updates=len(records),
        trainable_samples=int(mask.sum()),
    )
