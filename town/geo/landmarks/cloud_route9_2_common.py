"""Shared by the cloud_route9_2_*.py buildings (not a landmark itself): what shops, hotels and offices along Route 9 have on
their walls and roofs. Walls and roofs come from cloud_common.py and cloud_downtown_2_common.py (imported, not changed).
Wall frame: x along the wall, d metres out from it, z up; f.g(x) is the ground beside the wall."""
import os,sys,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_2_common import *

NAME,IDS='cloud_route9_2_common',[]
YEL='#c4a135';ALU='#a9adab';BRZ='#4b4540';PAD='#a5a197'

def ground(id_,ring,seat):
    """Ground beside the walls, straight from scan/ground-route9-2.txt. seat: how far the model is raised, as in SEAT."""
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-route9-2.txt');s=open(p).read().split(f'## {id_}\n')[1].split('## ')[0]
    up=float(re.search(r'raised (-?[\d.]+)',s).group(1))
    return slope(ring,{int(k):[float(x)+up for x in r.split()] for k,r in re.findall(r'edge (\d+) .*?: (.*)',s)},seat)

# ---- walls
def shop(x,w,z0,z1,v=2,h=1,fr=ALU,**k):
    """Shop window or curtain wall panel with v upright and h level bars."""
    return W(x,w,z0,z1,**{**dict(bars=(v,h),frame=fr,depth=.12,sill=False,head=None),**k})
def door(x,z0,w=1.0,h=2.15,leaf='#5a5f60',fr=ALU,glass=False,**k):
    """Steel door, or a glazed one."""
    return W(x,w,z0,z0+h,**{**dict(door=True,solid=not glass,frame=fr,leaf=leaf,depth=.14 if not glass else .2,sill=False,head=None),**k})

def free(f,ops,x0,x1,z0,z1,pad=.06):
    """Parts of x0..x1 without an opening between z0 and z1."""
    t=x0;out=[]
    for a,b in sorted((o['x0']-pad,o['x1']+pad) for o in ops if o['z0']<z1 and o['z1']>z0)+[(x1,x1)]:
        if a-t>.08:out.append((t,min(a,x1)))
        t=max(t,b)
    return out
def band(f,ops,z0,z1,color,d=.05,slot='stucco',x0=None,x1=None):
    """Level band that stops at openings and at inside corners."""
    a,b=f.ends
    for p,q_ in free(f,ops,(a if x0 is None else x0)+.003,(b if x1 is None else x1)-.003,z0,z1):bx(f,p,q_,0,d,z0,z1,color,slot,'b')
def piers(f,ops,X,w,z0,z1,color,d=.1,slot='brick'):
    """Flat piers at X, cut where an opening or a wall end is in the way."""
    a,b=f.ends
    for x in X:
        p,q_=max(x-w/2,a+.009),min(x+w/2,b-.009)
        if q_-p>.1 and not any(o['x0']<q_+.02 and o['x1']>p-.02 and o['z0']<z1 and o['z1']>z0 for o in ops):bx(f,p,q_,0,d,z0,z1,color,slot,'bd')
def joints(f,ops,step,z0,z1,color,w=.03):
    """Thin upright joints in a panel wall."""
    a,b=f.ends;n=max(1,round((b-a)/step))
    for i in range(1,n):
        x=a+(b-a)*i/n;cut=sorted((o['z0'],o['z1']) for o in ops if o['x0']-.05<x<o['x1']+.05);z=z0
        for p,q_ in cut+[(z1,z1)]:
            if p-z>.1:q(f,x-w/2,x+w/2,z,min(p,z1),.006,color,'metal')
            z=max(z,q_)
def sign(f,x,z,w,h,color='#c9c3b3',d=.16,edge=BRZ):
    """Blank sign panel in a metal frame."""
    bx(f,x-w/2,x+w/2,0,d,z,z+h,edge,'metal','b');q(f,x-w/2+.07,x+w/2-.07,z+.07,z+h-.07,d+.012,color,'paint')
def awning(f,x0,x1,z,out=1.2,drop=.7,color='#5b6b5d',slot='metal_panel'):
    """Sloped canopy on a wall; z is its top."""
    P=[(x0,-out,z-drop),(x1,-out,z-drop),(x1,-.01,z),(x0,-.01,z)];f.poly(P,slot,color);f.poly([(x0,-.01,z-drop-.12),(x1,-.01,z-drop-.12),(x1,-out,z-drop-.12),(x0,-out,z-drop-.12)],slot,shade(color,.8))
    f.poly([(x0,-out,z-drop-.12),(x1,-out,z-drop-.12),(x1,-out,z-drop),(x0,-out,z-drop)],slot,shade(color,.92))
    f.poly([(x0,-.01,z-drop-.12),(x0,-out,z-drop-.12),(x0,-out,z-drop),(x0,-.01,z)],slot,shade(color,.9));f.poly([(x1,-out,z-drop-.12),(x1,-.01,z-drop-.12),(x1,-.01,z),(x1,-out,z-drop)],slot,shade(color,.9))
def pack(f,x,z,color=BRZ):
    """Wall light of the kind used on the backs of shops."""
    bx(f,x-.17,x+.17,0,.2,z,z+.24,color,'metal','b');q(f,x-.13,x+.13,z+.03,z+.13,.206,'#e8dcae','lit_glass')
def bollard(f,x,d,z=None,color=YEL):
    z=f.g(x,d) if z is None else z;f.tube((x,-d,z-.3),(x,-d,z+1.0),.085,n=8,slot='metal',color=color)
def gas(f,x):
    """Gas meter and its pipe."""
    z=f.g(x)+.55;f.tube((x-.25,-.16,z-.8),(x-.25,-.16,z+.3),.03,n=6,slot='metal',color='#8b9092',caps=False);bx(f,x-.12,x+.22,.06,.3,z-.12,z+.24,'#9aa0a0','metal','');f.tube((x-.25,-.16,z+.3),(x+.05,-.16,z+.3),.025,n=6,slot='metal',color='#8b9092',caps=False);f.tube((x+.05,-.16,z+.24),(x+.05,-.16,z+.3),.034,n=6,slot='metal',color='#8b9092',caps=False)
def transformer(m,u,v,z,w=1.6,d=1.4,h=1.5):
    m.box(u-w/2-.3,u+w/2+.3,v-d/2-.3,v+d/2+.3,z-.5,z+.08,'concrete',PAD,'d');m.box(u-w/2,u+w/2,v-d/2,v+d/2,z+.08,z+h,'metal','#56684f','d')
def ladder(f,x,z0,z1,color=ALU):
    """Fixed roof ladder."""
    for t in (-.22,.22):f.tube((x+t,-.16,z0),(x+t,-.16,z1+.9),.022,n=5,slot='metal',color=color,caps=False)
    n=int((z1-z0)/.34)
    for i in range(1,n+1):f.tube((x-.22,-.16,z0+i*.34),(x+.22,-.16,z0+i*.34),.014,n=4,slot='metal',color=color,caps=False)
def dock(f,o,z=None,pad='#3a3b3b'):
    """Black seal round a loading door, bumpers and a plate below it."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];g_=f.g((x0+x1)/2,.6)
    bx(f,x0-.38,x0-.02,0,.3,z0+.1,z1+.3,pad,'metal','b');bx(f,x1+.02,x1+.38,0,.3,z0+.1,z1+.3,pad,'metal','b');bx(f,x0-.02,x1+.02,0,.3,z1+.02,z1+.3,pad,'metal','blr')
    if z0-g_>.45:
        for x in (x0+.05,x1-.35):bx(f,x,x+.3,0,.16,z0-.42,z0-.06,pad,'metal','b')
        bx(f,x0+.45,x1-.45,0,.06,z0-.4,z0-.02,'#71766f','metal','b')
def slab(f,x0,x1,d,z,color=PAD):
    """Pavement strip beside the wall, following nothing: z is its top."""
    bx(f,x0,x1,0,d,z-.6,z,color,'concrete','bd')
def ptac(f,ops,color='#8d8f8a',only=None):
    """Hotel room air conditioner grilles under the windows."""
    for o in ops:
        if o.get('door') or not o.get('ac'):continue
        c=(o['x0']+o['x1'])/2;z=o['z0'];bx(f,c-.54,c+.54,0,.07,z-.52,z-.1,color,'metal','b')
        for i in range(1,4):q(f,c-.5,c+.5,z-.52+i*.105-.012,z-.52+i*.105+.012,.075,shade(color,.7),'metal')

# ---- roofs
def unit(m,u,v,z,w,d,h,lod=0,color='#a7aaa6'):
    """Packaged roof unit on a curb: hood on one end, fans on top, louvres on the sides."""
    if lod:m.box(u-w/2,u+w/2,v-d/2,v+d/2,z,z+h,'metal_panel',color,'d');return
    m.box(u-w/2+.08,u+w/2-.08,v-d/2+.08,v+d/2-.08,z,z+.22,'metal',DARK,'du');m.box(u-w/2,u+w/2,v-d/2,v+d/2,z+.22,z+h-.08,'metal_panel',color,'')
    a=w>=d;L_=max(w,d);k=max(1,round(L_/1.6));r=min(min(w,d)*.32,L_/k*.36)
    for i in range(k):
        t=-L_/2+L_*(i+.5)/k;p=(u+t,v) if a else (u,v+t);m.tube((*p,z+h-.08),(*p,z+h),r,n=10,slot='metal',color=DARK)
    if a:
        for s_ in (-1,1):y=v+s_*(d/2+.012);P=[(u-w*.4,y,z+.45),(u+w*.05,y,z+.45),(u+w*.05,y,z+h-.3),(u-w*.4,y,z+h-.3)];m.poly(P if s_<0 else P[::-1],'metal','#6d716f')
    else:
        for s_ in (-1,1):x=u+s_*(w/2+.012);P=[(x,v-d*.4,z+.45),(x,v+d*.05,z+.45),(x,v+d*.05,z+h-.3),(x,v-d*.4,z+h-.3)];m.poly(P if s_>0 else P[::-1],'metal','#6d716f')
def fan(m,u,v,z,h=.7,r=.36,color='#b4b7b3'):
    """Mushroom exhaust fan."""
    m.box(u-r*.8,u+r*.8,v-r*.8,v+r*.8,z,z+h*.4,'metal','#8a8d8a','d');m.tube((u,v,z+h*.4),(u,v,z+h*.72),r,r,10,'metal',color);m.tube((u,v,z+h*.72),(u,v,z+h),r*1.15,r*.45,10,'metal',color)
def pipes(m,P,z,h=.5,r=.06):
    for u,v in P:m.tube((u,v,z-.05),(u,v,z+h),r,n=7,slot='metal',color='#d2d2cc')
def hatch(m,u,v,z):
    m.box(u-.55,u+.55,v-.75,v+.75,z,z+.4,'metal',ALU,'d')
def split(poly,planes,*a,**k):
    """One Body for each separate piece of an outline."""
    return [Body(p,planes,*a,**k) for p in parts(poly)]
def pyramid(cx,cy,half,deg,eave,rise,**k):
    """Four-sided roof on a square that is turned by deg; eave is the height at the edge, half the distance to it."""
    P=[];t0=math.radians(deg)
    for i in range(4):
        t=t0+i*math.pi/2;a,b=math.cos(t),math.sin(t);P.append((-rise*a,-rise*b,eave+rise*(half+a*cx+b*cy)))
    c=[(cx+half*math.sqrt(2)*math.cos(t0+math.pi/4+i*math.pi/2),cy+half*math.sqrt(2)*math.sin(t0+math.pi/4+i*math.pi/2)) for i in range(4)]
    return Body(c,P,**k)
def cased(f,ops,color,w=.13,d=.045,slot='stucco'):
    """Raised plaster frames round windows."""
    for o in ops:
        if o.get('door') or o['x1']-o['x0']<.5:continue
        x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];bx(f,x0-w,x0-.004,0,d,z0,z1,color,slot,'bdu');bx(f,x1+.004,x1+w,0,d,z0,z1,color,slot,'bdu');bx(f,x0-w,x1+w,0,d+.03,z1+.004,z1+.004+w,color,slot,'b');bx(f,x0-w-.03,x1+w+.03,0,d+.05,z0-w*.9,z0-.004,color,slot,'b')
def barn_door(f,x,w,z0,h,color,trim,track=0,d=.09):
    """Plank door hung in front of the wall, with a frame and a cross on each leaf; track: how far its rail runs on to the right."""
    n=max(1,round(w/1.9))
    for i in range(n):
        a=x-w/2+w*i/n+.01;b=a+w/n-.02;bx(f,a,b,0,d,z0,z0+h,color,'board_batten','b')
        for p,q_ in ((z0+.004,z0+.14),(z0+h-.14,z0+h-.004)):bx(f,a+.004,b-.004,d,d+.03,p,q_,trim,'wood','b')
        for p,q_ in ((a+.004,a+.13),(b-.13,b-.004)):bx(f,p,q_,d,d+.03,z0+.144,z0+h-.144,trim,'wood','bdu')
        for s in (1,-1):
            P=[(a+.13,z0+.14),(a+.27,z0+.14),(b-.13,z0+h-.14),(b-.27,z0+h-.14)];P=P if s>0 else [(a+b-u,z) for u,z in P[::-1]];f.poly([(u,-d-(.02 if s>0 else .025),z) for u,z in P],'wood',trim)
    if track:bx(f,x-w/2-.2,x+w/2+track,0,d+.05,z0+h+.02,z0+h+.16,'#4a4a48','metal','b')
def boards(f,L,ops,color,z0):
    """Like trimmed(), but no corner board at an inside corner, and none that stands higher than the roof over it."""
    trimmed(f,L,ops,color,z0,corner=False);a,b=f.ends
    for x0,x1,e,seam in ((a+.002,a+.13,a<.05,f.seam[0]),(b-.13,b-.002,L-b<.05,f.seam[1])):
        if not e or seam:continue
        lo=max(z0,at(f.low,x0),at(f.low,x1));hi=min(at(f.top,x0),at(f.top,x1))-.02
        if hi>lo+.3:bx(f,x0,x1,0,.03,lo,hi,color,'wood','bdu')
