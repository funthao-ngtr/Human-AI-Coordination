"""Convert fw-hm-prep-v1 demonstrations to H1N observations; preserve split identity.
Run from fireboy_watergirl with python -m training.behavior_cloning.convert_h1n_dataset
--data /path/FireWater_Human_Model_Data --output /private/output.
No human trajectories are committed to GitHub.
"""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path
import numpy as np

SETS=('bc','hproxy')
SUBSETS=('train','val')

def read_splits(root):
    groups={}
    used_ids=set();used_pairs=set();used_people=set()
    for purpose in SETS:
        for subset in SUBSETS:
            path=root/purpose/(subset+'_manifest.csv')
            with path.open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
            ids={r['episode_id'] for r in rows};pairs={r['pair_key'] for r in rows}
            people={r[k] for r in rows for k in ('fire_id','water_id')}
            if len(ids)!=len(rows) or used_ids & ids or used_pairs & pairs or used_people & people:
                raise ValueError('Split leakage or duplicate episode')
            used_ids.update(ids);used_pairs.update(pairs);used_people.update(people)
            groups[(purpose,subset)]=rows
    return groups

def cadence(actions):
    """At each even tick, use only labels unchanged through its 2-tick block.
    Last singleton is valid only when replay confirms genuine episode end.
    Independent role mask supports one-role BC without inventing partner actions.
    """
    if actions.ndim!=2 or actions.shape[1]!=2 or not np.issubdtype(actions.dtype,np.integer) or not len(actions) or not np.all((actions>=0)&(actions<6)):
        raise ValueError('Invalid joint action array')
    labels=actions[::2].astype(np.int64)
    mask=np.ones(labels.shape,dtype=bool);n=len(actions)//2
    mask[:n]=actions[:2*n:2]==actions[1::2]
    return labels,mask

def convert_episode(root,row):
    from environment.transfer_env import TransferEnv
    p=root/'data'/'episodes'/row['episode_id']
    actions=np.load(str(p)+'.act.npy',allow_pickle=False,mmap_mode='r')
    legacy_obs=np.load(str(p)+'.obs.npy',allow_pickle=False,mmap_mode='r')
    legacy_rewards=np.load(str(p)+'.rew.npy',allow_pickle=False,mmap_mode='r')
    meta=json.loads(Path(str(p)+'.json').read_text())
    n=int(row['T']);level=int(row['level_id'])
    if actions.shape!=(n,2) or legacy_obs.shape!=(n,1952) or legacy_rewards.shape!=(n,) or int(meta['max_steps'])!=3600 or int(meta['level_id'])!=level:
        raise ValueError('Source schema/horizon mismatch')
    if not np.isfinite(legacy_obs).all() or not np.isfinite(legacy_rewards).all():
        raise ValueError('Nonfinite legacy data')
    labels,mask=cadence(actions)
    obs=np.empty((len(labels),2,664),dtype=np.float32)
    env=TransferEnv(level);env.reset(seed=0);max_error=0.;max_reward_error=0.
    try:
        for t,action in enumerate(actions):
            # Native replay of actual human actions, NOT repeating modified labels.
            legacy=env.legacy_observe()['fire']
            err=float(np.max(np.abs(legacy-legacy_obs[t])))
            max_error=max(max_error,err)
            if err>1e-5:raise ValueError(f'Legacy observation mismatch at tick {t}: {err}')
            if t%2==0:
                o=env.observe();obs[t//2]=np.stack([o['fire'],o['water']])
            _,terminated,truncated,info=env._tick(action)
            re=abs(float(legacy_rewards[t])-info['legacy_reward']);max_reward_error=max(max_reward_error,re)
            if re>1e-5:raise ValueError(f'Legacy reward mismatch at tick {t}: {re}')
            if (terminated or truncated)!=(t==n-1):raise ValueError(f'Termination mismatch at tick {t}')
        if info['termination_reason']!=row['end_reason']:raise ValueError('Outcome mismatch')
        if not np.isfinite(obs).all() or not np.all(obs[:,:,0]==[0,1]):raise ValueError('Converted observation schema mismatch')
    finally:env.close()
    return obs,labels,mask,dict(ticks=n,anchors=len(labels),retained=int(mask.sum()),
        joint_compatible=int(mask.all(1).sum()),max_obs_error=max_error,max_reward_error=max_reward_error,
        class_counts=np.bincount(labels[mask],minlength=6).tolist())

def main():
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    groups=read_splits(a.data)
    a.output.mkdir(parents=True,exist_ok=False)
    report={'status':'IN_PROGRESS','obs_dim':664,'repeat':2,'splits':{},'source':'fw-hm-prep-v1'}
    report_path=a.output/'conversion_report.json'
    def save():report_path.write_text(json.dumps(report,indent=2))
    save()
    try:
        for (purpose,subset),rows in groups.items():
            folder=a.output/purpose/subset;folder.mkdir(parents=True);stats=[];manifest=[]
            for i,row in enumerate(rows):
                o,y,m,s=convert_episode(a.data,row)
                # Split-preserving episode shards; metadata remains private.
                np.savez_compressed(folder/(row['episode_id']+'.npz'),obs=o,actions=y,mask=m)
                manifest.append(dict(episode_id=row['episode_id'],level_id=row['level_id'],
                    pair_key=row['pair_key'],fire_id=row['fire_id'],water_id=row['water_id'],anchors=len(y),samples=int(m.sum())))
                stats.append(s)
                print(purpose,subset,i+1,'/',len(rows),'parity OK',flush=True)
            with (folder/'manifest.csv').open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(manifest[0]));w.writeheader();w.writerows(manifest)
            report['splits'][purpose+'_'+subset]=dict(episodes=len(rows),
                ticks=sum(s['ticks'] for s in stats),anchors=sum(s['anchors'] for s in stats),
                retained=sum(s['retained'] for s in stats),joint_compatible=sum(s['joint_compatible'] for s in stats),
                max_obs_error=max(s['max_obs_error'] for s in stats),max_reward_error=max(s['max_reward_error'] for s in stats),
                class_counts=np.sum([s['class_counts'] for s in stats],axis=0).tolist())
            save()
        report['status']='PASS'
    except Exception as e:
        report['status']='FAIL';report['error']=str(e);save();raise
    save()

if __name__=='__main__': main()
