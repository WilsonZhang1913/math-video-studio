import json, unittest
from pathlib import Path
from math_video.core.canvas import Canvas
from math_video.topics.overflow_race.topic import OverflowRace, LIMIT, digits

ROOT=Path(__file__).resolve().parent.parent

class OverflowTests(unittest.TestCase):
    def test_exact_operations_crossings_and_all_layers(self):
        cfg=json.loads((ROOT/'configs/overflow-race.json').read_text())
        topic=OverflowRace().prepare(cfg)
        self.assertEqual(len(topic.rows),21)
        self.assertTrue(all(len(row)==8 for row in topic.rows))
        self.assertEqual(topic.rows[1][0],4)
        self.assertEqual(topic.rows[2][0],14)
        self.assertEqual(topic.rows[3][0],2744)
        self.assertEqual(topic.rows[4][0],5488)
        self.assertEqual(topic.timeline.duration,44)
        for i,n in topic.crossings.items():
            self.assertLessEqual(topic.rows[n-1][i],LIMIT)
            self.assertGreater(topic.rows[n][i],LIMIT)
        self.assertEqual(len(topic.crossings),8)
        earliest=min(topic.crossings.values())
        self.assertEqual(topic.winners,[i for i,n in topic.crossings.items() if n==earliest])
        for n in [0,1,10,20]: topic.draw(Canvas(1280,720),n,topic.timeline.time_at(n))

    def test_digit_boundaries(self):
        for exponent in [1,10,308,1000]:
            self.assertEqual(digits(10**exponent-1),exponent)
            self.assertEqual(digits(10**exponent),exponent+1)

if __name__=='__main__': unittest.main()
