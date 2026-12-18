from verify import *
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Three walks upstairs</title><style>
body{max-width:910px;margin:auto;background:#091821;color:#e6f1f2;padding:20px;font:16px/1.6 system-ui}section{padding:18px;background:#112731;border:1px solid #284652;border-radius:16px;margin:18px auto}h1,h2{line-height:1.2}h2{font-size:20px;margin:0 0 8px}b,.a{color:#7de8cc}.b{color:#ffcd7b}small{color:#aec2ca}svg{width:100%;height:auto;margin-top:12px}text{font:14px system-ui;fill:#c5d6da}input{accent-color:#7de8cc}label{margin-right:20px}strong{color:#fff}table{width:100%;font-size:14px;border-collapse:collapse}td,th{padding:6px;text-align:left;border-bottom:1px solid #31515a}p{max-width:80ch}body:has(#b:not(:checked)) .beacon,body:has(#d:not(:checked)) .driver{display:none}</style>
<small>WIFI VISION &nbsp; / &nbsp; AIRTEL &nbsp; / &nbsp; 17 DEC 2026</small><h1>Three walks from downstairs to the PC</h1>
<p><b>All three traces contain a brief dip and recovery.</b> The change starts roughly nine seconds after the walking cue. The later signal near the PC differs considerably. These are recorded patterns, not measurements of location.</p>
<label class="a"><input id="b" type="checkbox" checked> Beacon average</label><label class="b"><input id="d" type="checkbox" checked> Driver average</label>
<p><small>Same axes for each walk. The shaded left area is the 15-second reference. Zero is the walking cue. The dotted vertical line marks when the new rule would have alerted, using timing and baseline values from the other two recordings. Each trace ends at the arrival click.</small></p>"""
for i,r in enumerate(ds):
 rows=r['rows']; signal=check(ds[:i]+ds[i+1:],rows)[0]-15
 x=lambda t:55+t*15
 y=lambda v:15+(-56-v)*14
 html+=f'<section><h2>Walk {i+1} · {r["end"]-15:.1f} seconds</h2><small>{len(rows)} readings &nbsp; / &nbsp; Alert at +{signal:.1f} s &nbsp; / &nbsp; {r["end"]-15-signal:.1f} s before click</small><svg viewBox="0 0 800 210" role="img" aria-label="Walk {i+1} signal in dBm"><rect x="55" y="15" width="225" height="154" fill="#253e4a"/>'
 for v in [-56,-59,-62,-65,-67]:
    html+=f'<path stroke="#35515f" d="M55 {y(v)}H775"/><text x="15" y="{y(v)+5}">{v}</text>'
 for s in [-15,-10,-5,0,5,10,15,20,25,30]:
    a=x(s+15);html+=f'<text text-anchor="middle" x="{a}" y="193">{s}s</text>'
 for idx,cl,color in [(2,'driver','#ffcd7b'),(3,'beacon','#7de8cc')]:
    points=' '.join(f'{x(row[0]):.2f},{y(row[idx])}' for row in rows)
    html+=f'<polyline class="{cl}" points="{points}" stroke="{color}" stroke-width="2.1" fill="none"/>'
 html+=f'<path stroke="#fff" stroke-dasharray="4 4" d="M{x(signal+15)} 15V169"/></svg></section>'
html+="""
<h2>What changed</h2><p>The first detector checked for generic RF variation and missed walk 1. The later template matcher required both signal channels to follow the shape of walk 1 and missed walks 2 and 3. Offline, each template matched its own trace but none of the other walks. A zero score can mean the shape check rejected a trace despite measurable activity.</p>
<table><tr><th>Pair</th><th>Driver correlation</th><th>Beacon correlation</th></tr>
<tr><td>1 and 2</td><td>0.24</td><td>0.45</td></tr><tr><td>1 and 3</td><td>−0.25</td><td>0.21</td></tr><tr><td>2 and 3</td><td>0.53</td><td>−0.14</td></tr></table>
<p>These correlations use 12 equal intervals of each walk. The old rule needed at least 0.5 on both channels, plus additional checks. Lowering the final points threshold alone would not bypass that requirement.</p>
<h2>How to read the new alert</h2><p>The new rule uses faster sampling. After a stable period it looks for a dip of at least 1 dB, checks the driver average, then requires a sustained recovery above the earlier level. The live recovery window is 9.6 seconds. A match is an approach cue, not proof of arrival. The score is not a probability.</p>
<p><b>Evidence limits.</b> We used all three walks to discover the rule. Holding out one walk at a time only separates the timing and reference estimates. Repeating the short still segments and reversing the walking traces produced no matches. The 75-second high-rate background recording produced none either. A separate 100-second recording was too sparse for the new rule. No actual downstairs descent was recorded. A reversed recording is not a real descent, and other movement can produce the same signal change.</p></html>"""
Path('../Three-walk-review.html').write_text(html)
