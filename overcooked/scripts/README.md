# Overcooked scripts

For new Self-play runs use self_play/train_selfplay_session.py with --profile paper_faithful and a dedicated upstream clone. See ../reports/self_play/paper_faithful_report.md. The two historical launcher names delegate to this runner. PPO-BC training is unchanged. Shared evaluation uses evaluate.py and evaluate_batch.py; see ../../docs/evaluation_protocol.md.
