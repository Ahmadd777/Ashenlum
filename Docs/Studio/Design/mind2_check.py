# The Weigher, round 7: can whoever falls for an answer still save himself? A man as a point, 13.8/s on the ground, 12.4 in the air, no dash.
# pans: centres 144 and 160, half 6.5. Landing hurts within 2.8 of her middle. t=0: she leaves. s = the shadow leaves him.
V=12.4; HALF=6.5; HURT=2.8; M=2.2
L,R=144.,160.
S=.30; SLIDE=.12
def clamp(x,c): return max(c-HALF+M,min(c+HALF-M,x))
def land(x):    # somewhere to stand?
    return any(abs(x-c)<=HALF for c in(L,R))
def run(x0,start,plan):         # plan: list of (time, dir)
    x=x0;t=0;dt=.01;d=0;tr=[]
    while t<plan['T']:
        for a,b in plan['p']:
            if t>=a: d=b
        nx=x+d*V*dt
        if plan.get('rim') and not land(nx): nx=x
        x=max(137.5,min(166.5,nx)); tr.append(x); t+=dt
    return x,tr
for part,T,still in((1,1.29,.62),(2,1.12,.50),(3,1.10,.50)):
    for name in('cross','step'):
        res={k:[0,0] for k in('does nothing','old habit, never reacts','reacts .25 after slide: turns back','reacts .25: runs on','reacts .25: the better one')}
        for i in range(0,45):
            x0=154.3+i*.27
            for start in(0.,.1,.22,.35):
                def shadow(tr):
                    # where it lies still
                    k=int((T-still)/.01)-1; x=tr[min(k,len(tr)-1)]
                    if name=='cross':
                        return clamp(x,L) if abs(x-L)<=8 else L+HALF-M       # inner half, or under him once he is over that side
                    return clamp(x-LEAD,R)
                LEAD=3.2
                if name=='step' and x0-LEAD<R-HALF+M: continue      # no room: no answer
                react=max(start,S+.25)
                def end(p): 
                    x,tr=run(x0,start,dict(T=T,p=p)); s=shadow(tr)
                    sd=L if name=='cross' else R
                    same=abs(x-sd)<=8
                    return same and abs(x-s)<HURT
                a=end([]); b=end([(start,-1)] if name=='cross' else [(start,-1),(start+.3,0)])
                c=end([(start,-1),(react,1)]); 
                c0=end([(start,-1),(react,0)]) if name=='step' else True
                d=end([(start,-1)])
                for k,v in zip(res,(a,b,c and c0,d,c and c0 and d)): res[k][0]+=v;res[k][1]+=1
        print('part',part,name,{k:f'{v[0]} of {v[1]} hit' for k,v in res.items()})
