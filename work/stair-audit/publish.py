from study import *
import csv,io,os,html
os.umask(0o077)
c=join('counters')
xs=latest()
gaps=windows(c)
def lineplot(series,lo,hi,end,marks,labels,highlight=(),yticks=()):
 def X(t):return 55+890*t/end
 def Y(v):return 190-(v-lo)*166/(hi-lo)
 items=['<svg viewBox="0 0 970 230" role="img" aria-label="Signal over time. Horizontal axis is time and vertical axis is dBm.">']
 for i,j in highlight:
  items.append(f'<rect x="{X(i):.2f}" y="18" width="{X(j)-X(i):.2f}" height="172" fill="#ffe3bb"/>')
 for y in yticks:
  items.append(f'<path d="M55 {Y(y)}H945" stroke="#cfdeda"/><text x="45" y="{Y(y)+5}" text-anchor="end">{y}</text>')
 for t,label in zip(marks,labels):
  items.append(f'<text x="{X(t)}" y="216" text-anchor="middle">{label}</text>')
 for name,col,pts in series:
  p=' '.join(f'{X(t):.1f},{Y(v):.1f}' for t,v in pts)
  items.append(f'<polyline class="{name}" stroke="{col}" stroke-width="2.4" fill="none" stroke-linejoin="round" points="{p}"/>')
 return ''.join(items)+'</svg>'
def table(headers,rows):
 return '<div class="wrap"><table><thead><tr>'+''.join('<th>'+x+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in r)+'</tr>' for r in rows)+'</tbody></table></div>'
def tag(v):
 return '<b class="yes">Hit</b>' if v else '<span class="no">Miss</span>'
doc="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Why the stair counter stayed at zero</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f6f3;color:#183438;font:17px/1.55 system-ui,sans-serif}
main{margin:auto;max-width:1050px;padding:28px 22px 64px}header{background:#103b41;color:white;padding:clamp(22px,5vw,50px);border-radius:18px}h1{font:700 clamp(34px,5vw,57px)/1.08 Georgia,serif;max-width:720px;margin:20px 0}header p{max-width:780px;color:#d5f2ec;margin-bottom:0}
.k{font-size:12px;font-weight:750;letter-spacing:1.7px;text-transform:uppercase;color:#097569}header .k{color:#a9ead9}h2{font:700 clamp(26px,4vw,34px)/1.18 Georgia,serif;margin:10px 0 18px}h3{margin:22px 0 6px;font-size:19px}section{margin-top:20px;border:1px solid #dbe3de;border-radius:16px;padding:clamp(16px,3.1vw,32px);background:white}p,li{max-width:880px}li{margin:12px 0}a{color:#096961;text-underline-offset:3px}.wrap,figure{overflow:auto;margin:18px 0}svg{display:block;width:100%;min-width:610px}text{fill:#485f65;font:15px system-ui}table{width:100%;border-collapse:collapse;font-size:15px;font-variant-numeric:tabular-nums;white-space:nowrap}td,th{text-align:right;padding:10px;border-bottom:1px solid #dce6e1}th{color:#385959;background:#f1f6f4}td:first-child,th:first-child{text-align:left}small,figcaption{display:block;color:#486568;font-size:14px}.yes{color:#007468}.no{color:#995322}aside{border-left:4px solid #d58937;background:#fff6e5;padding:14px 18px;margin:18px 0}button{border:1px solid #86a9a3;background:white;color:#15524d;padding:9px 16px;border-radius:8px;font-weight:700;margin:4px;cursor:pointer}button[aria-pressed=true]{background:#145a54;color:white}.only-beacon .driver,.only-driver .beacon{display:none}code{font-size:.87em;overflow-wrap:anywhere}summary{cursor:pointer;color:#096961;font-weight:600}
@media print{body{background:white;font-size:12pt}main{padding:0}header{background:white;color:#183438}header p,header .k{color:#183438}section{border:none;padding:5px}figure,table,h2{break-inside:avoid}button{display:none}svg{min-width:0}.wrap,figure{overflow:visible}td,th{font-size:12px;padding:5px}}
</style><main>
<header><div class="k">Airtel · Downstairs router to first-floor PC · 17 December 2026 · IST</div>
<h1>Why the stair counter stayed at zero</h1>
<p>The Wi-Fi signal changed in the time window you gave. The detector never accepted a stair pattern. The strongest finding is a timing problem in its inputs. Ordinary packets keep arriving while the reported beacon measurement can be unchanged for almost the entire confirmation window.</p></header>
<section><div class="k">01 / Last reported walk</div><h2>There was a sharp dip around 02:15:43</h2>
<p>You estimated arrival around 02:15–02:16. I recovered 240 driver-average samples from the running PC. Their timestamps are approximate, reconstructed from the sample age and the PC clock. The first available reading is at 02:15:30. An earlier arrival could fall outside this record.</p><figure>"""
doc+=lineplot([('driver','#125fa1',[(t-xs[0][0],v) for t,v in xs])],-76,-54,120,range(0,121,20),['02:15:30','15:50','16:10','16:30','16:50','17:10','17:30'],[(11,15),(99,102)],[-75,-70,-65,-60,-55])
doc+="""
<figcaption>Driver average in dBm. Amber bands mark two signal dips. Higher on the chart means a stronger signal. Times are local.</figcaption></figure>
<p>The first ten seconds had a median of −63 dBm. The signal reached −72 dBm at 02:15:43, then settled around −58 dBm from 02:15:45 to 02:16:00. A second dip to −75 dBm around 02:17:10 was outside the time you gave. A threshold on dip strength alone could flag both.</p>
<aside><b>What zero tells us</b><br>The PC was on the expected link at the snapshot, with zero route events and no reported sensor error. The general room log registered a change at 02:15:41. No fourth guided recording exists. The live history preserved the driver series but omitted the corresponding beacon series and rejection decisions. Neither the cause of the dip nor the precise reason for the miss is recoverable.</aside></section>
<section><div class="k">02 / Freshness check</div><h2>Two input streams ran at different rates</h2>
<p>I read station statistics from the associated Realtek adapter (rtw88_8821cu, 5200 MHz, power saving on). Over 180 seconds from 02:19:56 to 02:22:56, I collected 1,874 polls. Of 1,526 changes the app would accept after the initial poll, <b>915 (60.0%)</b> had a new packet count and the same beacon count. In 611 the beacon count advanced. A jump of many beacons only gives the app one new average.</p><figure>"""
doc+=lineplot([('driver','#125fa1',[(r[0],r[2]) for r in c if r[0]<60]),('beacon','#008375',[(r[0],r[3]) for r in c if r[0]<60])],-69,-53,60,range(0,61,10),[str(i)+' s' for i in range(0,61,10)],[(a,min(b,60)) for a,b,*_ in gaps if a<60],[-68,-64,-60,-56])
doc+="""
<figcaption>First minute of the later check. Blue shows the driver average. Green shows the beacon average. Amber marks pauses longer than one second between reported beacon counter updates, clipped at the edges.</figcaption></figure>
<p>Eleven complete long pauses lasted 9.51–10.09 seconds each. Their median duration was 9.72 seconds and their starts were roughly 15 seconds apart. The staircase rule waits <b>9.63 seconds</b>, and checks recovery from 1 second after a dip until that wait ends. A pause can therefore cover its whole recovery measurement.</p>
<p>The app used either counter advancing to accept the full set of signal readings. During a pause it can reuse the same beacon average many times, making the baseline look stable, hiding a dip, or giving repeated credit for one apparent recovery. A stationary average by itself cannot tell us whether packets were received. Only the later check included the counters.</p>
<p>Linux documents <a href="https://docs.kernel.org/driver-api/80211/cfg80211.html">distinct station and beacon statistics</a>. Its <a href="https://docs.kernel.org/driver-api/80211/mac80211-advanced.html#beacon-filter-support">beacon filtering documentation</a> and the <a href="https://git.zx2c4.com/linux-rng/commit/drivers/net/wireless/realtek/rtw88/mac80211.c?id=cd96e22bc1da0a7ddbe0769f6e393022aa8be1f1">rtw88 driver change</a> describe firmware processing that can limit what reaches the host. This is one possible explanation. The measured pauses concern reporting to the application. They do not establish a router outage, the cause of the cycle or which readings were fresh during the walk.</p>
</section>
<section id="walk"><div class="k">03 / Three original walks</div><h2>What did the replay actually recognize?</h2>
<p>All three files match the archived originals byte for byte. Each starts with 15 seconds of standing still. The graphs start at the walk cue and end at the PC click. Amber marks the interval between the first successful candidate dip and the later decision in the current replay.</p>
<div id="views"><button data-view="" aria-pressed="true">Both averages</button><button data-view="only-beacon" aria-pressed="false">Beacon only</button><button data-view="only-driver" aria-pressed="false">Driver only</button></div><small>Green shows beacon average. Blue shows driver average. All plots share the same scale in dBm.</small>"""
summary=[]
for i,w in enumerate(walks,1):
 r=w['rows'];st,t,base,n,gain,frac,ch,score=run(r)[0]
 duration=w['end']-15
 summary.append([i,f'{duration:.2f} s',f'{st-15:.2f} s',f'{t-15:.2f} s',f'{w["end"]-t:.2f} s',n,ch,score])
 doc+=f'<h3>Walk {i} · {len(r)} rows including baseline</h3><figure>'+lineplot([(name,col,[(x[0]-15,x[j]) for x in r if x[0]>=15]) for name,col,j in [('driver','#125fa1',2),('beacon','#008375',3)]],-67,-56,33,range(0,31,5),[str(x)+' s' for x in range(0,31,5)],[(st-15,t-15)],[-66,-63,-60,-57])+f'<figcaption>Local reference {base:.0f} dBm · mean recovery {gain:+.2f} dB · {100*frac:.0f}% of recovery readings at least 1 dB above reference</figcaption></figure>'
doc+=table(['Walk','Cue to click','Dip','Replay hit','Before click','Recovery rows','Value changes','Points'],summary)
doc+="""
<small>Dip and replay hit are seconds after the cue. Points are internal rule scores, never probabilities. Before click includes time taken to press the button.</small>
<p><b>Walk 2 is the warning.</b> All 58 samples in its accepted recovery were −63 dBm. That is one step above the local reference. They earned 100 points even though the recorded average never changed in that interval. The old files cannot distinguish repeat readings from new observations at the same strength.</p>
<p>The original live counters gained zero events. Walk 1 used the generic driver monitor (4 at start and finish). Walks 2 and 3 used the older route template (0 at start and finish). The later dip rule matched all three offline, about 9–14 seconds before the clicks. Its feature choice used all three recordings. Recomputing timing and reference from the other two walks also matched each held-out file, but the feature choice still saw them. This is a development check, with no independent estimate of accuracy.</p>
<p>The full walks have weak agreement. For the 12 equal-duration bins, pairwise beacon correlations were 0.45, 0.21 and −0.14. Driver correlations were 0.24, −0.25 and 0.53. The new rule looks for a short local event and never checks for a second event at the PC. It cannot establish that a walk continued upstairs.</p>
<details><summary>Exact rule that produced these scores</summary><p>After eight seconds of uninterrupted input, use the preceding 1–8 seconds for a baseline with at least 28 rows. Its median beacon must be within 2 dB of −64 and standard deviation at most 0.5 dB. A candidate needs a beacon dip of at least 1 dB and a driver reading no higher than baseline +1 dB. A gap of 0.65 seconds resets this process. Recovery requires at least 35 rows, a mean gain of 0.75 dB or more, and at least 65% of rows at least 1 dB higher. A match starts a 28.88-second cooldown. The visible score stays zero during rejected and pending checks.</p></details></section>
<section><div class="k">04 / Attempts to break the rule</div><h2>Three good replays can disappear easily</h2><p>I replayed each complete file through the same decision code after changing one property at a time. These are artificial stress tests on three recordings.</p>"""
sets=[trials(w['rows']) for w in walks]
names={'original':'Original data','reverse':'Walking section reversed','half rate':'Every second row, even','half rate alt':'Every second row, odd','2 Hz':'Nearest sample every 0.5 s','driver +1':'Driver only +1 dB','driver +2':'Driver only +2 dB','driver +3':'Driver only +3 dB','offset -3':'All readings −3 dB','offset +3':'All readings +3 dB','gap 1s at 24s':'Omit 8.7–9.7 s after cue'}
doc+=table(['Replay input','Walk 1','Walk 2','Walk 3'],[[label]+[tag(run(v[key])) for v in sets] for key,label in names.items()])
doc+="""
<p>The driver check compares two different averages using a fixed 1 dB allowance. A modest offset can block every candidate. At 2 Hz, seven seconds produce about 14 observations, short of the required 28. The recovered driver trace alone cannot be replayed as a full trial. A reversed file is a software check only. We have no real descent recording.</p>
<h3>What if the next walk begins at another point in the update cycle?</h3>
<p>I imposed a second, artificial cycle on each original trace. It updates the beacon value for 5 seconds and holds it for 10. Trying 15 different one-second starting offsets left matches at only 5, 5 and 7 offsets respectively. This illustrates sensitivity to timing. The originals already contain flat stretches, so these fractions cannot predict a real success rate.</p>
<h3>Could the driver alone rescue the miss?</h3>
<p>I also checked for a driver dip below the prior median, followed by a higher median. Each median covers 1–6 seconds from the dip on its side, with at least eight samples. I grouped hits within 29 seconds and required the dip and recovery to occur during the walk for a guided hit.</p>"""
doc+=table(['Drop / rise','Guided walks hit','Latest 120 s events','Other 475 s events'],[[f'{d} / {g} dB',f'{x} of 3',y,z] for d,g,x,y,z in [alt(*a) for a in [(4,3),(3,1),(2,1),(1,1)]]])
doc+="""
<p>The strict rule singled out the 02:15:43 dip but missed every guided walk. Loosening it produced more events in unrelated recordings. I did not enable this alternative. The comparison includes two previous unlabelled segments and a fresh five-minute sample. These are not guaranteed empty-room recordings. The later three-minute counter check overlaps the five minutes and is excluded from the table.</p>
<p>The current rule produced zero matches across those three comparison segments. The slower 2 Hz segment cannot pass the sample minimum. In a separate replay of the counter check, 44 qualifying rows queued recovery checks. All 44 failed recovery. Adjacent rows may represent one fluctuation, so these are not 44 separate events. There is no defensible false-alarm rate yet.</p></section>
<section><div class="k">05 / Evidence from other systems</div><h2>What would make direction believable?</h2>
<h3>One Wi-Fi path can react in several places</h3>
<p><a href="https://arxiv.org/abs/0911.1972">Patwari and Wilson’s RF sensing model</a> relates signal variation to position relative to the transmitter and receiver. Changes near either end or along reflected paths can affect the same reading. In this home, movement near the PC, the router and the stairs must be tested separately. A stronger disturbance alone cannot establish which location caused it.</p>
<h3>Staircase results use different measurements</h3>
<p><a href="https://www.mdpi.com/1424-8220/18/7/2177">A staircase versus flat-floor experiment</a> used an Intel 5300 exposing 30 Wi-Fi subcarriers, eight volunteers, and controlled motions between endpoints about five metres apart. It classified activities including walking, sitting, running and falling. It did not validate arrival direction between this house’s floors. The current Linux reader has three summaries of received power on one link. They do not supply that channel state information (CSI).</p>
<h3>Spatial order is stronger evidence than one dip</h3>
<p><a href="https://www.mdpi.com/1424-8220/26/24/7879">Multi-link zone traversal research</a> ordered events from three receivers monitoring separate zones on a common clock. A practical experiment here would use two distinct short sensing paths, one across the bottom landing and another across the top. First lower, then upper suggests ascent. The reverse suggests descent. A single hit, overlap or a long gap stays unknown. Two receivers hearing the same area may still be ambiguous. A mobile display by itself adds no sensing path.</p>
<h3>Two projects worth borrowing from</h3>
<p><a href="https://github.com/keyuraghao/wifisense">WiFiSense</a> separates ordinary single-link motion from multi-link spatial sensing and recommends testing whole sessions separately. That is why the 1,098 rows count as three walks. <a href="https://github.com/espressif/esp-csi">Espressif’s ESP-CSI</a> provides router-based CSI capture and local motion calibration with compatible hardware. That is an alternative sensor project. Check <a href="https://docs.espressif.com/projects/esp-techpedia/en/latest/esp-friends/get-started/board-selection.html">board and band support</a> before a trial, as many boards are 2.4 GHz only and the inspected connection was 5 GHz. No hardware purchase is needed for the next diagnostic.</p></section>
<section><div class="k">06 / Next decision</div><h2>Make the next miss explainable</h2>
<p>The <a href="http://127.0.0.1:8765/details">PC details page</a> now shows whether the beacon counter is advancing. Refresh once. After any future attempt, press <b>Save recent walk</b> at the PC within five minutes. It saves the available history in a new local file, including the three signal values, counter readings, candidate checks, reset gaps, recovery results and match count. The trace stays in memory until saved, ages out after five minutes, and resets on restart. Saved files remain unlabelled. The phone stays read-only.</p>
<ol><li><b>Check the input before another training session.</b> Compare counter update gaps under the same conditions. A controlled power-save comparison could test a possible cause. No Wi-Fi settings changed in this study. A better detector should require coverage from fresh observations, report insufficient evidence during gaps and avoid treating a large counter jump as dozens of independent values.</li>
<li><b>Test a alternative against the same records.</b> Estimate the normal driver-to-beacon difference per session, compare each channel to its own baseline, and evaluate elapsed time with fresh samples. Keep the current rule as a benchmark. Avoid training an expressive model on overlapping snippets of three walks.</li>
<li><b>Separate ascent from ordinary room movement.</b> For a first pilot, interleave five ascents, five descents, five upstairs-only walks and five downstairs-only walks across at least two sessions. Vary the wait before walking instead of synchronizing everything to a 15-second countdown. Include a quiet period with ordinary Wi-Fi traffic. Mark times at the endpoints. Leave the phone alone on the stairs.</li>
<li><b>Score a later session without retuning.</b> Report one hit per true ascent, missed ascents, false alerts during descents or room movement, unrelated alerts per hour, timing relative to the marked arrival, and time without usable readings. Retain ambiguous runs in the results. If single-link signals still overlap, test separately placed sensors before any more threshold changes.</li></ol>
<aside><b>Bottom line</b><br>The present system can flag a familiar radio pattern. It has not demonstrated that someone is coming upstairs. Better logging is live, the decision rule is unchanged, and no new walk was started.</aside>
<small>Local analysis · 17 December 2026 · No raw recordings were uploaded. Charts are embedded. Source links require internet. The PC link works on the computer hosting the app.</small>
</section></main>
<script>for(const b of document.querySelectorAll('button'))b.onclick=()=>{document.getElementById('walk').className=b.dataset.view;for(const a of document.querySelectorAll('button'))a.setAttribute('aria-pressed',a===b?'true':'false')}</script></html>""".replace('Test a alternative','Test an alternative')
(out/'Staircase-investigation.html').write_text(doc)
buf=io.StringIO();writer=csv.writer(buf)
writer.writerow(['approx_IST_2026-12-17','driver_average_dBm','motion_score','rx_advanced'])
a=read(root/'first.json')
for (t,v),h in zip(xs,a['state']['history']):writer.writerow([clock(t),v,h['motion'],h.get('rx_advanced')])
(out/'Staircase-partial-driver.csv').write_text(buf.getvalue())
