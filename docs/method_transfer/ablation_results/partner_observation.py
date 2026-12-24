"""Paired closed-loop inference, no training. Argument is output of coordination_evaluation/prepare.py."""
from pathlib import Path
import csv, json, sys, os, multiprocessing as mp, platform
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT/'coordination_evaluation'))
os.environ['OMP_NUM_THREADS']='1'
from evaluate import Recorder, play, matrix, load_all, torch, yaml, provenance, state_digest
OUT = Path(__file__).resolve().parent
KEYS = [9,10,17,20,21,22]
class Masked(Recorder):
    def observe(self):
        obs=super().observe()
        if self.mask:
            obs[self.role][KEYS]=0.
        return obs

def trial(job):
    c,seed=job
    results=[]
    for mask in [False,True]:
        env=Masked(3)
        env.mask,env.role=mask,c['role']
        try:
            r=play(env,c,seed,models,lv)
            results.append(dict(method=c[c['role']],train_seed=c['train_seed'],ppo_role=c['role'],eval_seed=seed,
                                condition='masked' if mask else 'intact',outcome=r['outcome'],ticks=r['ticks'],
                                both_reached=int(len(r['first_exit'])==2),missed_overlap=int('missed_overlap' in r['flags']),
                                mechanism_coverage=r['mechanism_coverage'],success=int(r['outcome']=='success')))
        finally:env.close()
    for k,m in models.items():assert state_digest(m)==ids[k]['weight_sha256']
    return results

if __name__=='__main__':
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    def config(key):return yaml.safe_load((ROOT/'coordination_evaluation'/('evaluation_'+key+'.yaml')).read_text())
    cfg,lv=config('pairings'),config('levels')
    assert provenance()['source_sha256']==cfg['formal_source_sha256']
    cells=list(matrix(cfg,dict(levels=[3],pairs=['sp_hp','pbc_hp'],train_seeds=[0,1,2])))
    models,ids=load_all(cells,ROOT/'runs',cfg,True)
    assert len(models)==7
    jobs=[(c,s) for s in range(970000,970010) for c in cells]
    meta=dict(level=3,interface=lv['interface'],source_sha256=cfg['formal_source_sha256'],python=platform.python_version(),
              torch=str(torch.__version__),seed_first=970000,seed_last=970009,mask_indices=KEYS,models={k:v['weight_sha256'] for k,v in ids.items()})
    (OUT/'partner_observation_design.json').write_text(json.dumps(meta,indent=2))
    with mp.get_context('fork').Pool(5) as pool, (OUT/'partner_observation_episodes.csv').open('w',newline='') as handle:
        for i,rows in enumerate(pool.imap(trial,jobs)):
            if i==0:
                writer=csv.DictWriter(handle,list(rows[0]),lineterminator='\n')
                writer.writeheader()
            writer.writerows(rows)
            if (i+1)%12==0:handle.flush();print(i+1,'paired trials',flush=True)
    assert i+1==120
