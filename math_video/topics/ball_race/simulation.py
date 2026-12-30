import math
from fractions import Fraction

def value(ball, n):
    kind, base = ball['kind'], Fraction(str(ball['base']))
    if kind == 'power': return Fraction(n) ** int(base)
    if kind == 'exponential': return base ** n
    if kind == 'factorial': return Fraction(math.factorial(n))
    if kind == 'linear': return base * n
    raise ValueError(f'Unknown formula kind: {kind}')

def simulate(cfg):
    active = set(range(len(cfg['balls'])))
    rows, events = [], []
    previous = [Fraction(0)] * len(cfg['balls'])
    for n in range(cfg['max_n'] + 1):
        values = [value(b, n) for b in cfg['balls']]
        for i in sorted(active):
            for exponent in cfg['milestones']:
                if previous[i] < 10 ** exponent <= values[i]:
                    events.append(dict(kind='milestone', n=n, ball=i, exponent=exponent))
        if n in cfg['checkpoints'] and len(active) > 1:
            low = min(values[i] for i in active)
            losers = [i for i in sorted(active) if values[i] == low]
            # All last-place ties leave together, unless everyone is tied.
            if len(losers) < len(active):
                active.difference_update(losers)
                events.append(dict(kind='elimination', n=n, balls=losers))
        rows.append(dict(n=n, values=values, active=sorted(active)))
        previous = values
    return rows, events

def logheight(v):
    return max(0, math.log10(v.numerator) - math.log10(v.denominator)) if v > 0 else 0

