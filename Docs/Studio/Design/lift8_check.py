import json
b=json.load(open('/mnt/user-data/uploads/Ashenlum/Tools/art/pixel/place_Town.json',encoding='utf-8-sig'))
S=b['solids']; S[:]=[s for s in S if s['name'] not in('tray 80.5','tray 45.5','tray 50.5','upright 125.0 9.0')]
def st(n,L,t=True): S.append(dict(name=n,line=L,through=t,closed=False))
def tray(x,y): st(f'tray {x}',[x-1.55,y,x+1.55,y])
tray(76.2,10);tray(45.5,18.5);tray(50.5,24.2)
st('upright 97',[97,9,97,20],False);st('upright 125',[125,30,125,57.8],False)
B=b['bridges']; B[:]=[g for g in B if g['from']!=[85.0,9.0]]
def br(a,c): B.append({'from':a,'to':c})
br([85,9],[97,9]);br([94,30.5],[125,30]);br([75,14.5],[77.3,14.5]);br([80.2,34],[84.5,34])
b['lifts'][0]['low']=14.5
json.dump(b,open('/tmp/t8.json','w'))
b=json.load(open('/tmp/t8.json'))
