# Formal training outputs

Raw artifacts are generated outside Git by default in fireboy_watergirl/runs/ (ignored). Keep them separately for each phase, method, layout and seed:

```text
runs/
  smoke/
    self_play/continuous/...
    ppo_bc/resume/...
  human_models/
    L01/
      bc/seed_0/best.pt
      bc/selected.pt
      hproxy/seed_0/best.pt   # seeds 0–4
      hproxy/selected.pt
      evaluation/{bc,hproxy}/summary.json
    L02/...                 # through L08
    selection_summary.json
  pilot/
    self_play/L01/seed_0/
      config.json
      status.json
      logs/{updates,episodes}.jsonl
      checkpoints/{latest,final,ticks_...}.pt
      evaluation/screen_....json
    ppo_bc/L01/seed_0/...
    matrix_status.json
  formal/
    self_play/L01/seed_0/...
    ppo_bc/L01/seed_0/...
  evaluation/
    self_play/L01/seed_0/{hproxy,self}/...
    ppo_bc/L01/seed_0/{hproxy,self}/...
```

## Lưu kết quả

Tách theo phương pháp, level, seed và đối tác. Lưu trọng số và log đầy đủ ngoài Git. Với mỗi lần chạy, giữ commit, fingerprint, cấu hình, số tick thực tế, đường học, thông tin checkpoint và số liệu đánh giá từng vai. [Script tổng hợp CSV](../../scripts/formal_training/export_curves.py).

Các thư mục [smoke](integration_smoke/), [pilot PPO-BC](ppo_bc_pilot/L01/seed_0/) và [đối chiếu cấu hình](consistency/offline_contract.json) lưu bằng chứng tích hợp lịch sử. [Chỉ mục pilot](../pilot_results/README.md) liên kết tới cả bốn phase. Các kết quả này không tính vào báo cáo formal.
