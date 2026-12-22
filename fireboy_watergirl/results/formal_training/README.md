# Formal training outputs

[**PPO Self-play · 24/24 runs**](self_play/) — L01–L08, seeds 0–2, 5M physics ticks per run. Includes training summaries, final self-play scores and [checkpoint identities for evaluation](self_play/evaluation_inputs.csv). [Coordination evaluation](../../coordination_evaluation/) packages the selected inputs separately.

[**PPO-BC · 24/24 runs**](ppo_bc/) — L01–L08, seeds 0–2, 5M physics ticks per run. Includes training summaries, final PPO-BC + BC scores and [checkpoint identities for evaluation](ppo_bc/evaluation_inputs.csv).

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

results/formal_training/ is reserved for compact reviewed summary CSV/JSON, plots and source/checkpoint hashes, not raw model weights, private demonstrations or huge duplicate logs. Exploratory transfer-pilot evidence remains in experiments/method_transfer/ (four phases). [Native integration smoke results](integration_smoke/README.md) are reviewed smoke-only evidence.

## Artifact naming convention

Name files and folders by their scientific content, method, phase, layout, metric, seed or checkpoint—not by task/roadmap number (e.g. avoid `task_5_6_results.csv`, `task57/`, `result_1.csv`). Use descriptive snake_case names such as `self_play/learning_curves.csv`, `ppo_bc/l05_success_rate.csv`, `human_models/bc_validation_metrics.json`, `integration/native_smoke_report.json`, and `evaluation/hproxy_crossplay_summary.csv`. Task IDs may appear in documentation as traceability metadata, not as artifact names. Preserve meaningful version identifiers and original filenames only when necessary for provenance; do not overwrite original evidence or mix pilot and formal results. Apply this convention to all new FWG experimental artifacts and reports.

- [Pilot result index](../pilot_results/README.md) links existing preliminary/diagnostic/H1N and integrated results without duplication.
- [Final consistency results](consistency/README.md) — offline audit now recorded; real partner smoke and artifact audit pending.
