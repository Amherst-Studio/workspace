"""Newman Catholic Center on Thatcher Road, University of Massachusetts Amherst, opened in August 2023.
Read: 19,000 square feet on two storeys, L-shaped, chapel in a wing of its own, student wing with cafe, floor-to-ceiling windows towards a garden,
 timber columns and beams in the student wing, stained glass of the old chapel used again (CBT Architects); white brick on the chapel, white
 masonry on the wing, rain garden in front (Amherst Indy on the planning board, 2020); flat roof on the wing (OpenStreetMap).
Measured in the public laser scan of 14 May 2024: wing 8.65 m; chapel roof that falls evenly from 11.95 m in the west to 9.2 m in the east, with
 its south-west corner folded up to 13.4 m; western 3 m of the wing under slats, a quarter of the laser pulses fall through to the ground;
 three groups of roof units; ledge between the storeys on the garden side. The outline in the map lies .6 m north of the building in the scan.
Inferred: the main door is in the corner between the two wings, where the path in the map ends, a second one on the north side in the same way.
Invented: number, width and colours of the stained glass windows, windows of the north and east side, small cross, colours of metal and timber."""
from cloud_newer_common import *
NAME,IDS='cloud_extra_newman',[]
ORIGIN=(-574.0,308.5);ZERO=-15.76;A=-19.0;SHIFT=(-.3,.6)
RING,_z=outline('map 26465',ORIGIN);GROUND=[z-ZERO for z in _z]
g=turned_ground(RING,GROUND,A)
WB,WM='#dedbd2','#d3d0c7';WM2='#c4c1b8';DK='#33373a';TI='#a87a4e';GLS='#3f545c';GLZ=('#3d5158','#465c64','#364950','#4e656d')
SG=['#64353a','#354d70','#8c7240','#456350','#594768','#3b6a75','#7f4d33','#303d5a']
TOP=8.6;UW=-20.4;F2=4.35

def draw(M_,b,lod,pieces):
    m=Mesh();WALLS.clear();r=square([(round(x,2),round(y,2)) for x,y in uv(b['ring'],A)])
    k=.169;main=Body([(1.5,-20.45),(5.15,-20.45),(5.15,-21.4),(15.35,-21.4),(15.35,-18.75),(19.15,-18.75),(19.15,8.55),(1.5,8.55)],[(-k,0,11.83+k*2.7)],'roof_membrane','#c6c8c4','#8d9294',.32)
    tip=Body((1.5,6.6,-20.45,-14.4),[(-.53,-.30,13.55-.53*-1.6-.30*20.0)],'roof_membrane','#c6c8c4','#8d9294',.32)
    dk=('roof_membrane','#c6c8c4')
    Z=tile(r,[('chapel',(1.75,25,-30,8.4),8.6,dict(bodies=[main,tip])),('porch',(-30,UW,-10,30),TOP,dict(open=True))],('wing',TOP,dict(par=.22,decks=dk)))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];X=along(s,p0);t=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;gz=lambda x:g(p0[0]+t[0]*x+t[1]*.4,p0[1]+t[1]*x-t[0]*.4);ops=[]
        fr=dict(frame=DK,sill=False,head=None)
        if n=='chapel':
            if nb is not None and nb['name']!='porch':return dict(color=WB,slot='brick',ops=())
            st=[]                                                            # stained glass: tall, narrow, in groups
            if L>18:st=[(X(v),1.15,1.5,9.0 if s=='W' else 7.6) for v in ((-17.6,-15.2,-10.4,-8.0,-3.2,-.8) if s=='W' else (-15.4,-13.0,-8.2,-5.8,-1.0,1.4,5.6))]
            elif s=='S' and L>8:st=[(X(u),1.15,1.5,7.3) for u in (7.4,9.6)]+[(X(12.9),1.15,1.5,7.3)]
            ops=[W(x,w,a,c,bars=(0,0),depth=.3,glass='#2b3338',**fr) for x,w,a,c in st if .7<x<L-.7]
            dr=[]
            if s=='S' and L<5:
                x=L/2;z0=round(gz(x)+.08,2);ops.append(W(x,1.0 if t and p0[0]>10 else 1.9,z0,z0+2.35,door=True,leaf='#5d4a3a',depth=.3,**fr));dr.append((x,z0))
            def fn(f,L,o):
                for i,(x,w,a,c) in enumerate(st):
                    if not .7<x<L-.7:continue
                    y=-.235 if not lod else .035
                    if lod:q(f,x-w/2,x+w/2,a,c,y,'#5a5560','glass');continue
                    q(f,x-w/2,x+w/2,a,c,-.25,'#26292b','metal')
                    for j in range(9):
                        for e in (0,1):
                            u0=x-w/2+.06+e*(w/2-.03);h=(c-a-.1)/9;q(f,u0,u0+w/2-.09,a+.08+j*h,a+.02+(j+1)*h,y,SG[(i*3+j*(5 if e else 3)+e*2)%8],'glass')
                if not lod:
                    if L>8:bx(f,0,L,0,.03,F2,F2+.07,WM2,'brick')
                    for x,z0 in dr:canopy(f,x-1.4,x+1.4,1.3,z0+2.55,DK,.16)
                    if s=='S' and p0[0]<3:                                  # a plain cross on the folded corner
                        x=L/2;bx(f,x-.07,x+.07,.05,.13,7.0,10.2,DK,'metal','');bx(f,x-.75,x+.75,.06,.12,9.0,9.14,DK,'metal','')
            return dict(color=WB,slot='brick',ops=ops,base=(.32,'stone','#8f8d87'),extra=fn)
        if nb is not None and nb['name']=='chapel':return None if nb else None
        big=(s=='S') or (s=='W' and p0[0]<-15)
        if big:                                                             # glass from floor to ceiling, timber behind and before it
            main_=s=='S' and p0[0]>-6 and L<8
            def fn(f,L,o):
                z0=max(gz(.3),gz(L-.3),0)+.14;nx=max(3,round(L/1.45));e=.25
                curtain(f,e,L-e,z0,F2-.15,nx,(z0+2.6,),DK,GLZ,y=-.05,lod=lod,seed=2,depth=.14)
                curtain(f,e,L-e,F2+.35,TOP-.35,nx,(F2+1.3,),DK,GLZ,y=-.05,lod=lod,seed=5,depth=.14)
                if s=='S' and not main_:f.box(-.05,L+.02,-.95,0,F2-.12,F2+.12,'metal_panel',DK,'b');f.box(-.05,L+.02,-1.1,0,TOP-.12,TOP+.2,'metal_panel',WM2,'b')
                if lod:return
                if main_:
                    x=L*.5;doors(f,x,z0);f.box(.05,L-.05,-2.2,0,z0+2.72,z0+2.94,'metal_panel',DK,'b')
                    for i in range(7):y=-2.05+i*.3;f.box(.1,L-.1,y,y+.06,z0+2.62,z0+2.72,'wood',TI,'u')
                elif s=='S':
                    k=5
                    for i in range(k):x=.15+(L-.5)*i/(k-1);f.box(x-.02,x+.2,-.93,-.7,-.5,F2-.12,'wood',TI,'du');f.box(x-.02,x+.2,-.93,-.7,F2+.12,TOP-.12,'wood',TI,'du')
                else:doors(f,X(3.0),z0)
            return dict(color=WM,slot='stone',ops=(),base=(.32,'stone','#8f8d87'),extra=fn)
        k=max(1,round(L/3.2)) if L>3 else 0;dx=X(-7.0) if s=='N' and p1[0]<-6 and p0[0]>0 else None
        xs=[(i+.5)*L/k for i in range(k)];w=1.7
        for i,x in enumerate(xs):
            if dx is None or abs(x-dx)>1.9:ops.append(W(x,w if i%3 else 1.1,.95,3.55,bars=(1,0),depth=.2,glass=GLS,**fr))
            ops.append(W(x,w if i%3 else 1.1,F2+1.0,TOP-.75,bars=(1,0),depth=.2,glass=GLS,**fr))
        if dx is not None:z0=round(gz(dx)+.08,2);ops.append(W(dx,1.9,z0,z0+2.35,door=True,leaf='#3a4043',depth=.25,**fr))
        def fn(f,L,o):
            if lod:return
            bx(f,0,L,0,.03,F2-.02,F2+.1,WM2,'stone')
            for i,x in enumerate(xs):
                if i%3 and (dx is None or abs(x-dx)>1.9):bx(f,x-w/2,x+w/2,0,.04,3.6,F2+.95,DK if i%3==1 else TI,'metal_panel')
            if dx is not None:canopy(f,dx-1.6,dx+1.6,1.7,z0+2.55,DK,.18)
        return dict(color=WM,slot='stone',ops=ops,base=(.32,'stone','#8f8d87'),extra=fn)
    stand(m,Z,lod,-1.6,look,cope='#8d9294',g=g)
    # ---- the porch towards Thatcher Road: white posts, beams, slats with gaps
    u0,u1,v0,v1=-23.55,UW-.02,-1.0,18.05
    if lod:m.box(u0,u1,v0,v1,TOP-.15,TOP+.1,'metal_panel','#b9b7b0','')
    else:
        m.box(u0,u0+.3,v0,v1,TOP-.35,TOP+.2,'metal_panel',WM2,'')
        for v in (v0,v1-.3):m.box(u0+.3,u1,v,v+.3,TOP-.35,TOP+.2,'metal_panel',WM2,'l')
        n=44
        for i in range(n):v=v0+.42+(v1-v0-.84)*(i+.5)/n;m.box(u0+.3,u1,v-.07,v+.07,TOP-.1,TOP+.08,'wood',TI,'lr')
    for i in range(6):
        v=v0+.02+(v1-v0-.34)*i/5;m.box(u0+.02,u0+.28,v,v+.3,-1.7,TOP-.35,'metal_panel',WM2,'du')
        if not lod and 0<i<5:m.box(u0+.3,u1,v+.05,v+.25,TOP-.4,TOP-.1,'wood',TI,'lr')
    zt=max(g(UW,3),g(UW,15),0)+.1
    if not lod:m.box(u0-.1,u1,v0+.3,v1-.3,-1.7,zt,'concrete','#aaa79e','d')
    # ---- roof units, in the places of the scan
    for u0,u1,v0,v1,h,n in ((-8.0,-5.7,9.6,12.2,2.2,1),(-5.6,1.6,9.6,12.2,2.45,3),(5.3,12.7,10.2,12.8,2.05,3),(7.2,13.2,16.0,17.9,1.85,2)):unit(m,u0,u1,v0,v1,TOP-.02,TOP+h,lod=lod,fans=0 if lod else n)
    if not lod:
        for u,v in ((-15,6),(3,14.2),(4,18),(14.6,14)):m.box(u-.35,u+.35,v-.35,v+.35,TOP,TOP+.7,'metal_panel','#9aa0a1','d')
        for i in range(5):m.box(5.4,12.6,8.5+i*.3,8.6+i*.3,TOP+.35,TOP+.55,'metal','#8d9395','')
    M_.add(m,recolor={'#8a5244':'#cfccc3',STONE2:'#c4c1b8'})
draw.angle=A
build=turned(draw)
if __name__=='__main__':raise SystemExit(finish(globals(),'newer-2','src/map.json, buildings, index 26465'))
