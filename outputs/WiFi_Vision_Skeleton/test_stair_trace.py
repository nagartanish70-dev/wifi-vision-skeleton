import unittest
from types import SimpleNamespace
from unittest.mock import patch
from chair_lab import Reader
from stair_trace import StairTrace
from route_match import StairPattern

class StairDiagnostics(unittest.TestCase):
    def setUp(self):
        self.trace=StairTrace()
        self.m=SimpleNamespace(link='demo',gate='no beacon dip',dips=[],decisions=[],count=0,
                               matched=False,reference=-64,recovery=9,duration=30)

    def add(self,t,count):
        self.trace.record(t,[-66,-63,-64],(int(t*10),count),self.m)

    def test_packet_counter_cannot_refresh_beacon_age(self):
        for i in range(20):
            self.add(i/10,10+min(1,i))
        self.assertEqual(self.trace.status(1.9)['beacon_age'],1.8)
        self.add(2,15)
        self.assertEqual(self.trace.status(2)['beacon_age'],0)
        self.add(2.1,1)
        self.assertIsNone(self.trace.status(2.1)['beacon_age'])

    def test_expire_and_gap(self):
        self.add(0,3)
        self.add(.1,4)
        self.add(2,9)
        self.assertIsNone(self.trace.status(2)['beacon_age'])
        result=self.trace.export(2,1002,self.m)
        self.assertEqual(result['start_unix'],1000)
        self.assertEqual(result['label'],'unlabelled')
        self.assertEqual(len(result['gaps']),1)
        self.assertEqual(len(result['columns']),len(result['rows'][0]))
        self.assertTrue(self.trace.status(3)['paused'])
        self.assertFalse(self.trace.status(303)['available'])
        with self.assertRaises(ValueError):self.trace.export(303,1303,self.m)

    def test_rejection_and_match_reason(self):
        samples=[[i/10,-62,-62+3*int(i>300),-64+2*int(190<=i<270)] for i in range(401)]
        record=dict(link='test',baseline=10,end=40,reason='Arrived',rows=samples)
        for recover,label in ((0,'weak recovery'),(9,'match')):
            m=StairPattern([record,record])
            trace=StairTrace()
            for i in range(230):
                b=-66 if i==100 else -62 if 101<=i<101+10*recover else -64
                v=[-62,-63,b]
                m.observe(i/10,v)
                trace.record(i/10,v,(i,i),m)
            result=trace.export(23,2000,m)
            self.assertEqual(result['rows'][100][6],'dip queued')
            self.assertEqual([item[-1] for row in result['rows'] for item in row[8]],[label])
            self.assertEqual(m.count,int(label=='match'))

    @patch('chair_lab.command')
    def test_named_counters_and_duplicate_suppression(self,cmd):
        reader=Reader.__new__(Reader)
        reader.previous=None
        reader.radio=SimpleNamespace(selected='local')
        reader.station='example'
        cmd.return_value='Station example\n beacon rx: 10\n rx packets: 1\n signal: -64 dBm\n signal avg: -60 dBm\n beacon signal avg: -66 dBm\n'
        self.assertEqual(reader.sample(),[-64,-60,-66])
        self.assertEqual(reader.counters,(1,10))
        self.assertIsNone(reader.sample())
        cmd.return_value=cmd.return_value.replace('packets: 1','packets: 2')
        self.assertIsNotNone(reader.sample())
        self.assertEqual(reader.counters,(2,10))
