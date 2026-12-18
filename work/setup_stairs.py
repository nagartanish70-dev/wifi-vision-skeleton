from pathlib import Path
for name in ('vision.py','room.html','dashboard.html','start-room.sh'):
 p=Path(name)
 Path('../../work/pre-route-'+name).write_bytes(p.read_bytes())
p=Path('vision.py')
s=p.read_text().replace("    p.add_argument('--room-trial'", """    p.add_argument('--stairs-trial',type=Path,help='Experimental route template on its original Wi-Fi link.')
    p.add_argument('--room-trial'""")
s=s.replace('    if a.room_trial:\n','''    route=None
    if a.stairs_trial and room:
        from route_match import Route
        try:
            recording=json.loads(a.stairs_trial.read_text())
            if recording['link']==key_for(reader.read().key):
                route=Route(recording)
                print('Experimental upstairs route monitor enabled',flush=True)
        except (KeyError,TypeError,OSError,ValueError,RuntimeError) as exc:
            p.error(str(exc))
    if a.room_trial and not route:
''').replace('    if room and chair_path.is_file():','    if room and not route and chair_path.is_file():')
s=s.replace('                        room.feed(s,now)','''                        room.feed(s,now)
                        if route:
                            route.feed(now,s)
                            if route.matched:
                                try:
                                    from recordings import save_new
                                    save_new(ROOT.parent/'history'/f'route-match-{time.time_ns()}.json',
                                             dict(link=route.link,score=route.score,verified=False))
                                except OSError as exc:
                                    history.error=f'Could not log route match: {exc}' ''')
s=s.replace('                            room.reset()','                            room.reset()\n                            if route: route.reset()')
s=s.replace('            data=room.state(now)','''            data=room.state(now)
            if route:
                data.update(route.state(now))
                data['stairs']=True
                data['link_match']=room.link is not None and key_for(room.link)==route.link''')
s=s.replace("                    elif self.path=='/api/room/start' and room:", """                    elif self.path=='/api/room/start' and route:
                        raise ValueError('The upstairs monitor is active. Use the regular launcher for room trials.')
                    elif self.path=='/api/room/start' and room:""")
p.write_text(s)
p=Path('start-room.sh')
p.write_text(p.read_text().replace(' --room-trial',' --stairs-trial ../history/stairs-1797452181664374464.json --room-trial'))
p=Path('room.html')
s=p.read_text().replace(" if(s.error){ title='Signal lost';", """ if(s.stairs){
  tag='Downstairs → first floor · Experimental';
  title=!s.link_match?'Waiting for Airtel':!ready?'Waiting for Wi-Fi':s.score==null?'Gathering readings':s.active?'Possible upstairs arrival':'Watching the stairs';
  hint='Compares the order of signal changes with your recorded walk. A match does not confirm a person or direction.';
  if(s.score==null && ready) hint='Building the first 26 seconds of signal history.';
 }
 byId('action').hidden=!!s.stairs;
 byId('duration').hidden=!!s.stairs || running;
 if(s.error){ title='Signal lost';""").replace(" byId('duration').hidden=running;","")
s=s.replace(" byId('count').textContent=s.count;", """ if(s.stairs){
   byId('metric').textContent='Route similarity';
   byId('eventsTitle').textContent='Possible arrivals';
   byId('rule').hidden=false;
   byId('rule').textContent='75 points required on successive checks. Points measure similarity, not probability.';
 }
 byId('count').textContent=s.count;""")
s=s.replace('</style>','button[hidden]{display:none!important}\n</style>')
p.write_text(s)
p=Path('dashboard.html')
s=p.read_text().replace('<b>Room alerts</b>','<b id="alertName">Room alerts</b>')
s=s.replace("  $('roomTotal').textContent=room.count;", """  $('roomTotal').textContent=room.count;
  $('alertName').textContent=room.stairs?'Possible arrivals':'Room alerts';""")
s=s.replace("  $('changeMetric').textContent='Separate RF log · 3.5 s';","""  if(room.stairs){
   pose=visible?'stairs':'none';
   $('status').textContent=!room.link_match?'Waiting for Airtel':!fresh?'Waiting for Wi-Fi':room.score==null?'Gathering route readings':visible?'Possible upstairs arrival':'Watching the stairs';
   $('visualTitle').textContent='DOWNSTAIRS → FIRST FLOOR';
   $('avatarLabel').textContent='Experimental route match';
   $('stageNote').textContent=visible?'POSSIBLE ARRIVAL · DIRECTION UNVERIFIED':'WAITING FOR A ROUTE MATCH';
   $('previewKey').textContent='Only matches to your saved walk count here. Direction is unverified.';
   $('sub').textContent='Route similarity '+num(room.score)+' / '+num(room.threshold)+' pts · '+(room.last==null?'No matches yet':'Last match '+room.last+'s ago');
  }
  $('changeMetric').textContent='Separate RF log · 3.5 s';""")
p.write_text(s)
