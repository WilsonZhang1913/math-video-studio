from dataclasses import dataclass
import math
import numpy as np

@dataclass(frozen=True)
class Timeline:
    knots: tuple[tuple[float, float], ...]

    def __post_init__(self):
        if len(self.knots) < 2 or self.knots[0][0] != 0:
            raise ValueError('Timeline must start at zero and contain at least two knots')
        if any(not math.isfinite(t) or not math.isfinite(p) for t,p in self.knots):
            raise ValueError('Timeline knots must be finite')
        if any(b[0] <= a[0] or b[1] < a[1] for a,b in zip(self.knots,self.knots[1:])):
            raise ValueError('Time must increase and progress must not decrease')

    @property
    def duration(self):
        return self.knots[-1][0]

    def progress_at(self, seconds):
        return float(np.interp(seconds, [k[0] for k in self.knots], [k[1] for k in self.knots]))

    def time_at(self, progress):
        for time, position in self.knots:
            if position == progress:
                return time
        raise ValueError(f'No knot for progress {progress}')

    @classmethod
    def counts(cls, maximum, seconds_per_count, checkpoints=(), hold=0, end_hold=2):
        if maximum < 1 or seconds_per_count <= 0 or hold < 0 or end_hold <= 0:
            raise ValueError('Invalid count timeline settings')
        knots = [(0.0, 0.0)]
        time = 0.0
        for count in range(1, maximum+1):
            time += seconds_per_count
            knots.append((time, float(count)))
            if count in checkpoints and hold:
                time += hold
                knots.append((time, float(count)))
        knots.append((time+end_hold, float(maximum)))
        return cls(tuple(knots))
