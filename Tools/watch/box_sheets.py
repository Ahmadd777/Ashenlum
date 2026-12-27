import sys; sys.path.insert(0,'Tools/watch'); from boxes import *
small=['Bones/Maggot','Bones/Old Guard','Book/Blot','Book/Ink Heron','Engine/Pipe Bat','Engine/Press','Engine/Stoker','Glass/Bindweed','Glass/Gardener','Glass/Glass Moth','Glass/Spitter','Lake/Anchor Man','Lake/Ice Crane','Lake/Slider','Sky/Chain Walker','Sky/Diving Kite','Sky/Egg Nest','Sky/Kite','Street/Lamp Thief','Street/Stilt Priest','Street/Two Eyes','Town/Weaver','Kiwi/Kiwi','Pegion/Pegion','Scavenger/Scavenger','Harpy/Harpy']
big=['Book/The Librarian','Engine/The Waker','Glass/The First Gardener','Lake/The Other Self','Sky/The Matriarch','Street/The Lamp Eater','Town/The Weigher']
def sheet(names,out,per,W,H,cy):
    rows=[]
    for n in names:
        p=next(p for p in J if p['path'].endswith(n+'.prefab')); fr=firsts(p); seen=set(); fr=[q for q in fr if '2|' not in q['name']][:per]; rows.append([cell(p,q,W,H,cy) for q in fr])
    o=Image.new('RGB',(per*W*S,len(rows)*H*S))
    for i,r in enumerate(rows):
        for k,c in enumerate(r): o.paste(c.convert('RGB'),(k*W*S,i*H*S))
    o.thumbnail((2000,2000)); o.save(out); print(out,o.size)
sheet(small[:9],'Temp/s1.png',7,9,6,2); sheet(small[9:18],'Temp/s2.png',7,9,6,1.5); sheet(small[18:],'Temp/s3.png',7,9,6,1); sheet(big[1:],'Temp/s4.png',8,16,11,4)
