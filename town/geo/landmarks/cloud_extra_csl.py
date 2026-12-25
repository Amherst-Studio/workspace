"""Computer Science Laboratories, University of Massachusetts Amherst, open since September 2025.
Read: 94,300 square feet on four storeys, an addition on the east side of the Computer Science Building and joined to it; two wings with a lower
 glass part between them whose timber beams show; brown metal cladding, windows of different sizes, curtain wall, skylights over the commons, flat
 roof with solar panels (UMass planning book, Consigli, Perkins Eastman). OpenStreetMap: four levels, flat roof, door in the southern hollow.
Measured in the public laser scan of 14 May 2024, when only the foundations and two concrete shafts stood: floor of the lowest level, places of
 the shafts and their tops (16.5 and 18.9 m above z=0), ground around the site, roof of the Computer Science Building next door 13.7 m.
Inferred: height. Four storeys of 4.45 m between the floor and the tops of the shafts give a roof at 17.2 m with a parapet to 17.7 m; the
 glass part of three storeys 13.6 m, the link to the old building 13.0 m. Which part of the outline is wing and which is glass follows from the
 outline itself: its eastern block lies askew, and the hollow with the door sits where the two wings meet.
Invented: rows and widths of windows, shades of the panels, skylights, plant screen, number of solar panels, canopies."""
from cloud_newer_common import *
NAME,IDS='cloud_extra_csl',[]
ORIGIN=(-1269.6,-600.4);ZERO=-32.89;A=24.4
RING=[(-33.1,-3.7),(-26.2,-19.4),(-19.4,-16.3),(-13.1,-31.3),(8.2,-21.7),(14.2,-13.1),(20.0,-16.7),(36.6,-9.2),(-18.1,31.3),(-36.6,23.7),(-25.5,-.6)]
GROUND=[z-ZERO for z in (-33.19,-33.75,-34.24,-32.62,-31.68,-33.04,-31.54,-30.2,-32.57,-32.89,-33.89)]
UV=[(-31.8,10.2),(-31.8,-6.8),(-24.9,-6.8),(-24.9,-23.1),(-1.5,-23.1),(7.5,-17.8),(11.3,-23.5),(29.5,-23.5),(-3.6,36.0),(-23.5,36.7),(-23.5,10.2)]
g=turned_ground(RING,GROUND,A)
BN=['#7b5b43','#6d4f3a','#87664b','#61462f','#74563f'];DK='#2f3335';GLZ=('#3d5158','#465c64','#364950','#4e656d');TIM='#a9814f';LT='#8d9294'
FL=[-.6,3.85,8.3,12.75];TOP,MID,LNK=17.2,13.2,12.7
PAT=[1.5,.75,2.6,.75,1.5,1.5,3.0,.75,2.1,1.2]

def draw(m,b,lod,pieces):
    WALLS.clear()
    east=[(11.4,-23.8),(29.8,-23.8),(-3.4,36.6),(-23.9,37.2),UV[5]]
    Z=tile(UV,[('east',east,TOP,dict(par=.5)),('link',(-32.1,-23.5,-7,10.6),LNK,dict(par=.3)),('west',(-25.2,-9.5,-23.4,4.2),TOP,dict(par=.5))],('glass',MID,dict(par=.4)))
    for z in Z:z['o'].setdefault('decks',('roof_membrane','#c3c5c1' if z['name']!='link' else '#a5a8a5'))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];out=nb is None;t=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;gz=lambda x:g(p0[0]+t[0]*x+t[1]*.4,p0[1]+t[1]*x-t[0]*.4);seed=int(abs(p0[0]*3+p0[1]*7))
        lo=min(gz(0),gz(L));hi=max(gz(0),gz(L),gz(L/2))
        if n=='glass':
            if not out:return dict(color=BN[1],slot='metal_panel',ops=())
            z0=hi+.12;k=max(2,round(L/1.45));notch=p0[1]<-15
            def fn(f,L,o):
                R=[z for f_ in FL[1:3] for z in (f_-.45,f_+.1,f_+2.7)]+[z0+2.6]
                curtain(f,.1,L-.1,z0,MID,k,sorted(r for i,r in enumerate(R) if all(abs(r-q_)>.35 for q_ in R[:i])),DK,GLZ,y=-.05,lod=lod,seed=seed,depth=.2)
                bx(f,-.02,L+.02,0,.3,MID,MID+.44,LT,'metal_panel')
                if lod:return
                for zz in FL[1:3]:bx(f,.13,L-.13,0,.09,zz-.42,zz+.07,TIM,'wood')              # edges of the timber floors behind the glass
                for i in range(0,k+1,3):x=min(max(.1+(L-.2)*i/k,.35),L-.35);bx(f,x-.2,x+.2,0,.08,z0,MID-.02,TIM,'wood','bdu')
                if L>9 and (not notch or abs(t[1])>.1):
                    x=L*.55 if notch else L*.32;w=1.95
                    f.box(x-w,x+w,-1.5,-.05,z0,z0+2.7,'metal',DK,'bd')
                    for i in range(4):a=x-w+.1+i*(2*w-.2)/4;f.poly([(a+.05,-1.51,z0+.08),(a+(2*w-.2)/4-.05,-1.51,z0+.08),(a+(2*w-.2)/4-.05,-1.51,z0+2.5),(a+.05,-1.51,z0+2.5)],'glass',GLZ[i])
                    f.box(x-w-.5,x+w+.5,-2.9,-.05,z0+2.7,z0+2.95,'metal_panel',LT,'b');f.box(x-w-.4,x+w+.4,-3.2,0,z0-1.5,z0-.02,'concrete','#aaa79e','bd')
            return dict(color=DK,slot='metal_panel',ops=(),base=None,extra=fn)
        if n=='link':
            if not out or s=='W':return dict(color=BN[1],slot='metal_panel',ops=())
            def fn(f,L,o):
                curtain(f,1.0,L-1.0,max(hi+.3,.4),LNK-.6,max(2,round((L-2)/1.3)),(FL[1]-.4,FL[1]+.1,FL[2]-.4,FL[2]+.1),DK,GLZ,y=-.05,lod=lod,seed=seed,depth=.16)
                if not lod:
                    for x0,x1 in ((.02,.95),(L-.95,L-.02)):panels(f,(),x0,x1,hi+.2,LNK+.1,BN,.31,d=.05)
            return dict(color=BN[1],slot='metal_panel',ops=(),base=(max(lo+.2,.2),'concrete','#96938b'),extra=fn)
        # ---- the two wings
        ops=[];bays=[]
        if out:
            if L>40:bays=[(L*.27,L*.27+7.4),(L*.70,L*.70+4.4)]
            elif L>17:bays=[(L-6.0,L-.5)] if s=='S' else [(.5,5.6)]
        k=max(1,round(L/3.2));w=L/k
        for j,f0 in enumerate(FL):
            if not out and j<3:continue
            for i in range(k):
                a=PAT[(i*3+j*4+seed)%10];x=(i+.5)*w+((i+j)%3-1)*.22;a=min(a,w-.75);tall=a>=2.5 or (i+2*j)%7==0;z0=f0+(.25 if tall else 1.0)
                if not out:z0=max(z0,MID+.95)
                if x-a/2<.35 or x+a/2>L-.35 or any(c-.5<x+a/2 and x-a/2<d+.5 for c,d in bays):continue
                if out and z0<max(gz(x-a/2),gz(x+a/2))+.3:
                    z0=max(gz(x-a/2),gz(x+a/2))+.45
                    if z0>f0+1.9:continue
                ops.append(dict(x0=x-a/2,x1=x+a/2,z0=z0,z1=f0+3.3,bars=(1 if a>1.3 else 0,0),frame=DK,depth=.2,sill=False,head=None))
        def fn(f,L,o):
            for c,d in bays:curtain(f,c,d,max(gz(c),gz(d))+.3,TOP-.5,round((d-c)/1.25),[z for f_ in FL[1:] for z in (f_-.45,f_+.1)],DK,GLZ,y=-.06,lod=lod,seed=seed,depth=.18)
            if lod:return
            hole=list(o)+[dict(x0=c-.03,x1=d+.03,z0=-9,z1=TOP-.46) for c,d in bays];lo_=(lambda x:gz(x)+.42) if out else MID+.45
            panels(f,hole,.02,L-.02,lo_,TOP+.24,BN,.98,d=.05,gap=.01,seed=seed,joints=[f_-.18 for f_ in FL[1:]])
            for c,d in bays:
                for f_ in FL[1:]:bx(f,c+.03,d-.03,0,.1,f_-.41,f_+.07,BN[3],'metal_panel')
                for x in (c-.14,d+.04):bx(f,x,x+.1,0,.42,max(gz(c),gz(d))+.3,TOP-.3,DK,'metal','bdu')
            bx(f,-.02,L+.02,0,.16,TOP+.25,TOP+.54,DK,'metal_panel')
            for d in o:                                                     # deep metal frames round some of the wide windows
                if d['x1']-d['x0']>1.9:
                    for x in (d['x0']-.07,d['x1']):bx(f,x,x+.07,0,.26,d['z0'],d['z1'],DK,'metal','bdu')
                    bx(f,d['x0']-.07,d['x1']+.07,0,.26,d['z1'],d['z1']+.07,DK,'metal')
        if n=='west' and s=='W' and out and L>10:
            x=L*.86;zz=round(gz(x)+.1,2);ops=[d for d in ops if abs((d['x0']+d['x1'])/2-x)>2 or d['z0']>4]+[dict(x0=x-.95,x1=x+.95,z0=zz,z1=zz+2.4,bars=(0,0),frame=DK,leaf='#3b4246',depth=.25,door=True)]
        return dict(color=BN[1],slot='metal_panel',ops=ops,base=(max(.25,lo+.35),'concrete','#96938b') if out else None,extra=fn)
    w=Mesh();stand(w,Z,lod,-2.6,look,cope=DK,g=g);m.add(w,recolor={STONE:'#5a5048',STONE2:'#5a5048'})
    # ---- roofs
    dv=(-33.1/68.1,59.5/68.1);nv=(-dv[1],dv[0])                             # along the eastern wing and across it, inwards
    E=lambda a,c:(26.4+dv[0]*a+nv[0]*c-.0,-21.5+dv[1]*a+nv[1]*c)
    f=Mesh()                                                                # frame: x along the wing, y = across (inwards)
    f.box(20,36,4.2,12.2,TOP-.05,TOP+3.0,'metal_panel','#7f8587','d')
    if not lod:
        for i in range(27):x=20.05+i*.6;f.box(x,x+.1,4.12,4.2,TOP+.3,TOP+2.95,'metal','#6d7375','d');f.box(x,x+.1,12.2,12.28,TOP+.3,TOP+2.95,'metal','#6d7375','d')
        for x in (23.5,28,32.5):f.tube((x,8.2,TOP+3.0),(x,8.2,TOP+3.3),1.0,n=14,slot='metal',color='#62686a')
        for a0,n_ in ((4.5,7),(38.5,10)):
            for i in range(n_):
                for j in range(5):
                    x,y=a0+i*1.95,2.0+j*2.25;f.poly([(x,y,TOP+.18),(x+1.75,y,TOP+.18),(x+1.75,y+1.1,TOP+.42),(x,y+1.1,TOP+.42)],'glass','#25303c');f.poly([(x+1.75,y+1.1,TOP+.02),(x,y+1.1,TOP+.02),(x,y+1.1,TOP+.42),(x+1.75,y+1.1,TOP+.42)],'metal','#8d9294')
    o=(26.4,-21.5);m.add(f,at=(o[0],o[1],0),yaw=math.atan2(dv[1],dv[0]))
    unit(m,-21.5,-16.5,-5.5,-2.5,TOP,TOP+2.2,lod=lod,fans=2);unit(m,-21.5,-17.5,.3,2.3,TOP,TOP+1.6,lod=lod,fans=1)
    if not lod:
        for i in range(6):
            for j in range(3):
                u,v=-23.2+i*2.0,-21.2+j*2.6;m.poly([(u,v,TOP+.18),(u+1.75,v,TOP+.18),(u+1.75,v+1.1,TOP+.42),(u,v+1.1,TOP+.42)],'glass','#25303c');m.poly([(u+1.75,v+1.1,TOP+.02),(u,v+1.1,TOP+.02),(u,v+1.1,TOP+.42),(u+1.75,v+1.1,TOP+.42)],'metal','#8d9294')
    for u,v in ((-3.6,-18.5),(-4.8,-14.2),(-6.0,-9.9),(-7.0,-5.6),(-16.0,13.2),(-19.6,17.6)):  # skylights over the commons
        if lod:m.box(u-1.2,u+1.2,v-1.4,v+1.4,MID-.05,MID+.8,'glass',GLZ[1],'d');continue
        m.box(u-1.3,u+1.3,v-1.5,v+1.5,MID-.05,MID+.45,'metal_panel',LT,'du');c=[(u-1.3,v-1.5),(u+1.3,v-1.5),(u+1.3,v+1.5),(u-1.3,v+1.5)]
        for i in range(4):m.poly([(*c[i],MID+.45),(*c[(i+1)%4],MID+.45),(u,v,MID+1.0)],'glass',GLZ[i])
draw.angle=A
build=turned(draw)
if __name__=='__main__':raise SystemExit(finish(globals(),'newer','src/map.json, buildings, index 26503'))
