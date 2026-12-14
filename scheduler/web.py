"""Local demo server; standard library only. No authentication; localhost use."""
import argparse, json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from .core import parse, solve
from .generate import generate

class Handler(BaseHTTPRequestHandler):
    def send(self, status, content, kind):
        self.send_response(status); self.send_header('Content-Type',kind); self.send_header('Content-Length',str(len(content))); self.end_headers(); self.wfile.write(content)
    def do_GET(self):
        url=urlsplit(self.path)
        if url.path=='/': self.send(200,(Path(__file__).parent/'static'/'index.html').read_bytes(),'text/html; charset=utf-8')
        elif url.path=='/api/schedule':
            try:
                q=parse_qs(url.query); n=int(q.get('tasks',['30'])[0]); seed=int(q.get('seed',['42'])[0])
                if not 1<=n<=300: raise ValueError('Choose 1–300 tasks for browser demo')
                result=solve(parse(generate(n,seed))); self.send(200,json.dumps(result).encode(),'application/json')
            except (ValueError,TypeError) as exc: self.send(400,json.dumps({'error':str(exc)}).encode(),'application/json')
        else: self.send(404,b'Not found','text/plain')

def main():
    a=argparse.ArgumentParser(); a.add_argument('--host',default='127.0.0.1'); a.add_argument('--port',type=int,default=8000); args=a.parse_args(); print(f'http://{args.host}:{args.port}',flush=True); ThreadingHTTPServer((args.host,args.port),Handler).serve_forever()
if __name__=='__main__': main()
