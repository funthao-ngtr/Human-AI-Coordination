"""Additional physical milestones for the FWG formal evaluation. No policy inference."""
import csv,gzip,hashlib,json,sys,zipfile
import numpy as np
from pathlib import Path
from multiprocessing import Pool
try:
    from orjson import loads
except ImportError:
    from json import loads

def init(paths):
    global zips
    zips={m:zipfile.ZipFile(p) for m,p in paths.items()}

def inspect(r):
    raw=zips['ppo_bc' if r['pair'].startswith('pbc') else 'self_play'].read(r['trace'])
    assert hashlib.sha256(raw).hexdigest()==r['trace_sha256']
    ts=list(map(loads,gzip.decompress(raw).splitlines()))
    assert len(ts)==r['ticks'] and ts[-1]['reason']==r['outcome']
    xy=np.asarray([t['xy'] for t in ts])
    g=np.asarray([t['goals'] for t in ts])
    a=np.asarray([t['a'] for t in ts])
    l=r['level']
    out={'trace':r['trace']}
    for j,who in enumerate(['fire','water']):
        xx,yy=xy[:,j,:].T
        hits=np.flatnonzero(g[:,j])
        goal=hits[0] if len(hits) else None
        assert (int(goal)+1 if goal is not None else None)==r['first_exit'].get(who)
        def flag(k,cond):
            out[who+'_'+k]=int(np.any(cond))
        flag('left_exit',goal is not None and not g[goal:,j].all())
        flag('died_after_exit',who in r['dead'] and goal is not None)
        out[who+'_jump_commands']=int((a[::2,j]>=3).sum())
        if goal is not None:
            away=np.flatnonzero(~g[goal:,j])
            out[who+'_first_stay']=int(away[0]) if len(away) else len(ts)-goal
        # Contact uses the actual platform top, horizontal overlap and the 30x42 body.
        def platform(u,v,y):
            return (xx+30>u)&(xx<v)&(yy+42==y)
        def zone(u,v,y1,y2):
            return (xx+30>u)&(xx<v)&(yy+42>y1)&(yy<y2)
        if l==1:
            flag('past_pool',xx>=(425 if j==0 else 765))
        if l==2:
            flag('side_platform',platform(675,765,520) if j==0 else platform(435,525,520))
            flag('center_platform',platform(550,650,420))
        if l in [3,4]:
            u=([230,925] if l==3 else [300,530])[j]
            flag('own_lever_zone',zone(u-15,u+45,593,637))
            uid=(['L6_LEFT','L6_RIGHT'] if l==3 else ['L8_FIRE','L8_WATER'])[j]
            flag('own_lever_on',uid in r['activated'])
            flag('past_gate',(xx>=430 if j==0 else xx+30<=770) if l==3 else xx>=850)
        if l==5:
            flag('past_gate',xx>=630)
            flag('returned',np.any(xx>=630) and np.any(xx[np.argmax(xx>=630):]<=570))
        if l==6:
            flag('right_step',platform(1530,1630,1030))
            flag('lower_floor',platform(250,1500,925))
            flag('left_step',platform(130,230,820))
            flag('middle_floor',platform(250,1500,715))
        if l==7:
            flag('lower_floor',platform(300,760,875)|platform(940,1400,875))
            flag('upper_floor',platform(300,1400,665))
            lift=np.fromiter((t['lifts']['L11_ELEVATOR'] for t in ts),int)
            contact=(np.abs(yy+42-lift)<=4)&(xx+30>805)&(xx<895)
            flag('lift_contact',contact)
            flag('ascending_contact',contact&(np.diff(lift,prepend=1073)<0))
            flag('top_contact',contact&(lift==863))
        if l==8:
            flag('past_gate',xx>=700)
            z=zone(925,985,593,637)
            out[who+'_first_team']=int(np.argmax(z))+1 if z.any() else None
            flag('past_team',xx>=985)
            flag('past_final',xx>=1200)
    if l==8:
        xx,yy=xy[:,:,0],xy[:,:,1]
        z=(xx+30>925)&(xx<985)&(yy+42>593)&(yy<637)
        if z.any(axis=0).all():
            f,w=[np.flatnonzero(v) for v in z.T]
            k=np.searchsorted(w,f)
            out['closest_zone_ticks']=min(np.abs(f-w[k.clip(0,len(w)-1)]).min(),np.abs(f-w[(k-1).clip(0,len(w)-1)]).min())
    return out
if __name__=='__main__':
    D=Path(sys.argv[1])/'fireboy_watergirl/results/failure_analysis/data'
    paths={};rows=[]
    for m in ['self_play','ppo_bc']:
        meta=json.loads((D/(m+'_validation.json')).read_text())
        p,=Path(sys.argv[2]).rglob(meta['archive'])
        with open(p,'rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==meta['archive_sha256']
        paths[m]=p
        rows.extend(map(json.loads,gzip.open(D/(m+'.jsonl.gz'))))
    assert len(rows)==17600
    with Pool(6,init,(paths,)) as pool:
        out=[]
        for n,r in enumerate(pool.imap(inspect,rows,chunksize=10),1):
            out.append(r)
            if n%2000==0:print(n,flush=True)
    fields=list(dict.fromkeys(k for row in out for k in row))
    with gzip.open('stage_evidence.csv.gz','wt',newline='') as f:
        writer=csv.DictWriter(f,fields,lineterminator='\n')
        writer.writeheader();writer.writerows(out)
    print('OK',len(out))
