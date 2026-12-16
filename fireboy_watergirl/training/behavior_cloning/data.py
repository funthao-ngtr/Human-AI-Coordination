"""Load converted H1N shards once, preserving original four disjoint splits."""
import csv
import hashlib
from pathlib import Path
import numpy as np
from training.common.contract import DIM,NA,read_json,sha_file

def audit(root):
    root=Path(root);report=read_json(root/'conversion_report.json')
    if report.get('status')!='PASS' or report.get('obs_dim')!=DIM or report.get('repeat')!=2:
        raise ValueError('Complete native H1N replay conversion PASS required')
    groups={};ids=set();pairs=set();people=set();h=hashlib.sha256()
    # Hash file bytes and boundaries, not private IDs in the public report.
    h.update(sha_file(root/'conversion_report.json').encode())
    for purpose in ('bc','hproxy'):
        for subset in ('train','val'):
            folder=root/purpose/subset
            with (folder/'manifest.csv').open(newline='',encoding='utf-8') as f:rows=list(csv.DictReader(f))
            i={r['episode_id'] for r in rows};p={r['pair_key'] for r in rows}
            u={r[k] for r in rows for k in ('fire_id','water_id')}
            if not rows or len(i)!=len(rows) or ids&i or pairs&p or people&u:
                raise ValueError('Empty split or episode/pair/person leakage')
            ids|=i;pairs|=p;people|=u
            h.update(sha_file(folder/'manifest.csv').encode())
            for r in rows:
                name=r['episode_id']
                if not name or Path(name).name!=name:raise ValueError('Unsafe episode ID')
                h.update(sha_file(folder/(name+'.npz')).encode())
            groups[purpose,subset]=rows
    return report,groups,dict(dataset_sha256=h.hexdigest(),episodes=len(ids),pairs=len(pairs),participants=len(people),leakage=False)

def materialize(root,purpose,subset,report,groups):
    root=Path(root);folder=root/purpose/subset;rows=groups[purpose,subset]
    expected=report['splits'][purpose+'_'+subset]['retained']
    x=np.empty((expected,DIM),np.float32);y=np.empty(expected,np.int64)
    role=np.empty(expected,np.int64);level=np.empty(expected,np.int64);cursor=0
    for row in rows:
        with np.load(folder/(row['episode_id']+'.npz'),allow_pickle=False) as f:
            obs=f['obs'];act=f['actions'];mask=f['mask']
            if obs.shape!=(len(act),2,DIM) or act.shape!=mask.shape or mask.dtype!=bool or act.ndim!=2 or act.shape[1]!=2 or not np.issubdtype(act.dtype,np.integer) or not np.all((act>=0)&(act<NA)):
                raise ValueError('Invalid converted shard')
            count=int(mask.sum());end=cursor+count
            if count!=int(row['samples']) or end>expected:raise ValueError('Sample count mismatch')
            q=obs[mask];rr=np.argwhere(mask)[:,1]
            if not np.isfinite(q).all() or not np.array_equal(q[:,0],rr):raise ValueError('Invalid role feature')
            l=int(row['level_id'])
            if not 1<=l<=8:raise ValueError('Held-out layout in human train split')
            x[cursor:end]=q;y[cursor:end]=act[mask];role[cursor:end]=rr;level[cursor:end]=l;cursor=end
    if cursor!=expected or expected<=0:raise ValueError('Incomplete split')
    return x,y,role,level
