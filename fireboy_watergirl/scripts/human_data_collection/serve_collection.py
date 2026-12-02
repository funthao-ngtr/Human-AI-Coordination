"""Write-only HTTPS-behind-proxy ingestion service, persistent SQLite storage."""
from __future__ import annotations
import argparse
import hashlib
import hmac
import io
import json
import os
import sqlite3
import sys
import time
import zlib
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from src.firewater.collection import MAX_COMPRESSED, validate_episode, utc_now


def connect(db):
    c=sqlite3.connect(db,timeout=30)
    c.execute('PRAGMA busy_timeout=30000')
    return c


def init_db(db):
    Path(db).parent.mkdir(parents=True,exist_ok=True)
    with closing(connect(db)) as c, c:
        c.execute('PRAGMA journal_mode=WAL')
        c.execute('''CREATE TABLE IF NOT EXISTS episodes (
            episode_id TEXT PRIMARY KEY, sha256 TEXT NOT NULL, level_id INTEGER NOT NULL,
            split TEXT NOT NULL CHECK(split IN ('train','test')), valid INTEGER NOT NULL,
            received_at TEXT NOT NULL, metadata TEXT NOT NULL, payload BLOB NOT NULL,
            CHECK((level_id BETWEEN 1 AND 8 AND split='train') OR
                  (level_id BETWEEN 9 AND 10 AND split='test')))''')


def store_episode(db, body, digest):
    meta=validate_episode(io.BytesIO(body))
    if meta['split'] != 'train' or not 1 <= meta['level_id'] <= 8:
        raise ValueError('Held-out levels are not accepted by human collection server')
    with closing(connect(db)) as c, c:
        c.execute('BEGIN IMMEDIATE')
        old=c.execute('SELECT sha256 FROM episodes WHERE episode_id=?',(meta['episode_id'],)).fetchone()
        if old:
            if old[0]!=digest: raise FileExistsError('episode ID already exists with different content')
            duplicate=True
        else:
            c.execute('INSERT INTO episodes VALUES (?,?,?,?,?,?,?,?)',(
                meta['episode_id'],digest,meta['level_id'],meta['split'],int(meta['valid']),utc_now(),json.dumps(meta),body))
            duplicate=False
    return {'stored':True,'duplicate':duplicate,'episode_id':meta['episode_id'],'sha256':digest,'split':meta['split'],'valid':meta['valid']}


class IngestServer(ThreadingHTTPServer):
    daemon_threads=True
    # Bound concurrent validation/decompression and pending TCP connections.
    request_queue_size=16
    def __init__(self,address,db,token):
        from threading import BoundedSemaphore
        self.db=str(db); self.token=token; self.slots=BoundedSemaphore(4)
        super().__init__(address,Handler)
    def process_request(self,request,client_address):
        if not self.slots.acquire(blocking=False):
            try: request.sendall(b'HTTP/1.0 503 Service Unavailable\r\nContent-Length: 0\r\n\r\n')
            finally: self.shutdown_request(request)
            return
        try: super().process_request(request,client_address)
        except BaseException:
            self.slots.release(); raise
    def process_request_thread(self,*args):
        try: super().process_request_thread(*args)
        finally: self.slots.release()


class Handler(BaseHTTPRequestHandler):
    server_version='FireWaterIngest/1'
    def setup(self):
        super().setup(); self.connection.settimeout(20)
    def reply(self,status,payload):
        body=json.dumps(payload,separators=(',',':')).encode()
        self.send_response(status); self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store')
        self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path=='/health': self.reply(200,{'status':'ok'})
        else: self.reply(404,{'error':'not found'})
    def do_POST(self):
        if self.path!='/v1/episodes': return self.reply(404,{'error':'not found'})
        provided=self.headers.get('Authorization','').encode()
        expected=('Bearer '+self.server.token).encode()
        if not hmac.compare_digest(provided,expected): return self.reply(401,{'error':'unauthorized'})
        if self.headers.get('Content-Type')!='application/gzip' or self.headers.get('Transfer-Encoding'):
            return self.reply(415,{'error':'expected fixed-length application/gzip'})
        try: n=int(self.headers.get('Content-Length','0'))
        except ValueError: return self.reply(400,{'error':'invalid content length'})
        if not 0<n<=MAX_COMPRESSED: return self.reply(413,{'error':'size limit'})
        try:
            body=self.rfile.read(n)
            if len(body)!=n: return self.reply(400,{'error':'incomplete body'})
            digest=hashlib.sha256(body).hexdigest()
            if digest!=self.headers.get('X-Content-SHA256'): return self.reply(400,{'error':'checksum mismatch'})
            ack=store_episode(self.server.db,body,digest)
        except FileExistsError: return self.reply(409,{'error':'episode id conflict'})
        except (ValueError,TypeError,KeyError,IndexError,EOFError,OSError,OverflowError,RecursionError,zlib.error) as exc:
            # No client payload/participant codes in server error logs.
            return self.reply(400,{'error':'invalid episode','detail':type(exc).__name__})
        except sqlite3.Error: return self.reply(503,{'error':'storage unavailable; retry'})
        self.reply(200 if ack['duplicate'] else 201,ack)
    def log_message(self,fmt,*args):
        # Do not log Authorization headers, body, or player IDs.
        print(time.strftime('%Y-%m-%dT%H:%M:%S'),fmt%args,flush=True)


def main():
    p=argparse.ArgumentParser(); p.add_argument('--host',default='127.0.0.1'); p.add_argument('--port',type=int,default=8080)
    p.add_argument('--db',default='server_data/episodes.sqlite3'); a=p.parse_args()
    token=os.environ.get('FIREWATER_UPLOAD_TOKEN','')
    if len(token)<32: p.error('Set FIREWATER_UPLOAD_TOKEN to a random secret of at least 32 characters')
    init_db(a.db); server=IngestServer((a.host,a.port),a.db,token)
    print(f'Listening on {a.host}:{a.port}. Use a TLS reverse proxy for public access.',flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()

if __name__=='__main__': main()
