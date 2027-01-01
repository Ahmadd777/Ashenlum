# where can he fall into the deep? for every x: is there anything to stand on; and every opening wider than his body (.65)
import json,sys
for f in sys.argv[1:]:
    b=json.load(open(f)); seg=[]
    for s in b['solids']:
        if not s['through'] and not s['closed']: continue
        L=s['line']; P=list(zip(L[::2],L[1::2]))
        seg+=[(min(p[0],q[0]),max(p[0],q[0])) for p,q in zip(P,P[1:]) if p[0]!=q[0] and min(p[1],q[1])<62]
    k0=b['bridges'][0]; print(f,'bridge keys',sorted(k0))
    for g in b['bridges']:
        a=g.get('a') or g.get('from') or g.get('at'); c=g.get('b') or g.get('to')
        if a and c: seg.append((a[0],c[0]))
    for l in b['lifts']: seg+=[(l['wheel'][0]+k*l['gap']-1.2,l['wheel'][0]+k*l['gap']+1.2) for k in(-1,1)]
    seg.sort(); end=-.5; holes=[]
    for a,c in seg:
        if a-end>.65: holes.append((round(end,1),round(a,1)))
        end=max(end,c)
    print('openings:',[h for h in holes if h[0]<172]); print('uprights',[ (s['name']) for s in b['solids'] if s['name'].startswith('upright')])
