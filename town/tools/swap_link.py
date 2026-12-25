"""Run the UnityLinker command Unity recorded for the player, on this lab's freshly compiled code."""
import json,glob,os,shlex,subprocess,sys
P,IN,OUT=sys.argv[1:4]
os.chdir(P);best=None
for f in sorted(glob.glob('Library/Bee/Player*.dag.json'),key=os.path.getmtime):
    for n in json.load(open(f)).get('Nodes',[]):
        a=n.get('Action') or ''
        if '/UnityLinker"' in a and 'PlayerScriptAssemblies/Assembly-CSharp.dll' in a: best=a
if not best: sys.exit('no recorded UnityLinker command: this lab needs one lab.sh build')
out=[]
for a in shlex.split(best):
    if a.startswith(('--profiler','--enable-analytics','--print-command-line')): continue
    if a.startswith('--out='): a='--out='+OUT
    i=a.find('/Library/')
    if '_worktrees/' in a and i>0:
        k=a.index('/Users/'); a=a[:k]+P+a[a.index('/Library/',k):]
    a=a.replace(P+'/Library/Bee/PlayerScriptAssemblies',IN)
    out.append(a)
r=subprocess.run(['nice','-n','5']+out,capture_output=True,text=True)
print(r.stdout[-3000:],r.stderr[-3000:]);sys.exit(r.returncode)
