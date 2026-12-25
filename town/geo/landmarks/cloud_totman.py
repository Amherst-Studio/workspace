"""Totman building, UMass Amherst (toa-3578): the former women's physical education building.

READ (UMass RecWell and Lost UMass pages, text only): opened 1958 or 1959 (sources differ) to replace the burnt Drill
 Hall; a pool and a gymnasium with two basketball courts; the pool is now closed. The name fits the shape.
MEASURED (2015 public laser scan): the big gymnasium roof at 14.7 m with three roof units to 16.45 m; a ring of 8.7 m
 round it; a 10.1 m west block with a 12.7 m plant room; a 10.3 m south block; 7.85 m corner blocks to the north;
 a 4.8 m north hall 33 x 18 m; two 4.7 m wings round a south forecourt; a 10.4 m stair tower on the east.
MEASURED (record): the outline, a landing with stairs on the east side of the north-east block.
INFERRED: the low north hall is the pool (its size fits); the west block is a second gymnasium; the main door opens on
 the south forecourt between the two low wings; a loading platform where the scan shows 3.1 m at the south-west.
INVENTED: brick and panel colours, every window, door, canopy, rail, pilaster and louvre.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import *

NAME='cloud_totman';IDS=['toa-3578'];A=23.4
BRICK='#a4604a';BRICK2='#995843';CAP='#c4c0b4';PANEL='#8fa3a5';SLAB='#b9b5a8';FR='#c3c7c6';DKF='#565c5e'
G0={0:[-1.09,-1.30],1:[-1.30,-1.31,-1.28,-1.26],3:[-1.34,-1.41],5:[-1.35,-1.32],6:[-1.32,-1.22],7:[-1.22,-1.23],8:[-1.23,-1.10,-1.02],
 9:[-1.02,-.97,-.99,-.98],10:[-.98,-.98,-.96,-.94,-.91,-.84,-.76],11:[-.76,-.49,-.57,-1.69],12:[-1.69,-2.05,-1.80,-1.06,-.72],13:[-.72,-.46,-.05],
 14:[-.05,.19],15:[.19,.58],16:[.58,.53],17:[.53,.60,.57,.52],18:[.52,.57],19:[.57,.52],20:[.52,.23],21:[.23,.28,.35],22:[.35,.45],23:[.45,.52],
 24:[.52,.59],25:[.59,.47],26:[.47,.48],27:[.48,.62],28:[.62,.54,.56,.54,.37],29:[.37,.42],30:[.42,.34,.08,-.08,-.47,-.94],31:[-.94,-1.09]}

def ribbon(L,z0,z1,edge=1.0,unit=1.25,pier=.7,run=5,**k):
    """Bands of steel windows between brick piers."""
    n=max(1,round((L-2*edge)/(run*unit+pier)));w=(L-2*edge+pier)/n-pier
    return [W(edge+(w+pier)*i+w/2,w,z0,z1,bars=(max(1,round(w/unit)-1),k.get('nh',1)),head=None,frame=FR,depth=.2,glass=k.get('glass',GLASS)) for i in range(n)]

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0)
    Z=tile(R,[('gym',(-10.55,23.05,-22.75,16.4),14.7,dict(top=.35)),('plant',(-17.85,-12.75,-6.0,6.1),12.65,dict(top=.2)),
        ('west',(-38,-12.75,-17,16.4),10.1,{}),('south',(-2.6,15.7,-32,-22.75),10.25,{}),('tower',(26.4,29.1,-23.5,-19.5),10.35,dict(top=.15)),
        ('porch',(29.1,32,-23.5,-19.5),4.45,dict(top=.15)),('east',(25.4,33,2.0,15.35),10.05,{}),
        ('ne',(21.75,33,15.35,29),7.8,{}),('nw',(-20,-8.9,16.4,29),7.8,{}),('bay',(-.45,6.8,34.7,37),4.5,dict(top=.15)),('pool',(-10,23.2,16.4,36),4.8,{}),
        ('sw',(-22,-13.75,-38,-16.3),4.7,{}),('sw2',(-14,-8.9,-38,-28.88),4.7,{}),('se',(21.8,33,-38,-27.99),4.7,{})],('ring',8.7,dict(top=.35)))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];o=[];c=BRICK;top=z['top'];ex=[]
        mid=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);gr=g(*mid);outside=nb is None
        def pil(f,L,k,z0,z1,w=.5):                          # flat piers
            for i in range(k+1):
                x=.3+(L-.6)*i/k;bx(f,x-w/2,x+w/2,0,.2,z0,z1,'#9f5b46','brick','bdu')
        def base(f,L):
            if outside:
                a=f.ends[0]
                for g0,g1 in sorted((w['x0'],w['x1']) for w in o if w['z0']<.55)+[(f.ends[1],L)]:
                    if g0-a>.05:bx(f,a,g0,0,.06,-1.2,.52,SLAB,'concrete','bd')
                    a=max(a,g1)
        ex.append(base)
        if n=='gym' and L>3:
            k=max(1,round(L/6.5))
            z0=11.2 if s=='W' else 9.9 if s in'E' else 11.3 if s=='S' else 10.2
            for i,x in enumerate(bays(L,k,.3)):
                w=L/k-1.1;o.append(W(x,w,z0,13.6,bars=(max(1,round(w/1.3)-1),2 if z0<11 else 1),head=None,frame=FR,glass='#57686c',depth=.2))
            if s=='N':ex.append(lambda f,L:pil(f,L,k,4.9,9.7))
            ex.append(lambda f,L:q(f,0,L,13.95,14.35,.04,CAP,'concrete'))
        elif n in('west','south','east') and outside and L>3:
            if n=='west':
                kk=max(1,round((L-2+.7)/5.7));ww=(L-1.3)/kk
                ex.append(lambda f,L:None if lod else [bx(f,x-.3,x+.3,0,.24,.52,9.7,'#9f5b46','brick','bd') for x in [.65+ww*i for i in range(kk+1)] if s!='S' or x>8])
                o+=ribbon(L,7.0,9.2,run=4,nh=1,glass='#46565b')
                if s in'WN':o+=[w for x in bays(L,max(2,round(L/6.2)),.5) for w in [W(x,2.4,1.2,2.6,bars=(1,1),head=None,frame=FR)]]
                k=max(1,round((L-1.3)/5.7))
                if s=='S':                                    # loading platform, measured at 3.1 m: a canopy over it
                    o+=[W(3.6,3.0,.12,3.0,door=True,frame=DKF,leaf='#5d6466'),W(6.6,1.05,.12,2.3,door=True,frame=DKF,leaf='#5d6466')]
                    def dock(f,L):
                        bx(f,.2,7.4,0,2.5,3.0,3.2,SLAB,'concrete','b')
                        if lod:return
                        for x in (.5,7.1):f.tube((x,-2.3,-.8),(x,-2.3,3.0),.07,n=6,slot='metal',color=DKF)
                        bx(f,.2,7.4,0,2.4,-1.1,.1,SLAB,'concrete','bd');dumpster(f,9.6,1.2);louvre(f,12.5,2.0,1.0,3.0)
                    ex.append(dock)
            elif n=='south':
                if s=='S':
                    k=5;w=(L-.8)/k
                    for i,x in enumerate(bays(L,k,.4)):
                        o+=[W(x,w-.75,4.7,6.7,bars=(2,1),head=None,frame=FR),W(x,w-.75,7.5,9.4,bars=(2,1),head=None,frame=FR)]
                        o+=[W(x,w-.75,.72,3.35,door=True,frame=FR,leaf='#4a5558',depth=.7)] if i in(1,2,3) else [W(x,w-.75,1.5,3.35,bars=(2,1),head=None,frame=FR)]
                    def entry(f,L):
                        for i in range(k+1):bx(f,.4+w*i-.26,.4+w*i+.26,0,.3,.55,9.75,CAP,'concrete','bd')
                        for i in range(k):q(f,.4+w*i+.3,.4+w*(i+1)-.3,6.75,7.45,.05,PANEL,'metal_panel')
                        a_,b_=.4+w*.75,L-.4-w*.75
                        bx(f,a_,b_,.3,3.1,3.65,3.95,CAP,'concrete','')
                        if lod:return
                        for x in (a_+.4,b_-.4):f.tube((x,-2.8,.4),(x,-2.8,3.65),.09,n=8,slot='metal',color=DKF)
                        bx(f,a_,b_,0,3.4,.2,.71,SLAB,'concrete','bd')
                        for x in (a_-.5,b_+.5):lamp(f,x+(-.1 if x<L/2 else .1),2.6)
                        bench(f,1.5,2.0,.5);bench(f,L-1.5,2.0,.5);bin_(f,b_+1.0,2.6,.5);bikes(f,L-4.5,6,4.6,.5)
                    ex.append(entry)
                else:o+=[W(L/2,1.1,z0,z0+1.9,bars=(1,1),head=None,frame=FR) for z0 in (4.7,7.5)] if L>2.6 else []
            else:
                o+=ribbon(L,7.3,9.3)+ribbon(L,4.3,6.2)+ribbon(L,1.3,3.2)
        elif n=='tower':
            if s in'NS' and outside:o+=[W(L/2,.8,5.2,9.6,bars=(0,5),head=None,frame=FR)]
            if s=='E':o+=[W(L/2,1.3,5.4,9.6,bars=(1,5),head=None,frame=FR)]
        elif n=='porch' and outside:
            if s=='E':
                o+=[W(L/2,1.9,.6,3.0,door=True,frame=FR,leaf='#4a5558')]
                ex.append(lambda f,L:None if lod else (bx(f,L/2-1.5,L/2+1.5,0,1.2,3.15,3.35,CAP,'concrete','b'),stair(f,L/2,2.4,.6,.38,0,False,SLAB),lamp(f,L/2+1.3,2.4)))
            else:o+=[W(L/2,1.0,1.5,3.4,bars=(0,1),head=None,frame=FR)]
        elif n in('ne','nw') and outside and L>2:
            for z0 in (1.4,4.9):o+=ribbon(L,z0,z0+1.75,edge=.9,run=3)
            if n=='ne' and s=='E':                             # landing and stair measured in the record
                x=3.3;o=[w for w in o if w['z1']>4 or w['x1']<x-1.1 or w['x0']>x+1.1]+[W(x,1.7,1.1,3.3,door=True,frame=FR,leaf='#4a5558')]
                def land(f,L):
                    bx(f,x-1.55,x+1.55,0,2.5,-1.1,1.08,SLAB,'concrete','bd')
                    if lod:return
                    for y in (x-1.5,x+1.5):
                        for d in (.15,1.2,2.4):f.tube((y,-d,1.05),(y,-d,2.05),.026,n=5,slot='metal',color=IRON,caps=False)
                        f.tube((y,-.1,2.05),(y,-2.45,2.05),.03,n=5,slot='metal',color=IRON,caps=False)
                    for i in range(6):bx(f,x-1.5,x+1.5,2.5+i*.3,2.8+i*.3,-1.1,.92-i*.18,SLAB,'concrete','bd')
                    bx(f,x-1.4,x+1.4,0,1.6,3.6,3.8,CAP,'concrete','b');lamp(f,x+1.25,2.7)
                ex.append(land)
        elif n=='pool' and outside and L>3:
            if s=='N':
                o+=ribbon(L,1.0,4.2,edge=.6,unit=1.35,pier=.8,run=2,nh=2,glass='#50636a')
            else:o+=ribbon(L,2.9,4.2,edge=.8,run=3,glass='#50636a')
        elif n=='bay' and outside and s=='N':
            o+=[W(L/2-1.7,1.05,-.15,2.0,door=True,frame=DKF,leaf='#5d6466'),W(L/2+1.3,2.4,1.2,3.6,bars=(2,1),head=None,frame=FR)]
            ex.append(lambda f,L:None if lod else (stair(f,L/2-1.7,1.6,-.15,-1.4,0,True,SLAB),lamp(f,L/2-.8,2.0)))
        elif n in('sw','sw2','se') and outside and L>3:
            o+=ribbon(L,1.35 if n!='se' else 1.6,3.6,edge=.8,run=3)
        elif n=='ring' and outside and L>2:
            if L>9:
                o+=ribbon(L,5.6,7.6,run=3)+ribbon(L,1.6,3.6,run=3)
                if s=='E':ex.append(lambda f,L:None if lod else (downpipe(f,.35,8.3),downpipe(f,L-.35,8.3)))
            else:o+=[W(L/2,min(1.4,L-1),5.6,7.4,bars=(1,1),head=None,frame=FR)]
        elif n=='ring' and L>9 and s in 'WS':o+=ribbon(L,6.0,7.6,run=3)
        if n=='plant' and L>3:ex.append(lambda f,L:None if lod else [louvre(f,x,2.0,10.9,12.2) for x in bays(L,max(1,round(L/4)),.3)])
        if outside:o=clear(o,p0,p1,g)
        return dict(color=BRICK2 if n in('plant','tower') else c,ops=o,extra=lambda f,L:[e(f,L) for e in ex])
    mass(m,Z,lod,-1.2,look,cope=CAP,back='#96543f')
    # three roof units on the gymnasium
    for v in (9.95,-2.85,-15.2):
        m.box(4.35,8.75,v-2.25,v+2.25,14.7,16.42,'metal_panel','#9a9d9b','d')
        if lod:continue
        m.box(4.2,8.9,v-2.4,v+2.4,16.42,16.52,'metal','#6f7476','')
        for s in (-1,1):
            face(m,(4.35,v+2.25) if s<0 else (8.75,v-2.25),(4.35,v-2.25) if s<0 else (8.75,v+2.25),lambda f,L:louvre(f,L/2,3.4,15.0,16.1))
    m.box(-28.4,-26.6,-1.9,2.0,10.1,11.2,'metal_panel','#9a9d9b','d')
    if not lod:
        plant(m,-33,9,10.1,2.4,1.8,.6);plant(m,20,-26,8.7,2.2,1.6,.6);plant(m,-6,-26,8.7,2.0,1.6,.6)
        for u,v,z in ((-33,-10,10.1),(-22,11,10.1),(-22,-11,10.1),(0,25,4.8),(8,29,4.8),(15,22,4.8),(0,5,14.7),(16,-8,14.7),(16,8,14.7),(27,24,7.8),(-14,22,7.8),(26,-33,4.7),(-17,-30,4.7)):
            m.tube((u,v,z-.05),(u,v,z+.55),.2,n=8,slot='metal',color=METAL)
draw.angle=A
build=turned(draw)
