"""Five-minute, RAM-only trace of actual route inputs and decisions."""
from collections import deque

class StairTrace:
    def __init__(self):
        self.rows=deque(maxlen=4000)
        self.breaks=deque(maxlen=4000)
        self.last_counter=None
        self.last_update=None
        self.interrupted=False

    def trim(self,t):
        for series in (self.rows,self.breaks):
            while series and t-series[0][0]>300:
                series.popleft()

    def pause(self,t,reason):
        self.trim(t)
        if not self.interrupted:
            self.breaks.append((t,reason))
        self.interrupted=True
        self.last_counter=self.last_update=None

    def record(self,t,values,counts,model):
        self.trim(t)
        if self.rows and t-self.rows[-1][0]>=.65:
            self.pause(t,'Input gap ≥ 650 ms')
        self.interrupted=False
        rx,beacons=counts
        if beacons is None or self.last_counter is None or beacons<self.last_counter:
            self.last_update=None
        elif beacons>self.last_counter:
            self.last_update=t
        self.last_counter=beacons
        self.rows.append((t,*values,rx,beacons,model.gate,len(model.dips),
                          model.decisions,model.count,model.matched))

    def status(self,t):
        self.trim(t)
        return dict(seconds=int(self.rows[-1][0]-self.rows[0][0]) if self.rows else 0,
                    available=bool(self.rows),paused=not self.rows or self.interrupted or t-self.rows[-1][0]>=.65,
                    beacon_age=None if self.last_update is None else round(t-self.last_update,1))

    def export(self,t,wall,model):
        self.trim(t)
        if not self.rows:
            raise ValueError('No recent stair readings.')
        start=self.rows[0][0]
        return dict(schema='stairs-diagnostic-v1',label='unlabelled',link=model.link,
                    start_unix=wall-(t-start),saved_unix=wall,
                    reference_dbm=model.reference,recovery_s=model.recovery,cooldown_s=model.duration,
                    columns=['elapsed_s','instant_dbm','driver_dbm','beacon_dbm','rx_packets',
                             'beacon_rx','dip_check','pending','recovery_checks','total_matches','matched'],
                    recovery_columns=['dip_seconds_ago','baseline_dbm','samples','gain_db','fraction','decision'],
                    rows=[[at-start,*values] for at,*values in self.rows],
                    gaps=[[at-start,reason] for at,reason in self.breaks if at>=start])
