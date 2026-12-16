"""Compact CSV learning curves from run logs; no duplicated checkpoint binaries."""
import argparse,csv,json
from pathlib import Path

def write(path,rows):
    if not rows:return
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
def main():
    p=argparse.ArgumentParser();p.add_argument('--runs',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True);updates=[];screens=[];statuses=[];human=[]
    for f in a.runs.rglob('logs/updates.jsonl'):
        run=f.parent.parent;meta=json.loads((run/'config.json').read_text())['config']
        ident=dict(method=meta['method'],profile=meta['profile'],level=meta['level'],seed=meta['seed'])
        updates.extend(dict(**ident,**json.loads(line)) for line in f.read_text().splitlines() if line)
        scr=run/'evaluation/screens.jsonl'
        if scr.exists():
            for line in scr.read_text().splitlines():
                x=json.loads(line);screens.append(dict(**ident,**{k:v for k,v in x.items() if k!='level' and not isinstance(v,(list,dict))}))
        if (run/'status.json').exists():
            s=json.loads((run/'status.json').read_text());statuses.append(dict(**ident,status=s['status'],ticks=s.get('ticks'),ppo_samples=s.get('ppo_samples'),bc_samples=s.get('bc_samples')))
    for f in a.runs.rglob('learning_curve.jsonl'):
        for line in f.read_text().splitlines():
            x=json.loads(line);v=x['val']
            human.append(dict(run=str(f.parent.relative_to(a.runs)),epoch=x['epoch'],train_nll=x['train_nll'],val_nll=v['nll'],val_accuracy=v['accuracy'],val_macro_f1=v['macro_f1'],gap=x['gap']))
    for name,data in [('ppo_updates.csv',updates),('ppo_screens.csv',screens),('run_status.csv',statuses),('human_curves.csv',human)]:write(a.out/name,data)
if __name__=='__main__':main()
