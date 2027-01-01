# the new thorns, on the real map file: does he land on rock, and is the way open?
import json,sys
d=json.load(open(sys.argv[1],encoding='utf-8-sig')); m=max((a for a in d['maps'] if a['solid']),key=lambda a:len(a['rows'])*len(a['rows'][0]))
g={(m['x']+i,m['y']+j) for j,r in enumerate(m['rows']) for i,c in enumerate(r) if c=='#'}
def fill(a,b,c,e):
    for x in range(a,c+1):
        for y in range(b,e+1): g.add((x,y))
fill(104,-9,106,-7); fill(107,-9,110,-8); fill(106,-6,106,-6)
top=lambda x:max(y for y in range(-30,4) if (x,y) in g)+1
print({x:top(x) for x in range(95,114)})
ok=lambda n,c:print('ok ' if c else 'BAD',n)
ok('lands at 104.8 on the bank',top(104)==-6 and top(105)==-6)
ok('lip 1 high',top(106)==-5); ok('thorn floor -7',all(top(x)==-7 for x in range(107,111))); ok('far bank -6',top(111)==-6)
ok('air over the lip for a jump of 7.2',not any((x,y) in g for x in range(104,113) for y in range(-5,5)))
ok('thorns in the picture from the step (feet -2, sees 7.4 down)',-2-7.4<-7)
left=[t['name'] for t in d['things'] if t.get('layer')=='Ground' and t.get('box') and t['box'][0]<112 and t['box'][2]>103 and t['box'][1]>-8 and t['box'][3]<8]
print('hangs over it today:',left)
