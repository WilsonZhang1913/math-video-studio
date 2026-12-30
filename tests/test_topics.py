import json
from pathlib import Path
import unittest
from fractions import Fraction
from math_video.core.timeline import Timeline
from math_video.core.canvas import Canvas
from math_video.core.export import VideoSettings
from math_video.topics.ball_race.topic import BallRace
from math_video.topics.ball_race.simulation import value
from math_video.topics.pythagoras.topic import Pythagoras

ROOT = Path(__file__).resolve().parent.parent


class TopicTests(unittest.TestCase):
    def test_original_race_outcomes(self):
        cfg=json.loads((ROOT/'race.json').read_text())
        topic=BallRace().prepare(cfg)
        self.assertEqual(value(cfg['balls'][3],2),Fraction(9,4))
        self.assertEqual([e['balls'] for e in topic.events if e['kind']=='elimination'],[[3],[0],[1]])
        self.assertEqual(max(topic.rows[-1]['active'],key=lambda i:topic.rows[-1]['values'][i]),7)
        self.assertAlmostEqual(topic.timeline.duration,22.7)
        for progress in (0,8,24):
            topic.draw(Canvas(640,360),progress,topic.timeline.time_at(progress))

    def test_last_place_ties_and_all_tied(self):
        cfg={'max_n':2,'seconds_per_count':1,'checkpoint_hold':1,'checkpoints':[1,2],'milestones':[],
             'balls':[{'kind':'linear','base':1,'label':'a'},{'kind':'linear','base':1,'label':'b'},{'kind':'power','base':2,'label':'c'}]}
        topic=BallRace().prepare(cfg)
        self.assertEqual(topic.rows[1]['active'],[0,1,2])
        self.assertEqual(topic.rows[2]['active'],[2])

    def test_holds_preserve_progress(self):
        timeline=Timeline.counts(3,1,[2],2)
        self.assertEqual(timeline.time_at(2),2)
        self.assertEqual(timeline.progress_at(3),2)
        self.assertEqual(timeline.progress_at(4.5),2.5)

    def test_geometry_is_independent(self):
        cfg=json.loads((ROOT/'configs/pythagoras.json').read_text())
        topic=Pythagoras().prepare(cfg)
        self.assertEqual(topic.report['c'],5)
        self.assertEqual(topic.events,[])
        for progress in (0,.5,1):
            topic.draw(Canvas(640,360),progress,progress*8)

    def test_invalid_settings(self):
        with self.assertRaises(ValueError): VideoSettings(fps=0)
        with self.assertRaises(ValueError): Timeline.counts(3,0)
        with self.assertRaises(ValueError): Timeline(((0,0),(0,1)))


if __name__=='__main__': unittest.main()
