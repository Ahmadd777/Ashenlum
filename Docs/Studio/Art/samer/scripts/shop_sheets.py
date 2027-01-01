# checks the shop against the old files and writes shop_before_after.png
import sys; sys.dont_write_bytecode = True
from shop_view import *
from PIL import ImageDraw
import numpy as np
S=ART+'/shop/' if 'ART' in globals() and str(ART).endswith('samer') else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/shop/'
OLD=ROOT+'/'+P
for n in ('back_open_0','back_open_1','back_open_2','g_01_00','g_02_00','g_01_01','g_02_01'):
    a,b=Image.open(OLD+n+'.png').convert('RGBA'),Image.open(S+n+'.png').convert('RGBA'); A,B=np.asarray(a)[...,3],np.asarray(b)[...,3]
    print(n,a.size==b.size,'half clear dots old',int(((A>0)&(A<255)).sum()),'new',int(((B>0)&(B<255)).sum()),'colours',len(np.unique(np.asarray(b).reshape(-1,4),axis=0)))
V=[((196,37),(190,31.2),(206,31.2)),((196,37),(203,31.2),(206,31.2))]
W=Image.new('RGB',(1280*2+20,720+20+40),(20,20,24)); d=ImageDraw.Draw(W)
for i,new in enumerate((False,True)):
    im=shop(new,*V[0]).convert('RGB'); W.paste(im.resize((1280,720),0),(i*1300,50)); d.text((i*1300+10,16),('BEFORE','AFTER')[i],fill=(240,230,200),font_size=24)
W.save(S+'shop_before_after.png')
l=np.asarray(shop(True,V[0][0],(-999,-999),(-999,-999)).convert('RGB')).astype(float)@[.299,.587,.114]/2.55
for x0 in range(124,556,36): print(x0,round(l[250:269,x0:x0+12].mean()),end=' | ')
