"""Temporary room display with stair test controls on the current private Wi-Fi subnet."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.request import build_opener,ProxyHandler,Request
from urllib.error import HTTPError
from walk_session import controls
from ipaddress import ip_interface,ip_address
from pathlib import Path
import json,secrets,subprocess,sys,time

def network():
    rows=json.loads(subprocess.check_output(['ip','-j','-4','addr','show','dev',device],timeout=3))
    return [ip_interface(f"{x['local']}/{x['prefixlen']}") for x in rows[0]['addr_info'] if x['scope']=='global']

def profile():
    return subprocess.check_output(['nmcli','-g','GENERAL.CONNECTION','device','show',device],text=True,timeout=3).strip()

def snapshot():
    with build_opener(ProxyHandler({})).open('http://127.0.0.1:8765/api/state',timeout=1) as response:
        raw=json.load(response)
    room=raw['room']
    if not room.get('stairs') or not room.get('link_match'):
        raise ValueError('Route link unavailable')
    fields=('mode pose prediction margin signal unit motion threshold age calibration packet_count '
            'disturbance_count last_disturbance_age rssi_source instant_signal average_signal '
            'beacon_signal shift_score shift_threshold rssi_profile calibrated_variation').split()
    data={k:raw.get(k) for k in fields}
    data.update(status='Live',detail='PC Wi-Fi adapter',message='',error=None,model=False,
                counts={},vector=[],disturbances=[],recording=None,report=None,range_test=None,
                can_calibrate=False,feature_ready=False,disturbance_log_error=None)
    data['history']=[{k:r.get(k) for k in ('t','signal','motion','rx_advanced')} for r in raw['history'][-120:]]
    data['room']={k:room[k] for k in ('ready active confirmed trained channel armed quiet adjusted score threshold count last history events unit stairs link_match').split()}
    data['room'].update(stair_pattern=room.get('stair_pattern',False),test=None,error='Signal unavailable' if room['error'] else None)
    if 'coverage' in room: data['room']['coverage']=room['coverage']
    if 'walk' in room: data['room']['walk']=room['walk']
    return data

def mirror(name):
    html=Path(__file__).with_name(name+'.html').read_text()
    html=html.replace('</style>',"""
    .controls,#chairBox,#save,#rfBlock,a[download]{display:none!important}
    header{flex-wrap:wrap}header a{font-size:14px}
    @media(max-width:640px){.layout{display:block}.panel{margin-bottom:12px}.panel-head{flex-wrap:wrap}.metrics{grid-template-columns:repeat(3,minmax(0,1fr))}h1{font-size:18px}.metric b{font-size:19px}.stage{height:clamp(230px,36vh,310px)}}
    </style>""",1)
    html=html.replace('href="/"','href="'+path+'/room"').replace('href="/details"','href="'+path+'"')
    html=html.replace('Signal details &amp; log ↗','Live skeleton ↗').replace('Experimental radio sensing','Shared stair test · PC sensor')
    html=html.replace("fetch('/api/state',","fetch('"+path+"/live',").replace("fetch('/api/room',","fetch('"+path+"/signal',")
    html=html.replace('document.hidden?600:85','document.hidden?1500:300')
    boundary='async function post(' if name=='dashboard' else "byId('action').onclick="
    html=html[:html.index(boundary)]+"refresh();\n</script></body></html>"
    return controls(html,path+'/stairs').encode()

class Display(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def setup(self):
        super().setup()
        self.connection.settimeout(4)
    def do_POST(self):
        if (ip_address(self.client_address[0]) not in addr.network
            or self.headers.get('Host')!=host or self.headers.get('Origin')!='http://'+host
            or self.path not in (path+'/stairs/start',path+'/stairs/stop',path+'/stairs/mark')
            or self.headers.get_content_type()!='application/json'):
            return self.send_error(403)
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=256: return self.send_error(400)
            base='http://127.0.0.1:8765'
            req=Request(base+'/api/stairs/'+self.path.rsplit('/',1)[1],self.rfile.read(size),
                        {'Origin':base,'Content-Type':'application/json'})
            with build_opener(ProxyHandler({})).open(req,timeout=4) as resp:
                body=resp.read()
            status=200
        except HTTPError as exc:
            status=exc.code
            body=exc.read()
        except (OSError,ValueError):
            status=503
            body=b'{"error":"PC unavailable. Check test status."}'
        self.send_response(status)
        self.send_header('Content-Type','application/json')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if (ip_address(self.client_address[0]) not in addr.network or self.headers.get('Host')!=host
            or self.path not in (path,path+'/live',path+'/room',path+'/signal') or self.headers.get('Sec-Fetch-Site')=='cross-site' and self.path!=path):
            return self.send_error(404)
        if self.path in pages:
            body=pages[self.path]
            mime='text/html; charset=utf-8'
        else:
            try:
                data=snapshot()
                body=json.dumps(data if self.path==path+'/live' else data['room'],allow_nan=False).encode()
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
    # The PC may still be binding its socket during a simultaneous restart.
    for attempt in range(40):
        try:
            snapshot()
            break
        except OSError:
            if attempt==39:raise
            time.sleep(.25)
    if network()!=[addr] or profile()!=wifi:
        raise SystemExit('Wi-Fi changed during startup.')
    import os,re
    token=os.environ.pop('WIFI_VIEW_TOKEN',None) or secrets.token_urlsafe(12)
    if not re.fullmatch(r'[a-zA-Z0-9_-]{16,64}',token):
        raise ValueError('Invalid phone token')
    path='/'+token
    pages={path:mirror('dashboard'),path+'/room':mirror('room')}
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
