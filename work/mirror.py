from pathlib import Path
p=Path('phone_view.py')
s=p.read_text()
a=s.index('def snapshot():');b=s.index('class Display')
s=s[:a]+'''def snapshot():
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
    data['room'].update(test=None,error='Signal unavailable' if room['error'] else None)
    return data

def mirror(name):
    html=Path(__file__).with_name(name+'.html').read_text()
    html=html.replace('</style>',"""
    .controls,#chairBox,#save,#rfBlock,a[download]{display:none!important}
    header{flex-wrap:wrap}header a{font-size:14px}
    @media(max-width:640px){.layout{display:block}.panel{margin-bottom:12px}.panel-head{flex-wrap:wrap}.metrics{grid-template-columns:repeat(3,minmax(0,1fr))}h1{font-size:18px}.metric b{font-size:19px}.stage{height:clamp(230px,36vh,310px)}}
    </style>""",1)
    html=html.replace('href="/"','href="'+path+'/room"').replace('href="/details"','href="'+path+'"')
    html=html.replace('Signal details &amp; log ↗','Live skeleton ↗').replace('Experimental radio sensing','Read-only · Experimental radio sensing')
    html=html.replace("fetch('/api/state',","fetch('"+path+"/live',").replace("fetch('/api/room',","fetch('"+path+"/signal',")
    html=html.replace('document.hidden?600:85','document.hidden?1500:300')
    boundary='async function post(' if name=='dashboard' else "byId('action').onclick="
    html=html[:html.index(boundary)]+"refresh();\\n</script></body></html>"
    return html.encode()

'''+s[b:]
s=s.replace("self.path not in (path,path+'/live')","self.path not in (path,path+'/live',path+'/room',path+'/signal')")
s=s.replace('if self.path==path:\n            body=page','if self.path in pages:\n            body=pages[self.path]').replace('            try:body=snapshot()','''            try:
                data=snapshot()
                body=json.dumps(data if self.path==path+'/live' else data['room'],allow_nan=False).encode()''')
s=s.replace("    page=Path(__file__).with_name('phone_view.html').read_bytes()\n",'').replace("    host=f'{addr.ip}:8765'","    pages={path:mirror('dashboard'),path+'/room':mirror('room')}\n    host=f'{addr.ip}:8765'")
p.write_text(s)
