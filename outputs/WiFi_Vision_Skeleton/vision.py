#!/usr/bin/env python3
"""WiFi Vision Skeleton: local, experimental sensing and illustrative avatars."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
from pathlib import Path
import random
import re
import shutil
import subprocess
import threading
import time
import webbrowser
from radio import WifiReader, FeitReader
from engine import Engine
from event_log import DisturbanceLog
from chair import Chair,key_for
from recordings import History,save_report
from room import RoomMonitor, replay_trial

ROOT=Path(__file__).resolve().parent

class Demo:
    """Explicitly synthetic UI demonstration, never used to train a live model."""
    def __init__(self):
        self.start=time.monotonic(); self.history=[]; self.last=-1; self.rng=random.Random(542)
    def state(self,now):
        tick=int((now-self.start)*8); phase=(now-self.start)%35
        stages=[(7,'none'),(14,'walking'),(21,'jumping'),(28,'running'),(35,'sitting')]
        pose=next(p for end,p in stages if phase<end)
        amp={'none':.15,'walking':2.4,'jumping':5,'running':4,'sitting':.18}[pose]
        signal=-56+amp*math.sin(phase*({'jumping':9,'running':12}.get(pose,5)))+.2*self.rng.random()
        motion=abs(amp*math.sin(phase*7))
        if tick!=self.last:
            self.history=(self.history+[{'t':now,'signal':signal,'motion':motion}])[-240:]; self.last=tick
        return dict(mode='demo',status='Simulated activity' if pose!='none' else 'Simulated quiet link',pose=pose,prediction=pose if pose!='none' else 'unknown',margin=None,signal=signal,unit='synthetic dBm',detail='Generated example data - no radio connected',motion=motion,threshold=1,age=0,calibration=None,error=None,message='Demo cycles through sample animations. No measurements or human detection.',history=self.history,vector=[math.sin(i*.4+phase)*amp for i in range(48)],recording=None,counts={},model=False,report=None,feature_ready=False,can_calibrate=False,packet_count=0)

def diagnose():
    print('WiFi Vision | read-only hardware report')
    for args in [['uname','-r'],['lspci','-nnk'],['lsusb'],['iw','dev']]:
        if not shutil.which(args[0]): print(args[0]+': not installed'); continue
        try:
            r=subprocess.run(args,capture_output=True,text=True,timeout=5)
            out=r.stdout.strip() or r.stderr.strip()
            if args[0]=='lspci':
                lines=out.splitlines(); out='\n'.join(line for i,l in enumerate(lines) if 'network controller' in l.lower() or 'wireless' in l.lower() for line in lines[i:i+4]) or 'No PCI wireless controller identified.'
            print('\n$ '+' '.join(args)+'\n'+out)
        except (OSError,subprocess.TimeoutExpired) as e: print(e)
    try:
        s=WifiReader().read(); print(f'\nConnected Wi-Fi: {s.detail}, {s.signal} {s.unit}')
    except RuntimeError as e: print('\nNo RSSI reading: '+str(e))
    print('\nCSI availability must be checked against chipset, driver, and capture tool documentation. Monitor mode is not sufficient.')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    modes=p.add_mutually_exclusive_group(); modes.add_argument('--demo',action='store_true'); modes.add_argument('--csi-file',type=Path)
    p.add_argument('--source-mac'); p.add_argument('--interface'); p.add_argument('--check',action='store_true'); p.add_argument('--diagnose',action='store_true')
    p.add_argument('--port',type=int,default=8765); p.add_argument('--interval',type=float); p.add_argument('--no-browser',action='store_true')
    p.add_argument('--event-log',type=Path,help='Append RF disturbance records to a local CSV.')
    p.add_argument('--hand-trial',type=Path,action='append',help='Seated hand trial. Pass both sessions to combine them.')
    p.add_argument('--chair-pairs',type=Path,help='Additional high-rate sitting and standing rounds.')
    p.add_argument('--chair-empty',type=Path,help='Optional matching empty-chair recording.')
    p.add_argument('--chair-pattern',type=Path,help='Local high-rate chair calibration file.')
    p.add_argument('--stairs-trial',type=Path,action='append',help='Experimental route template on its original Wi-Fi link.')
    p.add_argument('--room-trial',type=Path,help='Recheck a recorded trial on the same live Wi-Fi link.')
    p.add_argument('--rssi-source',choices=('average','instant','beacon'),default='average',
                   help='Linux RSSI input, default: driver average when available.')
    p.add_argument('--variation-ceiling',type=float,
                   help='Ceiling in dB for the variation threshold on the first calibrated averaged RSSI link, in Sensitive mode.')
    a=p.parse_args()
    if a.diagnose: diagnose(); return 0
    if a.csi_file and not re.fullmatch(r'(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}',a.source_mac or ''): p.error('CSI mode requires --source-mac for your own authorized transmitter.')
    if a.source_mac and not a.csi_file: p.error('--source-mac requires --csi-file')
    if not 1024<=a.port<=65535: p.error('Port must be between 1024 and 65535.')
    if a.variation_ceiling is not None and not 2<=a.variation_ceiling<=20:
        p.error('Variation ceiling must be between 2 and 20 dB.')
    mode='demo' if a.demo else 'csi' if a.csi_file else 'rssi'
    interval=a.interval if a.interval is not None else .15 if mode=='csi' else .5
    if not .08<=interval<=1: p.error('Interval must be between .08 and 1 seconds.')
    # A new capture avoids accidentally replaying old activity as live measurements.
    if mode=='csi' and a.csi_file.exists() and a.csi_file.stat().st_size>0:
        p.error('Use a new empty or not-yet-created capture file. Start this app before starting capture.')
    demo=Demo() if a.demo else None
    reader=None if a.demo else FeitReader(a.csi_file,a.source_mac) if a.csi_file else WifiReader(a.interface,a.rssi_source)
    if a.check:
        if demo: print('Demo available; no actual sensor used.'); return 0
        if mode=='csi': print('CSI reader configured; start a fresh FeitCSI capture after launching the dashboard.'); return 0
        try: s=reader.read(); print(f'{s.detail}: {s.signal:.2f} {s.unit}'); return 0
        except RuntimeError as e: print(e); return 1
    event_log=DisturbanceLog(a.event_log)
    engine=Engine(mode,on_disturbance=event_log.record,variation_ceiling=a.variation_ceiling)
    room=RoomMonitor() if mode=='rssi' else None
    route=route_reader=None
    if a.stairs_trial and room:
        from route_match import Route,StairPattern
        try:
            walks=[json.loads(path.read_text()) for path in a.stairs_trial]
            recording=walks[0]
            if recording['link']==key_for(reader.read().key):
                if len(walks)>1:
                    from chair_lab import Reader
                    route=StairPattern(walks,require_counter=True)
                    route_reader=Reader()
                    if route_reader.link!=route.link:
                        raise ValueError('Stairs adapter mismatch')
                else:
                    route=Route(recording)
                print('Experimental upstairs route monitor enabled',flush=True)
        except (KeyError,TypeError,OSError,ValueError,RuntimeError) as exc:
            p.error(str(exc))
    if route_reader:
        # Leave the RF diagnostics available in memory, but do not write
        # unrelated room disturbances to disk while watching the stairs.
        engine.on_disturbance=None
    if a.room_trial and not route:
        if not room:
            p.error('--room-trial requires live RSSI.')
        try:
            room=replay_trial(a.room_trial,reader.read().key)
        except (OSError,RuntimeError,ValueError) as exc:
            p.error(str(exc))
    chair_path=ROOT.parent/'chair-test.json'
    chair=None
    if room and not route and chair_path.is_file():
        try:
            base_record=json.loads(chair_path.read_text())
            chair=Chair(base_record)
            training_path=ROOT.parent/'chair-training.json'
            if training_path.is_file():
                chair=Chair(base_record,json.loads(training_path.read_text())['recordings'])
        except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
            print('Could not read the chair recording',exc)
    pattern=None
    if chair and a.chair_pattern:
        from chair_lab import PatternMonitor,Reader
        try:
            candidate=PatternMonitor(json.loads(a.chair_pattern.read_text()))
            if a.chair_empty:
                try:
                    candidate=PatternMonitor(json.loads(a.chair_pattern.read_text()),
                                             json.loads(a.chair_empty.read_text()))
                except (KeyError,TypeError,OSError,ValueError,IndexError) as exc:
                    print('Skipping empty-chair filter',exc)
            probe=Reader()
            if candidate.link==probe.link==chair.link:
                if a.chair_pairs:
                    try:
                        candidate.add_pairs(json.loads(a.chair_pattern.read_text()),
                                            json.loads(a.chair_pairs.read_text()))
                    except (KeyError,TypeError,OSError,ValueError,IndexError) as exc:
                        print('Skipping paired calibration',exc)
                pattern=candidate
            else:
                print('Different Wi-Fi link. Skipping chair pattern.')
        except (KeyError,TypeError,OSError,ValueError,RuntimeError,IndexError) as exc:
            print('Skipping chair pattern',exc)
    hand_model=hand_tracker=None
    if pattern and a.hand_trial:
        from hand import train as train_hand, live_hand
        try:
            trials=[json.loads(path.read_text()) for path in a.hand_trial]
            trial=trials[0]
            if trial['link']!=pattern.link:
                raise ValueError('Different Wi-Fi link')
            if len(trials)==1:
                hand_model=train_hand(trial)
            else:
                from hand_combined import combine,HandTracker
                hand_model=combine(trials)
                hand_tracker=HandTracker(hand_model)
        except (KeyError,TypeError,OSError,ValueError,IndexError) as exc:
            print('Skipping hand trial',exc)
    history=History(ROOT.parent/'history')
    result_path=ROOT.parent/'chair-latest.json'
    lock=threading.RLock(); stop=threading.Event()
    def log_route():
        if route.matched:
            from recordings import save_new
            try:
                save_new(ROOT.parent/'history'/f'route-match-{time.time_ns()}.json',
                         dict(link=route.link,score=route.score,verified=False,
                              method='fresh-beacon-v1' if route_reader else 'template'))
            except OSError as exc:
                history.error=f'Could not log route match: {exc}'

    if route_reader:
        from stair_trace import StairTrace
        trace=StairTrace()
        from walk_session import WalkSession,controls
        walk=WalkSession(ROOT.parent/'history',walks)

    def route_sampler():
        while not stop.is_set():
            start=time.monotonic()
            try:
                values=route_reader.sample()
                with lock:
                    now=time.monotonic()
                    if (not room.link or key_for(room.link)!=route.link or
                            room.last is None or now-room.last>=1.25):
                        route.reset()
                        walk.compare.reset()
                        trace.pause(now,'Link unavailable or changed')
                    elif values:
                        route.observe(now,values,beacon_rx=route_reader.counters[1])
                        cue=walk.cue if walk.running and now<=walk.deadline and not walk.error else None
                        walk.compare.observe(now,values,route_reader.counters[1],route,cue)
                        trace.record(now,values,route_reader.counters,route)
                        log_route()
                        burst=walk.compare.passage
                        if burst.resume_event is not None:
                            from recordings import save_new
                            event=dict(burst.resume_event,observed_unix=time.time(),link=route.link,
                                       during_test=walk.running,verified=False)
                            walk.compare.note_resumed(event)
                            try:
                                save_new(ROOT.parent/'history'/f'resumed-activity-{time.time_ns()}.json',event)
                            except OSError as exc:
                                history.error=f'Could not log resumed activity: {exc}'
                        if burst.gradual_event is not None:
                            from recordings import save_new
                            event=dict(burst.gradual_event,observed_unix=time.time(),link=route.link,
                                       during_test=walk.running,verified=False)
                            walk.compare.note_gradual(event)
                            try:
                                save_new(ROOT.parent/'history'/f'gradual-rise-{time.time_ns()}.json',event)
                            except OSError as exc:
                                history.error=f'Could not log gradual rise: {exc}'
                        # Keep isolated RF changes in memory for signal checks.
                        # Only a user-started test needs a separate short-event file.
                        if burst.short.triggered and walk.running:
                            from recordings import save_new
                            try:
                                save_new(ROOT.parent/'history'/f'short-motion-{time.time_ns()}.json',
                                         dict(link=route.link,method=burst.short.state(now)['method'],
                                              observed_unix=time.time(),rate=burst.short.rate,
                                              during_test=cue is not None,verified=False))
                            except OSError as exc:
                                history.error=f'Could not log short activity: {exc}'
                        if burst.matched:
                            from recordings import save_new
                            event=dict(link=route.link,method=burst.method,verified=False,
                                       observed_unix=time.time(),duration=now-burst.burst_start,
                                       early_lead=burst.early_lead,rise_lead=burst.rise_lead,
                                       peak_rate=burst.peak,settled_rate=burst.settled,
                                       followup=burst.return_hit,
                                       during_test=cue is not None and burst.after(cue))
                            walk.compare.note_passage(event)
                            try:
                                save_new(ROOT.parent/'history'/f'beacon-burst-{time.time_ns()}.json',event)
                            except OSError as exc:
                                history.error=f'Could not log beacon burst: {exc}'
                        if burst.trial.decided:
                            from direction_trial import METHOD
                            from recordings import save_new
                            decision=dict(link=route.link,method=METHOD,verified=False,
                                          observed_unix=time.time(),burst_age=now-burst.last_hit,
                                          during_test=cue is not None,
                                          **burst.trial.result)
                            walk.compare.note_automatic(decision)
                            try:
                                save_new(ROOT.parent/'history'/f'direction-trial-{time.time_ns()}.json',
                                         decision)
                            except OSError as exc:
                                history.error=f'Could not log direction trial: {exc}'
            except (ValueError,RuntimeError,OSError):
                with lock:
                    route.reset()
                    walk.compare.reset()
                    trace.pause(time.monotonic(),'Adapter read failed')
                stop.wait(.5)
            with lock:
                if walk.running and not walk.error and time.monotonic()>=walk.deadline:
                    try: walk.finish(time.monotonic(),trace,route,walk.id,'Time limit')
                    except ValueError: pass
            stop.wait(max(.01,.096-(time.monotonic()-start)))

    def pattern_sampler():
        while not stop.is_set():
            start=time.monotonic()
            try:
                values=probe.sample()
                with lock:
                    if values and chair.match:
                        pattern.feed(time.monotonic(),values)
                        if hand_tracker:
                            hand_tracker.update(pattern)
                    elif not chair.match:
                        pattern.rows.clear()
                        if hand_tracker: hand_tracker.reset()
            except (ValueError,RuntimeError,OSError):
                with lock:
                    pattern.rows.clear()
                    if hand_tracker: hand_tracker.reset()
                stop.wait(.5)
            stop.wait(max(.01,.096-(time.monotonic()-start)))

    def sampler():
        while not stop.is_set():
            began=time.monotonic()
            try:
                s=reader.read()
                with lock:
                    now=time.monotonic()
                    engine.feed(s,now)
                    if room:
                        if route_reader:
                            room.track_link(s,now)
                        else:
                            room.feed(s,now)
                        if route and not route_reader:
                            route.feed(now,s)
                            log_route()
                        if chair: chair.feed(s,now,pattern.guess(now) if pattern else None)
            except (RuntimeError,OSError,ValueError) as e:
                with lock:
                    # A short empty CSI poll is normal. A sustained gap resets the model.
                    if mode!='csi' or engine.last_t is None or time.monotonic()-engine.last_t>=1.8 or 'Waiting for' not in str(e):
                        engine.lost(str(e))
                        if room and room.link is not None:
                            room.reset()
                            if route: route.reset()
                            if route_reader:
                                walk.compare.reset()
                                trace.pause(time.monotonic(),'Main reader lost link')
                            if chair: chair.reset()
            with lock:
                history.capture(engine,room,time.monotonic())
            stop.wait(max(.01,interval-(time.monotonic()-began)))
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def reply(self,body,code=200,kind='application/json; charset=utf-8'):
            if not isinstance(body,bytes): body=json.dumps(body,allow_nan=False).encode()
            self.send_response(code); self.send_header('Content-Type',kind); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'"); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
        def valid_host(self): return self.headers.get('Host') in (f'127.0.0.1:{a.port}',f'localhost:{a.port}')
        def room_snapshot(self,now,display=False):
            data=room.state(now)
            if route:
                data.update(route.state(now))
                data['stairs']=True
                data['stair_pattern']=bool(route_reader)
                if route_reader:
                    data['trace']=trace.status(now)
                    data['walk']=walk.state(now,trace)
                data['link_match']=room.link is not None and key_for(room.link)==route.link
            if chair: data['chair']=chair.display_state(now,pattern) if display else chair.state(now)
            if display and hand_model:
                c=data['chair']
                c['hand']=(hand_tracker.state(now,c) if hand_tracker else live_hand(hand_model,pattern,c,now))
                if hand_tracker:
                    c['hand_preview']=True
            data['error']=engine.error
            if not route: data['unit']='dB' if engine.sample and engine.sample.unit=='dBm' else 'points'
            return data
        def do_GET(self):
            if not self.valid_host(): return self.reply({'error':'Forbidden'},403)
            if self.path=='/chair' and chair:
                return self.reply((ROOT/'chair.html').read_bytes(),kind='text/html; charset=utf-8')
            if self.path in ('/','/details'):
                page='room.html' if room and self.path=='/' else 'dashboard.html'
                html=(ROOT/page).read_text()
                if route_reader: html=controls(html,'/api/stairs')
                return self.reply(html.encode(),kind='text/html; charset=utf-8')
            if self.path=='/api/chair/latest' and chair:
                with lock:
                    try:
                        saved=json.loads(result_path.read_text())
                        if saved['link']==chair.link:
                            return self.reply({k:saved[k] for k in ('answers','correct','uncertain','time')})
                    except (OSError,KeyError,ValueError,TypeError):
                        pass
                return self.reply({})
            if self.path=='/api/room/trial' and room:
                with lock:
                    trial=room.test
                    if not trial or trial.result not in ('passed','failed','overlap') or trial.replayed:
                        return self.reply({'error':'Complete a live room test first.'},404)
                    import hashlib
                    record=dict(link=hashlib.sha256(room.link.encode()).hexdigest(),
                                samples=trial.trace,result=trial.state(time.monotonic()))
                return self.reply(record)
            if self.path=='/api/room' and room:
                with lock:
                    data=self.room_snapshot(time.monotonic())
                return self.reply(data)
            if self.path=='/api/state':
                with lock:
                    now=time.monotonic()
                    state=demo.state(now) if demo else engine.state(now)
                    if room:
                        state['room']=self.room_snapshot(now,display=True)
                    state['disturbances']=list(reversed(event_log.recent))[:8]
                    state['disturbance_log_error']=event_log.error or history.error
                return self.reply(state)
            if self.path=='/api/disturbances.csv' and not demo:
                with lock: data=event_log.csv_data()
                return self.reply(data,kind='text/csv; charset=utf-8')
            if self.path=='/api/range-test.csv' and not demo:
                with lock:
                    data=engine.range_test.csv_data() if engine.range_test else None
                if data is None:
                    return self.reply({'error':'Complete or stop a range test before exporting.'},404)
                return self.reply(data,kind='text/csv; charset=utf-8')
            return self.reply({'error':'Not found'},404)
        def do_POST(self):
            if not self.valid_host() or self.headers.get('Origin')!=('http://'+self.headers.get('Host','')): return self.reply({'error':'Forbidden'},403)
            if demo: return self.reply({'error':'Demo does not accept live training or calibration.'},409)
            try:
                size=int(self.headers.get('Content-Length','0'))
                if not 0<=size<=1024: return self.reply({'error':'Invalid request size'},400)
                payload=json.loads(self.rfile.read(size) or b'{}')
                if not isinstance(payload,dict): raise ValueError('Invalid request.')
                if route_reader and self.path in ('/api/stairs/start','/api/stairs/stop','/api/stairs/mark'):
                    with lock:
                        now=time.monotonic()
                        if self.path.endswith('/start'):
                            if not room.link or key_for(room.link)!=route.link or trace.status(now)['paused']:
                                raise ValueError('Wait for the stairs Wi-Fi link.')
                            kind=payload.get('kind','walk')
                            if isinstance(kind,str) and kind.startswith('spot-') and route.state(now)['coverage']!='ready':
                                raise ValueError('Wait for fresh beacon data before a spot check.')
                            if kind in ('turns','turns-up') and route.state(now)['coverage']!='ready':
                                raise ValueError('Wait for fresh beacon data before the turn walk.')
                            if kind=='pc' and route.state(now)['coverage']!='ready':
                                raise ValueError('Wait for fresh beacon data before a PC check.')
                            walk.start(now,payload.get('delay',0),payload.get('id'),kind)
                        elif self.path.endswith('/mark'):
                            walk.mark_turn(now,payload.get('id'),payload.get('turn'),payload.get('skip',False))
                        else:
                            walk.finish(now,trace,route,payload.get('id'),arrival=payload.get('arrival'))
                        status=walk.state(now,trace)
                    return self.reply(status)
                if self.path=='/api/stairs/save' and route_reader:
                    from recordings import save_new
                    with lock:
                        snapshot=trace.export(time.monotonic(),time.time(),route)
                    try:
                        path=save_new(ROOT.parent/'history'/f'stair-debug-{time.time_ns()}.json',snapshot)
                    except OSError:
                        return self.reply({'error':'Could not save stair readings.'},500)
                    return self.reply({'ok':True,'file':path.name,'samples':len(snapshot['rows'])})
                with lock:
                    if self.path=='/api/chair/result' and chair:
                        result=chair.report(payload.get('stamps'))
                        result['time']=int(time.time())
                        try:
                            save_report(result_path,result)
                        except OSError:
                            return self.reply({'error':'Could not save the chair result.'},500)
                        return self.reply({'ok':True,'answers':result['answers']})
                    elif self.path=='/api/room/start' and route:
                        raise ValueError('The upstairs monitor is active. Use the regular launcher for room trials.')
                    elif self.path=='/api/room/start' and room:
                        if engine.range_test and engine.range_test.running:
                            raise ValueError('Finish the range test before starting a room test.')
                        room.start(time.monotonic())
                        room.test.recording_link=key_for(room.link)
                    elif self.path=='/api/room/stop' and room: room.stop()
                    elif self.path=='/api/calibrate': engine.calibrate(time.monotonic())
                    elif self.path=='/api/rssi-profile': engine.set_rssi_profile(payload.get('profile'),time.monotonic())
                    elif self.path=='/api/range-test':
                        if room and room.test and not room.test.result:
                            raise ValueError('Finish the room test first.')
                        engine.start_range_test(payload.get('distance'),time.monotonic())
                    elif self.path=='/api/stop-range-test': engine.stop_range_test()
                    elif self.path=='/api/trial': engine.start_trial(payload.get('label'),time.monotonic())
                    elif self.path=='/api/train': engine.fit()
                    elif self.path=='/api/reset': engine.reset()
                    else: return self.reply({'error':'Not found'},404)
                    history.capture(engine,room,time.monotonic())
            except (ValueError,TypeError) as e: return self.reply({'error':str(e)},409)
            return self.reply({'ok':True})
    try: server=ThreadingHTTPServer(('127.0.0.1',a.port),Handler)
    except OSError as e: p.error(f'Cannot start local server: {e}. Try --port 8766.')
    thread=None
    if route_reader: threading.Thread(target=route_sampler,daemon=True).start()
    if pattern: threading.Thread(target=pattern_sampler,daemon=True).start()
    if not demo: thread=threading.Thread(target=sampler,daemon=True); thread.start()
    url=f'http://127.0.0.1:{a.port}/'
    print(f'WiFi Vision Skeleton | {mode.upper()}\n{url}\nCtrl+C to stop. Use only with consent. No identity or real joint reconstruction.',flush=True)
    if not a.no_browser: threading.Thread(target=webbrowser.open,args=(url,),daemon=True).start()
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally:
        stop.set(); server.server_close()
        if thread:
            thread.join(timeout=5)
            with lock:
                if route_reader and walk.running:
                    try: walk.finish(time.monotonic(),trace,route,walk.id,'Service stopped')
                    except ValueError as exc: print(exc,flush=True)
                if room: room.stop()
                engine.stop_range_test()
                history.capture(engine,room,time.monotonic())
    return 0

if __name__=='__main__': raise SystemExit(main())
