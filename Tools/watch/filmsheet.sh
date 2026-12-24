#!/bin/bash
# A film made as a page (Docs/concept/film.html) laid out frame by frame on one picture, to judge it without playing it.
#   bash Tools/watch/filmsheet.sh "1,3,5" [columns] [width of one frame]        writes Temp/art/film.png. "p3:1.2" is 1.2 s after the third press.
# A manga (Docs/concept/manga.html) is asked for by panel: FILM=manga bash Tools/watch/filmsheet.sh "3:2,8:1.5" is panel 3 after 2 s and panel 8 after 1.5 s.
set -e; T="$1"; C="${2:-4}"; F="${3:-400}"
py -3 - "$T" "$C" "$F" "${FILM:-film}" > Temp/art/film.size <<'P'
import sys,math
t,c,f=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); n=len(t.split(',')); h=round(f*9/16)
s=open('Docs/concept/%s.html'%sys.argv[4],encoding='utf-8').read()
s=s.replace('</body>','''<script>{ const T="%s".split(","),C=%d,F=%d,H=%d,o=document.createElement("canvas"); o.width=C*F; o.height=Math.ceil(T.length/C)*H; const q=o.getContext("2d"),c=document.getElementById("c");
c.width=F*2; c.height=H*2; T.forEach((v,i)=>{ const m=v.match(/^p(\\d):(.*)$/); film.at?film.at(v):m?film.draw(film.LEN+9,+m[1],+m[2]):film.draw(+v); q.drawImage(c,i%%C*F,Math.floor(i/C)*H,F,H); q.fillStyle="#7cf"; q.font="bold 13px sans-serif"; q.textAlign="left"; q.direction="ltr"; q.fillText(v,i%%C*F+5,Math.floor(i/C)*H+15); });
document.body.replaceChildren(o); document.body.style.cssText="display:block;margin:0;overflow:visible;height:auto"; o.style.cssText="width:"+o.width+"px;height:"+o.height+"px"; }</script></body>'''%(t,c,f,h))
open('Temp/art/film.html','w',encoding='utf-8').write(s); print(c*f, math.ceil(n/c)*h)
P
read -r W H < Temp/art/film.size; H=$(echo "$H" | tr -d '\r')
powershell -ExecutionPolicy Bypass -File Tools/art/render.ps1 -Html Temp/art/film.html -Png Temp/art/film.png -Width "$W" -Height "$H" < /dev/null
