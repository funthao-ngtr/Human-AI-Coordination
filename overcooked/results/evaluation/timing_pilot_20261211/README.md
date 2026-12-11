# Timing pilot and human data audit — 2026-12-11

Source archive: `evaluation_timing_pilot_1796984082267303958.zip`. This folder stores verified aggregate transcriptions, not the complete original archive. Retain the original ZIP with episode CSVs, error CSVs, summaries, commands, restore logs and audit JSON separately.

## Timing pilot — PASS
7/7 cells, 70/70 valid episodes, 0 rollout errors. All episode CSV rows marked pilot, horizon 400, episode return = sparse reward = 20 * soups delivered, 10 distinct evaluation seeds per cell. PPO-BC restore logs confirm exact PPO and frozen BC weights in both orders. Total measured cell wall time 144.331517419 seconds (excludes setup). Provisional seed-0 human models; SP and BC cells on Asymmetric Advantages and PPO-BC cells on Coordination Ring.

85 formal cells, 8500 episodes, projected serial runtime 2.6697890868583327 hours including measured per-cell overhead; estimate extrapolates from two layouts, one training seed, excludes dependency installation, retries and cross-layout variation. Retain 100 rollouts per cell and 3 training seeds. Pilot reward is not formal research evidence and should not be used for HProxy selection.

## Human data audit — PASS_TRIAL_SPLIT
63 TRAIN trials / 23 TEST trials; 151488 / 54794 individual human action samples. No shared trial IDs or exact whole-trajectory digests. Within each layout no shared participant IDs; globally 22 shared human players across layouts, so the full data is not participant-disjoint. This is an exact split audit, not a near-duplicate or universal leakage guarantee. All 10 provisional seed-0 model metadata checks passed (role/layout, data and weights hashes, old dynamics and sample count).

TRAIN SHA256: 5c9e67f62284b233dde900ca54f34e97e09925c1d5f5066bf8633cee6e7cd97d
TEST SHA256: 4ec605a7560bfeb7f59be2d9e34fbd6b4ecb1419a22de1971082018c1239d42b

## Remaining gates
Frozen selection manifest now exists under ../hproxy_selection/. All five selections used the documented fallback (no candidate outperformed its training BC on selection rollouts). Revalidate actual selected artifacts against the manifest, audited TEST source, inference references, and rollout evidence. Keep the selection independent of PPO evaluation. Obtain full PPO-BC inventory and generalize provenance/restore adapter beyond Ring seed 0; distinguish training BC identity and provisional proxy provenance from final evaluation HProxy identity. Formal approval remains false.
