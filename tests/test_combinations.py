import json,math,unittest
from pathlib import Path
from math_video.topics.combinations.math_model import Turn, solve_layer, small_formula, power10_exponential_crossing, integer_root, FIRST_FOUR
from math_video.topics.combinations.topic import Combinations
from math_video.core.canvas import Canvas

ROOT=Path(__file__).resolve().parent.parent

class CombinationTests(unittest.TestCase):
    def setUp(self): self.cfg=json.loads((ROOT/'configs/combinations.json').read_text())

    def test_requested_score_and_same_turn_tiebreak(self):
        t=Combinations().prepare(self.cfg)
        self.assertEqual(t.scores,[0,0,1,0,0,1,0,8])
        self.assertEqual([s['winner'] for s in t.solutions],[5,2]+[7]*8)
        self.assertEqual(t.solutions[0]['winning_turn'],Turn(1))
        self.assertEqual(t.solutions[1]['winning_turn'],Turn(2))
        for s in t.solutions[2:]:
            self.assertEqual(s['turns'][6],Turn(4))
            self.assertEqual(s['turns'][7],Turn(4))
        self.assertEqual(len(t.events),80)
        self.assertEqual(t.duration,785)
        self.assertEqual(t.solutions[0]['schedule'][-1][1],Turn(3))

    def test_every_moderate_crossing_is_strict_and_minimal(self):
        for layer in self.cfg['layers'][:8]:
            solution=solve_layer(layer)
            if layer['kind']=='integer':target=int(layer['value'])
            elif layer['kind']=='power2':target=2**layer['exponent']
            else:target=math.factorial(layer['n'])
            for index,turn in enumerate(solution['turns'][:6]):
                n=turn.small()
                # Avoid constructing gigantic exponentials for huge irrelevant turns.
                if index<=2:
                    before=small_formula(index,n-1);after=small_formula(index,n)
                else:
                    before=(2,3,4)[index-3]**(n-1);after=(2,3,4)[index-3]**n
                self.assertLessEqual(before,target)
                self.assertGreater(after,target)

    def test_symbolic_turns_and_certified_exponential_crossings(self):
        for exponent in [10,20,100,1000]:
            for base in [2,3,4]:
                n=power10_exponential_crossing(exponent,base)
                self.assertLessEqual(base**(n-1),10**exponent)
                self.assertGreater(base**n,10**exponent)
        for layer in self.cfg['layers'][8:]:
            exponent=int(layer['exponent']);s=solve_layer(layer)
            self.assertEqual(s['turns'][0],Turn(1,exponent,1))
            self.assertEqual(s['turns'][1],Turn(5,exponent-1,1))
            self.assertEqual(s['turns'][2],Turn(1,exponent//10,1))
            self.assertTrue(s['turns'][2]<s['turns'][1]<s['turns'][0])

    def test_every_shown_turn_has_commentary_and_no_spoilers_in_opening(self):
        t=Combinations().prepare(self.cfg)
        cues=[cue for cue in t.speeches if cue['kind']=='turn']
        self.assertEqual(len(cues),sum(len(sol['schedule']) for sol in t.solutions))
        for i,sol in enumerate(t.solutions):
            own=[cue for cue in cues if cue['layer']==i]
            self.assertEqual(len(own),len(sol['schedule']))
            for cue,(local,turn) in zip(own,sol['schedule']):
                self.assertEqual(cue['start'],sol['start']+local)
                self.assertEqual(cue['turn'],turn.json())
                self.assertTrue(cue['text'])
        opening=t.speeches[0]['text'].lower()
        self.assertNotIn('devourer',opening)
        self.assertNotIn('wins',opening)
        self.assertEqual(len(t.events),80)

    def test_podium_ties_and_educational_scene_order(self):
        t=Combinations().prepare(self.cfg)
        self.assertEqual(t.solutions[0]['places'][5],1)
        self.assertEqual(t.solutions[0]['places'][4],2)
        self.assertEqual(t.solutions[0]['places'][7],2)
        self.assertEqual(t.solutions[0]['places'][2],3)
        for sol in t.solutions[2:]:
            self.assertEqual([sol['places'][i] for i in [7,6,5]],[1,2,3])
        self.assertEqual(len([b for b in t.breaks if b['kind']=='transition']),9)
        googol=next(b for b in t.breaks if b['kind']=='googol')
        layer=t.solutions[6]
        self.assertEqual(googol['start'],layer['start']+layer['duration'])
        self.assertTrue(t.ack_start<t.intro)
        self.assertTrue(t.comparison_start>=t.race_end+t.outro)
        self.assertEqual(len([s for s in t.speeches if s['kind']=='formula']),8)

    def test_first_four_terms(self):
        self.assertEqual(FIRST_FOUR[0],['1','2','3','4'])
        self.assertEqual(FIRST_FOUR[1],['2','4','6','8'])
        self.assertEqual(FIRST_FOUR[2],['1','1,024','59,049','1,048,576'])
        self.assertEqual(FIRST_FOUR[3],['2','4','8','16'])
        self.assertEqual(FIRST_FOUR[4],['3','9','27','81'])
        self.assertEqual(FIRST_FOUR[5],['4','16','64','256'])
        self.assertEqual(FIRST_FOUR[6],['1','4','7,625,597,484,987','2^(2^513)'])
        self.assertEqual(FIRST_FOUR[7],['3','7','61','2^^7 - 3'])

    def test_small_ackermann_and_tetration(self):
        self.assertEqual([small_formula(7,n) for n in [1,2,3]],[3,7,61])
        self.assertEqual(small_formula(6,3),3**27)
        self.assertEqual(integer_root(1024,10),2)
        self.assertEqual(integer_root(1023,10),1)

    def test_scene_boundaries_and_all_crossings_before_next_layer(self):
        t=Combinations().prepare(self.cfg)
        for index,sol in enumerate(t.solutions):
            self.assertLess(max(time for time,n in sol['schedule']),sol['duration'])
            self.assertGreaterEqual(sol['schedule'][-1][1],max(sol['turns']))
        for seconds in [0,15,16,40,63.9,65,75.9,76,82,87,97.8,240,520,530]:
            c=Canvas(1280,720);t.draw(c,seconds,seconds)
        json.dumps(t.report)

if __name__=='__main__':unittest.main()
