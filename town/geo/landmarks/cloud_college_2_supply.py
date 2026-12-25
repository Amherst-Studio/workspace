"""Farm and building supply store near South Pleasant Street, Amherst (toa-16776): a long low store with one tall gabled part.

READ (town record; business listings, text only): built in 1986, one and a half storeys, sells building materials, hardware and farm goods; a family
 store of this kind is still listed on this part of the street in 2026.
MEASURED (2015 public laser scan): the store has a gable roof with an east-west ridge of 7.6 m set back towards the north, eaves at 4.45 m on
 the south and 6.1 m on the north; the west part has a steep gable roof of 10.15 m with a wide dormer (8.3 to 9.1 m) to the south and a small
 stair head beside it (8 m); a lean-to of 4.4 to 4.8 m on the west.
MEASURED (record): the outline; the south side faces the street.
INFERRED: the shop under the tall part with its door below the dormer; storage in the long part with loading doors.
INVENTED: board siding, metal roof and all colours, every window and door, the canopy, the plain sign board, lamps, pallets and pipes. No name
 or brand is shown.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_college_2_common import *

NAME='cloud_college_2_supply';IDS=['toa-16776'];A=-6.62
SEAT={'toa-16776':-.44}
SID='#a89a7f';SID2='#97896f';TRM='#e0dcd0';RF='#66716a';LEAF='#3d5147';CON='#a5a095';ROL='#cfcdc3'
G0={0:[-.5,-.36,-.46,-.37,-.32,-.3,-.25,-.13,.02,.1],1:[.1,.1],2:[.1,.14],3:[.14,.09,-.14],4:[-.14,-.11],5:[-.11,-.32],
 6:[-.32,-.39,-.4,-.48,-.66,-.72,-.74,-.77,-.81,-.87,-.93],7:[-.93,-.8,-.45,-.5]}

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.44);k_=dict(slot='roof_seam',color=RF,trim=TRM,thick=.24)
    ST=-11.85
    main=Body((ST+.05,25.42+.3,-9.57-.3,9.73+.25),[S_(-9.57,4.45,.2475),N_(9.73,6.1,.245)],**k_)
    low=Body([(-27.12,-9.87),(ST+.05,-9.87),(ST+.05,3),(-22.68,3),(-22.68,-4.93),(-27.12,-4.93)],[S_(-9.57,4.45,.2475)],**k_)
    tall=Body((-22.68-.3,ST+.25,-6.0,9.73+.35),[S_(1.95,10.15,.68),N_(9.73,5.02,.66)],**k_)
    dorm=Body((-20.6-.12,-14.05+.12,-5.35-.25,1.6),[S_(-5.35,8.28,.155)],**k_)
    head=Body((ST-.4,-10.05+.12,-1.45-.1,2.9+.1),[E_(-10.05,7.72,.22)],**dict(k_,thick=.16))
    lean=Body((-25.03-.25,-22.68,-5.09,9.29+.25),[W_(-25.03,4.35,.2)],**k_)
    Z=tile(R,[('dormer',(-20.6,-14.05,-5.35,.2),0,dict(bodies=[dorm,tall])),('head',(ST,-10.05,-1.45,2.9),0,dict(bodies=[head,main])),('lean',(-26,-22.68,-5.09,10),0,dict(bodies=[lean])),
        ('shop',(-22.68,ST,-5.0,10),0,dict(bodies=[tall,low])),('front',(-27,ST,-10,-5.0),0,dict(bodies=[low]))],('store',0,dict(bodies=[main])))
    w=dict(frame=TRM,depth=.12,case=TRM);dr=dict(door=True,frame=TRM,leaf=LEAF,depth=.18,case=TRM)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);out=nb is None
        if n=='front' and s=='S':
            c=X(-17.3);o=[W(c,1.9,.15,2.45,**dr)]+[W(c+t*2.6,2.4,.75,2.45,bars=(1,0),**w) for t in (-1,1)]+[W(c+t,1.9,.85,2.45,bars=(1,0),**w) for t in (-6.6,-9.0) if .9<c+t<L-.9]
        elif n=='store' and out:
            if s=='S':
                P=bays(L,8,.6);o=[W(x,1.9,1.2,2.6,bars=(1,1),**w) for i,x in enumerate(P) if i in(0,1,3,4,7)]+[roll(P[i],3.4,.05,3.45,leaf=ROL,light=1,case=TRM) for i in (5,6)]+[W(P[2],1.0,.15,2.25,**dict(dr,solid=True))]
            elif s=='N':
                P=bays(L,8,.6);o=[roll(P[i],3.4,.12,3.7,leaf=ROL,light=1,case=TRM) for i in (1,2,5)]+[W(P[i],1.0,.25,2.35,**dict(dr,solid=True)) for i in (4,)]+[W(x,1.9,3.0,3.9,bars=(1,0),**w) for i,x in enumerate(P) if i in(0,3,6,7)]
            elif s=='E':c=L/2;o=[roll(c+1.5,4.2,.1,4.0,leaf=ROL,light=1,case=TRM),W(c-4.6,1.0,.15,2.25,**dict(dr,solid=True))]+[W(c+t+1.5,1.2,4.75,5.75,bars=(1,0),**w) for t in (-1.3,1.3)]+[W(c+6.6,1.9,1.2,2.6,bars=(1,1),**w)]
        elif n=='shop':
            if s=='N':o=[W(x,1.4,1.0,2.6,bars=(1,1),**w) for x in bays(L,3,.8)]
            elif s=='W' and nb is not None:c=X(1.95);o=[W(c+t*2.0,1.2,5.9,7.5,bars=(1,1),**w) for t in (-1,0,1)]
            elif s=='E' and L>3:o=[]
        elif n=='dormer' and s=='S':o=[W(x,1.4,6.05,7.55,bars=(1,1),**w) for x in bays(L,3,.4)]
        elif n=='lean':
            if s=='W':o=[W(x,1.4,1.0,2.6,bars=(1,1),**w) for x in bays(L,4,.6)];x=X(-3.0);o=free(o,(x-1.2,x+1.2,0,4))+[W(x,1.0,.55,2.65,**dict(dr,solid=True))]
            elif s=='N':o=[W(L/2,1.1,1.0,2.4,bars=(1,1),**w)]
        elif n=='front' and s=='W' and out:o=[W(L/2,1.6,1.0,2.6,bars=(1,1),**w)]
        gx=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
        for i,d in enumerate(o):                                              # loading doors at the level of the yard
            if d.get('roll'):z=round(max(gx(d['x0']),gx(d['x1']))+.05,2);o[i]=dict(d,z0=z,nostep=True)
        hb=.78 if n in('lean','shop') else .42
        def dress(f,L,o):
            if lod:return
            trimmed(f,L,o,TRM,hb,True)
            if not out:return
            for d in o:
                if d.get('door'):
                    x=(d['x0']+d['x1'])/2
                    if d.get('roll'):bx(f,x-.2,x+.2,.05,.35,d['z1']+.3,d['z1']+.5,IRON,'metal','b')
                    elif n!='front':lamp(f,d['x1']+.45,d['z0']+1.8)
                    if d.get('roll') and s=='N':
                        for t in (d['x0']-.3,d['x1']+.3):f.tube((t,-.35,-.6),(t,-.35,1.0),.1,n=8,slot='metal',color='#c9a93e')
            if n=='front' and s=='S':
                c=X(-17.3);bx(f,c-4.1,c+4.1,0,1.7,2.75,2.95,LEAF,'metal','b')
                for t in (-3.95,3.95):f.tube((c+t,-1.55,-.6),(c+t,-1.55,2.75),.07,n=8,slot='metal',color=TRM)
                bx(f,c-3.2,c+3.2,0,.08,3.08,3.78,TRM,'wood','b');bx(f,c-3.05,c+3.05,.08,.1,3.2,3.66,LEAF,'wood','b')      # sign board without a name
                spout(f,.4,4.0,TRM)
            if n=='store' and s=='S':
                for x in (L-.4,):spout(f,x,4.0,TRM)
                bench(f,bays(L,8,.6)[3]-.1,.5,-.3)
            if n=='store' and s=='N':
                for x in (.4,L*.5):spout(f,x,5.6,TRM)
                P=bays(L,8,.6)
                for k in range(3):bx(f,P[3]-1.0,P[3]+.6,.5,1.6,-.2+k*.42,.18+k*.42,'#9b8159','wood','')
            if n=='store' and s=='E':meter(f,1.0,n=2)
        base=(hb,'concrete',CON)
        return dict(color=SID if n!='dormer' else SID2,slot='board_batten',ops=o,base=base if out else None,extra=dress)
    B=stand(m,Z,lod,-1.9,look,cope=TRM,g=g)
    if lod:return
    for u in (-4,6,16):m.tube((u,3.5,7.4),(u,3.5,8.0),.32,n=10,slot='metal',color=METAL);m.tube((u,3.5,8.0),(u,3.5,8.15),.45,.12,n=10,slot='metal',color=METAL)
    m.box(-5.9,-5.2,3.9,4.6,7.2,8.0,'metal_panel','#8b918d','d')
draw.angle=A
build=turned(draw)
