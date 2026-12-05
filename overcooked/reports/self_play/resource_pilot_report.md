# PPO Self-play — resource pilot report

Date: 2026-12-05. Evidence: Kaggle console outputs supplied by the project member. These are recorded observations, not a newly executed experiment on the repository server.

## Environment and validation

- Upstream commit: 739950a079cdaed5a44fcc662efc40244c205d06; clean upstream working tree reported.
- Tested project revision: c8c737d3a60c91e0c1c1038e7bc0b1d5d9215973 (Task 4 branch configuration).
- Python 3.10.22; Ray 2.2.0; TensorFlow 2.12.0; PyYAML 6.0.2.
- Kaggle: 4 logical CPUs, 2 physical cores, 31.35 GB RAM; 2 Tesla T4 GPUs (15,360 MiB each). One visible GPU selected.
- CUDA 11.8/cuDNN 8.6 packages in the Python environment were made discoverable through LD_LIBRARY_PATH. All nine tested shared libraries loaded. TensorFlow detected one GPU; MatMul and Conv2D executed on GPU:0.
- Six unit tests passed (0.401 s). Five layout configs and four pilot configs resolved successfully.
- Relocated Task 3 pipeline regression: 1 iteration, 800 environment timesteps, 1 checkpoint, status completed.
- Segmented resume test: 800 timesteps, iteration 1, paused (26.97 s); ZIP backup 0.5 MB; restored into a separate directory and process, then 1600 timesteps, iteration 2, completed (26.91 s). Configuration fingerprint unchanged. This was not a real Kaggle session reset and does not demonstrate bitwise-equivalent trajectories or external backup durability.

## Pilot A settings

cramped_room, seed 0; paper_adapted recipe; 2 rollout workers; 1 configured GPU; batch 4800; minibatch 800; 8 SGD epochs; learning rate 0.001; VF coefficient 0.5; constant entropy 0.1; shaping horizon 600000; old_dynamics true; use_phi false; 20 iterations. Checkpoint frequency 5.

## Results

| Metric | Observed |
|---|---:|
| Status | completed |
| Iterations | 20 |
| Actual environment timesteps | 96000 |
| Wall time (s) | 192.95 |
| RLlib elapsed time at final row (s) | 165.478079 |
| Wall-clock throughput (steps/s) | 497.54 |
| Minutes per 1M (approx.) | 33.50 |
| CPU average / maximum (%) | 53.694737 / 75.9 |
| RAM average / maximum sampled (GB) | 2.724124 / 2.891003 |
| GPU utilization average / maximum sampled (%) | 4.926316 / 57 |
| GPU memory average / maximum sampled (MiB) | 451.273684 / 515 |
| Total reward mean, first / last iteration | 13.083333 / 26.938640 |
| Sparse reward mean, first / last iteration | 1.666667 / 6.400000 |
| Final checkpoint | checkpoint_000020, verified present |

Resource observations were sampled 95 times at roughly two-second intervals on GPU index 0. GPU utilization samples may miss short kernels; neither GPU bottleneck nor full trainer device placement was conclusively established by this monitor. Reward metrics are training statistics, not held-out evaluation scores. A single seed and layout cannot establish generalization or convergence.

## Planning estimates

Using 497.53 steps/s as reported by the notebook and 20% contingency:

| Nominal steps/run | Iterations | Hours/run | 15 runs (hours) | With 20% buffer (hours) |
|---:|---:|---:|---:|---:|
| 504000 | 105 | 0.28 | 4.22 | 5.07 |
| 1003200 | 209 | 0.56 | 8.40 | 10.08 |
| 2001600 | 417 | 1.12 | 16.76 | 20.12 |

These are extrapolations from the short cramped_room pilot. Other layouts, evaluation, backups and long-run throughput can change runtime. GPU quota and session lifetime are separate constraints. Pilot A is selected to avoid redundant timing runs; B-D remain documented alternatives, not measured comparisons. Keep 2 workers, 4800/800 batch/minibatch, and the pilot-tested 600k shaping horizon. Preferred candidate 2M steps/run if quota permits and PPO-BC comparison budget is agreed; fallback 1M before any formal runs start. Do not mix budgets within the primary comparison.

Self-play formal budget of 2,001,600 steps/run approved by the owner on 2026-12-05. PPO-BC comparison agreement is pending but does not block Self-play. Check remaining GPU quota before launching. No claim of exact reproduction. The remaining untested conditions include other layouts with the paper-adapted recipe, actual cross-session durable backup, and sustained training beyond the pilot.
