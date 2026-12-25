"""Thompson low-rise, UMass Amherst, toa-10755: the one-storey lecture building joined to the Thompson tower.

READ (text only): the low-rise is connected to the ten-storey Thompson Hall. No page read describes its outside.
MEASURED (2015 public laser scan): the lower flat roof at 3.65 m all round, the raised middle part at 5.8 m, the two porches on the west
 side at 3.12 m, six roof vents on the centre line, the covered link to the tower at 3.2 m. MEASURED (record): the outline and both porches.
INFERRED: lecture rooms under the raised roof, lit by a band of high windows; the porches are the entrances. The ground is 1.4 m lower
 on the west side, so the wall is taller there.
INVENTED: brick piers and bays, concrete fascias, windows, doors, colours, the vents' shape, lamps, benches, bicycle racks, the metal
 panel of the raised part, the link's posts.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_north import *

NAME='cloud_umass_north_thompson';IDS=['toa-10755'];A=17
G={0:[-0.37,-0.6,-0.79],1:[-0.79,-1.11],2:[-1.11,-1.1],3:[-1.1,-0.86],4:[-0.86,-0.82,-0.81,-0.83,-0.86],5:[-0.86,-1.18],6:[-1.18,-1.35],7:[-1.35,-0.94],8:[-0.94,-1.17,-0.41],9:[-0.41,-0.12,0.35,0.5,0.56,0.83],
   10:[0.83,0.67,0.53,0.52,0.45,0.42,0.44,0.52,0.49,0.47,0.48,0.44,0.35],11:[0.35,0.36,0.26,0.07,-0.11,-0.37]}
BRICK='#96594a';BRICK2='#7f4a3e';CONC='#c9c4b7';FR='#3f4446';PANEL='#8c8f8b';PAN2='#a3a59f';GL=('#2f434b','#38505a','#2a3d45');MOD=3.05

def draw(m,b,lod,pieces):
    ring=square(uv(b['ring'],A));g=slope(ring,G)
    Z=tidy(tile(ring,[('hi',(-8.75,9.1,-24.5,24.75),5.79,dict(top=.13)),('porchn',(-20,-14.56,8,18),3.0,dict(top=.14)),('porchs',(-20,-14.56,-18,-8),3.0,dict(top=.14))],('low',3.64,dict(top=.13))))
    w3=lambda x,w,z0,z1,k,n=2,r=0,**o:W(x,w,z0,z1,head=None,frame=FR,glass=GL[k%3],bars=(n,r),**o)
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];o=[];ex=[];k_=max(1,round(L/MOD));X=bays(L,k_);at=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
        if n=='hi':                                             # high windows between metal panels
            o=[w3(x,2.3,4.45,5.3,k,2) for k,x in enumerate(X) if k%6!=5]
            def e(f,L):
                for i in range(k_+1):
                    x=L*i/k_;x0,x1=max(f.ends[0],x-.09),min(f.ends[1],x+.09)
                    if x1>x0:bx(f,x0,x1,0,.07,3.66,5.46,PAN2,'metal','b')
                bx(f,*f.ends,0,.16,5.46,5.7,CONC,'concrete','b')
                for k,x in enumerate(X):
                    if k%6==5:louvre(f,x,1.9,4.45,5.3)
            ex.append(e);return dict(color=PANEL,slot='metal_panel',ops=o,extra=e if not lod else None)
        if nb is not None:return dict(color=BRICK)
        if n!='low':                                            # glazed porches with a brick back corner
            if L>4:
                zg=at(L/2)+.08;o=[W(L/2,2.0,zg,zg+2.45,door=True,head=None,frame=FR,leaf='#38474d',depth=.3)]+[w3(x,1.15,max(zg+.1,-.75),2.5,1,0,1) for x in (.85,L-.85)]
                ex.append(lambda f,L:(lamp(f,L/2+1.35,zg+1.9),bx(f,.1,L-.1,0,1.7,zg-.6,zg-.02,CONC,'concrete','bd')))
            else:o=[w3(L/2,1.6,.1,2.5,1,1,1)]
            ex.append(lambda f,L:bx(f,f.ends[0],f.ends[1],0,.3,2.56,2.93,CONC,'concrete','b'))
            return dict(color=BRICK2,ops=clear(o,p0,p1,g,.12),extra=(lambda f,L:[e(f,L) for e in ex]) if not lod else None)
        link=s=='E'
        for k,x in enumerate(X):
            if L<4:continue
            if s in 'EW' and k%7==3:o.append(w3(x,1.0,1.25,2.85,k,0,1))      # brick bay with a narrow window
            else:o.append(w3(x,2.35,.95 if s!='W' else .55,2.85,k,2,1))
        if s=='E':
            x=13.7+30.8 if p1[1]>p0[1] else 30.8-13.7;zg=at(x)+.05
            o=[w for w in o if w['x1']<x-2.75 or w['x0']>x+2.75]
            o.append(W(x,3.4,zg,zg+2.4,door=True,head=None,frame=FR,leaf='#38474d',depth=.25))
            for t in (9.5,25.3,53):doorway(o,ex,X[int(t/L*k_)],1.9,at(t)+.05,2.35,lod=lod,frame=FR,cover=1.2)
        elif s in 'NS':doorway(o,ex,X[2 if s=='N' else -3],1.9,at(X[2 if s=='N' else -3])+.06,2.35,lod=lod,frame=FR,cover=1.2)
        elif L>18:doorway(o,ex,X[k_//2],1.9,at(L/2)+.06,2.4,lod=lod,frame=FR,cover=1.2)
        elif L>12:
            x=X[1];zg=at(x)+.05;o=[w for w in o if abs((w['x0']+w['x1'])/2-x)>1]
            ex.append(lambda f,L:(rollup(f,x,2.4,zg,zg+2.5),[bx(f,x+e*1.7-.09,x+e*1.7+.09,.5,.68,zg-.5,zg+1.0,'#c9a53a','metal','d') for e in (-1,1)]))
        def e(f,L):
            ribs(f,L,[L*i/k_ for i in range(k_+1)],.42,-2.2,3.12,.16,BRICK2)
            bx(f,f.ends[0],f.ends[1],0,.24,3.12,3.5,CONC,'concrete','b');band(f,L,o,-.12,.1,.05,CONC,inset=.21)
            for k,x in enumerate(X):
                if L>4 and any(abs((w['x0']+w['x1'])/2-x)<.1 and w['x1']-w['x0']<1.2 for w in o):
                    for y in (x-.85,x+.85):frame_panel(f,y,.55,.6,2.85,BRICK2)
            for i in range(2,k_,5):spout(f,L*i/k_+.36,max(at(L*i/k_)-.1,-1.2),3.12)
        ex.append(e)
        return dict(color=BRICK,ops=clear(o,p0,p1,g,.12),extra=(lambda f,L:[e(f,L) for e in ex]) if not lod else None)
    mass(m,Z,lod,-2.3,look,deckcol='#8b8d8b',cope=CONC,back=BRICK2)
    for v in (20.5,13,-1.5,-7,-12.5,-20.5):                     # vents on the raised roof
        m.box(-.35,.35,v-.35,v+.35,5.79,6.05,'metal_panel','#9fa4a4','d')
        if not lod:m.tube((0,v,6.05),(0,v,6.25),.2,n=8,slot='metal',color=METAL);m.tube((0,v,6.25),(0,v,6.33),.42,n=8,slot='metal',color=METAL)
    if not lod:
        for u,v in ((11.8,-20),(11.8,2),(-11.8,-4),(-11.8,22),(3,-27.5)):m.box(u-.5,u+.5,v-.5,v+.5,3.64,3.85,'metal_panel','#8f9595','d');m.box(u-.42,u+.42,v-.42,v+.42,3.85,3.98,'glass','#7d949b','d')
    # covered link to the tower: flat roof on posts with a glass side
    U0,U1,V0,V1=15.12,20.95,11.1,16.35
    m.box(U0,U1,V0,V1,2.85,3.2,'concrete',CONC,'')
    if not lod:
        m.box(U0-.02,U1,V0+.3,V1-.3,.2,.5,'concrete','#b9b4a8','d')
        for u in (U0+1.5,U0+4.9):
            for v in (V0+.35,V1-.35):m.box(u-.17,u+.17,v-.17,v+.17,-.2,2.85,'concrete',CONC,'du')
        for v in (V0+.35,V1-.35):
            for u in (U0+3.2,):m.box(u-1.35,u+1.35,v-.03,v+.03,.6,2.7,'glass',GL[0],'');m.box(u-1.4,u+1.4,v-.05,v+.05,2.7,2.78,'metal',FR,'');m.box(u-1.4,u+1.4,v-.05,v+.05,.52,.6,'metal',FR,'')
        face(m,(-14.56,8),(-14.56,-8),lambda f,L:(bench(f,3,1.0,g(-14.6,5)),bench(f,13,1.0,g(-14.6,-5))))
        face(m,(15.09,-8),(15.09,4),lambda f,L:bikes(f,2,5,1.6,g(15.1,-4)))
draw.angle=A
build=turned(draw)
