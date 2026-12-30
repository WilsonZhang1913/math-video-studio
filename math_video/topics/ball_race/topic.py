from ...core.timeline import Timeline
from .simulation import simulate, logheight

class BallRace:
    def prepare(self, config):
        return PreparedBallRace(config)

class PreparedBallRace:
    def __init__(self, cfg):
        if not cfg.get('balls'):
            raise ValueError('A race needs at least one ball')
        self.cfg = cfg
        self.rows, self.events = simulate(cfg)
        self.timeline = Timeline.counts(cfg['max_n'], cfg['seconds_per_count'], cfg['checkpoints'], cfg['checkpoint_hold'])
        for event in self.events:
            event['time'] = self.timeline.time_at(event['n'])
        self.maxlog = max(logheight(v) for r in self.rows for v in r['values'])+1
        self.report = {'events': self.events, 'final': [
            {'label': b['label'], 'value': str(self.rows[-1]['values'][i]), 'active': i in self.rows[-1]['active']}
            for i,b in enumerate(cfg['balls'])]}

    def draw(self, canvas, progress, seconds):
        cfg, rows, events = self.cfg, self.rows, self.events
        width, height, s = canvas.width, canvas.height, canvas.s
        d, fonts, maxlog = canvas.draw, canvas.fonts, self.maxlog
        count, time = progress, seconds
        n = min(int(count),cfg['max_n']); nxt = min(n+1,cfg['max_n']); mix=count-n
        top, bottom = s(145), height-s(105)
        left, right = s(150), width-s(45)
        def ypos(v):
            return bottom+s(24) if v == 0 else bottom-logheight(v)/maxlog*(bottom-top)
        canvas.header(cfg['title'], f"{len(cfg['balls'])} formulas. One shared counter. Exact arithmetic.")
        d.text((width-s(240),s(42)),f'n = {count:05.2f}',font=fonts['large'],fill='#7dd3fc')
        for exponent in cfg['milestones']:
            y=bottom-exponent/maxlog*(bottom-top)
            d.line((left-s(20),y,right,y),fill='#26334b',width=max(1,s(1)))
            name={0:'one',3:'thousand',6:'million',9:'billion',12:'trillion',15:'quadrillion',18:'quintillion',21:'sextillion',24:'septillion'}.get(exponent,f'10^{exponent}')
            d.text((s(20),y-s(8)),name,font=fonts['small'],fill='#899ab7')
        d.line((left-s(20),bottom+s(24),right,bottom+s(24)),fill='#42516c')
        for i,b in enumerate(cfg['balls']):
            x=left+(right-left)*(i+.5)/len(cfg['balls'])
            y0=ypos(rows[n]['values'][i]); y1=ypos(rows[nxt]['values'][i]); y=y0+(y1-y0)*mix
            alive=i in rows[n]['active']
            color=b['color'] if alive else '#374151'
            radius=s(19)
            d.ellipse((x-radius-s(6),y-radius-s(6),x+radius+s(6),y+radius+s(6)),fill='#15233a')
            d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=color)
            d.ellipse((x-s(8),y-s(10),x-s(1),y-s(3)),fill='#ecf4ff' if alive else '#647084')
            d.text((x,y+s(28)),b['label'],anchor='mt',font=fonts['body'],fill=color)
            d.text((x,bottom+s(36)),b['label'],anchor='mt',font=fonts['small'],fill=color)
        recent=[e for e in events if e['kind']=='elimination' and 0<=time-e['time']<cfg['checkpoint_hold']]
        if recent:
            e=recent[-1]; names=', '.join(cfg['balls'][i]['label'] for i in e['balls'])
            caption=f"CHECKPOINT n={e['n']}  |  Eliminated: {names}"
        elif n == cfg['max_n']:
            leader=max(rows[-1]['active'],key=lambda i:rows[-1]['values'][i])
            caption='WINNER: '+cfg['balls'][leader]['label']
        else: caption='LOGARITHMIC SCALE  /  Lowest formula leaves at each checkpoint'
        canvas.footer(caption)
