import unittest
from chair_lab import plan,describe,evaluate


class LabTests(unittest.TestCase):
    def test_sequence(self):
        for i in range(20):
            labels=plan()
            self.assertEqual(labels[:6],[0,1]*3)
            self.assertEqual(sum(labels[6:]),3)
            self.assertEqual(sorted(a for a,b in zip(labels[5:],labels[6:]) if a==b),[0,1])

    def test_missing_samples(self):
        self.assertIsNone(describe([]))
        self.assertIsNone(describe([[i*.1,-45,-45,-45] for i in range(40) if not 7<i<21]))

    def test_holdout_blind_to_instruction_and_baseline(self):
        labels=plan()
        blocks=[[[j*.1]+[-50+label*8]*3+['Uncertain'] for j in range(80)] for label in labels]
        answers=evaluate(blocks,labels)
        self.assertTrue(all(r['target']==r['prediction'] for r in answers))
        for i in range(6,12):
            labels[i]=1-labels[i]
            blocks[i][-1][4]='Standing'
        other=evaluate(blocks,labels)
        self.assertTrue(all(r['target']!=r['prediction'] for r in other))

    def test_indistinguishable_signal(self):
        block=[[i*.1,-48,-48,-48,'Sitting'] for i in range(80)]
        self.assertTrue(all(r['prediction']=='Uncertain' for r in evaluate([block]*12,plan())))

    def test_live_monitor_disallows_flat_or_stale_samples(self):
        from chair_lab import PatternMonitor
        labels=plan()
        blocks=[[[j*.1]+[-50+label*8]*3 for j in range(80)] for label in labels]
        monitor=PatternMonitor(dict(blocks=blocks,labels=labels,link='test'))
        for i in range(40):
            monitor.feed(i*.1,[-50]*3)
        self.assertEqual(monitor.guess(4),('Uncertain','flat'))
        for i in range(40,80):
            monitor.feed(i*.1,[-42+i%2]*3)
        self.assertEqual(monitor.guess(8),('Standing','pattern'))
        self.assertEqual(monitor.guess(9),('Uncertain','waiting'))

    def test_empty_filter(self):
        from chair_lab import PatternMonitor
        labels=plan()
        blocks=[[[j*.1]+[-56+label*8]*3 for j in range(80)] for label in labels]
        training=dict(blocks=blocks,labels=labels,link='test')
        empty=dict(blocks=[[[j*.1]+[-40]*3 for j in range(40)]]*12,link='test')
        with self.assertRaises(ValueError):
            PatternMonitor(training,dict(empty,link='other'))
        monitor=PatternMonitor(training,empty)
        def sample(start,end,level):
            for i in range(start,end):
                monitor.feed(i*.1,[level+i%2]*3)
            return monitor.guess(end*.1)
        self.assertEqual(sample(0,40,-48),('Standing','pattern'))
        self.assertEqual(sample(40,53,-40),('Uncertain','empty'))
        self.assertEqual(sample(53,90,-40),('Uncertain','empty'))
        self.assertEqual(sample(90,135,-70),('Uncertain','unfamiliar'))
        self.assertEqual(sample(135,180,-56),('Sitting','pattern'))

    def test_return_needs_fresh_evidence(self):
        from chair_lab import PatternMonitor
        labels=plan()
        blocks=[[[j*.1]+[-56+label*8]*3 for j in range(80)] for label in labels]
        empty=dict(blocks=[[[j*.1]+[-40]*3 for j in range(40)]]*12,link='test')
        monitor=PatternMonitor(dict(blocks=blocks,labels=labels,link='test'),empty)
        for i in range(40):
            monitor.feed(i*.1,[-40]*3)
        for i in range(40,65):
            monitor.feed(i*.1,[-56+i%2]*3)
        self.assertEqual(monitor.guess(6.5),('Uncertain','returning'))
        for i in range(65,80):
            monitor.feed(i*.1,[-56+i%2]*3)
        self.assertEqual(monitor.guess(8),('Sitting','pattern'))
        monitor.feed(8,[-40]*3)
        self.assertEqual(monitor.guess(8.1),('Sitting','pattern'))
        for i in range(81,91):
            monitor.feed(i*.1,[-48]*3)
        self.assertEqual(monitor.guess(9.1),('Uncertain','changing'))

    def test_display_clears_before_scored_snapshot(self):
        from chair_lab import PatternMonitor
        from chair import Chair,key_for
        from radio import Sample
        labels=plan()
        blocks=[[[j*.1]+[-56+label*8]*3 for j in range(80)] for label in labels]
        monitor=PatternMonitor(dict(blocks=blocks,labels=labels,link=key_for('desk')))
        c=Chair(dict(link=monitor.link,samples=[[i*.5]+[-56+(i//18%2)*8]*3 for i in range(144)]))
        for i in range(40):
            monitor.feed(i*.1,[-56+i%2]*3)
        c.feed(Sample([-56],-56,'dBm','desk','',2),3.91,monitor.guess(3.91))
        for i in range(40,44):
            monitor.feed(i*.1,[-48]*3)
        self.assertEqual(c.state(4.31)['posture'],'Sitting')
        live=c.display_state(4.31,monitor)
        self.assertEqual(live['pattern'],'changing')
        self.assertEqual(live['pattern_age_ms'],10)
        self.assertEqual(c.display_state(5,monitor)['pattern'],'waiting')
        self.assertEqual(len(c.snapshots),1)

    def test_same_level_different_patterns(self):
        from chair_lab import PatternMonitor,nearest_pose
        def record(count,length):
            labels=[0,1]*(count//2)
            blocks=[[[i*.1,-56+(1 if i%2 else -1)*(1+4*l),-56,-56,'Standing']
                     for i in range(length*10)] for l in labels]
            return dict(link='desk',labels=labels,blocks=blocks)
        base=record(12,8)
        pairs=record(8,9)
        monitor=PatternMonitor(base)
        with self.assertRaises(ValueError):
            monitor.add_pairs(base,dict(pairs,link='other'))
        with self.assertRaises(ValueError):
            monitor.add_pairs(base,dict(pairs,blocks=pairs['blocks'][:-1]))
        self.assertFalse(monitor.examples)
        monitor.add_pairs(base,pairs)
        for i,label in enumerate(('Sitting','Standing')):
            monitor.rows.clear()
            for row in pairs['blocks'][i]:
                monitor.feed(row[0],row[1:4])
            self.assertEqual(monitor.guess(9),(label,'pairs'))
        x=monitor.examples[0][1]
        self.assertEqual(nearest_pose([(0,x),(1,x)],x),'Uncertain')
        self.assertEqual(monitor.guess(10),('Uncertain','waiting'))
