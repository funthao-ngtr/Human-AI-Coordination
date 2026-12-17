"""One immutable experimental identity shared by both PPO methods."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ROLES=('fire','water')
INTERFACE='fwg-h1n-664-r2-v1'
DIM=664
NA=6
GAMMA=.995
LAM=.95
REPEAT=2
HORIZON=3600

def read_json(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def hash_obj(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def sha_file(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for x in iter(lambda:f.read(1024*1024),b''):h.update(x)
    return h.hexdigest()
def write_json(path,obj):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_name(p.name+'.tmp');tmp.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf-8');tmp.replace(p)

def interface_recipe_sha():
    h=read_json(ROOT/'configs/method_transfer/h1n_locked.json')
    keys=('version','engine','engine_commit','profile','variant','observation','action','horizon','repeat','gamma_tick','lambda_tick','reward')
    return hash_obj({k:h[k] for k in keys})

def load_config(profile, method, level, seed):
    if method not in ('self_play','ppo_bc') or profile not in ('smoke','pilot','formal') or type(level)!=int or level not in range(1,9):
        raise ValueError('Invalid method/profile/layout')
    c=read_json(ROOT/'configs/formal_training/common.json')
    h=read_json(ROOT/'configs/method_transfer/h1n_locked.json')
    if h['version']!=INTERFACE or h['observation']['dim']!=DIM or h['repeat']!=REPEAT or h['horizon']!=HORIZON or h['gamma_tick']!=GAMMA or h['lambda_tick']!=LAM:
        raise ValueError('Interface configuration mismatch')
    if c['interface']!=INTERFACE or any(c['ppo'][k]!=h['ppo'][k] for k in h['ppo']):
        raise ValueError('Common PPO configuration differs from H1N lock')
    if profile=='formal':
        gate=read_json(ROOT/'configs/formal_training/release_gate.json')
        # Keep waived checks distinct from passed tests; only explicitly approved,
        # non-repeated acceptance checks may be waived for the locked release.
        required=gate['required']
        waivable={'task54_native_selfplay_smoke_pilot_replication','task57_common_config_checkpoint_evaluation_audit'}
        waived={k for k,v in required.items() if v=='WAIVED_BY_USER'}
        approval=gate.get('user_release_approval',{})
        full_pass=gate.get('status')=='PASS' and all(v=='PASS' for v in required.values())
        accepted_lock=(gate.get('status')=='APPROVED_WITH_WAIVERS' and bool(waived)
            and waived<=waivable and waived==set(approval.get('waived_checks',[]))
            and approval.get('decision')=='AUTHORIZE_FORMAL_TRAINING_ON_EXISTING_EVIDENCE'
            and all(v in ('PASS','WAIVED_BY_USER') for v in required.values()))
        if not gate.get('official_launch_allowed') or not (full_pass or accepted_lock) or not gate.get('approved_source_commit'):
            raise RuntimeError('Official training is blocked by unreviewed release gates')
    settings=dict(c['ppo'],**c['profiles'][profile])
    schedule=c['partner']['sp' if method=='self_play' else 'ppo_bc']
    if profile=='smoke' and method=='ppo_bc':schedule=[[0,1],[1,1]] # ensure BC is actually exercised
    return dict(version=c['version'],interface=INTERFACE,interface_sha256=interface_recipe_sha(),common_sha256=hash_obj(c),
                method=method,profile=profile,level=level,seed=seed,policy=c['policy'],
                schedule=schedule,
                gamma_tick=GAMMA,lambda_tick=LAM,repeat=REPEAT,horizon=HORIZON,**settings)
