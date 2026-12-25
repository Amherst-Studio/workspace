"""Jenkins Hall, a student house on the east side of the Amherst College campus (toa-9055).

READ (college history pages, text only): one of a pair put up quickly in 1977-78 to end a shortage of rooms.
MEASURED (2015 public laser scan): three house-like blocks, one behind the other, each with its own ridge: the south block
 13.1 m high with a hipped south end, the middle one 12.0 m, the north one 9.1 m with a hipped north end; all slopes near
 31 degrees; low lean-to roofs on the south-west (3.9-4.4 m), east (4.2-4.5 m), south (4.1-5.0 m) and west (2.8-3.3 m).
MEASURED (record): the outline.
INFERRED: three storeys of 2.8 m in the two higher blocks and two in the north one; the south-west roof is an open porch; the
 north-east projection, hidden by trees in the scan, is a low entrance; stairs behind the tall windows.
INVENTED: grey stained boards and white trim, window sizes and places, doors, lamps, meters and vents. No page describes them.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_amherst_college_common import *

NAME='cloud_amherst_college_jenkins';IDS=['toa-9055'];A=.16
SEAT={'toa-9055':-.7}            # the model keeps the heights of the scan; the game ground here is that much lower
SID='#8b8478';SID2='#7c7569';TRM='#d9d6cb';RF='#55534f';FND='#97938a';LEAF='#4b5a55'
G0={0:[.38,.13],1:[.13,.12],2:[.12,-.63],3:[-.63,-.67],4:[-.67,-.89],5:[-.89,-.9],6:[-.9,-1.11],7:[-1.11,-1.04],8:[-1.04,-.97],9:[-.97,-.97],
 10:[-.97,-1.0],11:[-1.0,-.99],12:[-.99,-.94],13:[-.94,-.94],14:[-.94,-1.11],15:[-1.11,-1.11],16:[-1.11,-1.25],17:[-1.25,-1.24],
 18:[-1.24,-1.0],19:[-1.0,-1.06],20:[-1.06,-.87],21:[-.87,-1.0],22:[-1.0,-.68],23:[-.68,-.66],24:[-.66,-.56],25:[-.56,-.48,-.56],
 26:[-.56,-.56],27:[-.56,-.5,-.29],28:[-.29,-.16],29:[-.16,.5,.38]}

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.7);k=dict(color=RF,trim=TRM,thick=.24);l=dict(k,thick=.18);O=.35
    s=Body((-8.34-O,4.62+O,-19.86-O,-5.6+.25),[W_(-8.34,9.56,.585),E_(4.62,9.15,.6),S_(-19.86,9.3,.61)],**k)
    c=Body((-6.34-O,6.07+O,-6.6,6.22+.25),[W_(-6.34,8.02,.63),E_(6.07,8.4,.61)],**k)
    n=Body((-4.75-O,8.18+O,5.5,19.83+O),[W_(-4.75,5.55,.6),E_(8.18,5.68,.57),N_(19.83,4.9,.63)],**k)
    for x in (s,c):x.cheek=('board_batten',SID)
    Z=tile(R,[('porch',(-8.4,-6.95,-18.4,-13.45),0,dict(open=True,bodies=[Body((-8.34-.25,-6.95,-18.27-.2,-13.45+.2),[W_(-8.34,3.85,.36)],**l)])),
        ('low',(4.62,6,-15.1,-8.4),0,dict(bodies=[Body((4.62,5.8+.25,-15.05-.2,-8.46+.2),[E_(5.8,4.02,.36)],**l)])),
        ('low',(-4.8,-3.1,-20,-18.27),0,dict(bodies=[Body((-4.78-.2,-3.1,-19.86-.25,-18.27),[S_(-19.86,4.0,.6)],**l)])),
        ('lowW',(-6.5,-4.95,2.45,6.22),0,dict(bodies=[Body((-6.34-.25,-4.95,2.45-.2,6.22+.2),[W_(-6.34,2.7,.36)],**l)])),
        ('ent',(8.18,10.3,6.6,12.8),0,dict(bodies=[Body((8.18,10.21+.3,6.63-.25,12.79+.25),[E_(10.21,2.75,.36)],**l)])),
        ('south',[(-9,-20),(6.2,-20),(6.2,-6.5),(4.39,-6.5),(4.39,-5.6),(-9,-5.6)],0,dict(bodies=[s])),
        ('mid',[(-7,-5.6),(4.39,-5.6),(4.39,-6.5),(6.2,-6.5),(6.2,3.24),(4.91,3.24),(4.91,6.22),(-7,6.22)],0,dict(bodies=[c]))],('north',0,dict(bodies=[n])))
    clip(Z,(s,c,n),O)
    w=dict(bars=(1,1),frame=TRM,case=TRM,depth=.1,sill=False);dr=dict(door=True,frame=TRM,leaf=LEAF,case=TRM,depth=.14)
    FL=dict(south=(.2,3.0,5.8),mid=(.0,2.8,5.6),north=(-.35,2.45))
    def look(z,nb,L,s_,p0,p1):
        n_=z['name'];o=[];X=along(s_,p0);out=nb is None;ex=[]
        if n_ in FL:
            if L>1.7:
                k_=max(1,round(L/2.75));o=rows(bays(L,k_,.35),FL[n_],1.15,1.4,.85,**w)
                if n_=='south' and s_=='W' and L>6:                 # stair
                    x=X(-9.5);o=free(o,(x-.9,x+.9,0,9))+[W(x,1.0,z0,z0+1.7,**w) for z0 in (2.1,4.9,7.0)]+[W(x,1.0,.55,2.6,**dr)]
                if n_=='south' and s_=='W' and 4<L<6:x=X(-14.6);o=free(o,(x-.9,x+.9,0,2.9),(0,L,0,1.4))+[W(x,1.0,1.22,3.25,**dr)]
                if n_=='mid' and s_=='E' and L>6:x=X(-1.5);o=free(o,(x-.9,x+.9,-1,2.6))+[W(x,1.0,-.1,2.05,**dr)]
                if n_=='north' and s_=='N':x=L/2;o=rows((x-2.0,x+2.0),FL[n_],1.15,1.4,.85,**w)+[W(x,1.0,-.03,2.07,**dr)] if L>5 else o
                o=fit(o,profile(z['b'],p0,p1,-.02))
        elif n_=='ent' and s_=='E':
            x=L/2;o=[W(x,1.9,-.45,1.75,**dr)]+[W(x+t*2.0,1.0,.45,1.75,**w) for t in (-1,1)]
        elif n_=='ent':o=[W(L/2,.8,.6,1.8,**w)] if L>1.9 else []
        elif n_=='lowW':o=[W(L/2,1.0,.25,2.25,**dr)] if s_=='W' else []
        elif n_=='low' and L>4:o=rows(bays(L,3,.4),(.1,),1.15,1.5,.9,**w)
        elif n_=='low' and s_=='S':o=[W(L/2,.9,1.75,3.1,**w)]
        def dress(f,L,o):
            if not out:return
            trimmed(f,L,o,TRM,g(*[(a+b_)/2 for a,b_ in zip(p0,p1)])+.42 if L>1 else -9)
            if lod:return
            for d in o:
                if d.get('door') and n_!='south':lamp(f,d['x1']+.35,d['z0']+1.85)
            if n_ in FL and L>5:spout(f,.25 if s_ in'WS' else L-.25,color=TRM)
            if n_=='mid' and s_=='W' and L>5:meter(f,L-.9,n=2)
            if n_=='north' and s_=='E' and L>3:hood(f,.7,1.5)
            if n_=='north' and s_=='W' and L>5:condenser(f,2.9)
            if n_=='mid' and s_=='E' and L>5:hood(f,.45,1.4)
        lo=min(g(*p0),g(*p1),g((p0[0]+p1[0])/2,(p0[1]+p1[1])/2))
        return dict(color=SID if n_ in FL else SID2,slot='board_batten' if n_ in FL else CLAP,ops=o,base=(max(g(*p0),g(*p1))+.3,'concrete',FND),extra=dress)
    B=stand(m,Z,lod,-1.9,look,cope=TRM,g=g)
    if lod:return
    floor(m,(-8.3,-6.95,-18.2,-13.5),1.2,-.4,color='#9c968a',slot='concrete',skirt=FND)
    P=[(-8.15,v) for v in (-18.05,-15.9,-13.65)];posts(m,P,1.2,3.72,.08,TRM)
    for a,c_ in zip(P,P[1:]):balustrade(m,a,c_,1.2,color=TRM)
    m.box(-8.25,-8.05,-18.2,-13.5,3.55,3.75,'wood',TRM,'')
    vents(m,B,((-5,-12),(1.5,-9),(2.6,-1),(-3,2),(4.5,9),(-1.5,13)))
draw.angle=A
build=turned(draw)
