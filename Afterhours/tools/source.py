from pathlib import Path
import json,subprocess as sp,hashlib,concurrent.futures
info=json.loads(Path('refs/rocket.json').read_bytes())
chars=['Male_Adult_07','Female_Adult_07','Male_Adult_12']
def get(a):
    p=a['path']
    dest=None
    for i,c in enumerate(chars):
        if p.startswith('Assets/Avatars/Adults/'+c+'/') and ('/Textures/' in p and '_specular' not in p or p.endswith('/'+c+'.fbx')):
            dest='person'+str(i)+'/'+(c+'.fbx' if p.endswith('fbx') else p.split('/')[-1][5:])
    if p.startswith('Assets/Animations/') and p.split('/')[-1].split('.')[0] in [g+'_'+s for g in 'mf' for s in ['walk_neutral','run_neutral','idle_breathe_01','sit_chair_idle_neutral_01']]:
        dest='moves/'+p.split('/')[-1].split('.')[0]+'.fbx'
    if not dest:return
    path=Path('work/studio')/dest
    path.parent.mkdir(exist_ok=True,parents=True)
    if not path.exists() or path.stat().st_size!=a['size']:
        sp.run(['curl','-fsSL','--retry','2','--max-time','80','https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/'+info['sha']+'/'+p,'-o',str(path)],check=True)
    assert hashlib.sha1(('blob %d\0'%a['size']).encode()+path.read_bytes()).hexdigest()==a['sha']
    print(dest,flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    list(pool.map(get,info['tree']))
