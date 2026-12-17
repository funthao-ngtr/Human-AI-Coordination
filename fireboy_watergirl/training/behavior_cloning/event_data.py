"""Event labels from actual previous physics tick, never policy input features."""
import hashlib
import numpy as np
from .data import materialize

EVENTS = ('hold', 'transition', 'jump_onset')

def event_groups(actions):
    a=np.asarray(actions)
    if a.ndim!=2 or a.shape[1]!=2 or not len(a) or not np.issubdtype(a.dtype,np.integer) or not np.all((a>=0)&(a<6)):
        raise ValueError('Invalid raw joint actions')
    current=a[::2]
    previous=np.concatenate([np.zeros((1,2),dtype=a.dtype),a[1::2][:len(current)-1]])
    return np.where((current>=3)&(previous<3),2,np.where(current!=previous,1,0)).astype(np.int64)

def event_weights(groups, config):
    counts=np.bincount(groups,minlength=3)
    if len(counts)!=3 or not counts.sum():raise ValueError('Invalid event group counts')
    weights=np.ones(3,dtype=np.float64)
    for i,cap in [(1,config['transition_cap']),(2,config['jump_onset_cap'])]:
        if counts[i]:
            weights[i]=np.clip(counts[0]/(2*counts[i]),1,cap)
    weights/=np.dot(counts,weights)/counts.sum()
    return weights.astype(np.float32),counts

def attach_events(root, source, purpose, subset, report, groups, raw_groups):
    from .convert_h1n_dataset import cadence
    arrays=materialize(root,purpose,subset,report,groups)
    raw={r['episode_id']:r for r in raw_groups[purpose,subset]}
    rows=groups[purpose,subset]
    if set(raw)!=set(r['episode_id'] for r in rows):raise ValueError('Source/converted split IDs mismatch')
    events=[];digest=hashlib.sha256()
    for r in rows:
        name=r['episode_id'];s=raw[name]
        if any(r[k]!=s[k] for k in ('level_id','pair_key','fire_id','water_id')):
            raise ValueError('Source/converted metadata mismatch')
        actions=np.load(source/'data'/'episodes'/(name+'.act.npy'),allow_pickle=False)
        if len(actions)!=int(s['T']):raise ValueError('Raw episode length mismatch')
        labels,mask=cadence(actions)
        with np.load(root/purpose/subset/(name+'.npz'),allow_pickle=False) as f:
            if not np.array_equal(labels,f['actions']) or not np.array_equal(mask,f['mask']):
                raise ValueError('Action/cadence mismatch')
        digest.update(np.asarray(actions.shape,dtype='<i8').tobytes())
        digest.update(np.asarray(actions,dtype='<i8').tobytes())
        events.append(event_groups(actions)[mask])
    eg=np.concatenate(events)
    if len(eg)!=len(arrays[1]):raise ValueError('Event alignment mismatch')
    return (*arrays,eg),digest.hexdigest()
