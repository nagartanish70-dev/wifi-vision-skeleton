"""Temporary read-only room display on the current private Wi-Fi subnet."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.request import build_opener,ProxyHandler
from ipaddress import ip_interface,ip_address
from pathlib import Path
import json,secrets,subprocess,sys,time

def network():
    rows=json.loads(subprocess.check_output(['ip','-j','-4','addr','show','dev',device],timeout=3))
    return [ip_interface(f"{x['local']}/{x['prefixlen']}") for x in rows[0]['addr_info'] if x['scope']=='global']

def profile():
    return subprocess.check_output(['nmcli','-g','GENERAL.CONNECTION','device','show',device],text=True,timeout=3).strip()

def snapshot():
    with build_opener(ProxyHandler({})).open('http://127.0.0.1:8765/api/room',timeout=1) as response:
        original=json.load(response)
    data={key:original[key] for key in ('ready','active','trained','threshold','score','count','last','channel','history','unit')}
    data['ready']=data['ready'] and not original['error']
    trial=original.get('test')
    if trial and trial.get('running'):
        data['prompt']={k:trial[k] for k in ('stage','round','remaining')}
    return json.dumps(data,allow_nan=False).encode()

class Display(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def setup(self):
        super().setup()
        self.connection.settimeout(4)
    def do_GET(self):
        if (ip_address(self.client_address[0]) not in addr.network or self.headers.get('Host')!=host
            or self.path not in (path,path+'/live') or self.headers.get('Sec-Fetch-Site')=='cross-site' and self.path!=path):
            return self.send_error(404)
        if self.path==path:
            body=page
            mime='text/html; charset=utf-8'
        else:
            try:body=snapshot()
            except (OSError,KeyError,ValueError):return self.send_error(503)
            mime='application/json'
        self.send_response(200)
        for k,v in [('Content-Type',mime),('Content-Length',str(len(body))),('Cache-Control','no-store'),
                    ('Referrer-Policy','no-referrer'),('X-Content-Type-Options','nosniff'),
                    ('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")]:
            self.send_header(k,v)
        self.end_headers()
        self.wfile.write(body)

if __name__=='__main__':
    device=sys.argv[1]
    addr,=network()
    wifi=profile()
    if not addr.ip.is_private or addr.ip.is_loopback or wifi in ('','--'):
        raise SystemExit('Connect to private Wi-Fi first.')
    snapshot()
    page=Path(__file__).with_name('phone_view.html').read_bytes()
    path='/'+secrets.token_urlsafe(12)
    host=f'{addr.ip}:8765'
    with ThreadingHTTPServer((str(addr.ip),8765),Display) as server:
        print('http://'+host+path,flush=True)
        server.timeout=1
        check=time.monotonic()
        while True:
            server.handle_request()
            if time.monotonic()-check>3:
                if network()!=[addr] or profile()!=wifi:break
                check=time.monotonic()
