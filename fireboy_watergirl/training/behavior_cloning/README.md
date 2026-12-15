# Human Model preparation (pilot only)

Status: implementation prepared while the PPO V2.x reward/observation/action cadence is still under experiment. No formal BC or HProxy model has been selected or frozen. The current handoff uses a 1952-feature shared world observation with role in column 0, six actions and one action per physics tick. This is NOT the 664-feature PPO pilot interface. No padding, truncation, action-repeat conversion or reward changes are performed here.

## Design

- Reuse the existing `fw-hm-prep-v1` archive and `preprocessing/dataset.py`; do not redo or change its four pair-disjoint splits. Run BC and HProxy separately with the same role-conditioned MLP family (default 1952 -> 256 -> 128 -> 6 logits; ReLU, dropout 0.1). AdamW, cross-entropy. All choices here are provisional baseline defaults, not a validated final architecture.
- Uniform sampling and unweighted CE are the baseline. Optional train-only pair/participant/episode-balanced sampling and class weights are supported. Validation is always unweighted, sequential and unchanged. Keep the natural action distribution in validation. Normalization disabled to match the handoff's defaults.
- Select the best *pilot* epoch by lowest unweighted validation NLL; early stop after 5 epochs without improvement. Track accuracy, IDLE-only baseline, macro F1 (classes present in the evaluated group), action support/recall/F1, confusion matrix, role and level metrics, and train/val gap. Train metrics reflect the sampled training batches during optimization; compare cautiously if using weighted sampling. Do not treat the one-pair validation splits as independent test sets. For final selection, compare prespecified candidates on the respective validation split plus rollout diagnostics; keep HProxy out of PPO training and checkpoint selection. Do not use levels 9/10 for pilot tuning.

## Run from the repository root (WSL/Linux)

Use a Python environment with PyTorch >= 2.5, numpy, pandas, pytest (and the repository native game dependencies for rollout).

```bash
cd fireboy_watergirl
unzip -n human-data/FireWater_Human_Model_Data.zip -d human-data
DATA=human-data/FireWater_Human_Model_Data
python -m pytest -q training/behavior_cloning/test_human_model.py
python training/behavior_cloning/human_model.py --data "$DATA" --model bc --out results/human_model/pilot/bc_smoke --smoke
python training/behavior_cloning/human_model.py --data "$DATA" --model hproxy --out results/human_model/pilot/hproxy_smoke --smoke
```

Smoke = 4 training batches + 4 sequential validation batches; not representative metrics, not eligible for rollout. The output directory must be new. The implementation rechecks the four manifests for pair/participant/episode isolation and validates sample batches; it records hashes for configs, manifests, and the selected sample indexes. It does not repeat full replay parity or establish equivalence with a changed encoder.

After smoke passes, optional offline baseline diagnostics (NOT formal training):

```bash
python training/behavior_cloning/human_model.py --data "$DATA" --model bc --out results/human_model/pilot/bc_uniform_seed2026
python training/behavior_cloning/human_model.py --data "$DATA" --model hproxy --out results/human_model/pilot/hproxy_uniform_seed2026
```

Outputs: `run_config.json`, `history.json` (full metrics), `learning_curve.csv`, `best.pt`, `summary.json`. Keep outputs local, do not commit checkpoints or extracted participant data. Example candidate: `--sampling pair_balanced` or `--class-weights sqrt_inverse`; change one factor at a time and record the seed. A higher macro F1 alone does not demonstrate human likeness. Check NLL, per-action recall, action distribution, overfitting and closed-loop behavior.

## Native rollout diagnostic

Only the original 1952-dimensional environment at physics tick cadence is supported. The script rejects smoke checkpoints and changes in the original observation/action source blobs. Even matching source hashes are not a substitute for a complete environment parity check. After a non-smoke pilot has completed:

```bash
python training/behavior_cloning/rollout_human_model.py --checkpoint results/human_model/pilot/bc_uniform_seed2026/best.pt --levels 1 2 3 4 5 6 7 8 --episodes 10 --mode stochastic --out results/human_model/pilot/bc_uniform_seed2026/rollout_stochastic.json
```

Repeat for greedy mode and HProxy with separate output paths. This is model/model self-pair rollout (success/death/timeout, steps, rewards, role action counts); it does not measure actual human-AI coordination. Compare behavior with the respective human validation set, without tuning on held-out levels. A high success rate does not by itself indicate realistic human behavior.

## Before formal training (blocked on interface finalization)

1. Freeze the observation/action mapping, reward-history features and physics/decision cadence; verify that existing trajectories contain enough information to reconstruct the new observation. Do not silently reuse the 1952-input checkpoint for a different interface.
2. Convert observations and align labels to decision boundaries. For repeat > 1, quantify lost short actions/jumps and action changes within each block; verify offline/native parity and recheck the original split. No resplitting based on model performance.
3. Run real-data smoke tests and native parity/rollout gates; then train candidates on the respective training data and select using prespecified validation metrics. Freeze BC and HProxy before official PPO experiments. HProxy is never used to tune PPO or select PPO checkpoints.

Verification in this preparation: synthetic CPU unit tests exercise training/evaluation and checkpoint reload; real-data smoke, native rollout and formal training remain to be executed in the project environment. No new Human Model performance results are claimed.
