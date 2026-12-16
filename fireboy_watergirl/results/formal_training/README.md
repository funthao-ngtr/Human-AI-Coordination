# Formal training outputs — not yet generated

Raw artifacts are generated outside Git by default in fireboy_watergirl/runs/ (ignored). Keep them separately for each phase, method, layout and seed:

```text
runs/
  smoke/
    self_play/continuous/...
    ppo_bc/resume/...
  human/
    bc/seed_0/best.pt
    bc/selected.pt
    hproxy/seed_0/best.pt
    hproxy/selected.pt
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

results/formal_training/ is reserved for compact reviewed summary CSV/JSON, plots and source/checkpoint hashes, not raw model weights, private demonstrations or huge duplicate logs. Exploratory transfer-pilot evidence remains in experiments/method_transfer/ (four phases). This directory is intentionally empty of experimental results until real runs complete.
