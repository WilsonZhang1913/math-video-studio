"""Speech and scene timing derived from the same exact crossing schedule."""
from .math_model import Turn

OPENING='How many ways can you shuffle a deck? Now imagine numbers much bigger. Eight math balls face ten growing challenges. Pick a favorite, and watch what happens!'
INTRO=[
'The Counter counts up by one.',
'The Doubler gives twice the turn number.',
'The Jumper multiplies ten copies of the turn number.',
'This Doubler doubles its answer each turn.',
'The Tripler triples its answer each turn.',
'The Warper makes its answer four times larger each turn.',
'The Tower stacks powers. Four means a tower of four fours.',
'The Devourer starts small, then makes a giant leap.'
]
RULES='Beat the target to earn a point. Same turn? The bigger answer wins. Let everyone finish. Then start again.'
TARGETS=[
'A bit can be zero or one. Our first target is two.',
'Line up five people. There are one hundred twenty possible orders.',
'A hundred two-choice questions make two to the hundredth answer lists.',
'Each bit has two choices. This target counts one hundred twenty-eight bits.',
'Pick cards in order. Fifty-two choices, then fifty-one, all the way down.',
'This is the simplified key example: all strings of two hundred fifty-six bits.',
'A googol is one followed by a hundred zeros. Count up to that number.',
'A seven-by-seven cube has a huge number of different legal patterns.',
'DNA uses four letters. This model counts strings, not viable people.',
'Imagine rearranging body atoms. This is an example count with simplifying assumptions.'
]


def turns_for(solution):
    turns=[]
    for turn in [Turn(1)]+solution['turns']:
        if not any(turn==other for other in turns):turns.append(turn)
    return sorted(turns)


def turn_text(layer_index, turn, new_passed, variant=0):
    n=turn.small()
    if layer_index==0:
        return {1:"Turn one! Three balls pass. Warper's four is biggest.",
                2:'Turn two. Four more balls cross together!',
                3:'Turn three. Counter crosses. Everybody is through!'}[n]
    if layer_index==1:
        return {1:'Turn one. All eight balls are below the target.',
                2:'Turn two! Jumper shoots past and earns a point.',
                3:'Turn three. Tower flies over; the point is taken.',
                4:'Turn four. Warper and Devourer cross together.',
                5:'Turn five. Tripler follows them across.',
                7:'We jump ahead. The exponential Doubler crosses.',
                61:'Another jump! Doubler passes. Only Counter remains.',
                121:'Counter finally crosses! Time for the next target.'}[n]
    options=[
      ['Turn one. Everyone starts small against this bigger target.',
       "Turn four! Two cross. Devourer's larger answer wins.",
       'Next shown turn: Warper is over the line.',
       'Another jump! Tripler passes. The others keep moving.',
       'Now the exponential Doubler passes. Three balls still race.',
       'Jumper clears the line! Only two balls remain.',
       'Doubler crosses next. Counter is still on the track.',
       'At last, Counter passes! All eight are through.'],
      ['Turn one. The balls are far from this target.',
       'Turn four! Tower and Devourer pass. Devourer is bigger.',
       'We skip empty turns. Now Warper crosses!',
       'Tripler makes it across on this next turn.',
       'The exponential Doubler passes. Watch the three still racing.',
       'Jumper is through! Two balls are still coming.',
       'Doubler passes. Only Counter has yet to cross.',
       'Counter is through! Everybody can start the next challenge.']
    ]
    # All eight configured large layers have the same crossing order.
    if n==1:return options[variant%2][0]
    if n==4:return options[variant%2][1]
    lookup={5:2,4:3,3:4,2:5,1:6,0:7}
    if len(new_passed)!=1:raise ValueError('Unexpected crossing group')
    return options[variant%2][lookup[new_passed[0]]]
