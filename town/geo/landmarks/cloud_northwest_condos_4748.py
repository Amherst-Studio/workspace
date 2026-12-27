"""House and long metal-roofed workshop under one record in North Amherst (toa-4748). A home: outside only.

LOOKS UNPROVEN: no picture of any wall was found (see out/research/toa-4748.md).
SEEN (state aerials of 2021 and 2025, from above only): dark shingle roof with a cross gable and a chimney on the house, a porch strip at its
 road end; the long building's white metal roof (green on its older western part in 2021), a unit on the ridge, light aprons on its south side.
MEASURED (public laser scan of spring 2024, same ground datum as 2015; the 2015 scan shows the buildings that stood before): every roof plane.
 House: hipped main roof (ridge 9.7, slope .62), cross gable 8.55, east wing 8.45 with a hipped end, two lean-tos about 4 m, west porch roof.
 Long building: one north slope (.49) from a ridge of 7.0 in the west part and 7.8 in the deeper east part, south eaves 4.4 and 2.6 m.
INFERRED: two floors in the house; three vehicle doors in the west part behind the aprons; a barn or workshop use.
INVENTED: every wall, window and door, all wall and trim colours, porch posts and steps, sheet ribs, lamps, meters, pipes, downspouts.
SEAT: 0; the game ground lies up to .5 m under the floor along the long building, the walls go down to -1 m.
"""
import os,sys,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_gateways import *

NAME='cloud_northwest_condos_4748';IDS=['toa-4748'];A=-3.3;SEAT={'toa-4748':0.}
WHT='#d6d5cc';TR='#e8e6dc';RF='#47484c';RFL='#515256';BRICK='#86503f';STN='#837d74';LEAF='#3f4f47';LEAF2='#6a3b30'
MET='#c3c5bf';MRF='#e0e2df';MTR='#8d918c';BASE='#97948b';GDOOR='#dbdbd3';MDOOR='#66717a'
GL=('#2a373e','#404d54','#303b3f','#262f35','#565f62')

def ground_(id_,ring,seat):
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-northwest-condos.txt');s=open(p).read().split(f'## {id_}\n')[1].split('## ')[0]
    up=float(re.search(r'raised (-?[\d.]+)',s).group(1))
    return slope(ring,{int(k):[float(x)+up for x in r.split()] for k,r in re.findall(r'edge (\d+) .*?: (.*)',s)},seat)

# ---------------------------------------------------------------- roofs, from the scan of 2024
def bodies():
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.2)
    hip=Body((-27.45,-18.6,-4.25,5.45),[(0,.62,6.75+.62*4.25),(0,-.62,6.75+.62*5.45),(.62,0,6.75+.62*27.45),(-.55,0,9.75-.55*22.2)],**H)
    xg=Body((-22.5,-17.05,-4.3,5.65),[(.6,0,8.55+.6*19.6),(-.6,0,8.55-.6*19.6)],**H)
    wing=Body((-18.7,-11.1,-2.55,3.45),[(0,.62,6.8+.62*2.35),(0,-.62,6.8+.62*3.25),(-.63,0,7.0-.63*11.2)],**dict(H,color=RFL))
    ls=Body((-17.5,-11.1,-4.25,-2.3),[(0,.31,4.47+.31*2.3)],**H)
    ln=Body((-17.5,-11.1,3.2,5.75),[(0,-.33,4.68+.33*3.25)],**H)
    por=Body((-30.0,-27.1,-4.55,5.2),[(.32,0,13.42),(0,.3,5.17),(0,-.3,5.36)],**H)
    M=dict(slot='metal_panel',color=MRF,trim=MTR,thick=.16)
    bw=Body((-4.85,9.95,-1.2,9.75),[(0,.485,4.97),(0,-.49,9.07)],**M)
    be=Body((9.95,30.15,-8.3,9.75),[(0,.485,6.6),(0,-.49,9.07)],**M)
    return hip,xg,wing,ls,ln,por,bw,be

# ---------------------------------------------------------------- small things
def splash(f,o,z0,color,seed=0):
    """Rain splash and dirt along the foot of a wall."""
    r=random.Random(seed);a,b=f.ends
    for p,s in free(f,o,a+.02,b-.02,z0,z0+.4):
        x=p
        while x<s-.15:
            w=min(r.uniform(.4,1.1),s-x);h=r.uniform(.04,.16)
            f.poly([(x,-.018,z0),(x+w,-.018,z0),(x+w*.8,-.018,z0+h),(x+w*.25,-.018,z0+h*.7)],'paint',shade(color,r.uniform(.91,.96)));x+=w
def streaks(f,x0,x1,z,color,seed,n=2,d=.009):
    r=random.Random(seed)
    for i in range(n):
        x=r.uniform(x0,x1);w=r.uniform(.03,.08)
        f.poly([(x-w/2,-d-i*.011,z-r.uniform(.4,.9)),(x+w/2,-d-i*.011,z-r.uniform(.3,.8)),(x+w,-d-i*.011,z),(x-w,-d-i*.011,z)],'paint',shade(color,.93))

def draw(m,b,lod,pieces):
    g=ground_(IDS[0],uv(b['ring'],A),0.)
    hip,xg,wing,ls,ln,por,bw,be=bodies()
    def Z(name,u0,u1,v0,v1,bod,**k):return dict(name=name,poly=shp.geometry.polygon.orient(box(u0,v0,u1,v1)),deck=0,top=.4,roof=True,o=dict(bodies=bod,**k))
    zones=[Z('main',-27.1,-21.9,-3.9,5.15,[hip]),Z('cross',-21.9,-17.5,-3.95,5.4,[hip,xg]),
           Z('wing',-17.5,-11.4,-2.3,3.2,[wing]),Z('ls',-17.5,-11.4,-3.9,-2.3,[ls]),Z('ln',-17.5,-11.4,3.2,5.4,[ln]),
           Z('porch',-29.7,-27.1,-4.1,4.8,[por],open=True),
           Z('bw',-4.55,10.2,-.85,9.4,[bw,be]),Z('be',10.2,29.85,-7.95,9.4,[be])]

    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);ground_wall=nb is None or nb['o'].get('open')
        lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        fits=lambda t,w:lo+w/2+.14<t<hi-w/2-.14
        barn=n in('bw','be')
        def win(t,w,z0,z1,bars=(1,1),fr=None,**k):
            if fits(t,w):o.append(shop(X(t),w,z0,z1,*bars,fr or TR,glass=GL[int(abs(t*3+z0*2))%5],depth=.13,case=(MTR if barn else TR),**k))
        def man(t,z0,leaf=LEAF,glass=False,w=.95,**k):
            if fits(t,w):o.append(door(X(t),z0,w,2.1,leaf,TR,glass,case=(MTR if barn else TR),**dict(dict(nostep=barn),**k)))
        def gar(t,w,h,leaf=GDOOR,light=None,z0=.04):
            if fits(t,w):o.append(dict(roll(X(t),w,z0,z0+h,leaf,light=light,case=MTR),nostep=True))
        F1=(1.25,2.75);F2=(4.3,5.7)
        if n=='main':
            if s=='W':
                if ground_wall:
                    man(.4,.47,LEAF2,True,1.0,nostep=True)
                    for t in (-2.5,3.1):win(t,.95,*F1)
                for t in (-2.2,.5,3.2):win(t,.9,4.95,6.25)
            elif s=='S':
                for t in (-25.6,-23.2):win(t,.95,*F1);win(t,.95,*F2)
            elif s=='N':
                for t in (-25.6,-23.2):win(t,.95,*F1);win(t,.95,*F2)
        elif n=='cross':
            if s=='S':
                for t in (-20.8,-18.7):win(t,.9,*F1);win(t,.9,*F2)
                win(-19.7,.65,6.85,7.7,(1,0))
            elif s=='N':
                for t in (-20.8,-18.7):win(t,.9,*F1);win(t,.9,*F2)
                win(-19.7,.65,6.85,7.7,(1,0))
            elif s=='E' and L>1.3:win(lo+L/2,.7,4.9,5.9)
        elif n=='wing':
            if s=='E':win(-.9,.85,1.25,2.7);win(1.8,.85,1.25,2.7);win(.45,.85,4.6,5.9)
            elif s in 'SN':
                for t in (-16.0,-13.2):win(t,.8,4.95,6.1)
        elif n=='ls':
            if s=='S':
                man(-13.15,.12,LEAF,True)
                for t in (-16.2,):win(t,.95,1.2,2.65)
                win(-14.9,.6,1.5,2.6,(0,1))
            elif s=='E':win(lo+L/2,.6,1.4,2.6,(0,1))
        elif n=='ln':
            if s=='N':
                win(-15.9,.95,1.2,2.65);win(-12.9,.95,1.2,2.65);man(-14.35,.12,LEAF2)
        elif n=='bw':
            if s=='S':
                for t in (.35,3.85,7.35):gar(t,3.0,3.2,light=1)
                man(-2.6,.05,MDOOR)
            elif s=='W':
                man(1.0,.05,MDOOR);win(3.9,1.2,1.3,2.3,(1,0));win(6.4,1.2,1.3,2.3,(1,0))
            elif s=='N':
                for t in (-2.4,1.6,5.6,9.0):win(t,1.1,1.6,2.6,(1,0))
        elif n=='be':
            if s=='E':
                gar(-.9,4.0,3.7,shade(GDOOR,.93));man(3.0,.05,MDOOR)
                win(5.6,1.2,1.4,2.4,(1,0));win(-5.3,1.2,1.0,1.9,(1,0))
            elif s=='S':
                for t in (13.0,17.0,23.0,26.8):win(t,1.3,1.05,2.05,(1,0))
                man(20.1,.05,MDOOR)
            elif s=='N':
                for t in (13.4,18.2,23.0,27.4):win(t,1.1,1.6,2.6,(1,0))
            elif s=='W' and ground_wall:
                if L>5:man(-2.3,.05,MDOOR);win(-5.4,1.2,1.0,1.95,(1,0))

        def dress(f,L,o):
            if lod or L<.5:return
            top=min(at(f.top,.06),at(f.top,L-.06,False))
            a,e=f.ends
            has=lambda t,r=.3:r<X(t)<L-r
            if barn:
                joints(f,o,.6,max(at(f.low,L/2),.38) if not ground_wall else .38,top-.04,shade(MET,.9),.035)
                if ground_wall:
                    band(f,o,-1.0,.36,BASE,.035,'concrete');band(f,o,.36,.42,MTR,.05,'metal')
                    splash(f,o,.42,MET,int(abs(p0[0]*7+p0[1])))
                    r=random.Random(int(abs(p0[0]*13+p0[1]*3)))
                    for x0,x1 in free(f,o,a+.3,e-.3,1.0,top-.1):
                        x=x0+r.uniform(.6,2.0)
                        while x<x1-.3:streaks(f,x,x+.4,top-.08,MET,int(x*31),2);x+=r.uniform(2.5,4.5)
                for x in (.0,L-.14):
                    if not f.seam[0 if x==0 else 1]:
                        z0=max(at(f.low,x),at(f.low,x+.14),.0 if ground_wall else -1);z1=min(at(f.top,x),at(f.top,x+.14))-.04
                        if z1-z0>.4:bx(f,x+.001,x+.139,0,.045,z0,z1,MTR,'metal','b')
                for w in o:
                    if w.get('door') and not w.get('roll') and ground_wall:
                        cx=(w['x0']+w['x1'])/2;bx(f,cx-.75,cx+.75,0,.7,f.g(cx,.5)-.5,w['z0']-.015,'#a5a297','concrete','bd')
                    if w.get('roll'):
                        cx=(w['x0']+w['x1'])/2;W_=w['x1']-w['x0']
                        bx(f,w['x0']-.2,w['x1']+.2,0,(1.6 if n=='bw' else .7),f.g(cx,.8)-.5,.025,'#aeaba2','concrete','bd')
                        last=w['x1']>max(v['x1'] for v in o if v.get('roll'))-.01
                        for x in (w['x0']-.25,)+((w['x1']+.25,) if last else ()):
                            if .15<x<L-.15:bollard(f,x,.3,f.g(x,.3))
                    elif not w.get('door'):streaks(f,w['x0'],w['x1'],w['z0']-.08,MET,int(w['x0']*9),2,d=.012)
            else:
                trimmed(f,L,o,TR,.45 if ground_wall else -9)
                if ground_wall:
                    z0=.3
                    band(f,o,-1.0,z0,STN,.02,'stone');splash(f,o,.46,WHT,int(abs(p0[0]*11+p0[1]*5)))
                if top>5.5:
                    band(f,o,top-.28,top-.03,TR,.04,'wood',x0=a+.14,x1=e-.14)
                for w in o:
                    if not w.get('door') and w['z0']>1 and w['z1']<6.6:streaks(f,w['x0'],w['x1'],w['z0']-.1,WHT,int(w['x0']*17+w['z0']),2)
            # ---- things on particular walls
            if n=='main' and s=='W' and ground_wall:
                if has(1.45):lamp(f,X(1.45),2.3)
            if n=='main' and s=='S':
                spout(f,.3 if X(-26.8)<L/2 else L-.3,top-.25,TR)
                if has(-22.3):meter(f,X(-22.3))
            if n=='main' and s=='N':
                if has(-24.4):hood(f,X(-24.4),.7)
                spout(f,.3,top-.25,TR)
            if n=='cross' and s=='S':
                spout(f,L-.25,top-.3,TR)
                if has(-19.7):hood(f,X(-19.7),.6)
            if n=='cross' and s=='N':spout(f,.25,top-.3,TR)
            if n=='wing' and s=='E':
                if has(.45):lamp(f,X(.45),2.2)
                louvre(f,X(.45),.5,6.3,6.75) if top>6.95 else None
            if n=='ls' and s=='S':
                if has(-12.2):lamp(f,X(-12.2),2.3)
                if has(-17.0,.55):condenser(f,X(-17.0))
                spout(f,L-.2,top-.25,TR)
            if n=='ln' and s=='N':
                if has(-13.4):lamp(f,X(-13.4),2.3)
                if has(-11.9):gas(f,X(-11.9))
            if n=='bw' and s=='S':
                for t in (2.1,5.6,9.3):
                    if has(t):pack(f,X(t),3.7)
                if has(-1.6):lamp(f,X(-1.6),2.45)
                if has(-4.0):meter(f,X(-4.0),n=2)
                spout(f,.22,top-.22,MTR)
            if n=='bw' and s=='W':
                if has(2.0):lamp(f,X(2.0),2.45)
                louvre(f,X(4.25),.9,5.2,6.1)
            if n=='bw' and s=='N':
                for t in (-4.3,3.6,9.9):
                    if .2<X(t)<L-.2:spout(f,X(t),None,MTR)
            if n=='be' and s=='E':
                louvre(f,X(2.45),1.0,5.7,6.6);pack(f,X(-.9),4.1)
                if has(3.9):lamp(f,X(3.9),2.45)
                w=[w for w in o if w.get('roll')]
                if w:bx(f,w[0]['x0']-.3,w[0]['x1']+.3,0,.2,w[0]['z1']+.03,w[0]['z1']+.16,'#54554f','metal','b')
            if n=='be' and s=='S':
                if has(21.0):lamp(f,X(21.0),2.35)
                for t in (10.6,15.0,21.6,29.4):
                    if .2<X(t)<L-.2:spout(f,X(t),top-.15,MTR)
                if has(28.0,.6):condenser(f,X(28.0))
            if n=='be' and s=='N':
                for t in (10.6,20.5,29.5):
                    if .2<X(t)<L-.2:spout(f,X(t),None,MTR)
                if has(15.8):gas(f,X(15.8))
        if barn:return dict(color=MET,slot='metal_panel',ops=o,extra=dress)
        return dict(color=WHT,slot='clapboard',ops=o,extra=dress)
    B=stand(m,zones,lod,-1.0,look,cope=TR,g=g)

    # ---- chimney, roof unit
    stack(m,-18.05,.75,7.6,9.85,.72,.55,lod,BRICK)
    zr=be.z(20.3,2.3)
    m.box(19.9,20.7,1.7,2.95,zr-.45,zr+.12,'metal','#6d716f','d');unit(m,20.3,2.33,zr+.1,1.05,1.6,9.0-zr-.1,lod)
    # ---- porch: deck, posts, beam, steps
    floor(m,(-29.65,-27.1,-3.95,4.6),.45,-.6,'#77736a','wood','#6d695f')
    for v in (-3.8,-1.05,1.85,4.45):
        z1=por.z(-29.5,v)-.34
        if lod:m.box(-29.56,-29.44,v-.06,v+.06,.45,z1+.1,'wood',TR,'du')
        else:posts(m,[(-29.5,v)],.45,z1+.12,.075,TR)
    if lod:return
    # beam under the porch eave
    m.box(-29.58,-29.42,-3.85,4.5,3.42,3.6,'wood',TR,'')
    for v in (-3.82,4.47):m.box(-29.42,-27.1,v-.07,v+.07,3.42,3.6,'wood',TR,'')
    for a_,b_ in (((-29.5,-3.8),(-29.5,-1.05)),((-29.5,1.85),(-29.5,4.45)),((-27.15,-3.82),(-29.4,-3.82)),((-29.4,4.47),(-27.15,4.47))):
        balustrade(m,a_,b_,.45,.85,TR,.16)
    face(m,(-29.65,1.5),(-29.65,-.7),lambda f,L:stair(f,L/2,L,.45,g(-30.2,.4),0,False))
    # ---- back step at the south door
    face(m,(-14.3,-3.9),(-12.0,-3.9),lambda f,L:bx(f,0,L,0,.75,-.7,.1,'#a5a297','concrete','bd'))
    # ---- gutters
    for u0,u1,v,out,bd in ((-27.45,-22.5,-4.25,-1,hip),(-27.45,-22.5,5.45,1,hip),(-16.9,-11.15,-4.25,-1,ls),(-16.9,-11.15,5.75,1,ln)):
        gutter(m,u0,u1,v,bd.z((u0+u1)/2,v)-.04,out,'#d8d6ce',.11,.11)
    for u0,u1,v,out,bd in ((-4.85,9.85,-1.2,-1,bw),(10.0,30.15,-8.3,-1,be),(-4.85,30.15,9.75,1,be)):
        gutter(m,u0,u1,v,bd.z((u0+u1)/2,v)-.05,out,MTR,.13,.13)
    # ---- ridge caps
    ridgecap(m,-22.4,-22.0,.6,9.74,.62,shade(RF,.85),.2)
    ridgecap(m,-17.0,-13.4,.45,8.48,.62,shade(RF,.85),.2)
    ridgecap(m,-4.83,9.85,4.27,7.04,.487,'#c9ccc9',.22,'metal')
    ridgecap(m,9.92,19.75,2.45,7.82,.487,'#c9ccc9',.22,'metal');ridgecap(m,20.85,30.13,2.45,7.82,.487,'#c9ccc9',.22,'metal')
    # ---- ribs of the metal roof
    u=-4.3
    while u<30.0:
        east=u>10.2;bd=be if east else bw;vr=2.45 if east else 4.25;v0=-8.28 if east else -1.18
        for a_,c in ((v0,vr-.24),(vr+.24,9.72)):
            if east and 19.7<u<20.9 and a_<2<c:c=1.5
            if a_<vr<c:c=vr
            m.poly([(u-.02,a_,bd.z(u,a_)+.02),(u+.02,a_,bd.z(u,a_)+.02),(u+.02,c,bd.z(u,c)+.02),(u-.02,c,bd.z(u,c)+.02)],'metal',shade(MRF,.9))
        u+=.92
    vents(m,B,[(-24.6,2.6),(-15.2,1.7)],.35,.055)

draw.angle=A
build=turned(draw)
