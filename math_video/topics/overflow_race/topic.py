"""Exact integer compositions; logarithms are used only for visualization."""
import math
import sys
from ...core.timeline import Timeline

LIMIT = int(sys.float_info.max)


def apply(value, operation):
    kind, amount = operation
    if kind == 'add': return value + amount
    if kind == 'multiply': return value * amount
    if kind == 'power': return value ** amount
    raise ValueError(f'Unknown operation: {kind}')


def digits(value):
    guess = int(math.log10(value)) + 1
    if value < 10 ** (guess-1): return guess-1
    if value >= 10 ** guess: return guess+1
    return guess


def label(operation):
    kind, amount = operation
    return {'add':'+', 'multiply':'x', 'power':'^'}[kind]+str(amount)


class OverflowRace:
    def prepare(self, cfg): return PreparedOverflowRace(cfg)


class PreparedOverflowRace:
    def __init__(self, cfg):
        if cfg['layers'] != 20 or len(cfg['racers']) != 8:
            raise ValueError('This episode uses exactly 20 layers and 8 racers')
        if cfg['initial'] < 1 or cfg['seconds_per_layer'] <= 0 or cfg['intro'] <= 0 or cfg['outro'] <= 0:
            raise ValueError('Values and durations must be positive')
        for racer in cfg['racers']:
            ops=racer['operations']
            if len(ops)!=4 or any(k not in ('add','multiply','power') or type(a)!=int or a<1 for k,a in ops):
                raise ValueError('Each racer needs four positive integer operations')
            if math.prod(a for k,a in ops if k=='power') > 6:
                raise ValueError('Power product per cycle must be at most six for this demo')
        self.cfg=cfg
        knots=[(0.,0.),(float(cfg['intro']),0.)]
        for n in range(1,cfg['layers']+1):
            knots.append((cfg['intro']+n*cfg['seconds_per_layer'],float(n)))
        knots.append((knots[-1][0]+cfg['outro'],float(cfg['layers'])))
        self.timeline=Timeline(tuple(knots))
        self.rows=[[cfg['initial']]*8]
        self.crossings={}
        self.events=[]
        for n in range(1,cfg['layers']+1):
            row=[]
            for i,racer in enumerate(cfg['racers']):
                value=apply(self.rows[-1][i],racer['operations'][(n-1)%4])
                row.append(value)
                if value > LIMIT and i not in self.crossings:
                    self.crossings[i]=n
                    self.events.append({'kind':'overflow','ball':i,'layer':n,'time':self.timeline.time_at(n)})
            self.rows.append(row)
        earliest=min(self.crossings.values(),default=None)
        self.winners=[i for i,n in self.crossings.items() if n==earliest]
        self.report={'overflow_definition':'Exact integer > maximum finite IEEE-754 float64; math continues using Python integers.',
          'limit':str(LIMIT),'events':self.events,'winners':[cfg['racers'][i]['name'] for i in self.winners],
          'layers':[{'layer':n,'racers':[{'name':r['name'],'digits':digits(v),'log10':math.log10(v),'overflowed':v>LIMIT} for r,v in zip(cfg['racers'],row)]} for n,row in enumerate(self.rows)]}

    def draw(self, canvas, progress, seconds):
        cfg,d,s,fonts=self.cfg,canvas.draw,canvas.s,canvas.fonts
        canvas.header(cfg['title'],'Start at 2. Repeat each four-operation cycle for 20 layers.')
        n=min(int(progress),20); nxt=min(n+1,20); mix=progress-n
        step=(nxt-1)%4 if nxt else 0
        limitlog=math.log10(LIMIT)
        x0,x1=s(425),s(1035)
        for layer in range(1,21):
            x=s(48)+(layer-1)*s(53)
            d.rounded_rectangle((x,s(118),x+s(42),s(145)),radius=s(6),fill='#2563eb' if layer<=n else '#1c2941')
            d.text((x+s(21),s(122)),str(layer),anchor='mt',font=fonts['small'],fill='#e4ecff')
        d.text((s(1150),s(119)),f'{n}/20',font=fonts['body'],fill='#7dd3fc')
        d.line((x1,s(164),x1,s(535)),fill='#f87171',width=max(1,s(2)))
        d.text((x1,s(155)),'FLOAT64 LIMIT',anchor='mb',font=fonts['small'],fill='#f87171')
        for i,racer in enumerate(cfg['racers']):
            y=s(185+i*46)
            color=racer['color']
            d.rounded_rectangle((s(35),y-s(15),s(1245),y+s(23)),radius=s(8),fill='#111c30')
            d.text((s(48),y-s(8)),racer['name'],font=fonts['body'],fill=color)
            for j,operation in enumerate(racer['operations']):
                x=s(92+j*77)
                if j==step and seconds>=cfg['intro'] and n<20:
                    d.rounded_rectangle((x-s(5),y-s(10),x+s(64),y+s(17)),radius=s(4),fill='#304460')
                d.text((x,y-s(7)),label(operation),font=fonts['body'],fill=color)
            d.line((x0,y,x1,y),fill='#33425c',width=max(1,s(3)))
            l0,l1=math.log10(self.rows[n][i]),math.log10(self.rows[nxt][i])
            log=l0+(l1-l0)*mix
            x=x0+(x1-x0)*min(log/limitlog,1)
            d.ellipse((x-s(10),y-s(10),x+s(10),y+s(10)),fill=color)
            reached=self.crossings.get(i)
            caption=f'PASS @ {reached}' if reached is not None and n>=reached else f'{digits(self.rows[n][i]):,} digits'
            d.text((s(1070),y-s(8)),caption,font=fonts['small'],fill=color)
        if seconds<cfg['intro']:
            heading='ONE LAYER = ONE OPERATION'
            body='Each lane wraps its previous result. Colored blocks show the operation being applied.'
        elif n==20:
            heading='FIRST TO OVERFLOW: '+', '.join(cfg['racers'][i]['name'] for i in self.winners)
            body='First crossing is checked after each whole layer. The integers keep growing beyond float64.'
        elif n<5:
            heading='SQUARE AND CUBE'
            body='^2 means x times x. ^3 means x times x times x. Powers compound with every cycle.'
        elif n<10:
            heading='ORDER CHANGES THE RESULT'
            body='Adding before a power changes its base; multiplying afterward scales the result.'
        elif n<15:
            heading='OVERFLOW IS A COMPUTER LIMIT'
            body='The finish line is about 1.8 x 10^308. Crossing it does not make the number infinite.'
        else:
            heading='EXACT RESULTS, LOGARITHMIC MOTION'
            body='Python integers decide crossings. Logarithms fit the growing values onto the track.'
        d.rounded_rectangle((s(35),s(568),s(1245),s(650)),radius=s(12),fill='#1a2942')
        d.text((s(55),s(580)),heading,font=fonts['body'],fill='#f2f5ff')
        d.text((s(55),s(615)),body,font=fonts['small'],fill='#a8bbd7')
        canvas.footer('LOG10 TRACK  /  Balls stop at the limit; calculations continue  /  First crossing wins')
