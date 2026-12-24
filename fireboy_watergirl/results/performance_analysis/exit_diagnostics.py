"""Split first contact with an exit from simultaneous completion, on the two matched pairs."""
import csv
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COLUMNS = ['episodes', 'support', 'neither_reached', 'only_ppo_reached', 'only_hproxy_reached',
           'both_reached', 'both_reached_without_win', 'wins']


def main():
    groups = defaultdict(Counter)
    for method, pair in [('self_play', 'sp_hp'), ('ppo_bc', 'pbc_hp')]:
        with gzip.open(ROOT / 'data' / (method + '.jsonl.gz'), 'rt', encoding='utf-8') as f:
            for row in map(json.loads, f):
                if row['pair'] != pair:
                    continue
                counts = groups[row['level'], pair, row['train_seed']]
                counts['episodes'] += 1
                counts['support'] += int(bool(row['support']))
                reached = set(row['first_exit'])
                win = row['outcome'] == 'success'
                counts['wins'] += int(win)
                if not reached:
                    counts['neither_reached'] += 1
                elif len(reached) == 2:
                    counts['both_reached'] += 1
                    counts['both_reached_without_win'] += int(not win)
                elif row['role'] in reached:
                    counts['only_ppo_reached'] += 1
                else:
                    counts['only_hproxy_reached'] += 1
    assert len(groups) == 48
    with (ROOT / 'exit_diagnostics.csv').open('w', newline='', encoding='utf-8') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['level','pair','train_seed',*COLUMNS])
        for key, counts in sorted(groups.items()):
            assert counts['episodes'] == 200 == sum(counts[c] for c in COLUMNS[2:6])
            assert counts['both_reached'] == counts['wins'] + counts['both_reached_without_win']
            writer.writerow([*key, *[counts[c] if c != 'support' or key[0] in (5,6,7) else '' for c in COLUMNS]])


if __name__ == '__main__':
    main()
