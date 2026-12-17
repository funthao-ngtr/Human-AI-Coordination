"""Task 5 functional acceptance from existing learning evidence, not another pilot.
Historical H1N learning/replication is retained as historical, never relabeled as
integrated-source training. Direct private shard re-audit is optional; the
original converted-data and training-time loader audits are recorded separately.
Never opens the formal release gate.
"""
import argparse, collections, csv, json, math, os, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
from training.common.contract import read_json,write_json,sha_file
from training.common.runner import provenance
from training.common.checkpoint import load_ppo,load_human,state_digest
from verify_consistency import common_contract,audit_human,audit_dataset,audit_pilots

SOURCE='c58be86a75ba421eb6a4df29d7ce3b18da76e01a009e35356b9d538975adf5a2'
DATASET='daad3152f75b0860ec9332b295b7a6978264e078439998401014414b260d02ab'
BC_FINAL='f5158c7ab3b20fe8084d172febb23cbe839c4766173885253bec280ac9255524'
BC_FILE='04a37ecae54a8ad26785fe7ae8155ffe748b58b3ffe2f17025a81b6b4f05fada'
HIST=ROOT/'experiments/method_transfer/04_integrated_final_pilot/results/verification'

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--humans',type=Path,required=True)
    p.add_argument('--pilot',type=Path,required=True)
    p.add_argument('--dataset',type=Path)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    report=dict(status='IN_PROGRESS',scope='Task 5 implementation acceptance; no new learning experiment',checks={})
    def save():write_json(a.out/'consistency_report.json',report)
    save()
    try:
        source=provenance()
        assert source['source_sha256']==SOURCE,'Training source differs from the reviewed real BC pilot'
        assert not read_json(ROOT/'configs/formal_training/release_gate.json')['official_launch_allowed']
        report['source']={k:v for k,v in source.items() if k!='files'}
        report['checks']['common_config']=dict(status='PASS',pairs=common_contract());save()
        assert len(report['checks']['common_config']['pairs'])==48

        # Existing primary records for Task 5.2–5.4. No duplicated long training.
        parity=read_json(HIST/'native_parity.json');conv=read_json(HIST/'conversion_report.json')
        assert parity['status']=='PASS' and {x['level'] for x in parity['levels'] if x['status']=='PASS'}==set(range(1,9))
        assert conv['status']=='PASS' and conv['obs_dim']==664 and conv['repeat']==2
        assert sum(v['episodes'] for v in conv['splits'].values())==372
        assert sum(v['retained'] for v in conv['splits'].values())==336306
        with (HIST/'replication_summary.csv').open(newline='') as f:rep=list(csv.DictReader(f))
        assert {(int(x['level']),int(x['seed']),x['mode']) for x in rep}=={(l,s,m) for l in (1,3,5,8) for s in (1,2) for m in ('stochastic','greedy')}
        assert all(int(x['episodes'])==50 and int(x['training_ticks'])>=2000000 for x in rep)
        report['checks']['historical_learning']=dict(status='RECORDED_VERIFIED',native_parity_layouts=8,
                  representative_replicates=8,scope='Historical H1N runner, not integrated-source SP pilot; failures retained');save()

        # Verify actual trained Human Model files, 48 candidate histories, selection & 16 reports.
        humans,paths=audit_human([a.humans])
        assert len(humans)==16 and all(x['independent_rollout']=='PASS' for x in humans.values())
        assert sum(x['candidate_count'] for x in humans.values())==48
        totals=collections.Counter()
        for (l,purpose),path in paths.items():
            meta=read_json(path.parent/'config.json')
            assert meta['dataset']['dataset_sha256']==DATASET and meta['dataset']['episodes']==372
            assert meta['dataset']['pairs']==15 and meta['dataset']['participants']==30 and meta['dataset']['leakage'] is False
            for sub in ('train','val'):totals[purpose+'_'+sub]+=meta[sub+'_samples']
        assert dict(totals)=={k:v['retained'] for k,v in conv['splits'].items()}
        report['checks']['human_models']=list(humans.values())
        report['checks']['dataset_training_evidence']=dict(status='PASS_RECORDED_TRAINING_AUDIT',dataset_sha256=DATASET,
                     samples_by_split=dict(totals),source='Native conversion report and all 16 training metadata records; no split overlap reported')
        if a.dataset:
            ds=audit_dataset([a.dataset]);assert ds['status']=='PASS' and ds['identity']['dataset_sha256']==DATASET
            report['checks']['private_shards']=ds
        else:report['checks']['private_shards']=dict(status='NOT_REAUDITED',note='Original training-time loader and conversion checks retained; no claim of new direct shard audit.')
        save()

        # Reuse trained PPO-BC pilot; verify selected BC and current source.
        pilots,pairs=audit_pilots([a.pilot],source,humans)
        row=next(x for x in pilots if (x['method'],x['level'],x['seed'])==('ppo_bc',1,0))
        assert row['checkpoint_sha256']==BC_FINAL and row['source_matches'] and row['matching_selected_bc']
        cp=a.pilot/'ppo_bc/L01/seed_0/checkpoints/final.pt';assert sha_file(cp)==BC_FINAL
        report['checks']['pilot_runs']=pilots;report['checks']['matched_integrated_pilot_pairs']=pairs
        report['checks']['matched_integrated_pilot_scope']='Optional extra evidence, not a Task 5 requirement; historical SP pilot and replication retained separately.'
        save()

        # Current-source functional tests, no learning pilot. Recheck exact resume
        # using the repository's 512-tick fixture test.
        for script in ('tests/formal_training/test_offline_contract.py','tests/formal_training/test_torch_update.py'):
            proc=subprocess.run([sys.executable,str(ROOT/script)],cwd=ROOT,check=True,text=True,capture_output=True)
            print(proc.stdout,flush=True)
            report['checks'][Path(script).stem]=dict(status='PASS',output=proc.stdout.strip());save()
        fixture=a.out/'fixture_smoke'
        subprocess.run([sys.executable,str(ROOT/'scripts/formal_training/smoke_native.py'),'--out',str(fixture)],cwd=ROOT,check=True)
        report['checks']['fixture_smoke']=read_json(fixture/'smoke_report.json');save()

        # Both current pipelines' saved PPO models must actually run with selected
        # independent HProxy in both roles. SP is a smoke checkpoint; PPO-BC is its
        # real 2M pilot checkpoint. This verifies compatibility, NOT performance.
        import torch
        from evaluation.native_eval import evaluate
        torch.set_num_threads(1)
        hp,hid=load_human(paths[(1,'hproxy')],'hproxy',expected_level=1)
        _,bid=load_human(paths[(1,'bc')],'bc',expected_level=1)
        assert bid['file_sha256']==BC_FILE and hid['dataset_sha256']==bid['dataset_sha256']==DATASET
        results=[]
        for method,path in [('self_play',fixture/'self_play/resume/checkpoints/final.pt'),('ppo_bc',cp)]:
            model,d=load_ppo(path);assert d['config']['method']==method
            assert d['config']['interface']== 'fwg-h1n-664-r2-v1'
            model_before=state_digest(model);hp_before=state_digest(hp)
            evals={}
            for role in ('fire','water'):
                metrics,episodes=evaluate(model,1,2,941000,'stochastic',hp,role)
                assert metrics['episodes']==len(episodes)==2 and metrics['ppo_role']==role
                assert all(x['outcome'] in ('success','death','timeout') and 0<x['ticks']<=3600 and math.isfinite(x['raw_return']) for x in episodes)
                write_json(a.out/f'evaluation/{method}_{role}.json',dict(metrics=metrics,episodes=episodes))
                evals[role]=metrics
            assert model_before==state_digest(model) and hp_before==state_digest(hp)
            results.append(dict(method=method,checkpoint_sha256=sha_file(path),profile=d['config']['profile'],evaluation=evals))
        report['checks']['hproxy_runtime']=dict(status='PASS_FUNCTIONAL_ONLY',partner=hid,methods=results)
        report['status']='READY_FOR_GROUP_REVIEW'
        report['note']='Task 5 technical evidence complete at documented scope. No claim of all-layout stability or matched integrated SP pilot unless supplied. Release requires explicit review; gate is unchanged.'
        save()
    except Exception as e:
        report['status']='CHECK_FAILED';report['error']=str(e);save();raise
    print(report['status'],flush=True)

if __name__=='__main__':main()
