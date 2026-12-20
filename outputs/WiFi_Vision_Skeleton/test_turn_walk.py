import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from stair_trace import StairTrace
from walk_session import WalkSession
from turn_walk import interval


class TurnWalkTests(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)
        self.refs=[dict(link='demo',baseline=10,end=40,reason='Arrived',
                        rows=[[i/10,-62,-62+3*int(i>300),-64+2*int(190<=i<270)] for i in range(401)])]*2
        self.w=w=WalkSession(self.path,self.refs)
        self.m=w.compare.shadow
        self.trace=StairTrace()
        for i in range(501):
            self.trace.record(100+i/10,[-62,-61,-64+4*int(181<=i<225 and i%2)],(i,i),self.m)
        w.start(100,0,w.id,'turns')

    def test_complete_and_restore(self):
        w=self.w
        self.assertEqual(w.state(114)['phase'],'still')
        self.assertEqual(w.state(115)['turn_times'],[])
        for i,t in enumerate([118,122,124],2):w.mark_turn(t,w.id,i)
        self.assertEqual(w.state(127)['turn_times'],[3,7,9])
        w.compare.rise=12.1
        w.compare.passage_hits=[16.8]
        with patch('walk_session.save_new',side_effect=OSError):
            with self.assertRaises(ValueError):w.finish(135,self.trace,self.m,w.id,arrival='router')
        w.finish(137,self.trace,self.m,w.id)
        r=w.state(138)['turn_report']
        self.assertEqual(r['marks'],[0,3,7,9,20])
        self.assertEqual(r['points'],[1,2,3,4,5,6])
        self.assertEqual(r['point_times'],[0,3,7,9,14.5,20])
        self.assertEqual(r['estimated_points'],[5])
        self.assertEqual([leg['seconds'] for leg in r['sections']],[3,4,2,5.5,5.5])
        self.assertTrue(r['arrived'])
        self.assertEqual((r['rise'],r['burst']),(12.1,16.8))
        self.assertEqual(r['baseline']['rate'],0)
        self.assertEqual(r['legs'][1]['rate'],100)
        self.assertEqual([leg['seconds'] for leg in r['legs']],[3,4,2,11])
        self.assertEqual(len(list(self.path.glob('turn-walk-*.json'))),1)
        self.assertFalse(list(self.path.glob('guided-*')))
        self.assertEqual(w.compare.total,0)
        restored=WalkSession(self.path,self.refs)
        self.assertEqual(restored.state(150)['turn_report'],r)
        self.assertEqual(restored.compare.total,0)
        restored.start(160,0,restored.id,'down')
        with self.assertRaises(ValueError):restored.mark_turn(180,restored.id,2)
        self.assertNotIn('turn_times',restored.state(180))

    def test_out_of_order_skip_and_unmarked(self):
        w=self.w
        for t,key,n in [(110,w.id,2),(115.2,w.id,2),(116,w.id,3),(117,'old',2),(118,w.id,2.0)]:
            with self.assertRaises(ValueError):w.mark_turn(t,key,n)
        w.mark_turn(118,w.id,2)
        with self.assertRaises(ValueError):w.mark_turn(119,w.id,2)
        with self.assertRaises(ValueError):w.mark_turn(118.1,w.id,3)
        w.mark_turn(121,w.id,3,True)
        w.mark_turn(124,w.id,4)
        with self.assertRaises(ValueError):w.mark_turn(127,w.id,5)
        with self.assertRaises(ValueError):w.finish(135,self.trace,self.m,w.id,arrival='pc')
        w.finish(136,self.trace,self.m,w.id,arrival='router')
        r=w.turn_report
        self.assertEqual(r['marks'],[0,3,None,9,21])
        self.assertEqual(r['legs'][1:3],[None,None])
        self.assertEqual(r['legs'][3]['seconds'],12)

    def test_no_midpoint_without_both_ends(self):
        w=self.w
        for n,t in [(2,118),(3,122),(4,124)]:
            w.mark_turn(t,w.id,n)
        w.finish(130,self.trace,self.m,w.id)
        self.assertEqual(w.turn_report['point_times'],[0,3,7,9,None,None])
        self.assertEqual(w.turn_report['estimated_points'],[])
        w.start(131,0,w.id,'turns-up')
        w.mark_turn(147,w.id,4,True)
        w.mark_turn(148,w.id,3)
        w.finish(150,self.trace,self.m,w.id,arrival='door')
        self.assertEqual(w.turn_report['point_times'],[0,None,None,2,None,4])
        self.assertEqual(w.turn_report['sections'][:2],[None,None])
        self.assertEqual(w.turn_report['estimated_points'],[])

    def test_stair_halves_use_independent_readings(self):
        w=self.w
        w.finish(102,self.trace,self.m,w.id)
        w.start(103,0,w.id,'turns-up')
        self.trace.breaks.append((126,'gap'))
        w.mark_turn(128,w.id,4)
        w.finish(130,self.trace,self.m,w.id)
        lower,upper=w.turn_report['sections'][:2]
        self.assertGreater(lower['rate'],80)
        self.assertIsNone(upper['rate'])
        self.assertIsNone(w.turn_report['legs'][0]['rate'])

    def test_early_end_and_gaps(self):
        w=self.w
        self.trace.breaks.append((117,'gap'))
        w.mark_turn(118,w.id,2)
        w.finish(122,self.trace,self.m,w.id)
        self.assertFalse(w.turn_report['arrived'])
        self.assertIsNone(w.turn_report['legs'][0]['rate'])
        self.assertIsNone(w.turn_report['marks'][-1])
        w.start(123,0,w.id,'turns')
        w.finish(126,self.trace,self.m,w.id)
        self.assertFalse(w.turn_report['arrived'])
        self.assertEqual(w.turn_report['legs'],[None]*4)
        w.start(130,0,w.id,'turns')
        w.finish(330,self.trace,self.m,w.id)
        self.assertFalse(w.turn_report['arrived'])

    def test_router_to_door_turns(self):
        w=self.w
        w.finish(102,self.trace,self.m,w.id)
        w.start(103,0,w.id,'turns-up')
        self.assertEqual(w.state(119)['direction'],'up')
        with self.assertRaises(ValueError):w.mark_turn(119,w.id,2)
        for turn,t in [(4,128),(3,132),(2,137)]:
            w.mark_turn(t,w.id,turn)
        with self.assertRaises(ValueError):w.mark_turn(139,w.id,1)
        with self.assertRaises(ValueError):w.finish(144,self.trace,self.m,w.id,arrival='router')
        w.finish(144,self.trace,self.m,w.id,arrival='door')
        r=w.turn_report
        self.assertTrue(r['arrived'])
        self.assertEqual(r['direction'],'up')
        self.assertEqual(r['marks'],[0,10,14,19,26])
        self.assertEqual(r['points'],[6,5,4,3,2,1])
        self.assertEqual(r['point_times'],[0,5,10,14,19,26])
        self.assertEqual([leg['seconds'] for leg in r['sections']],[5,5,4,5,7])
        self.assertEqual(r['sections'][1]['rate'],0)
        self.assertGreater(r['sections'][0]['rate'],80)
        self.assertEqual([leg['seconds'] for leg in r['legs']],[10,4,5,7])
        self.assertEqual(WalkSession(self.path,self.refs).turn_report,r)

    def test_compare_completed_directions_and_restore(self):
        w=self.w
        for n,t in [(2,118),(3,122),(4,124)]:
            w.mark_turn(t,w.id,n)
        w.compare.passage_hits=[16.8]
        w.finish(135,self.trace,self.m,w.id,arrival='router')
        first=w.state(136)['turn_comparison']
        self.assertEqual(set(first),{'down'})
        self.assertEqual(first['down']['live'],16.8)
        self.assertEqual(first['down']['replay'],12.0)
        self.assertEqual(first['down']['rates'][1],100)
        w.start(136,0,w.id,'turns-up')
        w.mark_turn(154,w.id,4)
        w.mark_turn(158,w.id,3)
        w.mark_turn(160,w.id,2,True)
        trace=StairTrace()
        for i in range(310):
            trace.record(136+i/10,[-62,-61,-64+4*int(151<=i<165 and i%2)],(i,i),self.m)
        w.finish(165,trace,self.m,w.id,arrival='door')
        pair=w.state(166)['turn_comparison']
        self.assertEqual(set(pair),{'down','up'})
        self.assertEqual(pair['up']['rates'][:2],[None,None])
        self.assertEqual(pair['up']['rates'][-1],100)
        self.assertEqual(pair['down'],first['down'])
        w.start(167,0,w.id,'turns')
        w.finish(168,trace,self.m,w.id)
        self.assertEqual(w.state(169)['turn_comparison'],pair)
        restored=WalkSession(self.path,self.refs)
        self.assertFalse(restored.turn_report['arrived'])
        self.assertEqual(restored.state(169)['turn_comparison'],pair)
        other=WalkSession(self.path,[dict(r,link='different') for r in self.refs])
        self.assertNotIn('turn_comparison',other.state(169))
