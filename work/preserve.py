from pathlib import Path
for name in ['chair_check','chair_empty','chair_lab','chair_solo','hand_test']:
 p=Path(name+'.py')
 s=p.read_text().replace('from pathlib import Path','from pathlib import Path\nfrom recordings import save_new')
 if name=='hand_test':
    s=s.replace('        path.write_text(json.dumps(record))\n        try:', '        try:').replace('            path.write_text(json.dumps(record))\n','').replace('            print(path,result','            path=save_new(path,record)\n            print(path,result').replace('            print(path,exc','            path=save_new(path,record)\n            print(path,exc')
 else:
    import re
    s=re.sub(r'(out|path)\.write_text\(json.dumps\((dict\(.*?\))(?:,indent=1)?\)\)',r'\1=save_new(\1,\2)',s)
 p.write_text(s)
p=Path('vision.py')
s=p.read_text().replace('from chair import Chair','from chair import Chair,key_for\nfrom recordings import History,save_report')
s=s.replace('    result_path=ROOT.parent',"""    history=History(ROOT.parent/'history')
    result_path=ROOT.parent""")
s=s.replace('            stop.wait(max(.01,interval-',"""            with lock:
                history.capture(engine,room,time.monotonic() if not room or room.last is None else room.last)
            stop.wait(max(.01,interval-""")
s=s.replace("state['disturbance_log_error']=event_log.error","state['disturbance_log_error']=event_log.error or history.error")
s=s.replace("                        temp=result_path.with_suffix('.tmp')\n",'').replace('                            temp.write_text(json.dumps(result))\n                            temp.replace(result_path)','                            save_report(result_path,result)')
s=s.replace('                        room.start(time.monotonic())','                        room.start(time.monotonic())\n                        room.test.recording_link=key_for(room.link)')
s=s.replace('                    else: return self.reply({\'error\':\'Not found\'},404)\n            except',"""                    else: return self.reply({'error':'Not found'},404)
                    history.capture(engine,room,time.monotonic())
            except""")
p.write_text(s)
