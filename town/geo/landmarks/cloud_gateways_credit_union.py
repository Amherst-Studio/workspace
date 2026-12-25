"""UMassFive College Federal Credit Union, Westgate Center Drive, Hadley (ma-114172_901615): offices of 2001, two floors under a false hip roof.

READ (text only): the newer map gives the name; the record says two storeys, 2001; a business paper says the head office opened in 2001 and planned in 2022 to
 move the branch to another site. The credit union's own page still lists this address as branch and operations centre, with a drive-up window, a drive-up
 cash machine and one in the foyer by the entrance. Nothing found describes the outside.
MEASURED (2015 public laser scan): the sloping roof is a ring, slope .83, from 8.6 m at the eaves to 11.4 m, with an upright back; behind it a flat deck at
 8.3 m with two long machines, 10.7 and 11.2 m; the step in the north-west corner; the low flat canopy on the east by the south corner, 4.4 m, its front 5.15 m.
MEASURED (record): the outline; the scan shows the east walls 1.6 m further in than the outline, and the model follows the scan.
INFERRED: two floors at .3 and 4.25 m; the entrance is under the canopy; walls stand .7 m behind the eaves.
INVENTED: brick, stone-coloured bands, windows, colours, brick piers of the canopy, where the drive-up window is and how it looks (the scan shows no roof
 over a lane near the walls), side doors, lamps, benches, machines on the ground. The sign board is blank.
SEAT: the model keeps the heights of the scan; the game ground is .19 m lower.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_gateways import *
from shapely.geometry import Polygon

NAME='cloud_gateways_credit_union';IDS=['ma-114172_901615'];A=-2.6;SEAT={'ma-114172_901615':-.19}
BRK='#a4644a';BK2='#8a513c';STN='#cfc6b2';TR='#ece7da';RF='#575a5c';FR='#e8e5dc';LF='#3f5560';F1,F2=.36,4.25;BLU='#34566b'
GL=('#33434a','#3b4f57','#2d3d45','#7f8a8c','#36474e')
UW,U2,UE,UM=-12.64,-11.47,11.35,8.05;VS,VN,VC,VK=-21.1,21.2,-13.15,10.62

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.19);k=.833;H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.26)
    i=[(-10.75,-18.6),(5.54,-18.6),(5.5,-10.55),(8.68,-10.47),(8.68,18.64),(-9.55,18.64),(-9.55,8.68),(-10.75,8.5)]      # top line of the false roof
    bd=[Body(P,[pl],**H) for P,pl in (([(-13.3,-21.09),i[0],i[7],(-13.3,11.05)],(k,0,20.33)),([(-13.3,-21.78),(8.69,-21.78),i[1],i[0],(-13.3,-21.09)],(0,k,26.82)),
        ([(8.69,-21.78),(8.78,-21.78),(8.78,-13.84),i[2],i[1]],(-.84,0,15.98)),([(8.78,-13.84),(12.05,-13.84),i[3],i[2]],(0,k,20.13)),
        ([(12.05,-13.84),(12.05,22.0),i[4],i[3]],(-k,0,18.64)),([(12.05,22.0),(-12.5,22.0),(-12.5,21.86),i[5],i[4]],(0,-.828,26.87)),
        ([(-12.5,21.86),(-12.5,11.05),(-11.92,11.05),i[6],i[5]],(k,0,19.18)),([(-13.3,11.05),i[7],i[6],(-11.92,11.05)],(0,-k,18.455)))]
    deck=list(Polygon(i).buffer(.05,join_style=2).exterior.coords)[:-1]
    Z=tile(R,[('deck',deck,8.28,dict(par=0)),('e1',(UE,14,VC,23),0,dict(open=True,bodies=bd)),('e2',(UM,14,-23,VC),0,dict(open=True,bodies=bd)),('s1',(-14,UM,-23,VS),0,dict(open=True,bodies=bd)),
              ('man',(-14,14,VS,23),0,dict(bodies=bd))],('eave',0,dict(open=True,bodies=bd)))
    win=lambda x,f,i=0,w=2.0:shop(x,w,f+.8,f+2.95 if f<2 else f+2.8,1,1,FR,glass=GL[i%5],sill=True,depth=.16)
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];side=''
        lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L;C=[lo+L*(i+.5)/max(1,round(L/4)) for i in range(max(1,round(L/4)))]
        if n=='man' and nn!='deck' and L>1:
            side=s;up=[win(X(c),F2,i*2+1) for i,c in enumerate(C)]
            if L<3:o=[win(L/2,f,1,min(1.2,L-.6)) for f in (F1,F2)] if L>1.9 else []
            elif s=='W' and lo<0:
                o=up+[win(X(c),F1,i) for i,c in enumerate(C) if i not in(4,)]+[shop(X(C[4]),2.4,F1+.9,F1+2.5,1,0,ALU,glass=GL[2],sill=False,depth=.1)]
            elif s=='E' and lo<VS+1:                                       # entrance under the canopy
                c=-17.0;o=[shop(X(c)+t,2.0,F2+.8,F2+2.8,1,1,FR,glass=GL[1]) for t in (-2.2,0,2.2)]
                o+=[W(X(c),2.0,F1,F1+2.4,door=True,frame=ALU,leaf=BLU,depth=.2,sill=False,head=None)]+[shop(X(c)+t,1.5,F1+.08,F1+3.0,1,1,ALU,glass=GL[0]) for t in (-2.1,2.1)]
            elif s=='N' and L>15:o=up+[win(X(c),F1,i+1) for i,c in enumerate(C) if i!=1]+[door(X(C[1]),F1,1.0,2.15,LF,FR)]
            elif s=='E' and L>15:o=up+[win(X(c),F1,i+3) for i,c in enumerate(C) if i!=6]+[door(X(C[6]),F1,1.0,2.15,LF,FR,True)]
            else:o=up+[win(X(c),F1,i) for i,c in enumerate(C)]
        def dress(f,L,o):
            if lod or n!='man' or nn=='deck' or L<.5:return
            band(f,o,F2-.42,F2-.1,STN,.07,'concrete');band(f,o,.98,1.12,STN,.06,'concrete')
            top=min(at(f.top,.05),at(f.top,L-.05,False));band(f,o,top-.42,top-.06,TR,.09,'wood')
            if L>3:
                cs=[X(c) for c in C];d=(cs[1]-cs[0]) if len(cs)>1 else L
                E=sorted({round(c+t*d/2,3) for c in cs for t in (-1,1)});E=[min(max(x,.32),L-.32) for x in E]
                if not(s=='E' and lo<VS+1):piersto(f,o,E,.62,F2-.1,BK2,.08)
                for w in o:
                    if w['z0']>F2 and not w.get('door'):
                        bx(f,w['x0']-.05,w['x1']+.05,0,.05,w['z1']+.02,w['z1']+.26,STN,'concrete','b')
                    elif not w.get('door') and w['z1']<F2-.5:bx(f,w['x0']-.05,w['x1']+.05,0,.05,w['z1']+.02,w['z1']+.2,STN,'concrete','b')
            if s=='W' and lo<0:
                x=X(C[4]);bx(f,x-1.4,x+1.4,0,.5,F1+.55,F1+.85,ALU,'metal','b');awning(f,x-1.7,x+1.7,F1+3.05,1.3,.35,BLU);bx(f,x+1.55,x+1.85,0,.35,F1+.7,F1+1.5,'#c7cac8','metal','b')
                for t in (-1.9,1.9):bollard(f,x+t,.75)
                lamp(f,x-1.75,F1+2.0)
            if s=='N' and L>15:x=X(C[1]);awning(f,x-.8,x+.8,F1+2.6,.9,.3,BLU);gas(f,X(C[4])-1.9)
            if s=='E' and L>15:x=X(C[6]);awning(f,x-.8,x+.8,F1+2.6,.9,.3,BLU)
            if s=='S' and L>15:meter(f,X(C[2])+1.55,n=2)
        if nn=='deck':return dict(color='#7d8183',slot='metal_panel',ops=[])
        return dict(color=BRK,slot='brick',ops=o,base=(.98,'brick',BK2),extra=dress)
    B=stand(m,Z,lod,-1.4,look,cope=TR,g=g)
    # ---- canopy at the entrance
    v0,v1=-20.4,-13.7;m.box(UM,10.75,v0,v1,3.95,4.38,'stucco',TR,'l');m.box(10.75,11.5,v0,v1,3.75,5.15,'stucco',TR,'')
    m.box(10.68,11.57,v0-.07,v1+.07,5.15,5.27,'concrete',STN,'')
    P=[(11.12,v0+.4),(11.12,v0+2.2),(11.12,v1-2.2),(11.12,v1-.4)]
    for u,v in P:m.box(u-.3,u+.3,v-.3,v+.3,-.6,3.75,'brick',BRK,'du')
    face(m,(11.5,v0),(11.5,v1),lambda f,L:sign(f,L/2,4.47,4.2,.7,'#c9c3b3',.1,BLU))
    m.box(UM,11.9,v0-.4,v1+.4,-.8,F1-.03,'concrete','#aaa59a','dl')
    if lod:return
    for v in (v0+1.6,v1-1.6):m.box(9.0,9.7,v-.2,v+.2,3.9,3.95,'lit_glass','#efe6c4','u')
    for v in (v0+.5,v1-.5):                                                # benches on both sides of the way in
        m.box(8.9,10.4,v-.2,v+.2,F1+.38,F1+.46,'wood','#8a6b4a','');[m.box(u-.05,u+.05,v-.18,v+.18,F1-.03,F1+.38,'metal',IRON,'du') for u in (9.1,10.2)]
    # ---- machines on the deck
    for u in (-2.45,2.2):m.box(u-1.45,u+1.45,2.2,8.4,8.6,10.7,'metal_panel','#a7aaa6','d');m.box(u-1.45,u+1.45,8.4,10.4,8.6,11.2,'metal_panel','#9da19d','d');m.box(u-1.3,u+1.3,2.4,10.2,8.28,8.6,'metal','#5d605f','du')
    for u in (-2.45,2.2):
        for v in (3.4,5.3,7.2):m.tube((u,v,10.7),(u,v,10.95),.55,n=12,slot='metal',color='#6d7072')
        for sd,x in ((1,u+1.45),(-1,u-1.45)):face(m,(x,2.6) if sd>0 else (x,8.0),(x,8.0) if sd>0 else (x,2.6),lambda f,L:[louvre(f,L*t,1.3,9.2,10.3) for t in (.18,.5,.82)])
    hatch(m,-7.5,-6.0,8.28);pipes(m,((-6.0,12.0),(4.5,14.5),(-5.5,-14.0),(1.5,-15.0)),8.28)
    for u,v in ((5.8,-3.5),(-6.5,3.0)):fan(m,u,v,8.28)
draw.angle=A
build=turned(draw)
