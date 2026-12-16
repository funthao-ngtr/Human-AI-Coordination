"""Flat Level-1 diagnostic only; optional native physics parity gate. No imitation."""
import argparse,csv,json,os,sys,subprocess,shutil
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.distributions import Categorical
COMMIT='dcf839f97217347a19d49a2a443af377f2faa492'
REPO='https://github.com/funthao-ngtr/Human-AI-Coordination.git'
DX=np.array([0,-5,5,0,-5,5]); JUMP=np.array([0,0,0,1,1,1],bool)
class Flat:
 def __init__(self,n,task='jump',relative=True,horizon=240,seed=0,death=0.,dense=False):
  self.n=n;self.a=1 if task=='jump' else 2;self.task=task;self.relative=relative;self.horizon=horizon;self.rng=np.random.default_rng(seed);self.death=death;self.dense=dense
  self.h=np.array([340,680])[:self.a];self.go=np.array([1010,1100])[:self.a];self.start=np.array([80,140])[:self.a]
  self.x=np.zeros((n,self.a));self.y=self.x.copy();self.v=self.x.copy();self.dx=self.x.copy();self.g=np.zeros_like(self.x,bool);self.held=self.g.copy();self.cross=self.g.copy();self.goal=self.g.copy();self.origin=self.x.copy();self.t=np.zeros(n,int);self.reset(np.ones(n,bool))
 def reset(self,m):
  self.x[m]=self.start if self.task=='level1' else self.rng.integers(180,291,size=(m.sum(),1));self.y[m]=578;self.v[m]=0;self.dx[m]=0;self.g[m]=False;self.held[m]=False;self.cross[m]=False;self.goal[m]=False;self.origin[m]=-999;self.t[m]=0
 def obs(self):
  goal=np.broadcast_to(self.go if self.task=='level1' else self.h+85,self.x.shape);h=np.broadcast_to(self.h,self.x.shape);a=np.broadcast_to(np.arange(self.a),self.x.shape);px=self.x[:,::-1] if self.a==2 else self.x;py=self.y[:,::-1] if self.a==2 else self.y
  f=[a,self.x/1200,self.y/700,self.v/12.5,self.dx/5,self.g,self.held,h/1200,goal/1200,px/1200,py/700,self.cross,self.goal]
  if self.relative:f += [np.clip((h-self.x-30)/200,-3,3),np.clip((h+85-self.x)/200,-3,3),np.clip((goal-self.x)/400,-3,3),(578-self.y)/150,(px-self.x)/1200]
  return np.stack(f,-1).astype(np.float32)
 def tick(self,action,active):
  oldx=self.x.copy();oldg=self.g.copy();jump=JUMP[action];dx=DX[action];m=active[:,None];take=m&jump&~self.held&self.g;self.origin=np.where(take,self.x,self.origin);self.v=np.where(take,-12.5,self.v);self.dx=np.where(m,dx,self.dx);self.held=np.where(m,jump,self.held);self.x=np.where(m,np.clip(self.x+dx,0,1170),self.x);self.v=np.where(m,np.minimum(self.v+.60,12.),self.v);self.y=np.where(m,np.rint(self.y+self.v),self.y);land=m&(self.y>=578);self.y=np.where(land,578,self.y);self.v=np.where(land,0,self.v);self.g=np.where(m,land,self.g)
  death=(m&(self.x<self.h+85)&(self.x+30>self.h)&(self.y+42>608)&(self.y<620)).any(1);landed=m&self.g&~oldg;cross=landed&(self.origin+30<=self.h)&(self.origin>=0)&(self.x>=self.h+85)&~self.cross&~death[:,None];self.cross|=cross;self.origin=np.where(landed,-999,self.origin)
  at=(self.x<self.go+62)&(self.x+30>self.go)&(self.y+42>542)&(self.y<620);newgoal=m&at&~self.goal&~death[:,None];self.goal|=newgoal;success=(self.cross.all(1) if self.task=='jump' else at.all(1))&active&~death;self.t+=active;term=success|death;trunc=active&~term&(self.t>=self.horizon);r=success.astype(float)*(1 if self.task=='jump' else 30)+death*self.death
  if self.dense:
   r+=np.where(death,0,((self.x-oldx)/(200 if self.task=='jump' else 1000)).sum(1)*(.2 if self.task=='jump' else 2))
   if self.task=='level1':r+=cross.sum(1)*3+newgoal.sum(1)*3
  return r,term,trunc,success,death,cross,take
 def step(self,action,repeat,gamma):
  done=np.zeros(self.n,bool);term=done.copy();tr=done.copy();success=done.copy();death=done.copy();rew=np.zeros(self.n);duration=np.zeros(self.n,int);take=np.zeros((self.n,self.a),int);cross=take.copy()
  for k in range(repeat):
   active=~done;duration+=active;r,t,q,s,d,c,j=self.tick(action,active);rew+=gamma**k*r*active;term|=t;tr|=q;success|=s;death|=d;done|=t|q;cross+=c;take+=j
   if done.all():break
  return self.obs(),rew,term,tr,success,death,duration,cross,take
class Policy(nn.Module):
 def __init__(self,d):
  super().__init__();self.body=nn.Sequential(nn.Linear(d,64),nn.Tanh(),nn.Linear(64,64),nn.Tanh());self.actor=nn.Linear(64,6);self.critic=nn.Linear(64,1)
  for m in self.modules():
   if isinstance(m,nn.Linear):nn.init.orthogonal_(m.weight,np.sqrt(2));nn.init.zeros_(m.bias)
  nn.init.orthogonal_(self.actor.weight,.01);nn.init.orthogonal_(self.critic.weight,1.)
 def forward(self,x):
  h=self.body(x);return Categorical(logits=self.actor(h)),self.critic(h).squeeze(-1)
def evaluate(model,cfg,seed,episodes=100,greedy=False):
 torch.manual_seed(seed);e=Flat(episodes,**{k:cfg[k] for k in ('task','relative','horizon')},seed=seed);active=np.ones(episodes,bool);counts=dict(success=0,death=0,timeout=0,cross=0,takeoff=0);lengths=[];traj=[]
 while active.any():
  with torch.no_grad():d,_=model(torch.from_numpy(e.obs()));a=(d.probs.argmax(-1) if greedy else d.sample()).numpy()
  _,_,t,q,s,dead,_,c,j=e.step(a,cfg['repeat'],1.);counts['cross']+=int(c[active].sum());counts['takeoff']+=int(j[active].sum());counts['success']+=int((s&active).sum());counts['death']+=int((dead&active).sum());counts['timeout']+=int((q&active).sum());new=(t|q)&active;lengths.extend(e.t[new].tolist())
  if active[0]:traj.append(dict(t=int(e.t[0]),x=e.x[0].tolist(),y=e.y[0].tolist(),action=a[0].tolist(),success=bool(s[0]),death=bool(dead[0])))
  active&=~(t|q);e.reset(~active)
 return dict(**counts,episodes=episodes,success_rate=counts['success']/episodes,mean_ticks=float(np.mean(lengths))),traj
def train(cfg,out,budget,seed,n=64,rollout=64,eval_n=100):
 torch.manual_seed(seed);rng=np.random.default_rng(seed);out.mkdir(parents=True,exist_ok=True);e=Flat(n,**{k:cfg[k] for k in ('task','relative','horizon','death','dense')},seed=seed);model=Policy(e.obs().shape[-1]);opt=torch.optim.Adam(model.parameters(),lr=3e-4,eps=1e-5);gamma=.995;lam=.95;repeat=cfg['repeat'];ticks=decisions=updates=0;totals=dict(success=0,death=0,timeout=0,cross=0,takeoff=0)
 (out/'config.json').write_text(json.dumps(dict(**cfg,seed=seed,budget=budget,gamma_tick=gamma,lambda_tick=lam,n=n,rollout=rollout),indent=2));(out/'training.jsonl').write_text('')
 while ticks<budget:
  buf=[]
  for _ in range(rollout):
   x=torch.from_numpy(e.obs())
   with torch.no_grad():d,v=model(x);a=d.sample();lp=d.log_prob(a)
   ob,r,t,q,s,death,dur,c,j=e.step(a.numpy(),repeat,gamma)
   with torch.no_grad():_,nv=model(torch.from_numpy(ob))
   buf.append((x,a,lp,v,torch.tensor(r,dtype=torch.float32)[:,None],nv,torch.tensor(t)[:,None],torch.tensor(t|q)[:,None],torch.tensor(dur,dtype=torch.float32)[:,None]));ticks+=int(dur.sum());decisions+=n
   for key,val in [('success',s),('death',death),('timeout',q),('cross',c),('takeoff',j)]:totals[key]+=int(val.sum())
   e.reset(t|q)
   if ticks>=budget:break
  x,a,lp,v,r,nv,t,done,dur=map(torch.stack,zip(*buf));adv=torch.zeros_like(v);g=torch.zeros_like(v[0])
  for i in reversed(range(len(buf))):
   delta=r[i]+gamma**dur[i]*(~t[i])*nv[i]-v[i];g=delta+(gamma*lam)**dur[i]*(~done[i])*g;adv[i]=g
  ret=adv+v;x=x.reshape(-1,x.shape[-1]);a=a.flatten();lp=lp.flatten();ret=ret.flatten();adv=adv.flatten();adv=(adv-adv.mean())/(adv.std(unbiased=False)+1e-8)
  for _ in range(4):
   for ids in np.array_split(rng.permutation(len(a)),max(1,len(a)//512)):
    d,val=model(x[ids]);ratio=(d.log_prob(a[ids])-lp[ids]).exp();loss=-torch.minimum(ratio*adv[ids],ratio.clamp(.8,1.2)*adv[ids]).mean()+.5*(val-ret[ids]).square().mean()-.01*d.entropy().mean();opt.zero_grad();loss.backward();nn.utils.clip_grad_norm_(model.parameters(),.5);opt.step()
  updates+=1
  if updates%10==0 or ticks>=budget:
   row=dict(ticks=ticks,decisions=decisions,updates=updates,**totals);print(out.name,row,flush=True)
   with (out/'training.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 torch.save(model.state_dict(),out/'policy.pt');results={}
 for mode in ('greedy','stochastic'):
  results[mode],traj=evaluate(model,cfg,seed+10000,eval_n,mode=='greedy');(out/f'trajectory_{mode}.json').write_text(json.dumps(traj))
 result=dict(**cfg,seed=seed,ticks=ticks,decisions=decisions,training=totals,evaluation=results);(out/'result.json').write_text(json.dumps(result,indent=2));print('RESULT',out.name,results,flush=True);return result
def random_probe(out,seed=0,n=10000):
 rows=[]
 for repeat in (1,2,4,8):
  e=Flat(n,seed=seed);e.x[:]=290;e.g[:]=True;alive=np.ones(n,bool);success=np.zeros(n,bool);death=success.copy();action=np.full((n,1),5);rng=np.random.default_rng(seed)
  for k in range(45):
   if k and k%repeat==0:action=rng.integers(0,6,(n,1))
   _,t,_,s,d,_,_=e.tick(action,alive);success|=s;death|=d;alive&=~(t|e.g[:,0])
   if not alive.any():break
  rows.append(dict(repeat=repeat,n=n,success=int(success.sum()),death=int(death.sum()),same_bank=int(n-success.sum()-death.sum())))
 (out/'random_probe.json').write_text(json.dumps(rows,indent=2));print('PROBE',rows,flush=True)
def native_gate(repo,out):
 repo=Path(repo).resolve()
 if not repo.exists():
  subprocess.run(['git','clone','--filter=blob:none','--no-checkout',REPO,str(repo)],check=True);subprocess.run(['git','-C',str(repo),'checkout',COMMIT],check=True)
 sha=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip();assert sha==COMMIT,f'Expected {COMMIT}, got {sha}'
 os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy');sys.path.insert(0,str(repo/'fireboy_watergirl'));from environment.env import FireWaterEnv
 rng=np.random.default_rng(42);ticks=0;successes=0
 for trial in range(40):
  native=FireWaterEnv(level_id=1,max_steps=1800);native.reset();e=Flat(1,'level1',True,1800)
  for k in range(1800):
   if trial<10:
    a=np.array([0 if e.x[0,i]>=e.go[i] else 5 if (e.h[i]-70<=e.x[0,i]+30<=e.h[i]-10 and e.g[0,i]) else 2 for i in range(2)])
   else:a=rng.integers(0,6,2)
   _,_,t,q,info=native.step(a);_,et,eq,es,ed,_,_=e.tick(a[None,:],np.ones(1,bool));ticks+=1
   for i,key in enumerate(('fire','water')):
    p=info['true_state']['players'][key];assert p['rect'][:2]==[int(e.x[0,i]),int(e.y[0,i])],(trial,k,key,p['rect'],e.x,e.y);assert abs(p['vy']-e.v[0,i])<1e-6 and p['on_ground']==e.g[0,i] and p['jump_held']==e.held[0,i]
   assert bool(t)==bool(et[0]) and bool(q)==bool(eq[0]);assert (info['termination_reason']=='success')==bool(es[0]);assert (info['termination_reason']=='death')==bool(ed[0])
   if t or q:successes+=int(es[0]);break
 assert successes>=10,'Scripted native replay failed';data=dict(commit=sha,ticks_compared=ticks,scripted_successes=successes,status='PASS',scope='Level 1 physics and termination only; not reward/observation parity');(out/'native_gate.json').write_text(json.dumps(data,indent=2));print(data,flush=True)
def native_evaluate(repo,folder,cfg,seed,episodes=20):
 # Run learned Level-1 policy against real engine, checking mirror every tick.
 # Compact features are reconstructed from the verified mirror, not native 1952 obs.
 from environment.env import FireWaterEnv
 model=Policy(Flat(1,'level1',cfg['relative'],cfg['horizon']).obs().shape[-1]);model.load_state_dict(torch.load(folder/'policy.pt',map_location='cpu',weights_only=True));model.eval();results={}
 for mode in ('greedy','stochastic'):
  torch.manual_seed(seed+20000);counts=dict(success=0,death=0,timeout=0);lengths=[]
  for ep in range(episodes):
   env=FireWaterEnv(level_id=1,max_steps=cfg['horizon']);env.reset(seed=seed+20000+ep);e=Flat(1,'level1',cfg['relative'],cfg['horizon']);done=False
   while not done:
    with torch.no_grad():d,_=model(torch.from_numpy(e.obs()));a=(d.probs.argmax(-1) if mode=='greedy' else d.sample()).numpy()[0]
    for _ in range(cfg['repeat']):
     _,_,t,q,info=env.step(a);_,et,eq,es,ed,_,_=e.tick(a[None,:],np.ones(1,bool))
     for i,key in enumerate(('fire','water')):
      p=info['true_state']['players'][key];assert p['rect'][:2]==[int(e.x[0,i]),int(e.y[0,i])];assert abs(p['vy']-e.v[0,i])<1e-6 and p['on_ground']==e.g[0,i] and p['jump_held']==e.held[0,i]
     assert bool(t)==bool(et[0]) and bool(q)==bool(eq[0]);assert (info['termination_reason']=='success')==bool(es[0]);assert (info['termination_reason']=='death')==bool(ed[0])
     if t or q:
      counts[info['termination_reason']]+=1;lengths.append(int(e.t[0]));done=True;break
  results[mode]=dict(**counts,episodes=episodes,success_rate=counts['success']/episodes,mean_ticks=float(np.mean(lengths)))
 (folder/'native_evaluation.json').write_text(json.dumps(results,indent=2));print('NATIVE EVALUATION',folder.name,results,flush=True)
 return results
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',default='fwg_v6_results');p.add_argument('--repo',default='Human-AI-Coordination');p.add_argument('--skip-native',action='store_true');p.add_argument('--budget',type=int,default=500000);p.add_argument('--level-budget',type=int,default=2000000);p.add_argument('--seeds',type=int,nargs='+',default=[0]);p.add_argument('--runs',nargs='+',default=['S0','S1','S2','S3','S4','S5','S6','L0','L1','L2','L3']);p.add_argument('--envs',type=int,default=64);p.add_argument('--eval-n',type=int,default=100);p.add_argument('--native-eval-n',type=int,default=20);args=p.parse_args();torch.set_num_threads(1);out=Path(args.out).resolve();out.mkdir(parents=True,exist_ok=True)
 if not args.skip_native:native_gate(args.repo,out)
 else:(out/'native_gate.json').write_text(json.dumps({'status':'NOT_RUN','reason':'--skip-native; proxy only'}))
 random_probe(out);configs={}
 for i,(rep,rel) in enumerate([(1,False),(4,False),(8,False),(1,True),(4,True),(8,True)]):configs[f'S{i}']=dict(task='jump',repeat=rep,relative=rel,horizon=240,death=0.,dense=False)
 configs['S6']=dict(configs['S5'],dense=True)
 for i,(rep,rel,death,dense) in enumerate([(1,False,-.5,True),(4,True,0.,True),(8,True,0.,True),(8,True,0.,False)]):configs[f'L{i}']=dict(task='level1',repeat=rep,relative=rel,horizon=1800,death=death,dense=dense)
 results=[]
 for seed in args.seeds:
  for name in args.runs:
   cfg=configs[name];result=train(cfg,out/f'{name}_seed{seed}',args.budget if cfg['task']=='jump' else args.level_budget,seed,args.envs,eval_n=args.eval_n);
   if cfg['task']=='level1' and not args.skip_native and args.native_eval_n>0:result['native_evaluation']=native_evaluate(args.repo,out/f'{name}_seed{seed}',cfg,seed,args.native_eval_n)
   results.append(dict(run=name,**result));(out/'summary.json').write_text(json.dumps(results,indent=2));rows=[dict(run=r['run'],seed=r['seed'],task=r['task'],repeat=r['repeat'],relative=r['relative'],dense=r['dense'],death_penalty=r['death'],physics_ticks=r['ticks'],policy_decisions=r['decisions'],mode=m,**v) for r in results for m,v in r['evaluation'].items()]
   with (out/'summary.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 shutil.make_archive(str(out),'zip',out);print('ZIP',str(out)+'.zip')
if __name__=='__main__':main()
