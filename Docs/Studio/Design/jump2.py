G=49.704; DT=.02; J=32.3077; RUN=13.8; AIR=.951
def fly(v0=J, stacks=0, abil=0, T=3.2, ceil=None, hold=99, dash=None, carry=True):
    tgt=RUN*(1+.06*abil)*(1+.05*stacks); acc=min(1,20*(1+.08*abil)*DT); vx=tgt*AIR; vy=v0; x=y=t=0; out=[(0,0,0,vy)]; d=0
    while t<T:
        if dash is not None and abs(t-dash)<DT/2: d=.12; vx=30; vy=0
        if d>0: g=0; d-=DT; ended=d<=0
        else:
            g=G*(.6 if abs(vy)<4 else 1.35 if vy<0 else 1)
            if t>=hold: vx+=(0-vx)*min(1,25*DT)
            elif vx<=tgt: vx+=(tgt-vx)*acc
            elif not carry: vx=tgt*AIR
        vy=max((vy-g*DT)*(1-DT),-20); vx*=1-DT
        x+=vx*DT; y+=vy*DT; t+=DT
        if ceil is not None and y>ceil: y=ceil; vy=min(vy,0)
        out.append((t,x,y,vy))
    return out
def land(o,dy):
    r=None
    for a,b in zip(o,o[1:]):
        if b[3]<0 and a[2]>=dy>b[2]: r=(a[1]+(b[1]-a[1])*(a[2]-dy)/(a[2]-b[2]), b[0])
    return r
def reach(dy,**k):
    r=land(fly(**k),dy); return r[0] if r else None
def dreach(dy,**k): return max((reach(dy,dash=round(i*DT,2),**k) or 0) for i in range(3,70))
