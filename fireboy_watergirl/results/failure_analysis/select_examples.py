"""Stratified typical failures plus deterministic contrasts. Read the original archives only."""
from patterns import *
import extract_evidence as src
import sys
def select(d,x):
    chosen={}
    def choose(a,why):
        assert len(a),why
        # Least deviation from median terminal time and last progress within requested stratum
        dist=(a.ticks-a.ticks.median()).abs()+(a.last_progress-a.last_progress.median()).abs()
        r=a.assign(dist=dist).sort_values(['dist','case_id']).iloc[0]
        chosen.setdefault(r.case_id,[]).append(why)
        return r
    for (level,p),g in x[~x.success].groupby(['level','pair']):
        mode=g.tag.mode().iat[0]
        choose(g[g.tag.eq(mode)],'modal')
    for l,p,tag in [(1,'sp_hp','hazard'),(2,'sp_hp','hazard'),(3,'sp_hp','exit_timing'),
                    (3,'sp_hp','mechanism_stall'),(4,'pbc_hp','hazard'),(5,'sp_hp','exit_timing'),
                    (5,'pbc_hp','solo_exit'),(8,'pbc_hp','team_access')]:
        a=x[(x.level==l)&(x.pair==p)&(x.tag==tag)&(x.outcome_other=='success')]
        if l==5 and p=='sp_hp':a=a[a.support.eq(True)]
        if l==1:a=a[a.hp_no_jump]
        if l==2:a=a[a.ppo_dead]
        r=choose(a,'paired_loss')
        chosen.setdefault(r.case_id_other,[]).append('paired_win')
    for cond,why in [(x.static600,'static'),(x.tag.eq('other_timeout'),'other'),(x.victim.eq('both'),'double_death'),
                     (x.level.eq(5)&x.success&x.support.eq(False),'undetected_support'),
                     (x.level.eq(8)&x.missed,'after_team'),(x.level.eq(7)&x.support.eq(True)&x.timeout,'after_lift'),
                     (x.level.eq(5)&x.relay_gap&x.support.eq(True),'front_only'),
                     (x.level.eq(6)&x.loop,'reversal')]:
        choose(x[cond],why)
    choose(d[(d.level==8)&(d.tag=='team_direction')],'reference')
    ids=d[d.case_id.isin(chosen)].copy()
    ids['selection']=ids.case_id.map(lambda v:'|'.join(chosen[v]))
    ids['train_seed']=ids.train_seed.astype('Int64')
    cols=['case_id','selection','level','pair','train_seed','role','eval_seed','outcome','tag','ticks','raw_return','trace','trace_sha256']
    ids=ids[cols].sort_values(['level','pair','case_id']).reset_index(drop=True)
    assert len(ids)==len(chosen)
    return ids
if __name__=='__main__':
    d,x=load()
    ids=select(d,x)
    src.init(src.archives(sys.argv[1]))
    T.mkdir(exist_ok=True)
    for r in ids.to_dict('records'):
        (T/(r['case_id']+'.jsonl.gz')).write_bytes(src.read(r))
    save(ids,'representatives.csv')
    tables(d,x)
    print(ids.iloc[:,:10].to_string(index=False))
