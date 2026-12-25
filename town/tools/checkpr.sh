#!/bin/bash
# checkpr.sh <branch> <batch>: measure a cloud branch's building models against the scan with this Mac's own tools.
R=/Users/adityapatel/Documents/GitHub/gta-amherst; W=$R/_worktrees; B=origin/claude/$1; N=$2; T=$W/review/pr-$N; mkdir -p $T; cd $R; git fetch -q
U=${N//-/_}
echo "outside the batch's own files:"; git diff --name-only origin/main...$B | grep -vE "^town/geo/landmarks/cloud_$U|^town/geo/out/landmarks/|^town/review/$N/"
git diff --name-only --diff-filter=DM origin/main...$B | sed 's/^/CHANGED OR DELETED: /'
for f in $(git diff --name-only origin/main...$B | grep -E 'out/landmarks/.*npz$|review/.*(png|jpg)$'); do git show $B:$f > $T/$(basename $f); done
git show origin/main:town/batches/$N.md | grep -oE '^\| (toa|ma)-[0-9_]+' | cut -c3- > $T/ids.txt
cd $W; geo/run.sh py - $T <<'PY'
import sys,os;T=sys.argv[1];sys.path.insert(0,'/private/tmp/claude-501/s/715817039994/scratchpad')
from mkscan import *
ids=open(T+'/ids.txt').read().split()
for f in sorted(x[:-4] for x in os.listdir(T) if x.endswith('.npz')):
    if f not in ids:print('NOT IN BATCH',f);continue
    r=R[f];z=np.load(T+f'/{f}.npz');p=pts(r);old=scan.compare(r,p,np.load(G+f'/out/shells7/{f}.npz')['pos0'].reshape(-1,3,3))[0];e=scan.compare(r,p,z['pos0'].reshape(-1,3,3))[0]
    print(f,r['name'],'PROTECTED' if r['protected'] else '',old['match'],'->',{k:v for k,v in e.items()},'tris',[len(z[k])//3 if z[k].ndim==2 else z[k].size//9 for k in z.files if k.startswith('pos')])
print('missing',[i for i in ids if not os.path.exists(T+f'/{i}.npz')])
PY
ls $T | grep -E 'png|jpg' | wc -l
