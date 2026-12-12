# Formal BC baseline evaluation

2026-12-12. Source: BC_Evaluation_Results.zip.

Five layouts, 100 episodes per player order (BC first and partner first), 400 steps per episode, 1,000 formal episodes. The source status reports PASS for 10 cells and complete BC training provenance.

The summary is a pooled episode-level descriptive statistic, not variation across independently trained BC models. HProxy selection used FALLBACK_MAX_REWARD, a departure from the original paper's selection procedure. The selected HProxy cohort is shared with formal Self-play.

This commit contains the original summary and status files and checkpoint source metadata. Raw episode records, logs, smoke tests and the execution notebook are not included in this commit.
