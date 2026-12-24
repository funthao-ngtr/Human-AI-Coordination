"""Extra physical stage checks on L7/8, independent of credit assignments."""
from extract_evidence import *
def detailed(r):
    ts=list(map(loads,gzip.decompress(read(r)).splitlines()))
    xy=np.array([t['xy'] for t in ts])
    out={'trace':r['trace'],'fire_max_x':xy[:,0,0].max(),'water_max_x':xy[:,1,0].max(),
         'lift_rider_top':None,'lift_both_top':None,'and_open':None}
    if r['level']==7:
        # Contact with lift at endpoint. This does not require a full trip.
        top=np.array([t['lifts']['L11_ELEVATOR']==863 for t in ts])
        contact=(xy[:,:,0]+30>805)&(xy[:,:,0]<895)&(abs(xy[:,:,1]+42-863)<=4)
        out['lift_rider_top']=int((contact.any(axis=1)&top).any())
        out['lift_both_top']=int(((contact&top[:,None]).any(axis=0)).all())
    if r['level']==8:
        out['and_open']=int(any(t['doors']['L15_GATE2']==1 for t in ts))
    return out
if __name__=='__main__':
    paths=archives(sys.argv[1])
    rows=[r for n in paths for r in map(json.loads,gzip.open(D/(n+'.jsonl.gz'))) if r['level'] in [7,8]]
    with Pool(6,init,(paths,)) as pool:
        res=list(pool.imap(detailed,rows,chunksize=10))
    with open(D/'mechanism_evidence.csv','w',newline='') as f:
        w=csv.DictWriter(f,list(res[0]),lineterminator='\n')
        w.writeheader();w.writerows(res)
    print(len(res))
