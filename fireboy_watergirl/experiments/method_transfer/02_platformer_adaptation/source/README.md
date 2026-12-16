# V2.3 — Multi-layout learnability screening

## Scope
V2.2 user result: N1 native Level 1 seed 0 at 2M ticks, greedy 100/100 and stochastic 80/100. This phase tests whether that exact candidate can learn other skills. V2.4 is deferred. No configuration freeze, no BC/HProxy, no automatic training on Levels 4, 6, 8 or seeds 1/2. No rollout on held-out Levels 9/10.

## Kaggle
Import self-contained FWG_V2_3_Kaggle.ipynb, CPU, Internet on, Run All. No Add Input. Pinned repo commit dcf839f97217347a19d49a2a443af377f2faa492. Default LEVELS=[1,2,3,5,7], seed=0, 5M joint physics ticks per independent random-initialized run. Can run a subset in separate sessions (results not automatically merged). No resume from partial checkpoints. SMOKE=True is a short plumbing test on first selected level; GATE_ONLY=True checks environment only. Neither is evidence of learning.

## Frozen V2.2 candidate
Unchanged native_v2.py, 664-d general encoder, shared 64x64 tanh policy, 64 envs, rollout 64 decisions, 4 epochs, minibatch target 512, Adam lr .0003, entropy .01, value coefficient .5, grad clip .5, PPO clip .2. Repeat 4; tick gamma .995 and lambda .95, discounted block reward, bootstrap at truncation. Native physics unchanged. Horizon 1800 ticks L1, 3600 for other levels (scripted L6 takes 2449 ticks; L7 1400). Shared success +30, first exit +3 per role, first verified deadly-pool jump +3 per role/pool, interaction +1, cooperation +2. Signed horizontal progress only L1. Death ends episode but no explicit penalty; no timeout penalty or direct jump bonus. No flower reward. No use of human data or scripted demonstrations during training.

## Checks and outputs
1. Native Level 1 parity and general smoke on training layouts; held-out metadata only.
2. Replay existing train-level scripted actions at repeat 1; skip corresponding training on replay mismatch. Also project representative traces to repeat 4 using first action or per-role majority in each block, for diagnosis only. Failure of such projection does NOT prove no repeat-4 solution exists; do not use it to exclude a layout or tune on test data.
3. Train each selected representative independently. Evaluate at first update >=2M (30 episodes/mode) and final 5M (100/mode). Tick budget may overshoot by <=255 ticks. Greedy on fixed start states may be identical trajectories; stochastic gives sampling robustness, not human coordination.
4. Proposed screening criterion: greedy >=90%, stochastic >=80%, stochastic timeout <=5%, 5M budget and >=100 final stochastic episodes. Not a literature standard or multi-seed proof. All five attempted even if another fails; no automatic extension. `screening_summary.json` reports outcomes; `status.json` COMPLETE means process ended, not all passed.
5. `summary.csv`, protocol/source hashes, gate JSONs, training.jsonl, config, checkpoint evaluations, policies and per-outcome trajectory, controls, crossings, cooperation milestones, closest goal distances and death hazards. Latest ZIP produced after gates, each checkpoint eval and completed run, and at normal/exception exit. An externally killed session may lose later updates. Output `/kaggle/working/fwg_v2_3_results.zip` (timestamp suffix if rerun).

## Limitations
Level 1 native parity only; generalized observations and reward are candidate designs. Scripted repeat-1 success is not repeat-4 reachability; projection is only heuristic. No causal claims about cross-layout differences (different geometry/horizons). No final RLlib equivalence or BC action-timing compatibility. See SOURCES.md and UPSTREAM_COMPARISON.md; prior references inherited, no new algorithm claims. Local tests use proxy-backed mocks only; native gate and full training run on Kaggle.
