"""Small shopping centre on University Drive, Amherst (toa-9174): a flat block and steep gabled shops around covered walks.

READ (town record; public map, text only): built in 1986, one storey of shops; in use in 2026 by places to eat, shops, a laundry, a bank and
 health practices. No name or brand is shown.
MEASURED (2015 public laser scan): the south block is flat at 6.3 m with a sloping front over a walk on the west; a gabled part (9.7 and 11.3 m)
 closes it on the north-west; behind it a flat part of 4.4 m; north of that three steep gable roofs in the shape of an H, ridges 13.2, 13.2
 and 12.8 m, slopes near 45 degrees; a flat part of 4.4 m on the east; sloping roofs of 3.7 to 5 m over the walks on the west; two small
 gabled porches and a flat canopy of 2.6 m on the east; the units on the roofs.
MEASURED (record): the outline, with the cut-out for the loading yard in the south-east corner.
INFERRED: that the walks under the low roofs are open to the car park; shop fronts behind them.
INVENTED: brick, boards, shingles and all colours, every window, door, post, lamp and plain sign board, how the shops are divided.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_college_2_common import *

NAME='cloud_college_2_centre';IDS=['toa-9174'];A=6.07
SEAT={'toa-9174':-.24}
BR='#9a6a55';BR2='#875b48';BRD='#b7b1a2';TRM='#e4e0d5';RF='#77736b';MEM='#94938c';LEAF='#3f5148';SGN='#5a6a63';CON='#a5a199';FL=.34
G0={0:[.04,.04],1:[.04,-.02],2:[-.02,-.08],3:[-.08,.01],4:[.01,.01],5:[.01,.07,.05,.06,.08,-.13],6:[-.13,-.16],7:[-.16,-.11],8:[-.11,-.1],
 9:[-.1,-.02],10:[-.02,-.03,-.05],11:[-.05,-.13],12:[-.13,-.14],13:[-.14,-.05],14:[-.05,.03],15:[.03,-.01],16:[-.01,.01,.01],17:[.01,.02],
 18:[.02,.08],19:[.08,.04,.02,-.19],20:[-.19,-.15,-.13],21:[-.13,-.06],22:[-.06,-.1,-.1,-.11,-.11,-.11,-.11,-.13,-.2],
 23:[-.2,-.25,-.31,-.38,-.46,-.54,-.61],24:[-.61,-.88,-.7],25:[-.7,-.39],26:[-.39,-.28],27:[-.28,-.21,-.19,-.17,-.12,-.12,-.16,-.16],
 28:[-.16,-.17],29:[-.17,-.17],30:[-.17,-.15],31:[-.15,-.16],32:[-.16,.0],33:[.0,-.01,.02,.0,.01,.05],34:[.05,-.16],
 35:[-.16,-.11,-.1,-.1,-.13,-.16],36:[-.16,.04]}

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.24);k_=dict(slot='roof_asphalt',color=RF,trim=TRM,thick=.26)
    gab=Body((-20.2-.25,-3.3+.25,-8.1,4.76+.3),[N_(4.76,3.65,1.02),S_(-7.7,6.6,1.0)],**k_)
    gabw=Body((-27.08-.3,-20.0,-7.71-.3,4.76+.3),[N_(4.76,3.65,1.0),S_(-7.71,3.62,.95)],**k_)
    wst=Body((-25.73-.3,-23.36,-32,-4),[W_(-25.73,3.72,1.1)],**k_)
    strip=Body((-9.48-.3,-6.96,1.0,18),[W_(-9.48,3.72,.9)],**k_)
    g1=Body([(-10.72-.3,14.3-.3),(-6.9,14.0),(-6.9,18.0-.3),(15.45+.3,17.7),(15.45+.3,29.0+.2),(-11.02,29.2)],[S_(18.1,7.62,1.02),N_(28.36,8.42,1.0)],**k_)
    g2=Body((-8.6-.3,15.39+.3,54.5-.3,64.48+.3),[S_(54.6,7.7,1.0),N_(64.48,8.05,1.0)],**k_)
    e1=Body((-11.98-.3,-8.5,56.32-.3,63.0+.25),[S_(56.32,7.7,1.0),N_(63.0,7.5,1.03)],**k_)
    spine=Body((-7.95-.3,3.1+.3,23.6,59.7),[W_(-7.95,7.5,1.06),E_(3.1,7.5,1.0)],**k_)
    bay=Body((-11.79-.3,-7.5,35.89-.25,43.67+.25),[W_(-11.79,3.45,1.05)],**k_)
    leS=Body((-9.69-.3,-7.93,28.0,35.89),[W_(-9.69,3.62,.88)],**k_);leN=Body((-9.8-.3,-7.93,43.67,54.5),[W_(-9.8,3.62,.88)],**k_)
    aw=Body((-11.98-.3,-8.58,62.98,64.48+.3),[N_(64.48,3.72,.62)],**k_)
    p1=gable(15.42,17.8,21.7,25.5,3.75,4.95,over=.2,end=(0,.2),**dict(k_,thick=.18));p2=gable(15.41,17.63,55.76,60.48,3.65,4.95,over=.2,end=(0,.2),**dict(k_,thick=.18))
    hood=level((-11.2,-8.5,54.4,56.32),4.55,color=MEM,trim=TRM)
    fl=dict(par=.18,decks=('roof_membrane',MEM));op=lambda *B:dict(open=True,bodies=list(B))
    Z=tile(R,[('stub',(22.88,26.5,-6.6,-5.3),0,dict(void=True)),
        ('porch',(15.42,18,55.7,60.5),0,op(p2)),
        ('gab',[(-20.2,-7.9),(-3.3,-7.9),(-3.3,1.88),(-7.0,1.88),(-7.0,4.76),(-20.2,4.77)],0,dict(bodies=[gab])),
        ('gabw',[(-27.1,-7.72),(-23.4,-7.72),(-23.4,-4.74),(-20.2,-4.74),(-20.2,4.77),(-27.1,4.77)],0,dict(bodies=[gabw])),
        ('walkS',(-25.8,-23.4,-32,-7.71),0,op(wst)),
        ('g1',[(-10.8,14.32),(-7,14.32),(-7,18.1),(15.45,18.1),(15.45,29.0),(-7.95,29.0),(-7.95,28.36),(-10.8,28.36)],0,dict(bodies=[g1,spine])),
        ('walkM',(-9.6,-7.0,4.7,14.32),0,op(strip)),
        ('end',(-12,-8.6,56.32,63.0),0,dict(bodies=[e1])),('walkN',(-12,-8.6,63.0,64.6),0,op(aw)),
        ('hood',(-11.3,-8.6,54.5,56.32),0,dict(bodies=[hood])),
        ('g2',(-8.6,15.42,54.5,64.6),0,dict(bodies=[g2,spine])),
        ('bay',(-11.9,-7.95,35.89,43.67),0,dict(bodies=[bay])),
        ('walkA',(-9.9,-7.95,28.3,35.89),0,op(leS)),('walkB',(-9.9,-7.95,43.67,54.5),0,op(leN)),
        ('spine',(-7.95,3.1,29.0,54.5),0,dict(bodies=[spine])),
        ('east',(3.0,20.2,27.9,55.3),4.38,fl),('mid',(-7.0,15.5,1.88,18.1),4.4,fl)],('main',6.28,fl))
    w=dict(frame=TRM,depth=.14);wc=dict(w,case=TRM);dr=dict(door=True,frame=TRM,leaf=LEAF,depth=.18)
    def shops(L,n,a=.4,z0=None,zt=2.95,k=6):
        """n shops along a wall with a door each; returns the openings and the piers between them."""
        o=[];P=[a+(L-2*a)*i/n for i in range(n+1)]
        for i,(x,y) in enumerate(zip(P,P[1:])):
            o+=[W((x+y)/2,y-x-1.0,z0,zt,frame=TRM,depth=.22)] if lod else shopfront(x+.4,y-.4,z0,zt,k,TRM,(k//2,) if y-x<7 else (k//2-1,k//2),LEAF)
        return o,P
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);op_=nb is not None and nb['o'].get('open');out=nb is None;P=[];sg=[];gx=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
        lv=FL if op_ and not(n=='main' or z is None) else .12 if op_ else round(max(gx(L*i/6) for i in range(7))+.08,2)
        def dz(x,w_=1.0,h=2.15,**k):t=round(max(gx(x-w_/2),gx(x+w_/2))+.12,2);return W(x,w_,t,t+h,**dict(dr,**k))
        small=lambda X_,z0,z1,w_=1.5:[W(x,w_,z0,z1,bars=(1,1),**w) for x in X_]
        if n=='main':
            if s=='W' and op_:o,P=shops(L,3,z0=lv);sg=[]
            elif s=='W' and L>8:o,P=shops(L,2,z0=lv);sg=[(a+1.2,b-1.2,3.7,4.5) for a,b in zip(P,P[1:])]
            elif s=='S' and L>20:
                Q=bays(L,7,.8);o=small([Q[i] for i in (0,1,3,4,6)],1.0,2.6,1.9)+[dz(Q[2],solid=True),dz(Q[5],1.9,solid=True)]
            elif s=='E' and out and L>20:
                Q=bays(L,9,1.0);o=small([Q[i] for i in (0,2,3,5,6,7)],1.0,2.6,1.9)+[dz(Q[1],solid=True),dz(Q[4],1.9,solid=True),dz(Q[8]-1.4,solid=True)]
            elif s=='E' and out and L>5:o=shopfront(.6,L-1.0,round(max(gx(0),gx(L))+.1,2),2.45,5,TRM,(2,),LEAF)
            elif out and L>12:                                                 # the diagonal wall of the loading yard
                Q=bays(L,3,.6);o=[roll(Q[0],3.0,.35,3.5,leaf='#c9c6bb')|dict(nostep=True),roll(Q[1],3.0,.35,3.5,leaf='#c9c6bb')|dict(nostep=True),dz(Q[2],solid=True)]
            elif out and L>5:o=[dz(L/2,1.0,solid=True)]
        elif n=='gabw':
            if s=='W' and L>8:o,P=shops(L,2,z0=lv);c=L/2;o+=[W(c+t*1.7,1.4,5.0,6.8,bars=(1,1),**wc) for t in (-1,0,1)];sg=[(c-3.4,c+3.4,3.45,4.15)]
            elif s=='N':o,P=shops(L,1,z0=lv)
        elif n=='gab':
            if s=='N' and out:o,P=shops(L,2,z0=lv)
            elif s=='E' and L>6:o=[W(X(-2.8),1.2,7.6,9.0,bars=(1,1),**wc)]
        elif n=='mid':
            if s=='W' and op_:o,P=shops(L,2,z0=lv)
            elif s=='E':Q=bays(L,4,.6);o=small([Q[i] for i in (0,2)],1.1,2.7,1.9)+[dz(Q[1],1.9,solid=True),dz(Q[3],solid=True)]
        elif n=='g1':
            if s=='W' and L>8:o,P=shops(L,2,z0=lv);c=X(23.4);o+=[W(c+t*1.9,1.6,5.2,7.2,bars=(1,2),**wc) for t in (-1,0,1)]+[W(c,1.3,9.0,10.4,bars=(1,1),**wc)];sg=[(c-3.8,c+3.8,3.5,4.3)]
            elif s=='E' and out:
                c=X(23.6);t=round(max(gx(c-1),gx(c+1))+.1,2);o=[W(c,1.9,t,t+2.2,**dr)]+[W(c+q_*3.3,1.9,.95,2.75,bars=(1,1),**wc) for q_ in (-1,1)]+[W(c+t_*1.9,1.4,5.6,7.2,bars=(1,1),**wc) for t_ in (-1,0,1)]+[W(c,1.2,9.0,10.3,bars=(1,1),**wc)]
            elif s=='S' and L>12:o=[W(x,1.5,5.4,6.7,bars=(1,1),**wc) for x in bays(L,6,.8)]
            elif s=='N' and L>9:o=[W(x,1.5,5.4,6.7,bars=(1,1),**wc) for x in bays(L,4,.8)]
        elif n=='g2':
            if s=='N' and L>12:Q=bays(L,7,.8);o=[W(x,1.6,a,b_,bars=(1,1),**wc) for x in Q for a,b_ in ((1.0,2.7),(4.6,6.3))]
            elif s=='E' and L>2:
                c=X(58.2);t=round(gx(X(58.2)) +.12,2)
                if op_:o=[W(L/2,1.9,FL+.02,2.3,**dr)]+[W(L/2+t_*1.75,1.0,.9,2.3,bars=(0,1),**wc) for t_ in (-1,1)]
                o+=[W(X(59.6)+t_*1.7,1.4,5.6,7.2,bars=(1,1),**wc) for t_ in (-1,0,1) if .8<X(59.6)+t_*1.7<L-.8]
                if not op_ and L>3:o+=[W(L/2,1.6,1.0,2.7,bars=(1,1),**wc)]
            elif s=='S' and L>9:o=[W(x,1.5,5.4,6.7,bars=(1,1),**wc) for x in bays(L,4,.8)]
        elif n=='end':
            if s=='W':o,P=shops(L,1,z0=lv);c=L/2;o+=[W(c+t*1.2,1.3,4.7,6.6,bars=(1,1),**wc) for t in (-.8,.8)]
            elif s=='N':o,P=shops(L,1,k=4,z0=lv)
        elif n=='spine':
            if s=='W' and op_:o,P=shops(L,1 if L<8 else 2,z0=lv);o+=[W(x,1.5,5.75,6.95,bars=(1,1),**wc) for x in bays(L,2 if L<8 else 4,.5)]
            elif s=='E':o=[W(x,1.5,5.4,6.7,bars=(1,1),**wc) for x in bays(L,7,.8)]
        elif n=='bay':
            if s=='W':o,P=shops(L,1,zt=2.8,z0=lv)
            elif s in'NS' and L>2:o=[W(L/2,1.6,.9,2.8,frame=TRM,depth=.2)]
        elif n=='hood' and s=='W':o=[W(L/2,1.0,lv,2.3,**dr)]
        elif n=='east':
            if s=='E':Q=bays(L,7,.8);o=small([Q[i] for i in (0,2,3,5)],1.0,2.6,1.9)+[dz(Q[1],solid=True),dz(Q[4],1.9,solid=True),dz(Q[6],solid=True)]
            elif out and L>3:o=small([L/2],1.0,2.6,1.6)
        o=fit(o,f_top(z,p0,p1))
        def dress(f,L,o):
            if lod or not(out or op_) :return
            a,e=f.ends
            for x in P[1:-1]:bx(f,x-.3,x+.3,0,.12,-.6,3.1,BR2,'brick','bd')
            for x0,x1,y0,y1 in sg:bx(f,x0,x1,0,.12,y0,y1,TRM,'wood','b');bx(f,x0+.1,x1-.1,.12,.14,y0+.1,y1-.1,SGN,'wood','b')
            if L>3:belt(f,o,a,e,3.08,3.28,.06,TRM,'wood')
            if out and s in'E' or n=='main' and s=='S' or n=='main' and s not in 'NESW':
                for d in o:
                    if d.get('door'):lamp(f,d['x1']+.45,d['z0']+1.9)
            if n in('main','east','mid') and out and L>9:
                for x in (.5,L-.5):spout(f,x,4.0 if n!='main' else 5.9,TRM)
            if n=='g2' and s=='N':
                for x in (.4,L-.4):spout(f,x,7.4,TRM)
            if n=='main' and out and L>7 and s!='W':                          # brick piers and a panel between them, high on the back walls
                k=dict(E=9,S=7).get(s,3) if L>12 else 1;m_=1.0 if s=='E' else .8 if s=='S' else .6
                q_=[m_+(L-2*m_)*i/k for i in range(k+1)] if L>12 else [L*.5-3.2,L*.5+3.2]
                if L>12:fence(f,L,q_,.1,.46,6.24,.42,BR2)
                for x,y in zip(q_,q_[1:]):
                    if y-x>2:panel(f,x+.45,y-.45,4.05,5.75,BR2)
            if n=='main' and s=='E' and L>20:
                Q=bays(L,9,1.0);condenser(f,(Q[2]+Q[3])/2);condenser(f,(Q[6]+Q[7])/2);dumpster(f,(Q[4]+Q[5])/2+.3,1.0)
            if n=='main' and s=='S' and L>20:meter(f,L-1.2,n=3);Q=bays(L,7,.8);condenser(f,(Q[3]+Q[4])/2)
            if n=='main' and out and len(o)==3 and 12<L<15:
                for d in o[:2]:bx(f,d['x0']-.2,d['x1']+.2,0,.35,-1.2,.33,IRON,'metal','b');bx(f,d['x0']-.35,d['x1']+.35,0,1.0,3.7,3.9,LEAF,'metal','b')
        up=dict(gab=1,gabw=1,g1=1,g2=1,spine=1,end=1,bay=1).get(n)
        if up:return dict(color=BRD,slot='clapboard',ops=o,base=(3.1,'brick',BR) if out or op_ else None,extra=dress)
        return dict(color=BR,slot='brick',ops=o,base=(.45,'concrete',CON) if out else None,extra=dress)
    def f_top(z,p0,p1):return z['deck']+.1 if 'par' in z['o'] else 99
    clip(Z,[gab,gabw,wst,strip,g1,g2,e1,spine,bay,leS,leN,aw],.3)
    B=stand(m,Z,lod,-1.9,look,cope=TRM,g=g)
    # floors, posts and beams of the covered walks
    for u0,u1,v0,v1 in ((-25.73,-23.4,-32,-7.71),(-9.48,-7.0,4.76,14.32),(-9.69,-7.95,28.36,35.89),(-9.8,-7.95,43.67,54.5),(-11.98,-8.6,63,64.48),(15.42,17.7,21.8,25.4),(15.42,17.63,55.76,60.48),(22.88,25.78,-6.5,-5.38)):
        m.box(u0+.004,u1,v0+.004,v1-.004,-1.0,.12 if v1<0 else FL,'concrete',CON,'d')
    m.box(-7.14,-6.98,1.9,18.0,4.3,5.75,'clapboard',BRD,'d')                    # back of the sloping front of the flat part
    m.box(22.9,25.75,-3.6,1.86,2.36,2.62,'metal',TRM,'')
    p1.own=p1.cov=Point(999,999).buffer(.01);roof(m,[p1],lod)
    if lod:return
    W_P=[(-25.55,v) for v in rng(-31.7,-8.0,8)]+[(-9.3,v) for v in rng(5.0,14.0,4)]+[(-9.5,v) for v in rng(28.7,35.6,3)]+[(-9.6,v) for v in rng(43.95,54.2,4)]
    posts(m,W_P,FL,3.62,.13,TRM);posts(m,[(-11.8,64.3),(-8.8,64.3),(17.5,22.0),(17.5,25.2),(17.45,55.95),(17.45,60.3)],FL,3.6,.12,TRM)
    posts(m,[(25.5,-3.35),(25.5,-.9),(25.5,1.6)],-.3,2.36,.08,TRM,'metal')
    for u,v0,v1 in ((-25.55,-31.9,-7.8),(-9.3,4.9,14.2),(-9.5,28.5,35.8),(-9.6,43.75,54.4)):m.box(u-.1,u+.1,v0,v1,3.2,3.5,'wood',TRM,'')
    for u,v,z,a,h in ((4.2,50.6,4.38,1.1,1.1),(8.4,50.5,4.38,1.1,1.2),(4.3,47,4.38,1.0,1.0),(8.4,46.9,4.38,1.4,1.3),(13.9,44.3,4.38,.9,.8),(4.6,39.6,4.38,1.1,1.3),(8.4,39.4,4.38,1.1,1.0),(4.2,32,4.38,1.1,1.0),(8.4,31.7,4.38,1.3,1.3),
        (3,14.4,4.4,1.0,1.3),(5.6,14.3,4.4,1.1,1.4),(8.4,14.4,4.4,1.3,1.4),(5.2,5.5,4.4,1.2,1.2),(12.6,-15.6,6.28,1.7,1.4),(9.7,-22.8,6.28,2.0,1.6),(-4.6,-41.4,6.28,1.5,1.6),(-2.3,-43,6.28,1.5,1.6),(18,-35.2,6.28,1.1,1.1),(16.4,-15,6.28,.9,1.3)):
        m.box(u-a,u+a,v-a*.8,v+a*.8,z-.03,z+h,'metal_panel','#8f948f','d')
    m.box(17.9,22.4,-13.6,-13.2,6.25,7.5,'metal_panel','#8f948f','d')
    vents(m,B,((0,-10),(-14,-20),(6,-34),(12,8),(15,33),(-10,-48)),.5,.09)
def rng(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
draw.angle=A
build=turned(draw)
