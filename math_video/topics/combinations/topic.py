"""Ten target layers with a shared symbolic turn clock and persistent scores."""
import math
from ...core.timeline import Timeline
from .math_model import solve_layer, NAMES, FORMULAS, COLORS, Turn, small_formula, FIRST_FOUR, finish_places
from ...core.canvas import font
from .storyboard import OPENING, INTRO, RULES, TARGETS, turns_for, turn_text
from .enrichment import ANNOUNCEMENTS, ACKERMANN, GOOGOL, GRAHAM, TRANSITION

GROWTH=[
 'Count up by one.',
 'Take twice the turn number.',
 'Multiply ten copies of n.',
 'Double the answer each turn.',
 'Triple the answer each turn.',
 'Multiply the answer by four each turn.',
 'Stack powers: n copies of n, read from the top down.',
 'Starts at 3, 7, 61, then makes an enormous jump.'
]


class Combinations:
    def prepare(self,config): return PreparedCombinations(config)


class PreparedCombinations:
    def __init__(self,cfg):
        self.opening=cfg.get('opening_seconds',0)
        self.formula_intro=cfg.get('formula_intro_seconds',6)
        self.rules_duration=cfg.get('rules_seconds',12)
        self.formula_ranges=[]
        clock=self.opening
        for duration,text in ANNOUNCEMENTS:
            self.formula_ranges.append((clock,duration));clock+=duration
        self.ack_start=clock
        clock+=sum(d for d,t in ACKERMANN)
        self.intro=clock+self.rules_duration
        self.transition_seconds=cfg.get('transition_seconds',6)
        self.breaks=[]
        self.target_seconds=cfg.get('target_seconds',6)
        self.turn_seconds=cfg.get('turn_seconds',5)
        self.layer_hold=cfg.get('layer_hold_seconds',1)
        self.outro=cfg['outro_seconds']
        if len(cfg['layers'])!=10 or min(self.formula_intro,self.rules_duration,self.turn_seconds,self.target_seconds,self.outro)<=0:
            raise ValueError('Ten layers and positive scene durations are required')
        self.cfg=cfg
        self.solutions=[];self.events=[];scores=[0]*8
        self.speeches=[]
        def speech(start,duration,text,kind,**extra):
            self.speeches.append(dict(start=start,duration=duration,text=text,kind=kind,**extra))
        if self.opening:speech(0,self.opening,OPENING,'opening',unvoiced=True)
        for i,(duration,text) in enumerate(ANNOUNCEMENTS):speech(self.formula_ranges[i][0],duration,text,'formula',formula=i)
        clock=self.ack_start
        for duration,text in ACKERMANN:
            speech(clock,duration,text,'ackermann');clock+=duration
        speech(clock,self.rules_duration,RULES,'rules')
        start=self.intro
        for index,layer in enumerate(cfg['layers']):
            solved=solve_layer(layer)
            turns=turns_for(solved)
            schedule=[(self.target_seconds+i*self.turn_seconds,turn) for i,turn in enumerate(turns)]
            solved.update(schedule=schedule,start=start,duration=self.target_seconds+len(turns)*self.turn_seconds+self.layer_hold)
            solved['places']=finish_places(solved)
            solved['scores_before']=scores.copy()
            solved['award_time']=next(t for t,n in schedule if n==solved['winning_turn'])
            scores[solved['winner']]+=1;solved['scores_after']=scores.copy()
            speech(start,self.target_seconds,TARGETS[index],'target',layer=index)
            previous=None;solved['commentary']=[]
            for local,turn in schedule:
                new=[i for i,crossing in enumerate(solved['turns']) if crossing==turn]
                text=turn_text(index,turn,new,index%2)
                speech(start+local,self.turn_seconds,text,'turn',layer=index,turn=turn.json())
                solved['commentary'].append(text)
                for racer in new:self.events.append(dict(kind='crossing',layer=index+1,racer=racer,time=start+local))
                previous=turn
            self.solutions.append(solved)
            start+=solved['duration']
            if index==6:
                for duration,text in GOOGOL:
                    self.breaks.append(dict(start=start,duration=duration,kind='googol',layer=index))
                    speech(start,duration,text,'googol');start+=duration
            if index<9:
                self.breaks.append(dict(start=start,duration=self.transition_seconds,kind='transition',layer=index))
                speech(start,self.transition_seconds,TRANSITION[1],'transition',layer=index);start+=self.transition_seconds
        self.race_end=start
        speech(start,self.outro,'Devourer wins eight rounds. Warper and Jumper win one each. What surprised you most?','outro')
        self.scores=scores
        self.comparison_start=self.race_end+self.outro
        clock=self.comparison_start
        for duration,text in GRAHAM:
            speech(clock,duration,text,'graham');clock+=duration
        self.duration=clock
        self.timeline=Timeline(((0.,0.),(float(self.duration),float(self.duration))))
        self.report={'definitions':{'turns':'positive integers starting at 1; all formulas share each turn; reset per layer','crossing':'strictly greater than target','winner':'earliest crossing, then larger value at that same turn','tetration':'n^^n = right-associated tower, n copies of n','ackermann':['A(0,n)=n+1','A(m+1,0)=A(m,1)','A(m+1,n+1)=A(m,A(m+1,n))'],'symbolic_bound':'For all configured large targets: target < 4^^4 = 2^(2^513) < A(4,4) = 2^^7 - 3','pacing':'Only empty turn intervals are compressed. All eight crossings are shown.'},
          'duration':self.duration,'speeches':self.speeches,'scores':dict(zip(NAMES,scores)),'overall_winner':NAMES[scores.index(max(scores))],
          'layers':[{'target':layer['target'],'title':layer['title'],'winner':NAMES[s['winner']],'winning_turn':s['winning_turn'].json(),
              'places':{NAMES[i]:rank for i,rank in s['places'].items()},'crossings':dict(zip(NAMES,[t.json() for t in s['turns']]))} for layer,s in zip(cfg['layers'],self.solutions)]}

    def draw(self,canvas,progress,seconds):
        if seconds<self.opening:return self.draw_opening(canvas,seconds)
        if seconds<self.ack_start:
            for focus,(start,duration) in enumerate(self.formula_ranges):
                if start<=seconds<start+duration:return self.draw_intro(canvas,0,focus)
        if seconds<self.ack_start+sum(d for d,t in ACKERMANN):
            return self.draw_lesson(canvas,'ackermann',seconds-self.ack_start)
        if seconds<self.intro:return self.draw_intro(canvas,8*self.formula_intro)
        if seconds>=self.comparison_start:return self.draw_lesson(canvas,'graham',seconds-self.comparison_start)
        if seconds>=self.race_end:return self.draw_outro(canvas)
        for scene in self.breaks:
            if scene['start']<=seconds<scene['start']+scene['duration']:
                if scene['kind']=='googol':return self.draw_lesson(canvas,'googol',seconds-scene['start'])
                return self.draw_transition(canvas,scene['layer'],seconds-scene['start'])
        for index,sol in enumerate(self.solutions):
            if sol['start']<=seconds<sol['start']+sol['duration']:
                return self.draw_layer(canvas,index,seconds-sol['start'])

    def draw_opening(self,c,t):
        d,s,f=c.draw,c.s,c.fonts
        c.header('HOW MANY WAYS?','Eight math balls. Ten growing challenges.')
        tiles=[('A bit','0 or 1'),('A deck','52 cards'),('Beyond','?')]
        for j,(title,detail) in enumerate(tiles):
            x=s(190+j*340)
            d.rounded_rectangle((x,s(150),x+s(280),s(285)),radius=s(20),fill='#19324b')
            d.text((x+s(140),s(187)),title,anchor='mm',font=font(s(28),True),fill='#7dd3fc')
            d.text((x+s(140),s(240)),detail,anchor='mm',font=font(s(32),True),fill='#f2f8ff')
        for i,(color,formula) in enumerate(zip(COLORS,FORMULAS)):
            x=s(85+i*158);y=s(410+5*math.sin(t*1.7+i*.8))
            c.cartoon_ball(x,y,s(42),color,formula)
            d.text((x,s(480)),NAMES[i],anchor='mm',font=font(s(13),True),fill=color)
        d.text((s(640),s(578)),'Which ball would you pick?',anchor='mm',font=font(s(38),True),fill='#e9f5ff')
        c.footer('From everyday choices to enormous numbers. Let the race decide.')

    def draw_intro(self,c,t,focus_override=None):
        d,s,f=c.draw,c.s,c.fonts
        if t>=8*self.formula_intro:
            c.header('HOW TO PLAY','One turn number. Eight answers.')
            rules=['1. Get an answer bigger than the target.',
                   '2. First to pass earns one point.',
                   '3. Same turn? The bigger answer wins.',
                   '4. Let everyone finish. Then restart at turn 1.']
            for j,line in enumerate(rules):
                d.rounded_rectangle((s(65),s(150+j*107),s(1215),s(230+j*107)),radius=s(12),fill='#192e48')
                d.text((s(90),s(173+j*107)),line,font=font(s(30),True),fill='#eaf5ff')
            c.footer('Example: target 2. An answer of 2 does not pass. An answer of 3 does.')
            return
        focus=focus_override if focus_override is not None else min(7,int(t/self.formula_intro))
        color=COLORS[focus]
        c.header(f'{focus+1}/8   {NAMES[focus]}',GROWTH[focus])
        c.cartoon_ball(s(640),s(175),s(57),color,FORMULAS[focus])
        d.text((s(640),s(250)),'FIRST FOUR TURNS',anchor='mm',font=font(s(22),True),fill='#a9c0da')
        values=FIRST_FOUR[focus]
        for j,value in enumerate(values):
            x=s(45+j*310)
            d.rounded_rectangle((x,s(295),x+s(285),s(470)),radius=s(14),fill='#162d47',outline=color,width=max(1,s(2)))
            d.text((x+s(142),s(325)),f'TURN {j+1}',anchor='mm',font=font(s(24),True),fill='#91adc9')
            size=s(38)
            while size>s(17) and d.textlength(value,font=font(size,True))>s(259):size-=1
            d.text((x+s(142),s(397)),value,anchor='mm',font=font(size,True),fill='#f4f9ff')
        if focus==6:
            note='^^ means a power tower. The fourth value is exact, written in short form.'
        elif focus==7:
            note='2^^7 - 3 means a tower of seven 2s, minus 3. This is the exact fourth value.'
        else:
            note='Put 1, 2, 3, then 4 into the formula. These are the answers.'
        d.text((s(640),s(535)),note,anchor='mm',font=f['body'],fill='#b5c9df')
        for i in range(8):
            x=s(490+i*43)
            d.ellipse((x,s(600),x+s(16),s(616)),fill=COLORS[i] if i==focus else '#293c55')
        if focus==0:
            d.rectangle((0,s(650),c.width,c.height),fill='#0b1020')
            d.text((s(640),s(671)),'8 FORMULAS / 10 CHALLENGES',anchor='mm',font=font(s(28),True),fill='#fbd475')
            d.text((s(640),s(705)),'Pick a favorite. Let'+chr(39)+'s begin!',anchor='mm',font=f['small'],fill='#b5c9df')
        else:c.footer('The same turn number goes into every formula.')

    def draw_layer(self,c,index,local):
        d,s,f=c.draw,c.s,c.fonts
        layer=self.cfg['layers'][index]; sol=self.solutions[index]
        c.header(f"LAYER {index+1}/10   {layer['title']}",f"TARGET: {layer['target']}   |   Must be strictly greater")
        current=Turn(1);previous=Turn(1);lasttime=self.target_seconds;cue_index=0
        for k,(time,turn) in enumerate(sol['schedule']):
            if time<=local:previous=current;current=turn;lasttime=time;cue_index=k
            else:break
        phase=max(0,min(1,(local-lasttime)/.65))
        ease=1-(1-phase)**3
        logn=previous.log10()+(current.log10()-previous.log10())*ease
        awarded=local>=sol['award_time']
        scores=sol['scores_after'] if awarded else sol['scores_before']
        ready=local<self.target_seconds
        complete=not ready and current>=max(sol['turns'])
        status='Ready to start at 1' if ready else ('Everyone has passed' if complete else ('Skipping empty turns' if current>Turn(4) else 'Same turn for every formula'))
        age=1 if ready else local-lasttime
        c.turn_badge('1' if ready else current.label(),age,status)
        x0,x1=s(390),s(970)
        d.line((x1,s(211),x1,s(552)),fill='#e5efff',width=max(1,s(2)))
        d.text((x1,s(209)),'TARGET',anchor='mb',font=f['small'],fill='#e5efff')
        for i,(name,formula,color) in enumerate(zip(NAMES,FORMULAS,COLORS)):
            y=s(230+i*43)
            passed=not ready and current>=sol['turns'][i]
            place=sol['places'][i]
            if passed and place<=3:c.place_box((s(35),y-s(15),s(1245),y+s(25)),place,local)
            else:d.rounded_rectangle((s(35),y-s(15),s(1245),y+s(25)),radius=s(7),fill='#142138')
            d.text((s(48),y-s(8)),name,font=f['small'],fill=color)
            # The formula is printed on the cartoon ball itself.
            d.line((x0,y,x1,y),fill='#344460',width=max(1,s(3)))
            if ready:fraction=0
            elif passed:
                was_passed=cue_index>0 and previous>=sol['turns'][i]
                if was_passed:fraction=1
                else:
                    oldlog=previous.log10()
                    if cue_index==0:before=0
                    elif i<=2:before=((oldlog+math.log10(2)) if i==1 else oldlog*(10 if i==2 else 1))/sol['logtarget']
                    elif i<=5:before=10**min(0,oldlog+math.log10(math.log10((2,3,4)[i-3]))-math.log10(sol['logtarget']))
                    else:before=math.log10(small_formula(i,min(previous.small() or 3,3)))/sol['logtarget']
                    before=min(.94,max(0,before))
                    fraction=before+(1-before)*ease
            elif i<=2:
                logvalue=logn+(math.log10(2) if i==1 else 0)
                if i==2:logvalue=logn*10
                fraction=min(.94,max(0,logvalue/sol['logtarget']))
            elif i<=5:
                exponent=logn+math.log10(math.log10((2,3,4)[i-3]))-math.log10(sol['logtarget'])
                fraction=min(.94,10**min(0,exponent))
            else:
                n=current.small()
                fraction=min(.94,math.log10(small_formula(i,min(n or 3,3)))/sol['logtarget'])
            x=x0+(x1-x0)*fraction
            c.cartoon_ball(x,y,s(21),color,formula,happy=passed)
            badge=(('1st +1' if place==1 else ('2nd' if place==2 else '3rd')) if passed and place<=3 else ('PASSED' if passed else 'racing'))
            d.text((s(1000),y-s(8)),badge,font=f['small'],fill=color)
            d.text((s(1170),y-s(8)),f'{scores[i]} pt',font=f['small'],fill='#f2f5ff')
        d.rounded_rectangle((s(35),s(566),s(1245),s(650)),radius=s(10),fill='#1d304b')
        if ready:lines=layer['explain']
        else:
            text=sol['commentary'][cue_index]
            if len(text)>88:
                cut=text.rfind(' ',0,85);lines=[text[:cut],text[cut+1:]]
            else:lines=[text,('All eight are through. Next: a fresh turn counter.' if complete else 'Watch the balls: new turn, new answers.')]
        for j,line in enumerate(lines):d.text((s(55),s(580+j*30)),line,font=f['body'] if j==0 else f['small'],fill='#e0e9f7')
        c.footer('Balls stop at the target. A point goes to the first winner. Empty turns are skipped.')

    def draw_outro(self,c):
        d,s,f=c.draw,c.s,c.fonts
        c.header('FINAL SCORE','Ten layers completed. One point for each first-place finish.')
        for rank,i in enumerate(sorted(range(8),key=lambda i:-self.scores[i])):
            y=s(145+rank*57)
            score_place=sorted(set(self.scores),reverse=True).index(self.scores[i])+1
            if score_place<=3:c.place_box((s(110),y-s(10),s(1170),y+s(40)),score_place,0)
            d.text((s(170),y),f'{score_place}.  {NAMES[i]}   {FORMULAS[i]}',font=f['body'],fill=COLORS[i])
            d.text((s(950),y),f'{self.scores[i]} points',font=f['body'],fill='#f2f5ff')
        c.footer('WINNER: '+NAMES[self.scores.index(max(self.scores))].upper()+'  /  The score follows finite targets, not growth alone.')


    def draw_transition(self,c,index,local):
        d,s,f=c.draw,c.s,c.fonts
        next_layer=self.cfg['layers'][index+1]
        d.rounded_rectangle((s(35),s(40),s(1245),s(655)),radius=s(24),fill='#18344e',outline='#ffd45c',width=s(4))
        d.text((s(640),s(125)),f'LAYER {index+1} COMPLETE!',anchor='mm',font=font(s(48),True),fill='#ffd45c')
        winner=NAMES[self.solutions[index]['winner']]
        d.text((s(640),s(200)),winner+' earns 1 point',anchor='mm',font=font(s(28),True),fill='#e9f6ff')
        d.text((s(640),s(305)),f'NEXT: LAYER {index+2}',anchor='mm',font=font(s(38),True),fill='#8cd6ff')
        title=next_layer['title'];size=s(32)
        while d.textlength(title,font=font(size,True))>s(1080):size-=1
        d.text((s(640),s(372)),title,anchor='mm',font=font(size,True),fill='#f3f8ff')
        d.text((s(640),s(440)),next_layer['target'],anchor='mm',font=font(s(30),True),fill='#facc15')
        countdown=max(1,math.ceil(self.transition_seconds-local))
        d.text((s(640),s(545)),f'New target. Turn resets to 1.   {countdown}',anchor='mm',font=font(s(26),True),fill='#c2d8ed')
        c.footer('Take a breath. A fresh layer is coming!')

    def draw_lesson(self,c,kind,local):
        d,s,f=c.draw,c.s,c.fonts
        content={
          'ackermann':('ACKERMANN: WHY IT MATTERS',
             [('Recursion','The rule feeds an answer into another call.'),
              ('Computability','A classic example beyond primitive recursion.'),
              ('A practical cousin','Its inverse grows very slowly.'),
              ('Union-find','Keep track of connected groups efficiently.')]),
          'googol':('A GOOGOL, UP CLOSE',
             [('10^100','One followed by 100 zeros.'),
              ('Still finite','Huge does not mean infinite.'),
              ('In the real world',"It inspired Google's name."),
              ('In computing','Short notation makes big counts easier to discuss.')]),
          'graham':("ACKERMANN MEETS GRAHAM'S SEQUENCE",
             [('Start','g1 = 3 [four up-arrows] 3'),
              ('Repeat','g(k+1) = 3 [g(k) up-arrows] 3'),
              ("Graham's number",'G = g64: one fixed, gigantic number.'),
              ('Different ideas','A(4,4) < G, but Ackermann can keep taking bigger inputs.')])
        }
        title,rows=content[kind]
        c.header(title,{'ackermann':'A number monster with useful ideas inside.','googol':'A quick pause after the googol layer.','graham':'After the scores: a friendly big-number showdown.'}[kind])
        for j,(heading,body) in enumerate(rows):
            y=s(140+j*112)
            d.rounded_rectangle((s(55),y,s(1225),y+s(95)),radius=s(14),fill='#1b304a',outline='#80c8e8',width=s(2))
            d.text((s(80),y+s(14)),heading,font=font(s(25),True),fill='#fbd475')
            d.text((s(80),y+s(55)),body,font=f['body'],fill='#e1eef9')
        c.footer('Ask what the symbols mean. A short rule can describe a very large number.')
