"""Symbolic crossings for the ten configured targets, without iterating huge turns.

Exact integers for small targets; symbolic turns for 10**E with enormous E.
Certified Decimal log intervals locate exponential crossings. Ackermann is the
standard nonnegative-integer A(m,n); tetration is right-associated, height n.
No recursive expansion of A(4,4) or astronomical integers is performed.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext, ROUND_FLOOR, ROUND_CEILING
from functools import total_ordering
import math

NAMES=['The Counter','The Doubler','The Jumper','Exponential Doubler','The Tripler','The Warper','The Tower','The Devourer']
FORMULAS=['n','2n','n^10','2^n','3^n','4^n','n^^n','A(n,n)']
COLORS=['#f87171','#fb923c','#facc15','#a3e635','#2dd4bf','#38bdf8','#a78bfa','#f472b6']

@total_ordering
@dataclass(frozen=True,eq=False)
class Turn:
    coefficient: int
    exponent: int = 0
    offset: int = 0

    def small(self):
        return self.coefficient*10**self.exponent+self.offset if self.exponent<=500 else None

    def key(self):
        value=self.small()
        if value is not None: return (len(str(value)),value,0,0)
        return (self.exponent+len(str(self.coefficient)),self.coefficient,self.exponent,self.offset)

    def compare(self,other):
        a,b=self.small(),other.small()
        if a is not None and b is not None: return (a>b)-(a<b)
        da=self.exponent+len(str(self.coefficient)); db=other.exponent+len(str(other.coefficient))
        if da!=db: return (da>db)-(da<db)
        # Same decimal length: exponent differences are bounded by coefficient lengths.
        common=min(self.exponent,other.exponent)
        av=self.coefficient*10**(self.exponent-common)
        bv=other.coefficient*10**(other.exponent-common)
        if av!=bv: return (av>bv)-(av<bv)
        return (self.offset>other.offset)-(self.offset<other.offset)

    def __eq__(self,other): return isinstance(other,Turn) and self.compare(other)==0
    def __lt__(self,other): return self.compare(other)<0
    __hash__=None

    def label(self):
        value=self.small()
        if value is not None and value<10**9: return f'{value:,}'
        if self.exponent:
            lead='' if self.coefficient==1 else f'{self.coefficient}*'
            return f'{lead}10^({self.exponent:,})'+(f'+{self.offset}' if self.offset else '')
        text=str(value)
        return f'{text[0]}.{text[1:5]}e{len(text)-1} (approx)'

    def log10(self):
        value=self.small()
        return math.log10(value) if value else float(self.exponent)+math.log10(self.coefficient)

    def json(self): return {'coefficient':str(self.coefficient),'power_of_ten':str(self.exponent),'offset':self.offset,'display':self.label()}


def integer_root(value, power):
    low,high=0,1 << ((value.bit_length()+power-1)//power)
    while low+1<high:
        middle=(low+high)//2
        if middle**power<=value: low=middle
        else: high=middle
    return low


def exponential_crossing(value,base):
    low,high=0,value.bit_length()+1
    while low+1<high:
        middle=(low+high)//2
        if base**middle<=value: low=middle
        else: high=middle
    return high


def power10_exponential_crossing(exponent,base):
    # Decimal.ln is correctly rounded. Adjacent representable numbers enclose it.
    with localcontext() as ctx:
        ctx.prec=110
        a=Decimal(10).ln(); b=Decimal(base).ln()
        al,au=a.next_minus(),a.next_plus(); bl,bu=b.next_minus(),b.next_plus()
        ctx.rounding=ROUND_FLOOR
        lower=Decimal(exponent)*al/bu
        ctx.rounding=ROUND_CEILING
        upper=Decimal(exponent)*au/bl
        lo=int(lower.to_integral_value(rounding=ROUND_FLOOR))
        hi=int(upper.to_integral_value(rounding=ROUND_FLOOR))
        if lo!=hi: raise ArithmeticError('Insufficient precision to certify crossing')
        return lo+1


def small_formula(index,n):
    if index==0:return n
    if index==1:return 2*n
    if index==2:return n**10
    if index in (3,4,5):return (2,3,4)[index-3]**n
    if index==6:
        if n>3: raise ValueError('Use symbolic tower bound at n>=4')
        result=1
        for _ in range(n):result=n**result
        return result
    if index==7:
        if n>3: raise ValueError('Use symbolic Ackermann bound at n>=4')
        return [1,3,7,61][n]
    raise ValueError('Unknown formula')


def target_details(layer):
    if layer['kind']=='power10':
        exponent=int(layer['exponent'])
        return None,exponent,float(exponent)
    if layer['kind']=='power2': value=2**layer['exponent']
    elif layer['kind']=='factorial':value=math.factorial(layer['n'])
    elif layer['kind']=='integer':value=int(layer['value'])
    else:raise ValueError('Unknown target kind')
    return value,None,math.log10(value)


def solve_layer(layer):
    value,exponent,logtarget=target_details(layer)
    if value is not None:
        turns=[Turn(value+1),Turn(value//2+1),Turn(integer_root(value,10)+1)]
        turns += [Turn(exponential_crossing(value,b)) for b in (2,3,4)]
    else:
        if exponent%10:raise ValueError('Symbolic tenth root requires exponent divisible by 10')
        turns=[Turn(1,exponent,1),Turn(5,exponent-1,1),Turn(1,exponent//10,1)]
        turns += [Turn(power10_exponential_crossing(exponent,b)) for b in (2,3,4)]
    # All configured targets < 4^^4 < A(4,4). Check the target range explicitly.
    if logtarget>=1e100:raise ValueError('Target outside proven symbolic bound')
    for index in (6,7):
        crossing=4
        if value is not None:
            for n in (1,2,3):
                if small_formula(index,n)>value:
                    crossing=n;break
        turns.append(Turn(crossing))
    earliest=min(turns)
    candidates=[i for i,t in enumerate(turns) if t==earliest]
    n=earliest.small()
    if n is None or n>4:raise ValueError('Winning turn outside supported symbolic comparison')
    if n==4 and 7 in candidates:
        # A(4,4)=2^^7-3 > 2^(2^65536); 4^^4=2^(2^513).
        winner=7
    else:
        results={i:small_formula(i,n) for i in candidates}
        highest=max(results.values())
        tied=[i for i,v in results.items() if v==highest]
        if len(tied)!=1:raise ValueError('Exact equal-result tie: choose a scoring policy')
        winner=tied[0]
    return {'turns':turns,'winner':winner,'winning_turn':earliest,'logtarget':logtarget}


FIRST_FOUR = [
    [f'{small_formula(i,n):,}' for n in (1,2,3,4)] if i<6 else
    (['1','4','7,625,597,484,987','2^(2^513)'] if i==6 else ['3','7','61','2^^7 - 3'])
    for i in range(8)
]


def finish_places(solution):
    """Dense podium places: earlier crossing, then larger value; exact ties share."""
    from functools import cmp_to_key
    def compare(i,j):
        if i==j:return 0
        a,b=solution['turns'][i],solution['turns'][j]
        if a!=b:return -1 if a<b else 1
        n=a.small()
        if n==4:
            if i==7 or j==7:return -1 if i==7 else 1
            if i==6 or j==6:return -1 if i==6 else 1
        if n is None or n>1000:
            raise ValueError('New target needs an exact same-turn result comparator')
        x,y=small_formula(i,n),small_formula(j,n)
        return (y>x)-(y<x)
    order=sorted(range(8),key=cmp_to_key(compare))
    places={};place=0;previous=None
    for racer in order:
        if previous is None or compare(previous,racer)!=0:place+=1
        places[racer]=place;previous=racer
    return places
