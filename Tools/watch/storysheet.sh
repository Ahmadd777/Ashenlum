#!/bin/bash
# The opening (Docs/concept/last_spark) laid out picture by picture, to judge it without turning the pages.
#   bash Tools/watch/storysheet.sh "1:3,7:2" [columns] [width] [height]        writes Temp/art/story.png. "7:2" is step 7 after 2 seconds.
set -e; T="$1"; C="${2:-3}"; F="${3:-640}"; V="${4:-$((F*9/16))}"
py -3 - "$T" "$C" "$F" "$V" > Temp/art/film.size <<'P'
import sys,math,os
t,c,f,h=sys.argv[1],*map(int,sys.argv[2:5]); n=len(t.split(',')); s=open('Docs/concept/last_spark/index.html',encoding='utf-8').read()
s=s.replace('<head>','<head><base href="file:///%s/">'%os.path.abspath('Docs/concept/last_spark').replace('\\','/'))
s=s.replace('</body>','''<script>addEventListener('load',()=>{ film.stop(); const T="%s".split(","),C=%d,F=%d,H=%d,o=document.createElement("canvas"); o.width=C*F; o.height=Math.ceil(T.length/C)*H; const q=o.getContext("2d"),c=document.getElementById("c"),k=Math.max(1,Math.min(2,1600/F));
c.width=F*k; c.height=H*k; T.forEach((v,i)=>{ film.at(v); q.drawImage(c,i%%C*F,Math.floor(i/C)*H,F,H); q.fillStyle="#7cf"; q.font="bold 13px sans-serif"; q.fillText(v,i%%C*F+5,Math.floor(i/C)*H+15); });
document.body.replaceChildren(o); document.body.style.cssText="display:block;margin:0;overflow:visible;height:auto"; o.style.cssText="width:"+o.width+"px;height:"+o.height+"px"; })</script></body>'''%(t,c,f,h))
open('Temp/art/film.html','w',encoding='utf-8').write(s); print(c*f, math.ceil(n/c)*h)
P
read -r W H < Temp/art/film.size; H=$(echo "$H" | tr -d '\r')
powershell -ExecutionPolicy Bypass -File Tools/art/render.ps1 -Html Temp/art/film.html -Png Temp/art/story.png -Width "$W" -Height "$H" < /dev/null
