"""Task 4: lossless per-tick HH recording and offline-first upload.

This module uses only the standard library. The simulator is supplied by the caller.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import math
import os
import re
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib import error, request
from urllib.parse import urlparse

SCHEMA = 'firewater-hh-v2'
AGENTS = ('fire', 'water')
OBS_SIZE = 1952
FPS = 60
MAX_STEPS = 3600
TRAIN_LEVELS = tuple(range(1, 9))
MAX_COMPRESSED = 32 * 1024 * 1024
MAX_RAW = 384 * 1024 * 1024
MAX_LINE = 256 * 1024
CODE_RE = re.compile(r'[A-Za-z0-9_-]{1,32}\Z')
ID_RE = re.compile(r'[a-f0-9]{32}\Z')


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def split_for(level_id):
    if type(level_id) is not int or not 1 <= level_id <= 10:
        raise ValueError('level_id must be an integer from 1 to 10')
    return 'train' if level_id <= 8 else 'test'


def valid_codes(fire, water):
    return (isinstance(fire, str) and isinstance(water, str)
            and bool(CODE_RE.fullmatch(fire)) and bool(CODE_RE.fullmatch(water))
            and fire.casefold() != water.casefold())


def pair_id(fire, water):
    return hashlib.sha256('|'.join(sorted((fire.casefold(), water.casefold()))).encode()).hexdigest()[:24]


def default_root():
    return Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'FireWaterResearch' / 'task4'


def write_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def obs_json(obs):
    return {a: obs[a].tolist() if hasattr(obs[a], 'tolist') else list(obs[a]) for a in AGENTS}


class EpisodeRecorder:
    """Boundary format: initial state/obs + one successor for EVERY env.step().

    For transition t, s_t/o_t come from the preceding row, not from the state
    after the action. No frame sampling, no duplicate state/observation storage.
    """
    def __init__(self, root, *, level_id, fire_id, water_id, session_id, attempt,
                 initial_obs, initial_info, practice=False, build_id='task4-v2-train-only', verification_only=False):
        if not valid_codes(fire_id, water_id):
            raise ValueError('Enter distinct anonymous player codes')
        if not isinstance(session_id, str) or not ID_RE.fullmatch(session_id):
            raise ValueError('Invalid session_id')
        if type(attempt) is not int or attempt < 1:
            raise ValueError('Invalid attempt')
        self.root = Path(root)
        self.id = uuid.uuid4().hex
        self.practice = bool(practice)
        split = split_for(level_id)
        if split == 'test' and not verification_only:
            raise ValueError('Human collection is limited to levels 1–8')
        if self.practice and split == 'test':
            raise ValueError('Practice is limited to training levels')
        self.final_dir = self.root / ('verification' if verification_only else 'practice' if practice else 'pending') / split / f'level_{level_id:02}'
        self.final_dir.mkdir(parents=True, exist_ok=True)
        partial_dir = self.root / 'partial'
        partial_dir.mkdir(parents=True, exist_ok=True)
        self.temp = partial_dir / f'{self.id}.jsonl.gz.partial'
        self.final_path = self.final_dir / f'{self.id}.jsonl.gz'
        self.started = time.monotonic()
        self.count = 0
        self.total = 0.0
        self.closed = False
        self.finished_step = False
        self.end_reason = None
        self.last_success = False
        self.last_grade = None
        self.terminated = False
        self.truncated = False
        self.fp = gzip.open(self.temp, 'wt', encoding='utf-8', compresslevel=3, newline='\n')
        self._write({'type':'header','schema':SCHEMA,'episode_id':self.id,
            'session_id':session_id,'pair_id':pair_id(fire_id, water_id),
            'players':{'fire':fire_id,'water':water_id},'level_id':level_id,'split':split,
            'attempt':attempt,'practice':self.practice,'consent':True,'started_at':utc_now(),
            'fps':FPS,'max_steps':MAX_STEPS,'build_id':build_id,
            'reward_mode':initial_info.get('reward_mode'),
            'reward_shaping':initial_info.get('reward_shaping'),
            'state':initial_info['true_state'],'observation':obs_json(initial_obs)})

    def _write(self, row):
        self.fp.write(write_json(row) + '\n')

    def record(self, action, obs, reward, terminated, truncated, info):
        if self.closed or self.finished_step:
            raise RuntimeError('Episode already ended')
        if len(action) != 2 or any(type(a) is not int or not 0 <= a <= 5 for a in action):
            raise ValueError('Invalid joint action')
        state = info['true_state']
        if state['step'] != self.count + 1:
            raise ValueError('Environment and recorder step mismatch')
        terminated, truncated = bool(terminated), bool(truncated)
        if terminated and truncated:
            raise ValueError('Both terminal flags set')
        reason = info.get('termination_reason')
        self._write({'type':'transition','t':self.count,'action':list(action),
            'reward':float(reward),'next_state':state,'next_observation':obs_json(obs),
            'terminated':terminated,'truncated':truncated,'termination_reason':reason,
            'elapsed_ms':round((time.monotonic()-self.started)*1000),
            'reward_breakdown':info.get('reward_breakdown',{}),
            'agent_rewards':info.get('agent_rewards',{}),'grade':info.get('grade')})
        self.count += 1
        self.total += float(reward)
        self.last_success = bool(state['success'])
        self.last_grade = info.get('grade')
        self.terminated, self.truncated = terminated, truncated
        self.finished_step = terminated or truncated
        self.end_reason = reason
        # Flush periodically; never mark a partial file ready for upload.
        if self.count % FPS == 0:
            self.fp.flush()

    def finish(self, *, abort_reason='aborted'):
        if self.closed:
            return self.final_path
        reason = self.end_reason if self.finished_step else abort_reason
        if not self.finished_step and reason not in ('aborted','quit','restart','error'):
            raise ValueError('Invalid abort reason')
        self._write({'type':'footer','episode_id':self.id,'steps':self.count,
            'team_return':self.total,'duration_seconds':time.monotonic()-self.started,
            'terminated':self.terminated,'truncated':self.truncated,
            'success':self.last_success,'valid':self.finished_step,
            'end_reason':reason,'grade':self.last_grade,'ended_at':utc_now()})
        self.fp.close()
        with self.temp.open('rb+') as f:
            os.fsync(f.fileno())
        os.replace(self.temp, self.final_path)
        self.closed = True
        return self.final_path


def _expect(condition, message):
    if not condition:
        raise ValueError(message)


def _number(x):
    return type(x) in (int, float) and math.isfinite(x)


def _nonnegative_int(x):
    return type(x) is int and x >= 0


def _check_state(s, level_id, step, done):
    _expect(isinstance(s,dict), 'state must be an object')
    _expect(s.get('schema_version') == 2 and s.get('level_id') == level_id
            and s.get('step') == step and s.get('done') is done, 'state schema/level/step mismatch')
    _expect(type(s.get('success')) is bool and _nonnegative_int(s.get('death')), 'invalid outcome')
    _expect(isinstance(s.get('players'),dict) and set(s['players']) == set(AGENTS), 'missing players')
    for a in AGENTS:
        p=s['players'][a]
        _expect(isinstance(p,dict) and isinstance(p.get('rect'),list) and len(p['rect'])==4
                and all(_number(x) for x in p['rect']), 'invalid player state')
    for k in ('platforms','hazards','buttons','levers','doors','elevators','crates','flowers','goals','dead_agents'):
        _expect(isinstance(s.get(k),list), f'missing state field {k}')
    for k in ('world','target_modes','reward_history','milestone_history'):
        _expect(isinstance(s.get(k),dict), f'missing state field {k}')


def _check_obs(o):
    _expect(isinstance(o,dict) and set(o)==set(AGENTS),'invalid observation keys')
    for i,a in enumerate(AGENTS):
        x=o[a]
        _expect(isinstance(x,list) and len(x)==OBS_SIZE and all(_number(v) for v in x)
                and x[0]==i,'invalid observation shape/values/identity')


def validate_episode(fileobj, *, allow_practice=False):
    """Validate the entire gzip JSONL stream, not just client metadata.

    This checks data integrity, not whether a human actually generated actions.
    Exact dynamics can be verified separately by deterministic replay.
    """
    total_raw=0
    with gzip.GzipFile(fileobj=fileobj,mode='rb') as gz:
        def read_row():
            nonlocal total_raw
            b=gz.readline(MAX_LINE+1)
            if not b: return None
            total_raw+=len(b)
            _expect(len(b)<=MAX_LINE and total_raw<=MAX_RAW and b.endswith(b'\n'),'decompressed limits or incomplete row')
            row=json.loads(b,parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite JSON')))
            _expect(isinstance(row,dict),'row must be an object')
            return row
        h=read_row()
        _expect(h is not None and h.get('type')=='header' and h.get('schema')==SCHEMA,'invalid header')
        for k in ('episode_id','session_id'):
            _expect(isinstance(h.get(k),str) and ID_RE.fullmatch(h[k]),f'invalid {k}')
        level=h.get('level_id'); split=split_for(level)
        _expect(h.get('split')==split and h.get('consent') is True,'invalid split or consent')
        _expect(type(h.get('practice')) is bool and (not h['practice'] or (allow_practice and split=='train')),'practice not accepted')
        p=h.get('players')
        _expect(isinstance(p,dict) and set(p)==set(AGENTS) and valid_codes(p['fire'],p['water']),'invalid players')
        _expect(h.get('pair_id')==pair_id(p['fire'],p['water']),'invalid pair_id')
        _expect(type(h.get('attempt')) is int and h['attempt']>0,'invalid attempt')
        _expect(h.get('fps')==FPS and h.get('max_steps')==MAX_STEPS,'unexpected simulation settings')
        _check_state(h.get('state'),level,0,False); _check_obs(h.get('observation'))
        _expect(h['state']['success'] is False and h['state']['death']==0,'invalid initial outcome')
        n=0; total=0.0; term=False; trunc=False; success=False; last_reason=None; last_ms=0
        while True:
            r=read_row()
            _expect(r is not None,'missing footer')
            if r.get('type')=='footer': break
            _expect(r.get('type')=='transition' and r.get('t')==n and not(term or trunc) and n<MAX_STEPS,'invalid timestep sequence')
            act=r.get('action')
            _expect(isinstance(act,list) and len(act)==2 and all(type(a) is int and 0<=a<=5 for a in act),'invalid joint action')
            _expect(_number(r.get('reward')),'invalid reward')
            term,trunc=r.get('terminated'),r.get('truncated')
            _expect(type(term) is bool and type(trunc) is bool and not(term and trunc),'invalid terminal flags')
            _check_state(r.get('next_state'),level,n+1,term or trunc); _check_obs(r.get('next_observation'))
            state=r['next_state']; success=state['success']; n+=1; total+=r['reward']
            _expect(not success or (term and state['death']==0),'invalid success')
            _expect(term==(success or state['death']>0),'invalid termination')
            _expect(trunc==(n==MAX_STEPS and not term),'invalid truncation')
            last_reason='success' if success else 'death' if term else 'timeout' if trunc else None
            _expect(r.get('termination_reason')==last_reason,'invalid termination reason')
            ms=r.get('elapsed_ms'); _expect(_nonnegative_int(ms) and ms>=last_ms,'invalid elapsed time'); last_ms=ms
        f=r
        _expect(f.get('episode_id')==h['episode_id'] and f.get('steps')==n,'footer episode/steps mismatch')
        _expect(_number(f.get('team_return')) and math.isclose(f['team_return'],total,rel_tol=1e-9,abs_tol=1e-7),'return mismatch')
        _expect(f.get('terminated') is term and f.get('truncated') is trunc and f.get('success') is success and f.get('valid') is (term or trunc),'footer outcome mismatch')
        _expect(_number(f.get('duration_seconds')) and f['duration_seconds']>=0,'invalid duration')
        _expect(f.get('end_reason')==last_reason if term or trunc else f.get('end_reason') in ('aborted','quit','restart','error'),'invalid end reason')
        _expect(read_row() is None,'unexpected data after footer')
    return {'episode_id':h['episode_id'],'session_id':h['session_id'],'pair_id':h['pair_id'],
            'fire_id':p['fire'],'water_id':p['water'],'level_id':level,'split':split,
            'attempt':h['attempt'],'steps':n,'team_return':total,'success':success,
            'terminated':term,'truncated':trunc,'valid':term or trunc,
            'end_reason':f['end_reason'],'grade':f.get('grade'),'duration_seconds':f['duration_seconds'],
            'started_at':h.get('started_at'),'build_id':h.get('build_id'),'schema':SCHEMA}


class UploadQueue:
    """Single worker retries complete episodes; a successful ACK never deletes local data."""
    def __init__(self, root, endpoint='', token='', *, allow_http_local=False):
        self.root=Path(root); self.endpoint=endpoint.strip(); self.token=token.strip()
        self.stop_event=threading.Event(); self.wake=threading.Event(); self.thread=None
        self.status='LOCAL ONLY - server not configured'
        if self.endpoint:
            u=urlparse(self.endpoint)
            if (u.scheme!='https' and not (allow_http_local and u.scheme=='http' and u.hostname in ('localhost','127.0.0.1','::1'))) or not u.netloc or u.username or u.password:
                raise ValueError('Use an HTTPS upload URL (HTTP allowed only for explicit localhost tests)')
            if not self.token: raise ValueError('Upload token is missing')
            self.status='Waiting to sync'

    def pending(self):
        return sorted((self.root/'pending').glob('train/*/*.jsonl.gz'))

    def sent_count(self):
        return sum(1 for _ in (self.root/'sent').glob('train/*/*.jsonl.gz'))

    def start(self):
        if self.endpoint and self.thread is None:
            self.thread=threading.Thread(target=self._worker,daemon=True,name='firewater-upload')
            self.thread.start()

    def notify(self): self.wake.set()

    def stop(self, wait=1):
        self.stop_event.set(); self.wake.set()
        if self.thread: self.thread.join(wait)

    def upload_one(self, path):
        path=Path(path)
        if path.parent.parent.name != 'train' or path.parent.name not in {f'level_{i:02}' for i in TRAIN_LEVELS}:
            raise ValueError('Upload is limited to training levels 1–8')
        if path.stat().st_size>MAX_COMPRESSED: raise ValueError('Episode exceeds upload size limit')
        body=path.read_bytes(); digest=hashlib.sha256(body).hexdigest()
        req=request.Request(self.endpoint,data=body,method='POST',headers={
            'Content-Type':'application/gzip','Authorization':'Bearer '+self.token,'X-Content-SHA256':digest})
        # Do not follow redirects that could send credentials to another host.
        class NoRedirect(request.HTTPRedirectHandler):
            def redirect_request(self,*args,**kwargs): return None
        with request.build_opener(NoRedirect()).open(req,timeout=12) as response:
            ack=json.loads(response.read(4096))
            if ack.get('episode_id')!=path.name.removesuffix('.jsonl.gz') or ack.get('sha256')!=digest or ack.get('stored') is not True:
                raise ValueError('Server acknowledgement mismatch')
        dest=self.root/'sent'/path.relative_to(self.root/'pending')
        dest.parent.mkdir(parents=True,exist_ok=True)
        os.replace(path,dest)
        return ack

    def sync_once(self):
        failures=0; sent=0
        if not self.endpoint: return sent,len(self.pending())
        for p in self.pending():
            if self.stop_event.is_set(): break
            try:
                self.upload_one(p); sent+=1
                self.status='Synced'
            except (OSError,ValueError,error.URLError) as exc:
                failures+=1
                self.status=f'Pending retry (HTTP {exc.code})' if isinstance(exc,error.HTTPError) else f'Pending retry ({type(exc).__name__})'
                # Network failure: don't repeat a long timeout for every episode.
                if isinstance(exc,error.URLError) and not isinstance(exc,error.HTTPError): break
        if not self.pending(): self.status='All episodes synced'
        return sent,failures

    def _worker(self):
        delay=2
        while not self.stop_event.is_set():
            self.sync_once()
            delay=min(delay*2,60) if self.pending() else 2
            self.wake.wait(delay); self.wake.clear()


def load_client_config(path):
    data=json.loads(Path(path).read_text(encoding='utf-8-sig')) if path and Path(path).exists() else {}
    return {'endpoint':os.environ.get('FIREWATER_UPLOAD_URL',data.get('upload_url','')),
            'token':os.environ.get('FIREWATER_UPLOAD_TOKEN',data.get('upload_token','')),
            'allow_http_local':bool(data.get('allow_http_local',False)),
            'build_id':data.get('build_id','task4-v2-train-only')}
