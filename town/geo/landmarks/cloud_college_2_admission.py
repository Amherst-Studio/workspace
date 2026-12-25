"""Wilson Admission Center, Amherst College (toa-16931): a Federal house of 1810 with later wings.

READ (historic buildings site, text only): a Federal-style house built in 1810, bought by the college in 1924, used as the faculty club and then as
 the admission office.
MEASURED (2015 public laser scan): the old house has a gable roof with a north-south ridge of 9.85 m and eaves at 6.2 m, two chimneys on the
 ridge up to 11.4 m; behind it a lower house (ridge 9.05 m) with a cross wing to the east (9.1 m), a small gable between them (8.7 m) and a
 chimney; a long one-storey wing to the east (ridge 6.05 m, eaves 3.6 m) with a lean-to on each side.
MEASURED (record): the outline, a porch at the west end of the south wall, steps beside the southern lean-to.
INFERRED: two floors, five window bays with the front door in the middle of the west side towards the street.
INVENTED: white clapboard, green shutters, brick chimneys and foundation, all windows and doors, the door surround, lamps and pipes. Trees hide
 the west side in the scan.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_college_2_common import *

NAME='cloud_college_2_admission';IDS=['toa-16931'];A=-13.74
SEAT={'toa-16931':-.11}
CLP='#dedcd2';TRM='#ebe9e1';SHT='#3c4f44';BR='#94604c';RF='#5a5d5f';LEAF='#33453c'
G0={0:[.23,.16,.07,-.1],1:[-.1,-.17],2:[-.17,-.25],3:[-.25,-.25],4:[-.25,-.13],5:[-.13,-.15],6:[-.15,-.1,-.22,-.74],7:[-.74,-1.14,-.72],
 8:[-.72,-.49],9:[-.49,-.44,-1.16],10:[-1.16,-1.18,-.84],11:[-.84,-.56],12:[-.56,-.29],13:[-.29,-.21],14:[-.21,.0,.06,.12],15:[.12,.23]}

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.11);k_=dict(color=RF,trim=TRM,thick=.22)
    old=gable(-12.88,-1.04,-11.94,1.27,6.2,9.85,'v',over=.35,end=(.3,.06),c=-7.05,eave2=6.2,**k_)
    back=Body((-10.18-.35,-.9,1.235,12.96+.3),[W_(-10.18,6.38,.61),E_(-.94,6.15,.61)],**k_)
    cross=Body((-5.75,5.05+.3,4.14-.3,12.96+.35),[S_(4.14,6.15,.645),N_(12.96,6.38,.645)],**k_)
    link=Body((-6.0,-.94+.25,1.215,4.14+.02),[S_(1.27,8.05,.46),N_(4.14,8.0,.46)],**k_)
    long_=Body((-1.04,20.54+.3,-5.88-.3,1.53+.3),[S_(-5.88,3.66,.645),N_(1.53,3.66,.645)],**k_)
    ln=Body((-.94-.12,2.71+.2,1.0,3.34+.3),[N_(3.34,2.5,.6)],**k_);ls=Body((-1.04,2.61+.2,-7.91-.3,-5.3),[S_(-7.91,2.62,.5)],**k_)
    Z=tile(R,[('old',(-13,-1.04,-12,1.27),0,dict(bodies=[old])),('link',(-5.6,-.94,1.27,4.135),0,dict(bodies=[link,back])),('cross',(-5.6,6,4.13,14),0,dict(bodies=[cross,back])),
        ('back',(-11,-5.6,1.27,14),0,dict(bodies=[back,cross])),('north',(-.95,2.72,1.53,3.5),0,dict(bodies=[ln])),('south',(-1.05,2.62,-8,-5.88),0,dict(bodies=[ls]))],('long',0,dict(bodies=[long_])))
    w=dict(bars=(1,1),frame='#f2f0e8',depth=.1,case=TRM);dr=dict(door=True,solid=True,frame=TRM,leaf=LEAF,depth=.14,case=TRM);F1,F2=.2,3.15
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);out=nb is None;sh=False;c=L/2
        if n=='old':
            if s=='W':P=bays(L,5,.5);o=rows(P,(F1,F2),1.0,1.65,.75,**w);x=P[2];o=free(o,(x-1,x+1,-1,3))+[W(x,1.15,F1,F1+2.55,**dr)]
            elif s=='S':P=bays(L,4,.6);o=rows(P,(F1,F2),1.0,1.65,.75,**w)+[W(c+t*1.1,.8,6.75,8.0,**w) for t in (-1,1)];x=X(-11.1);o=free(o,(x-1.1,x+1.1,-1,3))+[W(x,1.0,F1,F1+2.15,**dr)]
            elif s=='E' and out:o=rows(bays(L,max(1,round(L/2.8)),.4),(F1,F2),1.0,1.65,.75,**w)
            elif s=='E' and nb['name'] in('long','south'):o=[W(X(v),1.0,F2+.75,F2+2.4,**w) for v in (-7.0,.55)]
            elif s=='N' and L>2:o=rows(bays(L,1),(F1,F2),1.0,1.65,.75,**w)
        elif n=='back':
            if s=='W':o=rows(bays(L,4,.5),(F1,F2),1.0,1.65,.75,**w)
            elif s=='N':o=rows(bays(L,2 if L>4.4 else 1,.5),(F1,F2),1.0,1.65,.75,**w)
        elif n=='cross':
            if s=='N':
                P=bays(L,4,.5);o=rows(P,(F1,F2),1.0,1.65,.75,**w);x=P[2];o=free(o,(x-1,x+1,-1,3))+[W(x,1.0,F1,F1+2.15,**dr)]
            elif s=='E':o=rows(bays(L,3,.6),(F1,F2),1.0,1.65,.75,**w)+[W(c,.9,6.7,7.95,**w)]
            elif s=='S':o=rows(bays(L,2,.5),(F1,F2),1.0,1.65,.75,**w)
        elif n=='link':
            if s=='E':o=[W(c,1.0,F1+.75,F1+2.4,**w),W(c,1.0,F2+.95,F2+2.6,**w)]
        elif n=='long' and out:
            if s=='E':o=rows(bays(L,3,.7),(F1,),1.0,1.6,.7,**w)+[W(c,.9,4.1,5.1,**w)]
            elif L>3:
                P=bays(L,6,.7);o=rows(P,(F1,),1.0,1.6,.7,**w);x=P[2];
                if s=='N':o=free(o,(x-1,x+1,-1,3))+[W(x,1.0,F1+.16,F1+2.26,**dr)]
                if s=='S':x=P[1];o=free(o,(x-1.4,x+1.4,-1,3))+[W(x,1.9,F1,F1+2.15,**dict(dr,solid=False))]
        elif n in('north','south') and out:
            if n=='south' and s=='E':o=[W(c,.9,F1,F1+2.05,**dr)]
            elif n=='north' and s in 'EW' :o=[] if L<1.7 else [W(c,.7,1.1,2.0,**w)]
            elif s in 'NS':o=[W(c+t*.85,.9,F1+.8,F1+2.0,**w) for t in (-1,1)]
        def dress(f,L,o):
            if lod:return
            if s=='N' and n in('cross','back'):f.seam=(n=='back',n=='cross')      # one wall in two zones
            trimmed(f,L,o,TRM,F1 if n!='long' else .4,True)
            if n in('old','back','cross') and out and not (n=='back' and s=='N'):shutters(f,[q_ for q_ in o if not q_.get('door') and q_['x1']-q_['x0']>.95],SHT)
            for d in o:
                if not d.get('door') or not out:continue
                x0,x1,z0,z1=d['x0'],d['x1'],d['z0'],d['z1'];x=(x0+x1)/2;lamp(f,x1+.45 if n!='old' or s!='W' else x1+.75,z0+1.75)
                if n=='old' and s=='W':                                   # Federal surround: flat columns, side lights, entablature
                    for t in (-.98,.98):bx(f,x+t-.12,x+t+.12,0,.12,z0,z1+.16,TRM,'wood','d')
                    for t in (-.74,.74):q(f,x+t-.11,x+t+.11,z0+.7,z1-.35,.012,GLASS,'glass')
                    bx(f,x-1.2,x+1.2,0,.24,z1+.16,z1+.44,TRM,'wood');bx(f,x-1.3,x+1.3,0,.36,z1+.44,z1+.54,TRM,'wood')
                elif n!='old':bx(f,x0-.3,x1+.3,0,.8,z1+.2,z1+.3,TRM,'wood','b')
            if s=='W' and n=='old' or n=='long' and s in 'NS' and L>10 or n=='cross' and s=='N' or n=='back' and s=='W':
                for x in (.35,L-.35)[:1 if n=='cross' else 2]:spout(f,x)
            if n=='cross' and s=='E':meter(f,.6,n=1)
            if n=='cross' and s=='S':condenser(f,L/2)
            if n=='long' and s=='S' and L>10:condenser(f,L-3.46)
        return dict(color=CLP,slot=CLAP,ops=o,base=(F1-.06,'brick',BR),extra=dress)
    B=stand(m,Z,lod,-2.4,look,g=g)
    stack(m,-7.05,-1.6,9.2,11.4,1.1,1.0,lod,BR,2);stack(m,-7.05,-9.2,9.2,11.4,1.1,1.0,lod,BR,2);stack(m,-4.0,6.45,7.0,9.8,.7,.7,lod,BR,1)
    # small porch on the south side, as in the record
    p=Body((-12.25,-9.95,-13.15,-11.94),[(0,.3,2.95+.3*11.94)],color=RF,trim=TRM,thick=.14);p.own=Point(999,999).buffer(.01);roof(m,[p],lod,False)
    if lod:return
    posts(m,((-12.08,-13.0),(-10.12,-13.0)),F1-.4,2.46,.08,TRM);vents(m,B,((-3.8,-5),(-8.2,7),(8,-3.3),(2,10)),.4)
draw.angle=A
build=turned(draw)
