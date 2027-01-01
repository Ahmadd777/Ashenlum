# The ground bird against one button and against the right answer. Numbers from the code; the man is a line, not a body: this is a sum, not play.
# new rule: if the beak hits nobody it sticks (STUCK s) and every blow on it counts double; if it hits, it is free again at once.
import sys
DT=.01
def fight(how,life,hp=15,double=2,stuck=1.17,after_hit=.6,after_miss=.3,start=3.0,old=False,limit=30):
    d=start; t=0; phase='warn'; left=.85; safe=0; nextblow=0; thrown=0; rec=0; got=False; lost=0; blows=0; openings=0; waited=0; pushcd=0; inopen=0
    if old: hp=9
    while t<limit and life>0:
        t+=DT; safe-=DT; thrown-=DT; rec-=DT; left-=DT; pushcd-=DT
        tier=0 if life>66 else 1 if life>=34 else 2
        dmg=(2,3,5)[tier]; gap=(.40,.36,.33)[tier]
        # bird
        if left<=0:
            if phase=='warn': phase='lead'; left=.06
            elif phase=='lead': phase='beak'; left=.22; got=False
            elif phase=='beak':
                if old: phase='wait'; left=1.17
                elif got: phase='wait'; left=after_hit
                else: phase='stuck'; left=stuck; openings+=1
            elif phase=='stuck': phase='wait'; left=after_miss
            elif phase=='wait': phase='near'; left=0
        if phase=='near':
            if d<=3.4: phase='warn'; left=.85
            else: d-=2.6*DT
        if phase in('lead','beak'): d-=1.5*DT
        if phase=='beak' and d<=3.5+.33 and safe<=0: life-=20; lost+=20; safe=1.; thrown=.2; got=True
        # man
        want=0
        if how=='press': want=1
        if how=='answer':                       # waits beside it; steps back to 4.3 when it warns; comes in .25 s after it is stuck
            if phase=='stuck' or (old and phase=='wait'): waited+=DT
            else: waited=0
            want=1 if waited>.25 else (-1 if d<4.3 and phase in('warn','lead','beak') else 0)
        if how=='greedy':                       # two blows into the warning, then away; then as above
            if phase=='stuck': waited+=DT
            else: waited=0
            want=1 if waited>.25 or (phase=='warn' and left>.40) else (-1 if d<4.3 and phase in('warn','lead','beak') else 0)
        v=-9.5 if thrown>0 else -5. if rec>0 else 13.8*want*.9
        nd=d-v*DT
        if nd<1.2 and not(how!='press'): pass
        d=max(nd,1.2)
        if d<=1.21 and pushcd<=0 and safe<=0 and thrown<=0: thrown=.2; pushcd=.5
        reach=4.4 if phase=='stuck' else 3.05
        press=how in('press','stand') or want==1
        if press and t>=nextblow and thrown<=0:
            nextblow=t+gap
            if d<=reach: hp-=dmg*(double if phase=='stuck' and not old else 1); blows+=1; rec=.12
            if hp<=0: return f'{t:4.1f} s, {blows} blows, {openings} openings, lost {lost}'
    return f'NOT WON in {t:.0f} s, lost {lost}, bird has {hp}'
for old in(True,False):
    print('--- step 2 as it was written: life 9' if old else '--- new: life 15, stuck when it misses, double then')
    for how in('press','stand','answer','greedy'):
        for life in(100,60,25):
            if old and how=='greedy': continue
            print(f'{how:7} life {life:3}:',fight(how,life,old=old))
