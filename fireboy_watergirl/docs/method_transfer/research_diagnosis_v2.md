# V2 — Research-based diagnosis (Task 5.3)
Updated 13 December 2026. V1 preliminary experiments are archived in [experiment log](../../results/preliminary_v1/EXPERIMENT_LOG.md). V2 replaces the previous plan to keep tuning reward empirically. V3 will be official implementation/evaluation only after diagnosis, verification and reward freeze.

## Current question
Why does PPO struggle to learn reliable movement/jumping on Fireboy & Watergirl despite limited coordination successes? Reward adjustments alone did not establish a successful Level 1 policy. Distinguish reward objective, observation representation, action timing, exploration, PPO optimization and environment parity. Do not assume that any single cause is established.

## Existing diagnostic evidence
Source supplied by user: FWG_V6_Diagnostic.zip, RESULTS.md (legacy label V6; now V2 diagnostic). Local CPU PyTorch/NumPy, simplified flat-ground simulation, single agent, single hazard, seed 0. Native gate NOT_RUN. No human data. No original engine change.
- Conditional random jump probe, 10,000 trials per repeat, Fireboy at x=290, grounded, first block RIGHT_JUMP then random actions. Repeat 1: 0 crosses/2686 deaths; 2: 1/3771; 4: 99/4689; 8: 624/5546. Not full-episode success; persistence changes both crossing and death.
- Controlled PPO at repeat 4 and same reward: S1 absolute, 500163 ticks, 1 training success, greedy 0/200, stochastic 0/200 (200 timeout). S4 relative, 500196 ticks, 5679 training successes, greedy 200/200, stochastic 184/200 (16 deaths). Policy decisions 125056 vs 129984; input width differs. Supports a representation bottleneck in the simplified task, not a definitive causal claim for full original observation or native game.
- Short probes at ~100k ticks: S0 absolute/repeat1/sparse 0/100 both modes; S5 relative/repeat8/sparse 0/100 greedy, 3/100 stochastic; S6 same with displacement shaping 0/100 greedy, 2/100 stochastic. Not directly comparable with 500k runs. Interrupted longer sweep not final evidence.

## Work plan
1. Literature review: platformer RL, relative/object-centric representation, temporal abstraction/action repeat, exploration and credit assignment; record paper and implementation links and distinguish direct reproduction vs adaptation.
2. Audit native observation (including jump_held/on_ground/vy, role, relative geometry, scaling, object masks), action edge semantics, physics, rewards, termination, rollout/GAE/PPO. Compare to pinned Overcooked RLlib upstream 739950a079cdaed5a44fcc662efc40244c205d06 and project reference; differences alone do not establish bugs.
3. Controlled diagnostic tests: reproduce simplified absolute/relative comparison with seeds 1,2; match input capacity where possible; isolate repeat and representation; track both physics ticks and policy decisions. Analyze failure trajectories and checkpoint logits. Verify native parity first; no scripted traces for training.
4. Native Level 1: paired observation-only ablation, then independent temporal exploration ablation, with original action/physics/human data compatibility preserved or explicitly documented. Use fixed evaluation objective and comparable budgets, report greedy/stochastic and skill events. No held-out 9–10 tuning.
5. Validate promising methods on train levels and multiple seeds; audit collector/BC compatibility before freezing reward and PPO. Formal SP vs PPO-BC remains pending. Separate V1 findings from V2 evidence.

## Constraints
Do not change jump controls solely to rescue training. Action repeat may change decision frequency and reward discounting, and requires explicit compatibility evaluation for human trajectories/BC. Do not infer generalization from simplified single-seed evidence. Record exact commits, budgets, configs, eval seeds, time estimates and artifact paths. V1 G5/G6 notebooks were prepared but completed output unavailable; they are not certified completed. V2 diagnostic evidence above is a summary of supplied RESULTS.md, not a new run or independent reproduction. Raw ZIP and diagnostic code not uploaded in this commit.
