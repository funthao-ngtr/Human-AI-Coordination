"""Optional: python rebuild_traces.py PATH_TO_BOTH_FULL_ZIPS [workers]"""
from pathlib import Path
import gzip,hashlib,zipfile,sys,json,csv,multiprocessing as mp
try:
    import orjson as parser
except ImportError:
    parser=json
from data.metrics_calculator import episode
D=Path('data')
def read(p):
    return json.loads(p.read_text(encoding='utf8'))
levels={i:read(D/f'level_{i:02}.json') for i in range(1,9)}
targets=read(D/'self_play.json')['levels']['levels']
def init(files):
    global archives
    archives={k:zipfile.ZipFile(p) for k,p in files.items()}
def digest(r):
    b=archives['ppo_bc' if r['pair'].startswith('pbc') else 'self_play'].read(r['trace'])
    assert hashlib.sha256(b).hexdigest()==r['trace_sha256']
    ts=list(map(parser.loads,gzip.decompress(b).splitlines()))
    l=r['level']
    check=episode(ts,targets[str(l)]['targets'])
    for k,v in check.items():
        assert v==r[k] or (isinstance(v,float) and abs(v-r[k])<1e-7),(r['trace'],k,v,r[k])
    d={'trace':r['trace']}
    # First activation and first verified interaction/support, in physics ticks.
    acts={}; events=[]; solo=run=longest=0
    for t in ts:
        for a in t['active']: acts.setdefault(a,t['tick'])
        for kind,uid,actors in t['events']:
            if kind in ('cooperation','interaction'):events.append(t['tick'])
        f,w=t['goals']
        if f!=w:
            solo+=1
            run=run+1 if (run and f==prev) else 1
            longest=max(longest,run);prev=f
        else:run=0
    assert set(acts)==set(r['activated'])
    d.update(first_active=min(acts.values(),default=None),first_verified=min(events,default=None),
             front=acts.get('REF1_FRONT_PLATE'),back=acts.get('REF1_BACK_PLATE'),
             team=acts.get('L15_TEAM'),solo_ticks=solo,longest_solo=longest)
    for j,name in enumerate(('fire','water')):
        x,y=ts[-1]['xy'][j]
        hits=[]
        for h in levels[l]['hazards']:
            a,c,w,hgt=h['rect']
            if h['type'] in ('acid',('water','lava')[j]) and x<a+w and a<x+30 and y<c+hgt and c<y+42:
                hits.append(h['type'])
        assert len(hits)==int(name in r['dead']),(r['trace'],hits,ts[-1])
        d[name+'_hazard']=next(iter(hits),None)
        d[name+'_last_action']=ts[-1]['a'][j]
        d[name+'_jump_last30']=int(any(t['a'][j]>=3 for t in ts[-30:]))
    return d
if __name__=='__main__':
    files={};rows=[]
    for k in ['self_play','ppo_bc']:
        spec=read(D/(k+'_validation.json'))
        p,=Path(sys.argv[1]).rglob(spec['archive'])
        assert hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==spec['archive_sha256']
        files[k]=p
        rows.extend(map(json.loads,gzip.open(D/(k+'.jsonl.gz'))))
    with mp.Pool(int(sys.argv[2]) if len(sys.argv)>2 else 4,init,(files,)) as pool, gzip.open(D/'tick_features.csv.gz','wt',newline='') as out:
        for i,r in enumerate(pool.imap(digest,rows,chunksize=12)):
            if not i:
                w=csv.DictWriter(out,list(r));w.writeheader()
            w.writerow(r)
            if i%1000==0:print(i,flush=True)
    print('Verified',i+1,'episodes',sum(r['ticks'] for r in rows),'ticks')
