import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache

@lru_cache(maxsize=256)
def font(size, bold=False):
    paths = (['/System/Library/Fonts/Supplemental/Comic Sans MS Bold.ttf','/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if bold else ['/System/Library/Fonts/Supplemental/Comic Sans MS.ttf','/System/Library/Fonts/Supplemental/Chalkboard.ttc'])
    for p in paths + ['/System/Library/Fonts/Supplemental/Arial.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if Path(p).exists(): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

class Canvas:
    def __init__(self, width, height):
        self.width, self.height = width, height
        self.image = Image.new('RGB', (width, height), '#0b1020')
        self.draw = ImageDraw.Draw(self.image)
        self.fonts = {k: font(self.s(v)) for k,v in [('title',38),('large',32),('body',20),('small',16)]}

    def s(self, pixels):
        return round(pixels*self.width/1280)

    def header(self, title, subtitle):
        self.draw.text((self.s(45),self.s(25)),title,font=self.fonts['title'],fill='#f2f5ff')
        self.draw.text((self.s(45),self.s(78)),subtitle,font=self.fonts['body'],fill='#9caec9')

    def footer(self, text):
        self.draw.text((self.s(45),self.height-self.s(37)),text,font=self.fonts['body'],fill='#d4deee')

    def turn_badge(self, label, age=1.0, status=''):
        """Large, restrained turn display. Scale pulses 4% and long labels fit."""
        d,s=self.draw,self.s
        d.rounded_rectangle((s(35),s(108),s(1245),s(197)),radius=s(12),fill='#16314e',outline='#459bdb',width=max(1,s(2)))
        d.rounded_rectangle((s(35),s(108),s(43),s(197)),radius=s(4),fill='#7dd3fc')
        d.text((s(55),s(120)),'TURN',font=font(s(18),True),fill='#95cfff')
        d.text((s(55),s(150)),'n =',font=font(s(24),True),fill='#95cfff')
        pulse=1+.04*math.exp(-max(0,age)/.12)
        size=round(s(58)*pulse)
        limit=s(1030)
        while size>s(20) and d.textlength(label,font=font(size,True))>limit:
            size-=1
        face=font(size,True)
        d.text((s(160),s(142)),label,anchor='lm',font=face,fill='#f5fbff')
        if status:d.text((s(160),s(174)),status,font=self.fonts['small'],fill='#9fbed9')

    def cartoon_ball(self,x,y,r,color,formula,happy=False):
        """Reusable cartoon ball with a soft black rim and readable printed formula."""
        from PIL import ImageColor
        d=self.draw
        rgb=ImageColor.getrgb(color)
        light=tuple(round(v+(255-v)*.4) for v in rgb)
        # Subtle dark shadow and a thin soft-black outline.
        d.ellipse((x-r*.85,y+r*.66,x+r*.92,y+r*1.04),fill='#080d17')
        d.ellipse((x-r-1,y-r-1,x+r+1,y+r+1),fill='#263142')
        d.ellipse((x-r,y-r,x+r,y+r),fill=color,outline='#12151b',width=max(1,round(r*.075)))
        d.ellipse((x-r*.57,y-r*.76,x-r*.12,y-r*.48),fill=light)
        eye=max(1,r*.13)
        for offset in [-.25,.25]:
            ex,ey=x+r*offset,y-r*.44
            d.ellipse((ex-eye,ey-eye*1.2,ex+eye,ey+eye*1.2),fill='#f8fcff')
            pupil=max(1,eye*.5)
            d.ellipse((ex-pupil,ey-pupil,ex+pupil,ey+pupil),fill='#10131a')
        size=max(8,round(r*.57))
        while size>6 and d.textlength(formula,font=font(size,True))>r*1.72:size-=1
        d.text((x,y+r*.07),formula,anchor='mm',font=font(size,True),fill='#11151e')
        d.arc((x-r*.24,y+r*.3,x+r*.24,y+r*(.74 if happy else .65)),0,180,fill='#171b22',width=max(1,round(r*.06)))

    def place_box(self, bounds, place, seconds):
        """Gentle 0.8 Hz medal-color pulse, rather than rapid strobing."""
        from PIL import ImageColor
        colors={1:'#ffd45c',2:'#d6e0ec',3:'#ce925f'}
        color=colors[place]
        rgb=ImageColor.getrgb(color)
        pulse=.65+.35*(.5+.5*math.sin(2*math.pi*.8*seconds))
        outline=tuple(round(v*pulse) for v in rgb)
        self.draw.rounded_rectangle(bounds,radius=self.s(8),fill=tuple(round(v*.14) for v in rgb),outline=outline,width=max(1,self.s(2+round(pulse))))
