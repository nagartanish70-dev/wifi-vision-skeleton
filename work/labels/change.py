from pathlib import Path
p=Path('walk_compare.py')
s=p.read_text().replace('import json','from walk_labels import load_record, direction as actual_direction').replace('data=json.loads(path.read_text())','data=load_record(path)')
a=s.index("        down=data.get('direction')")
b=s.index("        number=",a)
s=s[:a]+"""        direction=actual_direction(data)
        down=direction=='down'
        selected=data.get('selected_direction',direction)
"""+s[b:]
s=s.replace("        if checked and not pc", "        outcome=None\n        if checked and not pc")
s=s.replace('entry=dict(estimate=first,','entry=dict(outcome=outcome,corrected=selected!=direction,estimate=first,')
p.write_text(s)
p=Path('walk_session.py')
s=p.read_text().replace("expected,reason='Stopped'):","expected,reason='Stopped',*,arrival=None):")
s=s.replace("        if self.pending is None:\n", """        if self.pending is None:
            if arrival is not None and (arrival not in ('pc','router') or self.pc or t<self.cue):
                raise ValueError('Invalid arrival for this test.')
            actual=self.direction if arrival is None else 'up' if arrival=='pc' else 'down'
""")
s=s.replace("direction=self.direction,link=model.link,", """direction=actual,link=model.link,
                      selected_direction=self.direction,arrival=arrival,
                      label_source='arrival' if arrival else 'start',""")
s=s.replace("if self.direction=='down' else 'user-timed'", "if actual=='down' else 'user-timed'")
s=s.replace("if self.direction=='down' else 'guided-stair'", "if self.pending['direction']=='down' else 'guided-stair'")
p.write_text(s)
p=Path('vision.py')
s=p.read_text().replace("walk.finish(now,trace,route,payload.get('id'))","walk.finish(now,trace,route,payload.get('id'),arrival=payload.get('arrival'))")
p.write_text(s)
for name in ('evaluate_direction','evaluate_passage','evaluate_recovery'):
 p=Path(name+'.py')
 s=p.read_text().replace('from datetime import datetime','from datetime import datetime\nfrom walk_labels import guided')
 s=s.replace("[g for p in sorted(HISTORY.glob('guided-stair-*.json')) if (g:=read(p))['link']==link]","list(guided(HISTORY,link,'up'))")
 s=s.replace("    for i,path in enumerate(sorted(HISTORY.glob('guided-stair-*.json'))[:5],1):\n        g=read(path)", "    for i,g in enumerate(list(guided(HISTORY,refs[0]['link'],'up'))[:5],1):")
 s=s.replace("        tests=[g for p in sorted(HISTORY.glob(pattern+'-*.json')) if (g:=read(p))['link']==link]", """        tests=(list(guided(HISTORY,link,label.lower())) if label!='PC' else
               [g for p in sorted(HISTORY.glob(pattern+'-*.json')) if (g:=read(p))['link']==link])""")
 s=s.replace("    print('No exact descent times are available. Other events have unknown causes.')","    print('Recorded descents take priority over timing guesses.')")
 s=s.replace("    streams=continuous(sources,link)\n    print('\\nContinuous replay", "    streams=continuous(sources,link)\n    descents=list(guided(HISTORY,link,'down'))\n    print('\\nContinuous replay")
 s=s.replace("No exact descent times are available. Other events have unknown causes.","Recorded descents take priority over timing guesses.")
 s=s.replace("            for i,g in enumerate(pc,1):", """            for i,g in enumerate(descents,1):
                if g['cue']<=onset-g['start_unix'] and t<=g['start_unix']+g['end']:
                    label=f'Downstairs {i}'
            for i,g in enumerate(pc,1):""")
 p.write_text(s)
