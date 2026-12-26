# What a player really sees of our enemies: for every place he can stand on (each 4 units, inside a room, with air over it), how many of them are inside the picture (40 x 22.5).
# Ceilings and the outside of the rock do not count (seen.py counted them, so its numbers were too bad). Passages between regions and boss rooms are left out: they are empty on purpose.
import json,subprocess,sys
def run(d):
    foes=[(t['x'],t['y']) for t in d['things'] if t['kind']=='foe']; P={}
    S=[]
    for q in d['solids']+d.get('bridges',[]):
        L=q.get('line')
        if not L: continue
        pts=list(zip(L[0::2],L[1::2])); 
        if q.get('closed'): pts=pts+pts[:1]
        S.append((q,pts))
    def inside(x,y):
        for q,pts in S:
            if not q.get('closed'): continue
            c=False
            for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
                if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0: c=not c
            if c: return True
        return False
    rooms=[r['at'] for r in d.get('rooms',[])]; T=[t['at'] for t in d.get('throats',[])]
    for q,pts in S:
        for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
            if abs(x1-x0)<2 or abs(y1-y0)>abs(x1-x0): continue
            x=min(x0,x1)+1
            while x<max(x0,x1):
                y=y0+(y1-y0)*(x-x0)/(x1-x0)
                if not inside(x,y+1) and not inside(x,y+2) and (not rooms or any(l<=x<=r and b<=y+1<=t for l,b,r,t in rooms)) and not any(abs(x-a)<34 and abs(y-b)<14 for a,b in T): P[(round(x/4)*4,round(y/2)*2)]=1
                x+=4
    c=[sum(abs(fx-x)<20 and abs(fy-y-4)<11.25 for fx,fy in foes) for x,y in P]
    return len(foes),len(P),sum(c)/len(c),100*c.count(0)/len(c),100*sum(v>1 for v in c)/len(c),max(c),sorted((y,x) for (x,y),v in zip(P,c) if v==0)
for n in 'Town Glass Street Engine Sky Book MirrorLake'.split():
    new=json.load(open('Tools/art/pixel/place_%s.json'%n,encoding='utf-8')); old=json.loads(subprocess.check_output(['git','show','HEAD:Tools/art/pixel/place_%s.json'%n]))
    a,b=run(old),run(new); print('%-11s before: %2d foes %.2f, nobody %2d %%, two or more %2d %%  | now: %2d foes %.2f, nobody %2d %%, two or more %2d %%, most %d  (%d places, %d rooms)'%(n,a[0],a[2],a[3],a[4],b[0],b[2],b[3],b[4],b[5],b[1],len(new.get('rooms',[]))))
    if len(sys.argv)>1: 
        E={}
        for y,x in b[6]: E.setdefault(y,[]).append(x)
        print('   empty:',' | '.join('%d: %s'%(y,','.join(map(str,E[y]))) for y in E))
