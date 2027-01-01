# Compile the drafts with Unity's own compiler, into the scratch folder. Touches nothing in the project.
import re,os,sys,glob,subprocess,runpy
S=sys.argv[1]; which=sys.argv[2:]
DOT=glob.glob('C:/Program Files/Unity/Hub/Editor/6000.3.11f1/Editor/Data/NetCoreRuntime/dotnet.exe')+glob.glob('C:/Program Files/Unity/Hub/Editor/6000.3.11f1/Editor/Data/**/dotnet.exe',recursive=True)
CSC='C:/Program Files/Unity/Hub/Editor/6000.3.11f1/Editor/Data/DotNetSdkRoslyn/csc.dll'
over={}; new=[]
def base(p): return p.replace('\\','/')
for w in which:
    sys.argv=['x']
    src=open(f'Docs/Studio/Code/{w}/apply.py',encoding='utf-8').read()
    # files already changed by an earlier bundle are read from there
    g={'__name__':'x','__file__':os.path.abspath(f'Docs/Studio/Code/{w}/apply.py')}
    import builtins; real=builtins.open
    def op(p,*a,**k):
        q=over.get(base(str(p))); 
        return real(q,*a,**k) if q and (not a or 'w' not in a[0]) else real(p,*a,**k)
    builtins.open=op
    try: exec(compile(src,w,'exec'),g)
    except SystemExit as e: print(w,'exit',e.code); assert not e.code
    finally: builtins.open=real
    for p,t in g['files'].items():
        d=f'{S}/src/{w}/'+os.path.basename(p); os.makedirs(os.path.dirname(d),exist_ok=True); real(d,'w',encoding='utf-8',newline='').write(t); over[base(p)]=d
    for f in g.get('new',[]): new.append((g['home'][os.path.basename(f)]+os.path.basename(f),f))
def run(name,extra):
    r=open(f'Library/Bee/artifacts/1900b0aE.dag/{name}.rsp',encoding='utf-8').read().splitlines(); out=[]
    for l in r:
        q=l.strip().strip('"')
        if re.match(r'[-/](out|refout|analyzer|additionalfile|generatedfilesout)',l) : continue
        if l.startswith('"') and base(q) in over: l=f'"{over[base(q)]}"'
        if 'Assembly-CSharp.ref.dll' in l and name!='Assembly-CSharp': l=f'-r:"{S}/Assembly-CSharp.dll"'
        out.append(l)
    out+= [f'"{a}"' for a in extra]+[f'-out:"{S}/{name}.dll"','-nologo']
    p=f'{S}/{name}.rsp'; open(p,'w',encoding='utf-8').write('\n'.join(out))
    x=subprocess.run([DOT[0],CSC,'/noconfig','@'+p],capture_output=True,text=True,encoding='utf-8',errors='replace'); E=[l for l in x.stdout.splitlines() if 'error' in l]
    print(name,'code',x.returncode,len(E),'errors'); print('\n'.join(E[:25]) or x.stderr[:600])
run('Assembly-CSharp',[f for h,f in new]); run('Assembly-CSharp-Editor',[])
