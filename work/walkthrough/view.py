import sys,gi
gi.require_version("Gst","1.0")
from gi.repository import Gst
Gst.init(None)
w,h=map(int,sys.argv[1:3])
pipeline=Gst.parse_launch(f'filesrc location="/home/USER/Downloads/Telegram Desktop/IMG_3808.mp4" ! qtdemux name=d d.video_0 ! queue ! avdec_h264 ! videoconvert ! videoscale ! video/x-raw,format=I420,width={w},height={h},pixel-aspect-ratio=1/1 ! videobalance contrast=2 saturation=0 ! videobalance contrast=2 ! videobalance contrast=2 ! videobalance contrast=2 brightness=-0.45 ! jpegenc quality=89 ! appsink name=out sync=false max-buffers=1')
out=pipeline.get_by_name('out')
pipeline.set_state(Gst.State.PAUSED)
pipeline.get_state(5*Gst.SECOND)
for i,t in enumerate(sys.argv[3:]):
 assert pipeline.seek_simple(Gst.Format.TIME,Gst.SeekFlags.FLUSH|Gst.SeekFlags.ACCURATE,int(float(t)*Gst.SECOND))
 sample=out.emit('try-pull-preroll',5*Gst.SECOND)
 assert sample is not None,t
 b=sample.get_buffer()
 open(f'inspect{i}.jpg','wb').write(b.extract_dup(0,b.get_size()))
pipeline.set_state(Gst.State.NULL)
