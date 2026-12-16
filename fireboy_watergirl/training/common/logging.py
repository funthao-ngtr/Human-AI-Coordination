"""Append-only JSONL, with checkpoint-aware resume truncation."""
import json
from pathlib import Path

def append(path,rows):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('a',encoding='utf-8') as f:
        for r in rows:f.write(json.dumps(r,allow_nan=False)+'\n')

def trim(path,update):
    p=Path(path)
    if not p.exists():return
    tmp=p.with_name(p.name+'.tmp')
    with tmp.open('w',encoding='utf-8') as f:
        for line in p.read_text().splitlines():
            try:r=json.loads(line)
            except json.JSONDecodeError:break
            if r['update']<=update:f.write(line+'\n')
    tmp.replace(p)
