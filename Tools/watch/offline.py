# Compiles the project with some files exchanged, outside Unity and without touching Assets.
#   py -3 Tools/watch/offline.py <folder with the new .cs files>     files are matched by name; the dlls land in that folder too
import re, os, sys, glob, subprocess
d = sys.argv[1].rstrip('/\\').replace('\\', '/'); U = 'C:/Program Files/Unity/Hub/Editor/6000.3.11f1/Editor/Data/'
new = {os.path.basename(p): p.replace('\\', '/') for p in glob.glob(d + '/*.cs')}; A = 'Library/Bee/artifacts/1900b0aE.dag/'; worst = 0
known = ''.join(open(A + n + '.rsp', encoding='utf-8').read() for n in ('Assembly-CSharp', 'Assembly-CSharp-Editor'))
for n in ('Assembly-CSharp', 'Assembly-CSharp-Editor'):
    out = []; used = 0
    for l in open(A + n + '.rsp', encoding='utf-8').read().splitlines():
        m = re.match(r'"?(Assets/.*\.cs)"?$', l.strip())
        if m and os.path.basename(m[1]) in new: l = f'"{new[os.path.basename(m[1])]}"'; used += 1
        if l.startswith('-out:'): l = f'-out:"{d}/{n}.dll"'
        elif l.startswith('-refout:'): l = f'-refout:"{d}/{n}.ref.dll"'
        elif n.endswith('Editor') and 'Assembly-CSharp.ref.dll' in l: l = f'-r:"{d}/Assembly-CSharp.ref.dll"'
        out.append(l)
    out += [f'"{p}"' for b, p in new.items() if '/' + b + '"' not in known and ('using UnityEditor' in open(p, encoding='utf-8-sig').read()) == n.endswith('Editor')]   # new files, in Assets already or not
    open(f'{d}/{n}.rsp', 'w', encoding='utf-8').write('\n'.join(out))
    r = subprocess.run([U + 'NetCoreRuntime/dotnet.exe', U + 'DotNetSdkRoslyn/csc.dll', '/noconfig', f'@{d}/{n}.rsp'], capture_output=True, text=True)
    bad = [x for x in (r.stdout + r.stderr).splitlines() if 'error ' in x]; worst |= r.returncode
    print(n, 'exchanged', used, 'errors', len(bad), *bad[:8], sep='\n  ')
sys.exit(worst)
