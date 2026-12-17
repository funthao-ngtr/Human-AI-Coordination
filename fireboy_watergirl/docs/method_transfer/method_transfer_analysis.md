# Chuyển giao PPO từ Overcooked sang Fireboy & Watergirl

## Nguồn và phạm vi
- [Overcooked actual implementation audit](../../../overcooked/reports/reproduction/paper_implementation_comparison.md).
- [RLlib Reference configuration](../../../overcooked/configs/self_play/rllib_reference/training_config.yaml), upstream pinned commit 739950a079cdaed5a44fcc662efc40244c205d06.
- [FWG environment design](../gymnasium_environment/environment_design.md), [environment tests](../gymnasium_environment/environment_test_report.md).
- FWG smoke/pilot sử dụng PyTorch PPO riêng để kiểm tra pipeline/reward, không phải chuyển nguyên mã RLlib/TensorFlow. Không chứng nhận tương đương số học hay official training.

## Thành phần giữ lại và điều chỉnh

| Thành phần | Overcooked | FWG |
|---|---|---|
| Môi trường | RLlib multi-agent, nấu và giao súp trong 400 bước | Gymnasium native, hai nhân vật cùng đến cửa, tối đa 3.600 tick |
| Observation | CNN trên bản đồ, BC dùng đặc trưng riêng | Bộ thu thập lưu 1.952 giá trị. Replay H1N tạo 664 giá trị mỗi vai cho cả PPO, BC và HProxy |
| Action | 6 hành động mỗi người | 6 hành động khác nghĩa, cùng thực hiện theo thứ tự Fire rồi Water, lặp tối đa 2 tick |
| Policy | Shared actor-critic | Giữ chia sẻ trọng số, thêm role ID. MLP 64 × 64 tanh, lấy mẫu riêng từng vai |
| PPO | Clipped objective, GAE, entropy, KL | Giữ clipping, GAE và chuẩn hóa advantage. Cố định entropy, chỉ ghi approximate KL |
| Reward | Sparse delivery và dense shaping | H1N dùng chung, cùng điều kiện thành công, chết và timeout |
| PPO-BC | Chọn đối tác mỗi episode, chỉ cập nhật PPO | Chọn BC theo phần ngân sách đã dùng, ngẫu nhiên một vai, cố định trọng số và loại mẫu BC khỏi loss |
| Human Model | BC từ người chơi và proxy độc lập | Tách theo cặp người chơi, model riêng từng level. Đánh giá HProxy theo cả hai vai |
| Checkpoint | Trạng thái trainer RLlib | PyTorch, optimizer, RNG, lịch sử hành động, nguồn và cấu hình |

Nguồn upstream cố định: [RLlib multi-agent](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/rllib/rllib.py) dòng 123–124, 263–271, 370–385, 734–755; [PPO config](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/ppo/ppo_rllib_client.py); [BC TF2](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/imitation/behavior_cloning_tf2.py) dòng 208,262,369–372. Actual Overcooked: [joint implementation audit](../../../overcooked/reports/reproduction/), [training audit](../../../overcooked/results/performance_analysis/ppo_bc/training_audit.csv), [final assessment](../../../overcooked/reports/stability_and_reproduction/). 6255 PPO-BC records log ppo_updated=True và bc_frozen=True; đây không phải independent weight-hash audit.

## Source audit against the pinned author repository

Pin: [739950a079cdaed5a44fcc662efc40244c205d06](https://github.com/HumanCompatibleAI/overcooked_ai/tree/739950a079cdaed5a44fcc662efc40244c205d06). Reviewed directly during implementation:
- [rllib.py lines 123–124](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/rllib/rllib.py#L123-L124): SP schedule zero.
- [lines 262–281](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/rllib/rllib.py#L262-L281): always PPO, random BC partner based on factor, shuffle role positions.
- [lines 370–391](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/rllib/rllib.py#L370-L391): piecewise-linear partner schedule.
- [lines 488–501](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/rllib/rllib.py#L488-L501): update schedule at training result by timestep_total, separate reward factor. FWG updates p for reset at vector joint ticks; not exact RLlib timing; H1N fixed shaping.
- [lines 734–755](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/rllib/rllib.py#L734-L755): mappings and policies_to_train PPO only.
- PPO objective, original architectural/hyperparameter audit: [Overcooked implementation comparison](../../../overcooked/reports/reproduction/paper_implementation_comparison.md); [upstream PPO configuration](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/ppo/ppo_rllib_client.py). FWG differs in observation, action physics, framework, optimizer/minibatch/entropy/KL and shaping. No exact parity claim.

## Triển khai

### 1. Common interface and run configuration

H1N design [locked config](../../configs/method_transfer/h1n_locked.json); L1–L8 (each layout separate policy), role feature 0=Fireboy/1=Watergirl, 664 float32, 6 categorical actions, joint [fire,water], same 3600 physics-tick horizon, repeat 2, gamma_tick .995, lambda_tick .95, same reward; no reward annealing/curriculum warm-start. See [environment](environment_interface.md) and [reward](reward_design.md). Native [TransferEnv](../../environment/transfer_env.py) used for all PPO and deployment, not proxy.

[common config](../../configs/formal_training/common.json) preserves H1N pilot 64 env ×64 decisions; 64×64 tanh shared actor-critic, orthogonal initialization (actor gain .01, critic gain 1); PPO clip .2, value coefficient .5, entropy .01, Adam .0003 eps 1e-5, 4 epochs, minibatch 512, grad clip .5. Exact minibatches + final short batch, unlike pilot array_split; acknowledge change. Fixed LR/entropy and no adaptive KL; record approximate KL, clip fraction, entropy and loss. PyTorch port rather than numerical reproduction RLlib. CPU training. 2M tick pilot, proposed 5M tick formal per method/layout/seed, seeds 0/1/2; both methods use same target and bounded vector-step overshoot <2*n physics ticks, report actual tick and agent sample counts rather than equate optimizer updates or force BC through PPO loss.

### 2. Task 5.4 — PPO Self-play

[Entry point](../../training/train_selfplay.py) calls [shared runner](../../training/common/runner.py), [rollout](../../training/common/rollout.py), [GAE](../../training/common/gae.py), [PPO](../../training/common/ppo.py). Both roles share one policy/value network, independent categorical sampling conditioned on role. At each decision collect joint action, original macro reward, duration d, final observation and terminal/truncated flags. For each role: delta = R + gamma_tick^d * (1-terminated) * V(next) - V(current); recursion uses (gamma_tick*lambda_tick)^d and masks any episode end. Timeout bootstraps final observation, death/success zero; no leakage across resets. Reward reported once, duplicated only for trainable role advantage. Normalize advantage only on PPO samples; clipped ratio objective, value MSE, entropy, gradient clipping. Actual PPO samples and BC samples separately counted.

Checkpoint includes model/optimizer, Python/NumPy/Torch RNG, seed, counters, partner schedule/config, source hashes, complete in-flight episode action histories, role masks and observations/true states. Resume reconstructs native in-flight states with recorded actions; reject divergence or mismatched code/config/partner/dependency version. Append JSONL logs and truncate uncheckpointed records on resume. Fixed-budget final checkpoint plus interval milestones. Independent screen (PPO/PPO both methods, no HProxy) is diagnostic; does not choose the official checkpoint.

### 3. Task 5.5 — Human Model

[Baseline training configuration](../../configs/formal_training/human_baseline.json); [BC](../../training/train_bc.py), [HProxy](../../training/train_hproxy.py). Use native replay conversion PASS and exact repeat-2 mask, preserving four disjoint participant/pair/episode splits. Audit converted manifests and shard hashes; reject overlap, invalid roles, missing layout coverage. Per layout L1–8: one BC seed 0, five independently initialized HProxy candidates seeds 0–4 (48 completed runs). Models: 664→64 ReLU→64 ReLU→6 logits; Adam 1e-3, batch 512, unweighted categorical cross entropy, no additional normalization, maximum 30 epochs with patience 6. Each candidate's epoch is selected by the original validation criterion (lowest NLL then higher macro-F1). Checkpoint metadata records layout, purpose, interface and dataset identity. The [100-epoch event-aware pilot](human_event_aware_pilot.md) was tested on three layouts but not expanded; no claim of full fixed-100-epoch training.

[Reselection](../../notebooks/formal_training/human_model_selection.ipynb) uses archived 50 native stochastic screening episodes per candidate, choosing success descending, mean raw undiscounted H1N team return descending, death ascending, ordinary validation NLL ascending, seed ascending. Reward precedes death to avoid ranking only by passive survival when success is tied; shaped return does not prove success. All baseline BC weights remain unchanged, and no candidate is retrained. Keep highest-ranked HProxy even when not outperforming BC, explicitly recording fallback. Five layouts changed selected seed and received new 50-episode native reports on the original report seed base (disjoint from screening); unchanged reports retained by checkpoint hash. All 16 report artifacts and 48 candidate hashes were verified; see [final results](human_event_aware_pilot.md). This ranking is a documented post-hoc adaptation, not an upstream paper threshold. Never reselect from reporting or PPO evaluation outcomes. Human self-pair evaluation is a proxy, not an actual human experiment. All raw checkpoints and private converted data remain outside Git.

### 4. Task 5.6 — PPO-BC

[Entry point](../../training/train_ppo_bc.py) uses identical runner and reward. At least one PPO role in every episode. At reset, partner selected with probability from linearly interpolated schedule; uniformly random assignment of BC to Fireboy or Watergirl, masks fixed until termination/truncation. If no BC, two PPO roles share weights. Proposed **one common schedule for every FWG layout**: p=0 through 15% of target physics ticks, linear p=0→1 over 15–75%, p=1 thereafter. No additional behavior-cloning loss on PPO. Original schedule varied by Overcooked layout; 15/75 is our declared normalized adaptation, not an upstream default or experimentally verified optimum. Smoke uses p=1 specifically to exercise BC. BC weights require_grad=False, eval mode, no optimizer membership, SHA256 checked at updates/checkpoints, BC samples excluded from objective and advantage normalization. HProxy is rejected as training partner; random fixture restricted to smoke and explicitly not a trained partner. A selected BC checkpoint is required for pilot and formal PPO-BC.

[Báo cáo và giới hạn thực nghiệm](implementation_transfer_report.md) · [Giao diện](environment_interface.md) · [Reward](reward_design.md)
