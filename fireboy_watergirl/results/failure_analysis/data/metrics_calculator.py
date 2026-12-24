"""FWG evaluation. Rebuild episode and hierarchical metrics from tick logs."""
import csv
import gzip
import hashlib
import tempfile
import json
import math
from collections import defaultdict, Counter
from pathlib import Path
from statistics import fmean, stdev

OUTCOMES = ('success', 'death', 'timeout')
KEY = ('level', 'pair', 'train_seed', 'role')
MEASURES = ('success_rate', 'death_rate', 'timeout_rate', 'mean_ticks',
            'success_ticks', 'raw_return', 'discounted_return', 'exit_gap',
            'one_exit_timeout_rate', 'mechanism_coverage', 'support_rate',
            'flag_rate', 'fire_death_rate', 'water_death_rate')


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def episode(ticks, targets, stall=300):
    """Validate every tick including terminal precedence; count a team once."""
    seen, activated, first_exit = set(), set(), {}
    last = 0
    raw = discounted = 0.
    support = False
    counts = [[0]*6 for _ in range(2)]
    require(0 < len(ticks) <= 3600, 'invalid episode length')
    for i, t in enumerate(ticks, 1):
        require(t['tick'] == i and t['decision'] == (i+1)//2, 'tick/decision discontinuity')
        require(len(t['a']) == 2 and all(type(a) is int and 0 <= a < 6 for a in t['a']), 'action')
        if i % 2:
            for j, a in enumerate(t['a']):
                counts[j][a] += 1
        else:
            require(t['a'] == ticks[i-2]['a'], 'repeat changed')
        dead, goals = t['dead'], t['goals']
        end = 'death' if dead else 'success' if all(goals) else 'timeout' if i == 3600 else None
        require(len(goals) == 2 and t['reason'] == end and
                t['terminated'] == (end in ('death', 'success')) and
                t['truncated'] == (end == 'timeout') and
                bool(end) == (i == len(ticks)), 'inconsistent terminal state')
        require(math.isfinite(t['r']), 'nonfinite reward')
        raw += t['r']
        discounted += .995**(i-1)*t['r']
        for role, yes in zip(('fire','water'), goals):
            if yes and role not in first_exit:
                first_exit[role] = last = i
        if set(t['active']) - activated:
            activated.update(t['active'])
            last = i
        for kind, uid, actors in t['events']:
            if kind in ('interaction','cooperation'):
                require(uid in targets, 'unknown mechanism')
                if uid not in seen:
                    seen.add(uid)
                    last = i
                support |= kind == 'cooperation'
    gap = abs(first_exit['fire']-first_exit['water']) if end == 'success' else None
    one = end == 'timeout' and sum(goals) == 1
    flags = []
    if targets and end == 'timeout':
        if one:
            flags.append('one_exit')
        if len(first_exit) == 2:
            flags.append('missed_overlap')
        if activated and len(seen) < len(targets) and i-last >= stall:
            flags.append('mechanism_stall')
    return dict(outcome=end, ticks=i, decisions=(i+1)//2, raw_return=raw,
                discounted_return=discounted, dead=dead, final_goals=goals,
                first_exit=first_exit, exit_gap=gap, one_exit_timeout=one,
                activated=sorted(activated), verified=sorted(seen), last_progress=last,
                mechanism_coverage=len(seen)/len(targets) if targets else None,
                support=support if any(x.startswith(('lift:', 'door:REF1_', 'door:L7_MID',
                                                       'door:L11_TOP')) for x in targets) else None,
                flags=flags, flagged=bool(flags) if targets else None, action_counts=counts)


def group(rows, keys):
    d = defaultdict(list)
    for r in rows:
        d[tuple(r[k] for k in keys)].append(r)
    for k, part in d.items():
        yield dict(zip(keys, k)), part


def avg(v):
    a = [x for x in v if x is not None]
    return fmean(a) if a else None


def cell(part):
    n = len(part)
    c = Counter(r['outcome'] for r in part)
    require(sum(c[k] for k in OUTCOMES) == n, 'invalid outcome')
    out = dict(n=n, **{k:c[k] for k in OUTCOMES}, **{k+'_rate':c[k]/n for k in OUTCOMES})
    out.update(mean_ticks=avg(r['ticks'] for r in part),
               success_ticks=avg(r['ticks'] for r in part if r['outcome']=='success'),
               fire_death_rate=avg('fire' in r['dead'] for r in part),
               water_death_rate=avg('water' in r['dead'] for r in part))
    for dst, src in [('one_exit_timeout_rate','one_exit_timeout'),('flag_rate','flagged'),
                     ('support_rate','support'),('mechanism_coverage','mechanism_coverage'),
                     ('raw_return','raw_return'),('discounted_return','discounted_return'),
                     ('exit_gap','exit_gap')]:
        out[dst] = avg(r[src] for r in part)
    return out


def combine(rows, keys, unit, sd=False):
    result = []
    for key, part in group(rows, keys):
        row = dict(key, **{'n_'+unit:len(part)})
        for m in MEASURES:
            data = [r[m] for r in part if r[m] is not None]
            row[m] = avg(data)
            if sd:
                row[m+'_sd'] = stdev(data) if len(data)>1 else None
            if len(data) != len(part) or m in ('success_ticks','exit_gap','mechanism_coverage','support_rate','flag_rate'):
                row[m+'_valid_'+unit] = len(data)
        result.append(row)
    return result


def tables(rows, formal):
    require(bool(rows), 'no episodes')
    cells = []
    for key, part in group(rows, KEY):
        require(len({r['eval_seed'] for r in part}) == len(part), 'duplicate episode')
        cells.append(dict(key, **cell(part)))
    seeds = combine(cells, KEY[:3], 'roles')
    levels = combine(seeds, KEY[:2], 'seeds', True)
    result = dict(cells=cells, by_seed=seeds, by_level=levels,
                  by_role=combine(cells, ('level','pair','role'), 'seeds', True),
                  macro=combine(levels, ('pair',), 'levels'))
    if formal:
        paired, gaps = [], []
        for key, part in group(cells, KEY[:3]):
            sr = {r['role']:r['success_rate'] for r in part}
            if set(sr)=={'fire','water'}:
                gaps.append(dict(key,fire_minus_water_pp=100*(sr['fire']-sr['water'])))
        if gaps:
            result['role_gap'] = gaps
        for key, part in group(seeds, ('level','train_seed')):
            hp = {r['pair']:r for r in part if r['pair'] in ('sp_hp','pbc_hp')}
            if len(hp) == 2:
                paired.append(dict(key, delta_pp=100*(hp['pbc_hp']['success_rate']-hp['sp_hp']['success_rate'])))
        if paired:
            result['paired'] = paired
            result['contrast'] = []
            for key, part in group(paired, ('level',)):
                d = [r['delta_pp'] for r in part]
                result['contrast'].append(dict(key,n=len(d),delta_pp=avg(d),sd_pp=stdev(d) if len(d)>1 else None))
            result['contrast'].append(dict(level='macro',n=len(result['contrast']),
                                           delta_pp=avg(r['delta_pp'] for r in result['contrast']),sd_pp=None))
    return result


def export(folder, rows, formal):
    for name, records in tables(rows, formal).items():
        with (folder/(name+'.csv')).open('w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, list(dict.fromkeys(k for row in records for k in row)))
            w.writeheader()
            w.writerows(records)


def read_trace(path):
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        return [json.loads(line) for line in f]


def audit(folder, replay=None):
    meta = json.loads((folder/'manifest.json').read_text())
    rows = [json.loads(line) for line in (folder/'episodes.jsonl').read_text().splitlines()]
    cfg = meta['levels']
    done = json.loads((folder/'COMPLETE.json').read_text())
    require(len(rows)==done['episodes'] and done['frozen'], 'incomplete output')
    for filename, digest in done['sha256'].items():
        require(hashlib.sha256((folder/filename).read_bytes()).hexdigest()==digest, 'digest mismatch '+filename)
    keys = [tuple(r[k] for k in KEY)+ (r['eval_seed'],) for r in rows]
    ref = [tuple(c[k] for k in KEY)+(e,) for c in meta['cells'] for e in meta['eval_seeds']]
    require(keys == ref and len(keys)==len(set(keys)), 'missing, duplicate or reordered episode')
    for index, r in enumerate(rows):
        c = meta['cells'][index//len(meta['eval_seeds'])]
        require(all(r[k]==v for k,v in c.items()), 'incorrect policy assignment')
        ticks = read_trace(folder/r['trace'])
        got = episode(ticks, cfg['levels'][str(r['level'])]['targets'], cfg['stall_ticks'])
        require(all(r[k]==v for k,v in got.items()), 'summary mismatch '+r['trace'])
        if replay:
            replay(r, ticks)
    with tempfile.TemporaryDirectory() as tmp:
        export(Path(tmp),rows,meta['profile']=='formal')
        for f in Path(tmp).glob('*.csv'):
            require(f.read_bytes()==(folder/f.name).read_bytes(),'CSV mismatch '+f.name)
    print('PASS', len(rows), 'episodes,', sum(r['ticks'] for r in rows), 'ticks')
    return rows


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('run', type=Path)
    a = p.parse_args()
    audit(a.run)
