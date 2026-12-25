"""Physical Sciences Building, University of Massachusetts Amherst, finished in 2018.
Read: 95,486 square feet on three levels with a basement below them, grey Roman brick and upright curtain wall, large windows and glass walls for the
 laboratories, bridges to Goessmann Laboratory and to West Experiment Station (UMass planning book, Boston Real Estate Times).
Measured in the public laser scan of 14 May 2024: main part 16.5 m above the ground, lower fronts of 10.1 m on the south (two slanted walls that
 meet in a hollow, then a straight one) and 10 m with an 11 m parapet on the north, taller stair end on the west, five exhaust stacks to 20.3 m,
 parapets and ground. The outline in the map lies 0.7 m north of the building in the scan.
Inferred: storeys of 5 m, 5 m and 6.4 m; the two low fronts are the lower two levels, the third stands back. Doors stand where OpenStreetMap has them.
Invented: rhythm of the windows, division of the glass walls, metal cladding of the third level, colours, canopies, railings, roof hatches.
The bridge to Goessmann is a building of its own in the map (index 25846) and not part of this model."""
from cloud_newer_common import *
NAME,IDS='cloud_extra_psb',[]
ORIGIN=(-961.6,-404.1);ZERO=-24.0;A=24.0;SHIFT=(.1,.7)
RING=[(-24.4,-22.7),(-25.2,-23.4),(-24.8,-24.2),(-22.6,-22.6),(-20.1,-25.8),(-3.0,-12.7),(19.5,-8.0),(35.1,-.8),(24.2,25.9),(-35.1,.1),(-26.4,-20.2)]
GROUND=[z-ZERO for z in (-24.5,-24.75,-24.92,-24.25,-25.6,-24.05,-24.0,-23.87,-23.99,-23.97,-23.89)]
UV=[(-32.4,-12.2),(-29.0,-12.2),(-28.4,-15.4),(-7.9,-10.5),(14.5,-15.3),(32.2,-15.3),(32.2,14.0),(-32.4,14.0)]
g=turned_ground(RING,GROUND,A)
BR,BR2='#8f8b86','#7f7b77';ZN=['#6e7578','#697073','#737a7d','#656c70'];DK='#33383b';GLZ=('#3a4e55','#435961','#33464d','#4b626a');SP='#4c5558'
TOP,LOW=16.4,10.0

def draw(m,b,lod,pieces):
    WALLS.clear()
    tall=[(-32.4,-12.2),(-29.4,-12.2),(-29.4,-9.9),(32.2,-9.9),(32.2,11.7),(-29.4,11.7),(-29.4,8.55),(-32.4,8.55)]
    Z=tile(UV,[('tall',tall,TOP,dict(par=.12)),('north',(-32.5,32.3,8,14.1),LOW,dict(par=1.0))],('south',LOW,dict(par=.2)))
    for z in Z:z['o'].setdefault('decks',('roof_membrane','#c2c4bf' if z['name']=='tall' else '#a9aca8'))
    fr=dict(frame=DK,depth=.22)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];X=along(s,p0);out=nb is None;ops=[];t=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;gz=lambda x:g(p0[0]+t[0]*x+t[1]*.4,p0[1]+t[1]*x-t[0]*.4)
        def door(x,w,h=2.45,**k):z0=round(gz(x)+.1,2);return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z0+h,bars=(0,0),frame=DK,leaf='#3b4246',depth=.3,door=True,**k)
        def win(x,w,z0,z1,bars=(1,1)):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,bars=bars,**fr)
        def strips(x0,x1,k,skip=()):                                       # upright glass over two levels, narrow and wide in turn
            w=(x1-x0)/k;Q=[]
            for i in range(k):
                x=x0+(i+.5)*w;a=(2.15,1.25,2.15,1.7)[i%4]
                if not any(abs(x-d)<1.9 for d in skip):Q.append(win(x,a,.75,4.45))
                Q.append(win(x,a,5.35,9.2))
            return Q
        def spandrel(f,o):
            if lod:return
            for d in o:
                if abs(d['z0']-5.35)<.01:
                    bx(f,d['x0'],d['x1'],0,.05,4.52,5.24,SP,'metal_panel');x=(d['x0']+d['x1'])/2
                    for e in (d['x0']-.05,d['x1']-.03):bx(f,e,e+.08,0,.16,.75 if any(abs(c['x0']-d['x0'])<.01 and c['z0']<1 for c in o) else 4.5,9.2,DK,'metal','bdu')
        def bands(f):
            if lod:return
            for zz in (4.88,LOW-.3):bx(f,0,L,0,.03,zz,zz+.07,BR2,'brick')
        def heads(f,o,d=1.4):
            if not lod:
                for e in o:
                    if e.get('door'):canopy(f,e['x0']-.4,e['x1']+.4,d,e['z1']+.2,DK,.18)
        base=(.45,'stone','#7b7a76')
        if n=='tall' and not out:                                          # third level above the low roofs, set back
            if L<4 or s in'EW':return dict(color=ZN[0],slot='metal_panel',ops=())
            k=max(2,round(L/3.23));w=L/k;ops=[win((i+.5)*w,1.75 if i%5!=4 else .9,11.55 if s=='S' else 12.0,14.3,(1,0)) for i in range(k)]
            def fn(f,L,o):
                if lod:return
                panels(f,o,.03,L-.03,LOW+.3,TOP-.1,ZN,.54,d=.045,joints=(14.75,))
                bx(f,-.02,L+.02,0,.5,TOP-.14,TOP+.14,'#8b9193','metal_panel')
                for i in range(k):
                    if i%5==4:
                        for j in range(6):bx(f,(i+.12)*w,(i+.88)*w,0,.1,14.95+j*.17,15.05+j*.17,'#7e8588','metal','bd')
            return dict(color=ZN[1],slot='metal_panel',ops=ops,extra=fn)
        if n=='tall':
            if s=='W' and L>10:
                sk=X(-3.7)                                                  # the bridge to Goessmann meets the wall here
                for v in (6.6,3.4,.2,-7.4):
                    for z0,z1 in ((.9,3.3),(5.7,8.2),(11.4,14.2)):ops.append(win(X(v),1.35,z0,z1))
                for z0,z1 in ((.75,4.45),(5.35,9.2),(10.3,15.2)):ops.append(win(X(-10.4),1.9,z0,z1,(1,2)))
                def fn(f,L,o):
                    spandrel(f,o);bands(f)
                    if not lod:
                        bx(f,sk-1.9,sk+1.9,0,.22,4.5,8.65,SP,'metal_panel');bx(f,-.02,L+.02,0,.25,TOP-.2,TOP+.14,'#8b9193','metal_panel');bx(f,0,L,0,.04,9.95,10.05,BR2,'brick');bx(f,X(-8.9)-.05,X(-8.9)+.05,0,.12,.45,TOP-.2,DK,'metal','bd')
                return dict(color=BR,slot='brick',ops=ops,base=base,extra=fn)
            if s=='E':
                ops=[door(X(-3.9),1.1)]+[win(X(v),w,z0,z1) for v,w in ((-8.2,1.7),(5.9,1.7),(8.2,1.25),(10.4,1.7)) for z0,z1 in ((.75,4.45),(5.35,9.2),(11.2,14.8))]+[win(X(-5.4),1.25,5.35,9.2),win(X(-5.4),1.25,11.2,14.8)]
                def fn(f,L,o):
                    a,c=sorted((X(-2.6),X(4.3)));curtain(f,a,c,.35,15.6,5,(2.9,4.6,5.3,8.2,9.8,10.6,13.4),DK,GLZ,y=-.04,lod=lod,seed=3,depth=.18)
                    spandrel(f,o);bands(f);heads(f,o,1.1)
                    if not lod:
                        for zz in (4.6,9.8):bx(f,a+.03,c-.03,0,.1,zz+.05,zz+.68,SP,'metal_panel')
                        bx(f,-.02,L+.02,0,.25,TOP-.2,TOP+.14,'#8b9193','metal_panel');bx(f,a-.12,a-.02,0,.45,.2,TOP-.2,DK,'metal','bdu');bx(f,c+.02,c+.12,0,.45,.2,TOP-.2,DK,'metal','bdu')
                return dict(color=BR,slot='brick',ops=ops,base=base,extra=fn)
            if s=='S':ops=[door(L/2,1.9)]+[win(L/2,1.9,z0,z1,(1,2)) for z0,z1 in ((5.35,9.2),(10.5,15.2))]
            def fn(f,L,o):
                bands(f);heads(f,o)
                if not lod:bx(f,-.02,L+.02,0,.25,TOP-.2,TOP+.14,'#8b9193','metal_panel')
            return dict(color=BR,slot='brick',ops=ops,base=base if L>2 else None,extra=fn)
        if n=='north':
            if s=='N' and out:
                d=X(-28.5);ops=strips(.6,L-.6,20,(d,))+[door(d,1.9)]
                def fn(f,L,o):
                    spandrel(f,o);bands(f);heads(f,o,1.6)
                    if not lod:bx(f,-.02,L+.02,0,.12,10.75,11.0,'#8b9193','metal_panel')
                return dict(color=BR,slot='brick',ops=ops,base=base,extra=fn)
            if out:ops=[win(L/2,.9,z0,z1,(0,1)) for z0,z1 in ((.75,4.45),(5.35,9.2))]
            return dict(color=BR,slot='brick',ops=ops,base=base if out else None,extra=(lambda f,L,o:(bands(f),spandrel(f,o))) if out else None)
        # ---- the low south front
        if not out:return dict(color=BR,slot='brick',ops=())
        slant=s=='S' and abs(t[1])>.05 and L>10
        if slant:
            c0=(p0[0]<-10);q0,q1=(1.4,L-.15) if c0 else (.15,L-1.4);z0=max(gz(q0),gz(q1),0)+.25
            def fn(f,L,o):
                curtain(f,q0,q1,z0,9.35,round((q1-q0)/1.32),(2.75,4.5,5.25,6.1,8.2),DK,GLZ,y=-.05,lod=lod,seed=5 if c0 else 1,depth=.2)
                if lod:return
                bx(f,q0+.03,q1-.03,0,.1,4.54,5.21,SP,'metal_panel');bx(f,-.02,L+.02,0,.32,9.42,10.24,'#8b9193','metal_panel')
                k=round((q1-q0)/1.32)
                for i in range(0,k+1,2):x=q0+(q1-q0)*i/k;bx(f,x-.03,x+.03,0,.42,5.3,9.35,'#7e8588','metal','bdu')
                if c0:return                                           # the ground falls away here, no door
                x=(q0+q1)/2+3;zz=round(gz(x)+.1,2);f.box(x-1.05,x+1.05,-.28,-.05,max(zz,z0),z0+2.45,'metal',DK,'bd')
                for e in (-1.0,.03):f.poly([(x+e+.07,-.29,z0+.1),(x+e+.9,-.29,z0+.1),(x+e+.9,-.29,z0+2.35),(x+e+.07,-.29,z0+2.35)],'glass','#4b626a')
                canopy(f,x-1.7,x+1.7,1.7,z0+2.6,DK,.18);f.box(x-1.8,x+1.8,-2.2,0,z0-1.6,z0-.02,'concrete','#aaa79e','bd');f.box(x-1.8,x+1.8,-2.6,-2.2,z0-1.6,z0-.18,'concrete','#aaa79e','bd')
            return dict(color=BR,slot='brick',ops=(),base=base,extra=fn)
        if s=='S' and L>10:
            ops=strips(.5,L-5.2,4)
            def fn(f,L,o):
                spandrel(f,o);bands(f);curtain(f,L-4.6,L-.12,.35,9.35,4,(2.8,4.5,5.25,8.2),DK,GLZ,y=-.05,lod=lod,seed=2,depth=.16)
                if not lod:bx(f,L-4.57,L-.15,0,.1,4.54,5.21,SP,'metal_panel');bx(f,-.02,L+.02,0,.12,LOW,LOW+.2,'#8b9193','metal_panel')
            return dict(color=BR,slot='brick',ops=ops,base=base,extra=fn)
        if s=='E' and L>4:                                                   # main door towards North Pleasant Street
            x=X(-11.9)
            def fn(f,L,o):
                z0=round(gz(x)+.12,2);curtain(f,.12,L-.2,z0,9.35,4,(z0+2.5,4.5,5.25,8.2),DK,GLZ,y=-.05,lod=lod,seed=4,depth=.16)
                if lod:return
                bx(f,.15,L-.23,0,.1,4.54,5.21,SP,'metal_panel');bx(f,-.02,L+.02,0,.12,LOW,LOW+.2,'#8b9193','metal_panel');f.box(x-1.05,x+1.05,-.3,-.05,z0,z0+2.5,'metal',DK,'bd')
                for e in (-1.0,.03):f.poly([(x+e+.07,-.31,z0+.1),(x+e+.9,-.31,z0+.1),(x+e+.9,-.31,z0+2.4),(x+e+.07,-.31,z0+2.4)],'glass','#4b626a')
                canopy(f,x-2.2,x+2.2,2.4,z0+2.75,DK,.24);f.box(x-2.4,x+2.4,-2.6,0,z0-1.2,z0-.02,'concrete','#aaa79e','bd')
            return dict(color=BR,slot='brick',ops=(),base=base,extra=fn)
        return dict(color=BR,slot='brick',ops=(),base=base,extra=lambda f,L,o:bands(f))
    w=Mesh();stand(w,Z,lod,-2.2,look,cope='#8b9193',g=g);m.add(w,recolor={'#8a5244':'#76726e',STONE:'#9a9c99',STONE2:'#8d908d'})
    # ---- roofs: the wide parapet of the north front, exhaust stacks, hatches
    m.box(-29.3,32.0,12.75,13.85,10.95,11.02,'metal_panel','#8b9193','')
    for u in (-19.0,-10.0,.2,9.8,19.6):
        m.box(u-1.0,u+1.0,-6.85,-5.35,TOP-.1,TOP+1.3,'metal_panel','#9aa0a1','d')
        for e in (-.48,.48):
            m.tube((u+e,-6.1,TOP+1.3),(u+e,-6.1,TOP+3.85),.42,n=6 if lod else 12,slot='metal',color='#aab0b1')
            if not lod:m.tube((u+e,-6.1,TOP+2.5),(u+e,-6.1,TOP+2.6),.47,n=12,slot='metal',color='#7c8284')
    if not lod:
        for u,v in ((-25,3),(-5,5),(14,4),(27,-3)):m.box(u-.8,u+.8,v-.6,v+.6,TOP-.05,TOP+.5,'metal_panel','#9aa0a1','d')
        for a in range(-14,20,6):m.box(a,a+4.8,-3.3,-3.05,TOP+.1,TOP+.35,'metal','#8d9395','')
        for x in range(-24,31,6):m.box(x-.4,x+.4,12.0,12.35,LOW,LOW+.4,'metal_panel','#9aa0a1','d')
draw.angle=A
build=turned(draw)
if __name__=='__main__':raise SystemExit(finish(globals(),'newer','src/map.json, buildings, index 25734'))
