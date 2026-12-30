"""Register a topic here; core modules never import topic implementations."""
from .ball_race.topic import BallRace
from .pythagoras.topic import Pythagoras

from .overflow_race.topic import OverflowRace

from .combinations.topic import Combinations

TOPICS = {'ball-race':BallRace, 'pythagoras':Pythagoras, 'overflow-race':OverflowRace, 'combinations':Combinations}
