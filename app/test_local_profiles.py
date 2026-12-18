import json
import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from local_profiles import references


class ProfileSelection(unittest.TestCase):
    def test_uses_one_link_and_complete_walks(self):
        with TemporaryDirectory() as folder:
            base = Path(folder)
            rows = [[i/10,-60,-60+math.sin(i/30),-62+math.cos(i/20)] for i in range(421)]
            for n,key in enumerate(['A','B','A','A','A','B','C']):
                data = dict(link=key,reason='Arrived',baseline=10,end=42,rows=rows)
                (base / f'stairs-{n}.json').write_text(json.dumps(data))
            (base/'stairs-9.json').write_text('invalid')
            (base/'stairs-8.json').write_text(json.dumps(dict(data,reason='Window closed')))
            self.assertEqual(references(base,'A'),['2','3','4'])
            self.assertEqual(references(base,'B'),['1','5'])
            self.assertEqual(references(base,'C'),[])
            self.assertEqual(references(base),['1','5'])
