import gzip
import hashlib
import io
import json
import sqlite3
import threading
import uuid
from urllib import request,error
import pytest
from src.firewater.collection import EpisodeRecorder,UploadQueue,validate_episode,split_for,OBS_SIZE
from scripts.human_data_collection.serve_collection import IngestServer,init_db,store_episode
from scripts.human_data_collection.export_dataset import export
from collect_human_data import key_action


def state(level,step,done=False,success=False,death=0):
    s={'schema_version':2,'level_id':level,'step':step,'done':done,'success':success,'death':death,
       'players':{a:{'rect':[0,0,30,42]} for a in ('fire','water')}}
    s.update({k:[] for k in ('platforms','hazards','buttons','levers','doors','elevators','crates','flowers','goals','dead_agents')})
    s.update({k:{} for k in ('world','target_modes','reward_history','milestone_history')})
    return s

def obs(): return {'fire':[0.]*OBS_SIZE,'water':[1.]+[0.]*(OBS_SIZE-1)}
def record(root,level,success=True,practice=False,abort=False):
    r=EpisodeRecorder(root,level_id=level,fire_id='P001',water_id='P002',session_id=uuid.uuid4().hex,
        attempt=1,initial_obs=obs(),initial_info={'true_state':state(level,0)},practice=practice,verification_only=(level>8 and not practice))
    r.record([0,5],obs(),0,False,False,{'true_state':state(level,1),'termination_reason':None})
    if not abort:
        r.record([1,2],obs(),45 if success else -30,True,False,{'true_state':state(level,2,True,success,0 if success else 1),'termination_reason':'success' if success else 'death'})
    return r.finish()

@pytest.mark.parametrize('level',range(1,11))
def test_split_and_record(tmp_path,level):
    p=record(tmp_path,level)
    assert p.parent.parent.name==('train' if level<=8 else 'test')
    with p.open('rb') as f: m=validate_episode(f)
    assert m['steps']==2 and m['valid'] and m['team_return']==45 and m['split']==split_for(level)
    with gzip.open(p,'rt') as f: rows=[json.loads(line) for line in f]
    assert [r['action'] for r in rows[1:-1]]==[[0,5],[1,2]]
    assert rows[0]['state']['step']==0 and rows[1]['next_state']['step']==1

def test_key_map():
    assert [key_action(*a) for a in [(0,0,0),(1,0,0),(0,1,0),(0,0,1),(1,0,1),(0,1,1)]]==list(range(6))
    assert key_action(1,1,0)==0 and key_action(1,1,1)==3

def test_failure_abort_practice(tmp_path):
    for kwargs,valid,reason in [({'success':False},True,'death'),({'abort':True},False,'aborted')]:
        p=record(tmp_path,1,**kwargs)
        with p.open('rb') as f: m=validate_episode(f)
        assert m['valid']==valid and m['end_reason']==reason
    p=record(tmp_path,1,practice=True)
    with p.open('rb') as f:
        with pytest.raises(ValueError): validate_episode(f)
    with p.open('rb') as f: assert validate_episode(f,allow_practice=True)['valid']
    with pytest.raises(ValueError): record(tmp_path,9,practice=True)

def test_tampering(tmp_path):
    p=record(tmp_path,9)
    with gzip.open(p,'rt') as f: rows=[json.loads(x) for x in f]
    for edit in ('split','timestep','reward','observation','missing_footer'):
        rs=json.loads(json.dumps(rows))
        if edit=='split': rs[0]['split']='train'
        if edit=='timestep': rs[1]['t']=2
        if edit=='reward': rs[-1]['team_return']=999
        if edit=='observation': rs[1]['next_observation']['fire']=[0]
        if edit=='missing_footer': rs.pop()
        b=gzip.compress(('\n'.join(json.dumps(r) for r in rs)+'\n').encode())
        with pytest.raises(ValueError): validate_episode(io.BytesIO(b))

def test_http_retry_deduplicate_and_export(tmp_path):
    root=tmp_path/'client'; db=tmp_path/'server.db'; init_db(db); token='x'*40
    p=record(root,1); p2=record(root,8); p3=record(root,7,abort=True)
    for level in (9,10):
        held=record(root,level); body=held.read_bytes()
        with pytest.raises(ValueError): store_episode(db,body,hashlib.sha256(body).hexdigest())
    import socket
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0)); port=sock.getsockname()[1]
    url=f'http://127.0.0.1:{port}/v1/episodes'
    q=UploadQueue(root,url,token,allow_http_local=True)
    q.sync_once(); assert len(q.pending())==3
    srv=IngestServer(('127.0.0.1',port),db,token); thread=threading.Thread(target=srv.serve_forever,daemon=True); thread.start()
    try:
        data=p.read_bytes(); digest=hashlib.sha256(data).hexdigest()
        # Simulate server commit + lost ACK: local file remains pending.
        assert store_episode(db,data,digest)['duplicate'] is False
        assert store_episode(db,data,digest)['duplicate'] is True
        with pytest.raises(error.HTTPError) as e:
            request.urlopen(request.Request(url,data=data,method='POST',headers={'Authorization':'Bearer wrong','Content-Type':'application/gzip','X-Content-SHA256':digest}))
        assert e.value.code==401
        assert q.sync_once()==(3,0) and q.sent_count()==3 and not q.pending()
        with sqlite3.connect(db) as c: assert c.execute('SELECT COUNT(*) FROM episodes').fetchone()[0]==3
        summary=export(db,tmp_path/'export'); assert summary['train']['valid']==2 and summary['test']['valid']==0 and summary['train']['aborted']==1
        assert list((tmp_path/'export'/'train'/'level_08').glob('*/trajectory.jsonl.gz'))
        assert list((tmp_path/'export'/'quarantine'/'train'/'level_07').glob('*/trajectory.jsonl.gz'))
    finally: srv.shutdown(); srv.server_close(); thread.join()

def test_https_required(tmp_path):
    with pytest.raises(ValueError): UploadQueue(tmp_path,'http://example.org/v1/episodes','x'*40)

def test_partial_and_practice_not_uploaded(tmp_path):
    r=EpisodeRecorder(tmp_path,level_id=1,fire_id='P001',water_id='P002',session_id=uuid.uuid4().hex,
        attempt=1,initial_obs=obs(),initial_info={'true_state':state(1,0)})
    assert not UploadQueue(tmp_path).pending()
    r.finish(abort_reason='quit')
    record(tmp_path,1,practice=True)
    assert len(UploadQueue(tmp_path).pending())==1

def test_worker_retries_after_network_recovers(tmp_path):
    import socket,time
    root=tmp_path/'client'; db=tmp_path/'db.sqlite'; init_db(db); token='t'*40
    record(root,8)
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0)); port=sock.getsockname()[1]
    q=UploadQueue(root,f'http://127.0.0.1:{port}/v1/episodes',token,allow_http_local=True)
    q.start()
    srv=None
    try:
        deadline=time.monotonic()+3
        while 'retry' not in q.status and time.monotonic()<deadline: time.sleep(.02)
        assert q.pending() and 'retry' in q.status
        srv=IngestServer(('127.0.0.1',port),db,token)
        thread=threading.Thread(target=srv.serve_forever,daemon=True); thread.start(); q.notify()
        deadline=time.monotonic()+5
        while q.pending() and time.monotonic()<deadline: time.sleep(.02)
        assert not q.pending() and q.sent_count()==1
    finally:
        q.stop()
        if srv: srv.shutdown(); srv.server_close(); thread.join()

def test_full_timeout_no_dropped_ticks(tmp_path):
    from src.firewater.collection import MAX_STEPS
    o=obs(); r=EpisodeRecorder(tmp_path,level_id=10,fire_id='P001',water_id='P002',session_id=uuid.uuid4().hex,
        attempt=1,initial_obs=o,initial_info={'true_state':state(10,0)},verification_only=True)
    for step in range(1,MAX_STEPS+1):
        timeout=step==MAX_STEPS
        r.record([0,0],o,0,False,timeout,{'true_state':state(10,step,timeout),'termination_reason':'timeout' if timeout else None})
    p=r.finish()
    with p.open('rb') as f: m=validate_episode(f)
    assert m['steps']==MAX_STEPS and m['valid'] and m['truncated'] and not m['success'] and m['end_reason']=='timeout'

@pytest.mark.parametrize('level',[9,10])
def test_human_recorder_rejects_heldout(tmp_path,level):
    with pytest.raises(ValueError):
        EpisodeRecorder(tmp_path,level_id=level,fire_id='P001',water_id='P002',session_id=uuid.uuid4().hex,attempt=1,initial_obs=obs(),initial_info={'true_state':state(level,0)})
    p=record(tmp_path,level)
    assert p.parents[2].name=='verification'
    assert not UploadQueue(tmp_path).pending()
