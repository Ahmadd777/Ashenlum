import sys
from PIL import Image
n=sys.argv[2:]; s=Image.new('RGB',(1920,360*((len(n)+2)//3)))
for i,x in enumerate(n):
    try: s.paste(Image.open(f'Temp/rig/{x}.png').convert('RGB').resize((640,360)),(i%3*640,i//3*360))
    except Exception as e: print(e)
s.save(sys.argv[1])
