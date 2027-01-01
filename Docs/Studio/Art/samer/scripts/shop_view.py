# The shop as the game shows it. python3 shop_view.py
from view import *
P='Assets/Sprites/Pixel/World/Shop/'; b=js('Tools/art/pixel/world_Shop.json')
def shop(new,eye,hero=None,keep=None,base=None):
    v=Image.new('RGBA',(W,H),(*b['dark'],255)); g=lambda n: load(f'{ART}/shop/{n}.png') if new and os.path.exists(f'{ART}/shop/{n}.png') else load(f'{ROOT}/{P}{n}.png')
    air(v,b['back'],g,eye,b['box'],'open')
    for q in b['squares']: at(v,g(q['name']),eye,*q['at'][:2])
    for q in b['black']: v.paste((*b['dark'],255),(round((q[0]-eye[0])*D)+320,round((eye[1]-q[1]-q[3])*D)+180,round((q[0]+q[2]-eye[0])*D)+320,round((eye[1]-q[1])*D)+180))
    if keep: t=load(f'{ROOT}/Assets/Sprites/Pixel/Things/One/traveller_0.png'); at(v,t,eye,keep[0]-26/16,keep[1]-.1)
    if hero: figure(v,'Hero','idle_0',eye,*hero)
    return v.convert('RGB')
if __name__=='__main__': shop(True,(196,37),(190,31.2),(206,31.2)).resize((1280,720),0).save('/tmp/shop.png')
