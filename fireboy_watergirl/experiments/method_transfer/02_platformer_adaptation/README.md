# 02 — Platformer adaptation

**Câu hỏi:** observation tương đối và action repeat có giúp PPO học vượt hazard, sau đó chuyển sang native engine hay không?

| Thực nghiệm | Kết quả chính |
|---|---|
| Diagnostic jump | S1 absolute/non-relative: 0/200; S4 relative: 186/200 stochastic (93%), 200/200 greedy, repeat 4 |
| Proxy Level 1 | Relative + signed progress + repeat 4: 96.5% stochastic, 100% greedy ở 2M ticks; repeat 8 kém hơn |
| Reproducibility | 3 seed proxy training, native evaluation 97%, 99%, 99% stochastic; mean 98.33%, sample SD 1.15 điểm phần trăm |
| Native training | 18-d: 97% stochastic; 664-d: 80%, 100% greedy cả hai ở 2M ticks |
| Representative native layouts | L1/L2/L3: 100/97/100% stochastic; L5/L7: 0%, 100% timeout ở 5M ticks seed 0 |

Relative observation và action repeat là điều chỉnh môi trường platformer, không thay PPO objective. Native adapter parity PASS trong phạm vi L1 (22,208 ticks); không khẳng định toàn bộ observation Markov hay repeat-4 reachability. Level 3 đã có tương tác lever/door; chưa học được phối hợp dài hạn L5/L7.

**Tệp:** [metrics.csv](metrics.csv), [seed aggregate](seed_aggregate.csv), [protocols](protocols.json), [validation](validation.json), [source](source/). Source được lấy nguyên văn từ archive representative native pilot để giữ imports và provenance (filename nội bộ có ID lịch sử).

**Tái lập:** CPU, cài numpy, torch, gymnasium, pygame, pyyaml; chạy từ source: `python run_v2_3.py --repo /path/to/Human-AI-Coordination --out /path/to/new-output --budget 5000000 --eval-n 100 --levels 1 2 3 5 7`. Native environment được pin ở commit `dcf839f97217347a19d49a2a443af377f2faa492`. Native integration runner `run_v2_2.py` cần checkpoint seed 0 từ archive reproducibility: copy `L1_seed0/policy.pt` thành `source/proxy_seed0.pt` (SHA-256 trong protocols.json); không commit weights theo quy ước repo. Chỉ dùng artifact đáng tin cậy.

**Giới hạn:** proxy training khác native training; V2.1 seed replication không thay thế replication cấu hình cuối. Level 9–10 không huấn luyện.
