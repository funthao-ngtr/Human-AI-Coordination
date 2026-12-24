"""Rebuild tick_evidence.csv.gz from the two original evaluation ZIPs. Fail closed on mismatch."""
import csv, gzip, hashlib, json, sys, zipfile
from pathlib import Path
from multiprocessing import Pool
import numpy as np
try:
    from orjson import loads
except ImportError:
    from json import loads
from data.metrics_calculator import episode
D=Path('data')
levels={l:json.loads((D/f'level_{l:02}.json').read_text()) for l in range(1,9)}
cfg=json.loads((D/'self_play.json').read_text())['levels']['levels']
def archives(folder):
    paths={}
    for name in ['self_play','ppo_bc']:
        meta=json.loads((D/(name+'_validation.json')).read_text())
        p,=Path(folder).rglob(meta['archive'])
        with p.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==meta['archive_sha256']
        paths[name]=p
    return paths
def init(paths):
    global files
    files={n:zipfile.ZipFile(p) for n,p in paths.items()}
def read(r):
    b=files['ppo_bc' if r['pair'].startswith('pbc') else 'self_play'].read(r['trace'])
    assert hashlib.sha256(b).hexdigest()==r['trace_sha256']
    return b
def inspect(r):
    ts=list(map(loads,gzip.decompress(read(r)).splitlines()))
    l=r['level']; meta=levels[l]
    check=episode(ts,cfg[str(l)]['targets'])
    for k,v in check.items():
        assert v==r[k] or (isinstance(v,float) and abs(v-r[k])<1e-7),(r['trace'],k)
    xy=np.array([t['xy'] for t in ts],dtype=int)
    act=np.array([t['a'] for t in ts])
    goals=np.array([t['goals'] for t in ts],bool)
    d=dict(trace=r['trace'])
    for j,role in enumerate(('fire','water')):
        x,y=xy[:,j,:].T
        gx,gy,gw,gh=next(g['rect'] for g in meta['goals'] if g['owner']==role)
        assert np.array_equal((x+30>gx)&(x<gx+gw)&(y+42>gy)&(y<gy+gh),goals[:,j])
        hit=[]
        for h in meta['hazards']:
            a,b,w,k=h['rect']
            if h['type'] in ('acid',('water','lava')[j]) and x[-1]<a+w and x[-1]+30>a and y[-1]+42>b and y[-1]<b+k: hit.append(h['type'])
        assert len(hit)==int(role in r['dead'])
        d[role+'_hit']=next(iter(hit),None)
        d[role+'_jump30']=int((act[-30:,j]>=3).any())
        d[role+'_last_action']=int(act[-1,j])
        d[role+'_best_y']=y.min()
        d[role+'_exit_ticks']=goals[:,j].sum()
        for w in (150,300,600):
            d[f'{role}_span{w}']=np.ptp(x[-w:])+np.ptp(y[-w:])
        d[role+'_path300']=abs(np.diff(x[-300:])).sum()
        d[role+'_net300']=abs(x[-1]-x[-300:][0])
        d[role+'_idle300']=np.sum(act[-300:,j]==0)
    d['min_exit_separation']=None
    if goals.any(axis=0).all():
        a,b=[np.flatnonzero(g) for g in goals.T]
        i=np.searchsorted(b,a)
        d['min_exit_separation']=min(abs(a-b[np.minimum(i,len(b)-1)]).min(),abs(a-b[np.maximum(i-1,0)]).min())
    d['front_ticks']=d['back_ticks']=d['team_fire']=d['team_water']=d['joint_zone']=d['joint_right']=None
    d['lift_top_ticks']=None
    if l==5:
        for key in ['front','back']:
            d[key+'_ticks']=sum('REF1_'+key.upper()+'_PLATE' in t['active'] for t in ts)
    if l==7:
        d['lift_top_ticks']=sum(t['lifts']['L11_ELEVATOR']==863 for t in ts)
    if l==8:
        # Engine Lever.update: 30 x 10 inflated by (30,34). Direction is actual dx.
        u=next(z for z in meta['levers'] if z['id']=='L15_TEAM')
        a,b,w,h=u['rect'];assert u['required_players']==2 and u['on_direction']==1
        x,y=xy[:,:,0],xy[:,:,1]
        zone=(x+30>a-15)&(x<a+w+15)&(y+42>b-17)&(y<b+h+17)
        dx=np.diff(x,axis=0,prepend=[[meta['spawns'][k][0] for k in ['fire','water']]])
        d['team_fire'],d['team_water']=zone.sum(axis=0)
        d['joint_zone']=zone.all(axis=1).sum()
        right=(zone&(dx>0)).all(axis=1)
        d['joint_right']=right.sum()
        assert right.any()==('L15_TEAM' in r['activated'])
    return d
if __name__=='__main__':
    paths=archives(sys.argv[1])
    rows=[r for n in paths for r in map(json.loads,gzip.open(D/(n+'.jsonl.gz'))) if r['pair'] in ('sp_hp','pbc_hp','sp_sp','pbc_bc','hp_hp')]
    assert len(rows)==17600
    tmp=D/'evidence.part.gz'
    with Pool(int(sys.argv[2]) if len(sys.argv)>2 else 6,init,(paths,)) as pool,gzip.open(tmp,'wt',newline='') as f:
        for i,d in enumerate(pool.imap(inspect,rows,chunksize=8)):
            if not i:
                writer=csv.DictWriter(f,list(d),lineterminator='\n');writer.writeheader()
            writer.writerow(d)
            if i%1000==0:print(i,flush=True)
    tmp.replace(D/'tick_evidence.csv.gz')
    print('PASS',len(rows),sum(r['ticks'] for r in rows))
