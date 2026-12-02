"""Export server database to the existing project dataset layout; no public read API."""
import argparse
import csv
import hashlib
import json
import sqlite3
from pathlib import Path


def export(db, destination):
    root=Path(destination); root.mkdir(parents=True,exist_ok=True)
    manifest=[]
    with sqlite3.connect(Path(db).resolve().as_uri()+'?mode=ro',uri=True) as c:
        for meta_json,sha,received,body in c.execute('SELECT metadata,sha256,received_at,payload FROM episodes ORDER BY level_id,episode_id'):
            m=json.loads(meta_json)
            if hashlib.sha256(body).hexdigest()!=sha: raise ValueError('database payload checksum mismatch')
            prefix=Path(m['split']) if m['valid'] else Path('quarantine')/m['split']
            path=root/prefix/f"level_{m['level_id']:02}"/m['episode_id']
            path.mkdir(parents=True,exist_ok=True)
            (path/'trajectory.jsonl.gz').write_bytes(body)
            m.update(sha256=sha,received_at=received,path=str((path/'trajectory.jsonl.gz').relative_to(root)))
            (path/'metadata.json').write_text(json.dumps(m,indent=2),encoding='utf-8')
            manifest.append(m)
    fields=['episode_id','session_id','pair_id','fire_id','water_id','level_id','split','attempt','steps','team_return','success','terminated','truncated','valid','end_reason','grade','duration_seconds','started_at','build_id','schema','sha256','received_at','path']
    with (root/'dataset_manifest.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(manifest)
    summary={s:{'valid':sum(m['valid'] and m['split']==s for m in manifest),'success':sum(m['success'] and m['split']==s for m in manifest),'aborted':sum(not m['valid'] and m['split']==s for m in manifest)} for s in ('train','test')}
    (root/'collection_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--db',default='server_data/episodes.sqlite3'); p.add_argument('--out',default='data/human_human'); a=p.parse_args()
    print(json.dumps(export(a.db,a.out),indent=2))
