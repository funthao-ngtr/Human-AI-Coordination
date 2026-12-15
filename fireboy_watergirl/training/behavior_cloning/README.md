# Human model preparation (pilot only)

BC and HProxy use the same configurable MLP and supervised training implementation, but independent existing pair-level splits. No environment or reward code is changed. The current HH-v2 observation has 1952 features, role at index 0, and actions IDLE/LEFT/RIGHT/JUMP/LEFT_JUMP/RIGHT_JUMP in that order.

## Integration boundary
Use the archive preprocessing/dataset.py to construct the existing train and validation loaders, without reshuffling split membership. Adapt each batch to (float observation tensor, integer action tensor). Do not load the HProxy splits for PPO training. The fit function accepts loaders rather than assuming unverified archive APIs. Use unweighted cross entropy and natural sample frequencies for the baseline. Supply a distinct output directory for each seed and purpose. Set seeds before constructing loaders and seed their generators/workers explicitly.

```python
from training.behavior_cloning.pipeline import fit
# train_loader, val_loader: existing BC or HProxy loaders, independently verified
fit(train_loader, val_loader, output="runs/human_pilot/bc_seed0",
    purpose="bc", interface_id="hh-v2-1952-native-tick",
    split_id="fw-hm-prep-v1/bc", device="cpu")
```

## Evaluation and selection
Select the minimum validation cross entropy checkpoint within each run (earliest on ties). Report accuracy, macro F1 over supported labels, per-action recall/support, confusion matrix and train/validation curves from history.json. Compare against the train-majority action baseline. Report metrics by role and level separately before formal selection; the aggregate pipeline does not yet implement these strata. Validation comprises only one pair per purpose and is not an independent test set. Do not claim human generalization from it.

## Interface gate
The policy act method returns integer actions, stochastic by default. load_policy requires matching interface identity. Before rollout, verify exact feature order, role, action semantics, normalization, and action cadence; matching dimensions alone are not sufficient. Never pad/truncate 1952 features to match a different encoder. Convert observations from raw state where available and align actions at decision boundaries; quantify lost within-repeat action changes. Re-audit pair/player leakage and sample validity after conversion. Check rollout behavior against human success, deaths, timeout, action distributions and cooperation events per level. Freeze BC/HProxy only after the formal interface and selection protocol are finalized.

## Status
Pilot scaffold only. Archive loader integration, actual training, role/level metrics, plotting and native rollout remain to be verified. No checkpoints are official.
