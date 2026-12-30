"""Second topic: geometry, with no race formulas or elimination logic."""
import math
from ...core.timeline import Timeline

class Pythagoras:
    def prepare(self, config):
        return PreparedPythagoras(config)

class PreparedPythagoras:
    def __init__(self, cfg):
        self.cfg = cfg
        if min(cfg['a'], cfg['b_start'], cfg['b_end']) <= 0:
            raise ValueError('Triangle legs must be positive')
        duration = float(cfg['duration'])
        if duration <= 1:
            raise ValueError('Geometry duration must exceed one second')
        self.timeline = Timeline(((0.0,0.0),(duration-1,1.0),(duration,1.0)))
        self.events = []
        self.report = {'a':cfg['a'], 'b':cfg['b_end'], 'c':math.hypot(cfg['a'],cfg['b_end'])}

    def draw(self, canvas, progress, seconds):
        cfg, d, s = self.cfg, canvas.draw, canvas.s
        a = cfg['a']; b = cfg['b_start']+(cfg['b_end']-cfg['b_start'])*progress
        c = math.hypot(a,b)
        canvas.header(cfg['title'], 'Change a leg. Watch the hypotenuse respond.')
        unit = min(s(650)/max(cfg['b_start'],cfg['b_end']),s(330)/a)
        x,y = s(180),s(535)
        d.line([(x,y-a*unit),(x,y),(x+b*unit,y),(x,y-a*unit)],fill='#38bdf8',width=max(1,s(5)))
        d.line([(x,y-s(20)),(x+s(20),y-s(20)),(x+s(20),y)],fill='#9caec9',width=max(1,s(2)))
        d.text((x-s(95),y-a*unit/2),f'a = {a:g}',font=canvas.fonts['body'],fill='#facc15')
        d.text((x+b*unit/2,y+s(20)),f'b = {b:.2f}',font=canvas.fonts['body'],fill='#2dd4bf')
        d.text((x+b*unit/2,y-a*unit/2-s(35)),f'c = {c:.2f}',font=canvas.fonts['body'],fill='#f472b6')
        d.text((s(850),s(240)),'a^2 + b^2 = c^2',font=canvas.fonts['large'],fill='#f2f5ff')
        d.text((s(850),s(300)),f'{a*a:.2f} + {b*b:.2f}',font=canvas.fonts['body'],fill='#9caec9')
        d.text((s(850),s(340)),f'= {c*c:.2f}',font=canvas.fonts['body'],fill='#9caec9')
        canvas.footer('PYTHAGOREAN THEOREM  /  Applies to right triangles')
