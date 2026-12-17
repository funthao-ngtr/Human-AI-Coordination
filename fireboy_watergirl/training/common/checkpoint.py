"""Versioned checkpoint IO, strict kind/interface and frozen partner identity."""
import hashlib
from pathlib import Path
import torch
from .contract import INTERFACE, DIM, NA, sha_file, interface_recipe_sha
from .models import ActorCritic,HumanPolicy

def save(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+'.tmp');torch.save(data,tmp);tmp.replace(path)

def load(path):
    return torch.load(path,map_location='cpu',weights_only=True)

def state_digest(model):
    h=hashlib.sha256()
    for name,t in sorted(model.state_dict().items()):
        x=t.detach().cpu().contiguous()
        h.update(name.encode());h.update(str(x.dtype).encode());h.update(str(tuple(x.shape)).encode());h.update(x.numpy().tobytes())
    return h.hexdigest()

def human_payload(model,purpose,**kw):
    if purpose not in ('bc','hproxy'):raise ValueError('Invalid purpose')
    return dict(kind='human_policy',purpose=purpose,interface=INTERFACE,obs_dim=DIM,actions=NA,
                architecture='mlp_64_64_relu',interface_sha256=interface_recipe_sha(),model=model.state_dict(),weight_sha256=state_digest(model),**kw)

def load_human(path,purpose,allow_fixture=False,expected_level=None):
    d=load(path)
    if d.get('kind')!='human_policy' or d.get('purpose')!=purpose or d.get('interface')!=INTERFACE or d.get('architecture')!='mlp_64_64_relu' or d.get('obs_dim')!=DIM or d.get('actions')!=NA or d.get('interface_sha256')!=interface_recipe_sha():
        raise ValueError('Human checkpoint has wrong type/scope/interface')
    if d.get('fixture',False):
        if not allow_fixture:raise ValueError('Synthetic fixture is smoke-only')
    elif not d.get('dataset_sha256') or not d.get('validated_checkpoint') or not d.get('selected_checkpoint') or type(d.get('level')) is not int or d['level'] not in range(1,9):
        raise ValueError('Human checkpoint has not been selected on validation')
    if not d.get('fixture',False) and expected_level is not None and d['level']!=expected_level:raise ValueError('Human checkpoint layout mismatch')
    model=HumanPolicy();model.load_state_dict(d['model'],strict=True);model.eval()
    for p in model.parameters():p.requires_grad_(False)
    if state_digest(model)!=d['weight_sha256']:raise ValueError('Weight fingerprint mismatch')
    return model,dict(file_sha256=sha_file(path),weight_sha256=d['weight_sha256'],purpose=purpose,dataset_sha256=d.get('dataset_sha256'),fixture=bool(d.get('fixture')),selected_seed=d.get('seed'),level=d.get('level'))

def load_ppo(path):
    d=load(path)
    if d.get('kind')!='ppo' or d.get('config',{}).get('interface')!=INTERFACE or d.get('config',{}).get('interface_sha256')!=interface_recipe_sha():
        raise ValueError('Wrong PPO checkpoint interface')
    model=ActorCritic();model.load_state_dict(d['model'],strict=True);model.eval()
    if state_digest(model)!=d['model_sha256']:raise ValueError('PPO checkpoint digest mismatch')
    return model,d
