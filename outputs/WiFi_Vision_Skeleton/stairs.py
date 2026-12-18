"""Single prompted walk with a quiet reference and manual arrival marker."""
import json, time, math
from pathlib import Path
from chair_lab import Reader
from chair_check import Gtk, GLib, BASE, urlopen
from recordings import save_new
reader=Reader()
def room():
    r=json.load(urlopen(BASE+'/api/room',timeout=.65))
    return [r[k] for k in ('ready','count','score','threshold','confirmed','channel')]
first=room()
assert first[0] and reader.sample()
win=Gtk.Window(title='WiFi Vision · Downstairs to first floor')
win.set_default_size(700,380)
win.set_position(Gtk.WindowPosition.CENTER)
win.set_keep_above(True)
box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=18)
box.set_border_width(28)
win.add(box)
title=Gtk.Label()
hint=Gtk.Label()
btn=Gtk.Button(label='ARRIVED AT PC')
btn.set_size_request(550,100)
for w in [title,hint,btn]:box.pack_start(w,True,True,0)
rows=[];events=[];counters=[];last=-1;done=False
start=time.monotonic()
def finish(reason):
    global done
    if done:return
    done=True
    end=time.monotonic()-start
    path=save_new(Path(__file__).resolve().parent.parent/'history'/f'stairs-{time.time_ns()}.json',dict(link=reader.link,baseline=15,reason=reason,end=end,rows=rows,monitor=events,counters=counters,counter_columns=["rx_packets","beacon_rx"]))
    title.set_markup('<span font="Sans Bold 34">Recording saved</span>')
    hint.set_text(f'{reason} · {len(rows)} readings')
    btn.set_label('Close')
    btn.set_sensitive(True)
    print(path,reason,end,flush=True)
    GLib.timeout_add_seconds(12,lambda:win.destroy())
def tick():
    global last
    if done:return False
    t=time.monotonic()-start
    if t>=135:
        finish('Time limit')
        return False
    try:
        v=reader.sample()
        if v:
            rows.append([round(t,3),*v])
            counters.append(reader.counters)
    except (OSError,ValueError,RuntimeError):pass
    if t-last>=.28:
        try:events.append([round(t,3),*room()])
        except Exception:pass
        last=t
    btn.set_sensitive(t>=15)
    title.set_markup('<span font="Sans Bold 32">'+('Stay still · '+str(math.ceil(15-t))+' s' if t<15 else 'Walk to the first floor')+'</span>')
    hint.set_text('Stay beside the router.' if t<15 else 'Once safely at the PC, click below.')
    return True
btn.connect('clicked',lambda *_:win.destroy() if done else finish('Arrived'))
def close(*args):
    finish('Window closed')
    Gtk.main_quit()
win.connect('destroy',close)
win.show_all();win.present();tick();GLib.timeout_add(96,tick);Gtk.main()
