"""Role-conditioned H1N dataset; compatible with torch DataLoader or NumPy.
Only load a conversion whose complete parity report is PASS.
"""
import csv
import json
from pathlib import Path
from functools import lru_cache
import numpy as np

class H1NDataset:
    def __init__(self, root, purpose, subset):
        if purpose not in ('bc','hproxy') or subset not in ('train','val'):
            raise ValueError('Invalid split')
        root=Path(root)
        report=json.loads((root/'conversion_report.json').read_text())
        if report['status']!='PASS' or report['obs_dim']!=664 or report['repeat']!=2:
            raise ValueError('Conversion has not passed replay parity')
        self.folder=root/purpose/subset
        with (self.folder/'manifest.csv').open(newline='') as f:self.rows=list(csv.DictReader(f))
        self.index=[]
        for i,row in enumerate(self.rows):
            with np.load(self.folder/(row['episode_id']+'.npz'),allow_pickle=False) as a:
                y=a['actions'];m=a['mask']
                if y.shape!=m.shape or m.dtype!=bool or int(m.sum())!=int(row['samples']):
                    raise ValueError('Invalid converted shard')
                self.index.extend((i,int(t),int(role)) for t,role in np.argwhere(m))
        if len(self.index)!=report['splits'][purpose+'_'+subset]['retained']:
            raise ValueError('Missing converted samples')
    def __len__(self):return len(self.index)
    @lru_cache(maxsize=8)
    def _load(self,i):
        with np.load(self.folder/(self.rows[i]['episode_id']+'.npz'),allow_pickle=False) as a:
            return a['obs'],a['actions']
    def __getitem__(self,i):
        e,t,r=self.index[i];o,y=self._load(e)
        x=np.array(o[t,r],dtype=np.float32);label=int(y[t,r])
        if x.shape!=(664,) or x[0]!=r or not np.isfinite(x).all() or not 0<=label<6:
            raise ValueError('Invalid converted feature or label')
        return x,label
    def meta(self,i):
        e,t,r=self.index[i];row=self.rows[e]
        return dict(episode_id=row['episode_id'],t=2*t,role=r,pair=row['pair_key'],
                    participant=row['fire_id' if r==0 else 'water_id'],level=int(row['level_id']))
