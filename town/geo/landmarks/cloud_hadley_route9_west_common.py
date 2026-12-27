"""Shared by the batch hadley-route9-west: ground heights of scan/ground-hadley-route9-west.txt and a few parts used on several of its buildings.
Walls, roofs and most details come from the earlier common files (imported, never changed)."""
import os,sys,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_gateways import *
from cloud_route9_2_common import shop,door,free,band,ptac,cased,pack,bollard,gas,awning,joints,pyramid
from cloud_downtown_2_common import casing,shutters,hipped,gable,W_,E_,S_,N_
from old_campus_common import arc
from letters import sign as letters

def ground(id_,ring,seat=0.):
    """g(u,v): ground beside the walls, straight from the ground file. ring: the outline in the building frame; seat as in SEAT."""
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-hadley-route9-west.txt');s=open(p).read().split(f'## {id_}\n')[1].split('## ')[0]
    up=float(s.split('raised ')[1].split()[0]);E=[]
    for l in s.splitlines():
        if l.startswith('edge '):
            k=int(l.split()[1]);h=[float(x)+up-seat for x in l.split(': ')[1].split()];E.append((ring[k],ring[(k+1)%len(ring)],h if len(h)>1 else h*2))
    def g(u,v):
        best=(1e9,0)
        for a,b,h in E:
            L=math.dist(a,b) or 1;t=max(0,min(1,((u-a[0])*(b[0]-a[0])+(v-a[1])*(b[1]-a[1]))/L/L));d=math.dist((u,v),(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
            if d<best[0]:x=t*(len(h)-1);k=min(int(x),len(h)-2);best=(d,h[k]+(h[k+1]-h[k])*(x-k))
        return best[1]
    return g

def column(m,u,v,z0,z1,r,color='#e3e0d6',n=10,foot=True):
    """Round column, a little thinner at the top, with a square foot and cap. r .12 for a porch, .3 for a drive-in canopy."""
    k=r*1.32
    if foot:m.box(u-k,u+k,v-k,v+k,z0,z0+r*.8,'paint',color,'d')
    m.box(u-k,u+k,v-k,v+k,z1-r*.55,z1,'paint',color,'u');m.tube((u,v,z0+(r*.8 if foot else 0)),(u,v,z1-r*.55),r,r*.84,n,'paint',color,caps=False)

def rail(m,a,b,z,h=.95,color='#e0dfd8',step=.24,post=2.4,ends=(1,1),slot='wood'):
    """Rail with flat balusters between two points, a post every few metres."""
    L=math.dist(a,b);t=Mesh()
    if L<.4:return
    t.box(0,L,-.035,.035,z+h-.08,z+h,slot,color,'lr');t.box(0,L,-.025,.025,z+.08,z+.14,slot,color,'lr');k=max(1,round(L/post));n=max(1,round(L/k/step))
    for i in range(k+1):
        x=L*i/k
        if (i>0 or ends[0]) and (i<k or ends[1]):t.box(x-.07,x+.07,-.07,.07,z,z+h+.08,slot,color,'d')
        if i<k:
            for j in range(1,n):
                y=x+L/k*j/n
                for s in (1,-1):P=[(y-.022,-.004*s,z+.14),(y+.022,-.004*s,z+.14),(y+.022,-.004*s,z+h-.08),(y-.022,-.004*s,z+h-.08)];t.poly(P if s>0 else P[::-1],slot,color)
    m.add(t,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))

def rounded(f,o,wall,slot,trim='#e4e3dd',fan=6):
    """Turns a square opening (use shop(...,0,0), depth .12) into a round-headed one: wall pieces in its corners, pale ring, spreading bars. Call it in extra()."""
    x0,x1,z1=o['x0'],o['x1'],o['z1'];c=(x0+x1)/2;r=(x1-x0)/2;zs=z1-r;A=arc(o,12);G=arc(o,12,.13);h=6
    f.poly([(x0,-.002,z1)]+[(x,-.002,z) for x,z in A[:h+1]],slot,wall);f.poly([(x1,-.002,z1),(x1,-.002,zs)]+[(x,-.002,z) for x,z in A[:h-1:-1][1:]],slot,wall)
    for a,b,c_,e in zip(A,A[1:],G[1:],G):f.poly([(e[0],-.05,e[1]),(a[0],-.05,a[1]),(b[0],-.05,b[1]),(c_[0],-.05,c_[1])],'wood',trim)
    for a in (x0-.13,x1+.001):bx(f,a,a+.129,0,.05,o['z0'],zs,trim,'wood','bu')
    bx(f,x0-.2,x1+.2,0,.1,o['z0']-.1,o['z0'],trim,'wood','b');bx(f,x0+.02,x1-.02,-.1,-.03,zs-.06,zs+.06,trim,'wood','lr')
    for k in range(1,fan):
        t=math.pi*k/fan;ux,uz=math.cos(t),math.sin(t);px,pz=-uz*.02,ux*.02
        f.poly([(c+px,.06,zs+.06+pz),(c-px,.06,zs+.06-pz),(c+ux*r*.98-px,.06,zs+uz*r*.98-pz),(c+ux*r*.98+px,.06,zs+uz*r*.98+pz)],'wood',trim)

def splash(f,o,color,slot,h=.26,d=.012):
    """Darker, wavy foot of an outside wall. Only for walls that stand on the ground."""
    for x0,x1 in free(f,o,f.ends[0]+.17,f.ends[1]-.17,-.6,h+.5,.16):
        k=max(1,round((x1-x0)/2.5));X=[x0+(x1-x0)*i/k for i in range(k+1)]
        for a,e in zip(X,X[1:]):za,ze=f.g(a)+h+.1*math.sin(a*2.1),f.g(e)+h+.1*math.sin(e*2.1);f.poly([(a,-d,f.g(a)-.3),(e,-d,f.g(e)-.3),(e,-d,ze),(a,-d,za)],slot,shade(color,.9))

def streaks(f,x0,x1,z,color,slot,seed=1,n=3,d=.012):
    """A few faint rain marks under a sill, a vent or a room unit whose lower edge is at z."""
    r=random.Random(seed)
    for i in range(n):x=x0+(x1-x0)*(i+.2+r.random()*.5)/n;q(f,x,x+.05+r.random()*.07,z-.35-r.random()*.45,z-.01,d,shade(color,.94),slot)

def corner_boards(f,z0,z1,color,w=.16,d=.03,slot='wood'):
    """Boards at the free ends of a wall."""
    a,e=f.ends;L=f.top[-1][1][0]
    for x0,x1,free_,same in ((a+.002,a+w,a<.05,f.seam[0]),(e-w,e-.002,L-e<.05,f.seam[1])):
        if free_ and not same and L>1.2 and z1>z0+.8:bx(f,x0,x1,0,d,z0,z1,color,slot,'bdu')
