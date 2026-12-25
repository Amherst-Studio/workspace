"""Two-storey apartment house beside Chestnut Court, off Chestnut Street, Amherst (toa-10393), very likely the Jean Elder House.

READ (text only): the record calls it "formerly Housing Authority, removed June 2009"; that must mean the entry in the record, as the laser scan of 2015 and
 the newer map both show the building with this outline. The housing authority says that the Jean Elder House in Chestnut Street is a former
 fraternity house made into six flats for elderly and disabled people, with a community room and a laundry, and still lists it. That name
 fits the place and the size but is INFERRED: no page ties it to this outline.
MEASURED (2015 public laser scan): east block with its ridge at 7.79 m, slope .205, eaves 6.4 m; the flat middle block, 5.8 m; the flat west wing, turned by
 thirteen degrees, 5.9 m; two boxes on the roofs, 7.1 m and 6.6 m; the outside stair and the gallery of the west wing, 2.8 m; the platform
 before the south door, .6 m; the ground, 2 m higher on the north than on the south.
MEASURED (record): the outline, the stair and the gallery.
INFERRED: two floors, the lower one half in the ground on the north side; the main door at the platform in the south end.
INVENTED: brick below and boards above, colours, windows, doors, blinds, rails, the ramp, lamps, meters, vents, the shape of the two roof boxes. No sign.
SEAT: the model keeps the heights of the scan; the game ground (raised .45) is .99 m lower than that.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_gateways import *

NAME='cloud_gateways_elder_house';IDS=['toa-10393'];A=-12.1;SEAT={'toa-10393':-.99}
BRK='#a87a5c';BK2='#8c6249';BRD='#8d9486';BR2='#a9ab9b';TR='#e4e0d3';RF='#5b5a58';FR='#d9d6cb';LF='#5a4a3e';CON='#aaa59a'
GL=('#33434a','#8d938f','#3b4f57','#2d3d45','#a39b86');LE,UE=.65,3.55;LW,UW=.1,2.85
P0,P1,P2=(-23.62,-8.78),(-12.14,-11.47),(-9.44,-.32);D=(.9736,-.2281);N_IN=(.2281,.9736)
at_=lambda x,d:(P0[0]+D[0]*x-N_IN[0]*d,P0[1]+D[1]*x-N_IN[1]*d)            # along the south wall of the west wing, d metres out from it

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.99);H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.22)
    ea=Body((1.95,17.05,-17.4,15.1),[(.206,0,5.82),(-.204,0,9.75)],**H);fl=dict(par=.14,copeslot='metal')
    Z=tile(R,[('head',[at_(3.4,.05),at_(7.4,.05),at_(7.4,-1.85),at_(3.4,-1.85)],6.42,dict(fl)),('box',(-17.0,-13.6,4.5,7.0),6.98,dict(fl)),
              ('porch',(7.4,11.2,-19,-17.0),2.4,dict(fl)),('east',(2.4,16.6,-17.05,14.72),0,dict(bodies=[ea])),
              ('wing',[P0,P1,P2,(-9.44,.6),(-20.9,2.6),(-20.9,2.15)],5.76,dict(fl))],('mid',5.62,dict(fl)))
    BE=[-17.05+31.77/8*(i+.5) for i in range(8)]
    win=lambda x,w,z0,h=1.35,i=0,v=1,**k:shop(x,w,z0,z0+h,v,0,FR,**{**dict(glass=GL[i%5],sill=True,depth=.14),**k})
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];out=nb is None
        gx=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
        dr=lambda x,f,w=1.0,glass=False,**k:door(x,f,w,2.1,LF,FR,glass,**k)
        def both(x,w,f0,f1,i):
            zl=max(f0+.85,gx(x)+.35);q_=[win(x,w,f1+.8,1.35,i)]
            return q_+([win(x,w,zl,f0+2.2-zl,i+2)] if f0+2.2-zl>.5 else [])
        if n=='east':
            if s=='E':
                for i,v in enumerate(BE):o+=both(X(v),2.0,LE,UE,i) if i!=4 else [dr(X(v),max(LE,gx(X(v))+.1)),win(X(v),1.0,UE+.8,1.35,1,0)]
            elif s=='W':
                for i,v in enumerate(BE):
                    x=X(v)
                    if not 1.2<x<L-1.2:continue
                    if out:o+=both(x,2.0,LE,UE,i+1)
            elif s=='S':
                for i,u in enumerate((4.7,14.1)):
                    if p0[0]-.1<=u<=p1[0]+.1:o+=both(X(u),2.2,LE,UE,i)
                o+=[win(X(9.3),1.6,UE+.8,1.35,2)] if .9<X(9.3)<L-.9 else []
            elif s=='N':
                for i,u in enumerate((5.2,9.5,13.8)):o+=[win(X(u),2.0 if i!=1 else 1.1,UE+.8,1.35,i,1 if i!=1 else 0)]
        elif n=='porch':
            if s=='S':o=[W(L/2,1.7,.64,2.2,door=True,frame=FR,leaf='#55605e',depth=.12,sill=False,head=None,nostep=True)]
        elif n in('mid','wing') and out:
            if s=='S' and n=='mid':
                for i,u in enumerate((-6.6,-3.0,.6)):o+=both(X(u),1.9,LW,UW,i) if i!=1 else [dr(X(u),LW,1.0,True),win(X(u),1.5,UW+.8,1.35,3)]
            elif s=='S':
                o=both(1.7,1.7,LW,UW,1)+[win(8.3,1.2,LW+.85,1.2,2,0),dr(9.4,UW,1.0,nostep=True),win(5.4,1.0,LW+1.0,.9,0,0)]
            elif s=='E':
                for i,x in enumerate(bays(L,3,.4)):o+=[dr(x-.95,UW,.95,nostep=True),win(x+.55,1.4,UW+.7,1.4,i),win(x+.4,1.7,LW+.85,1.25,i+1)]
            elif s=='N' and L>2:
                for i,x in enumerate(bays(L,max(1,round(L/3.7)),.2)):
                    if n=='mid' and L>8 and p0[0]<-8 and i==1:o.append(dr(x,UW,1.0))
                    elif L>5 and i==1 and p0[0]>-8:o.append(shop(x,2.6,UW+.35,UW+2.3,2,0,FR,glass=GL[1]))
                    else:o.append(win(x,2.0,UW+.75,1.4,i))
            elif s=='W' and L>2:
                for i,x in enumerate(bays(L,max(1,round(L/3.6)),.3)):o+=both(x,1.8,LW,UW,i)
        elif n=='box' :o=[shop(L/2,L-.7,6.15,6.8,max(1,round(L/1.1)),0,FR,glass=GL[1],sill=False)]
        o=[w for w in o if w['x0']>.12 and w['x1']<L-.12]
        def dress(f,L,o):
            if lod or n in('box','porch'):return
            z1={'east':UE,'mid':UW,'wing':UW}.get(n)
            if z1 and at(f.low,L/2)<z1-.6:band(f,o,z1-.16,z1+.02,TR,.045,'wood')
            if n=='east' and out:
                if s in 'NS':
                    if L>9:louvre(f,X(9.55),1.1,6.55,7.1)
                else:
                    for i in (1,3,5,6):
                        x=(X(BE[i])+X(BE[i+1]))/2
                        if .4<x<L-.4:spout(f,x,6.0,TR)
                    for i,v in enumerate(BE):
                        if i%3==1 and 1<X(v)<L-1:hood(f,X(v)+1.35,LE+1.9)
                if s=='E' and L>20:lamp(f,X(BE[4])+.85,max(LE,f.g(X(BE[4])))+1.9);meter(f,X(BE[4])-1.6,n=3)
            if n=='mid' and s=='S' and L>9:lamp(f,X(-3.0)+.85,2.0);spout(f,X(-1.2),5.3,TR)
            if n=='mid' and s=='N' and L>7:pack(f,L/2+1.9,5.1);spout(f,.3,5.3,TR)
            if n=='wing' and s=='E' and L>9:
                for x in bays(L,3,.4):pack(f,x-.15,5.0)
            if n=='wing' and s=='S' and p0[0]<-23:condenser(f,2.75)
            if s=='W' and L>3:spout(f,L-.4,5.3,TR)
        lo_=nb is None
        up=dict(base=((UE if n=='east' else UW)-.08,'brick',BRK)) if lo_ and n!='porch' else {}
        return dict(color=BRK if n in('porch','head') else BR2 if n=='box' else BRD,slot='brick' if n in('porch','head') else 'board_batten',ops=o,extra=dress,**up)
    B=stand(m,Z,lod,-1.0,look,cope=TR,g=g)
    # ---- outside stair and gallery of the west wing
    zg=g(*at_(4.0,1.0));zt=UW-.03
    def south(f,L):
        n_=16;t=.29;x0=8.55-n_*t
        for i in range(n_):bx(f,x0+i*t,x0+(i+1)*t+.03,.12,1.28,zg+(i+1)*(zt-zg)/n_-.09,zg+(i+1)*(zt-zg)/n_,CON if i%2 else shade(CON,.94),'concrete','')
        for d in (.14,1.24):f.poly([(x0,-d-(.03 if d>1 else -.03),zg-.15),(8.6,-d-(.03 if d>1 else -.03),zt-.45),(8.6,-d-(.03 if d>1 else -.03),zt-.05),(x0,-d-(.03 if d>1 else -.03),zg+.2)],'metal',IRON)
        bx(f,8.55,13.2,.03,1.35,zt-.18,zt,CON,'concrete','')
        if lod:return
        f.tube((x0,-1.24,zg+1.05),(8.55,-1.24,zt+.95),.03,n=5,slot='metal',color=IRON,caps=False)
        for k in range(0,n_+1,2):f.tube((x0+k*t,-1.24,zg+k*(zt-zg)/n_),(x0+k*t,-1.24,zg+k*(zt-zg)/n_+1.02),.02,n=4,slot='metal',color=IRON,caps=False)
    face(m,P0,P1,south)
    def east(f,L):
        bx(f,-1.35,L+.0,.03,1.35,zt-.18,zt-.004,CON,'concrete','')
        for x in (-1.2,2.4,6.0,9.6):bx(f,x-.07,x+.07,1.18,1.32,-.6,zt-.18,TR,'wood','du')
    face(m,P1,P2,east)
    ex=(D[0],D[1]);ey=(-N_IN[0],-N_IN[1])
    c=(P1[0]+D[0]*1.3+ey[0]*1.3,P1[1]+D[1]*1.3+ey[1]*1.3);e_=(P2[0]+D[0]*1.3,P2[1]+D[1]*1.3)
    if lod:return
    balustrade(m,at_(8.62,1.3),c,zt,1.0,IRON,.16,'metal');balustrade(m,c,(e_[0]-.0,e_[1]-.15),zt,1.0,IRON,.16,'metal')
    # ---- platform, steps and ramp at the south door
    gp=g(9,-18.3);m.box(6.3,10.6,-20.4,-18.08,-1.2,.62,'concrete',CON,'d')
    for i in range(4):m.box(7.4,9.4,-20.4-(i+1)*.3,-20.4-i*.3,-1.2,.62-(i+1)*(.62-gp)/5,'concrete',CON if i%2 else shade(CON,.93),'d')
    P=[(10.6,-19.9),(18.6,-19.9),(18.6,-18.5),(10.6,-18.5)];z0,z1=.62,g(16.6,-17.3)+.03
    m.poly([(*P[0],z0),(*P[1],z1),(*P[2],z1),(*P[3],z0)],'concrete',shade(CON,1.04))
    m.poly([(P[0][0],P[0][1],-1.2),(P[1][0],P[1][1],-1.2),(P[1][0],P[1][1],z1),(P[0][0],P[0][1],z0)],'concrete',CON);m.poly([(P[2][0],P[2][1],-1.2),(P[3][0],P[3][1],-1.2),(P[3][0],P[3][1],z0),(P[2][0],P[2][1],z1)],'concrete',CON)
    for v in (-19.82,-18.58):
        for h in (.5,.92):m.tube((10.6,v,z0+h),(18.5,v,z1+h),.025,n=5,slot='metal',color=IRON,caps=False)
        for k in range(5):u=10.7+k*1.92;zz=z0+(z1-z0)*(u-10.6)/8;m.tube((u,v,zz-.1),(u,v,zz+.92),.022,n=5,slot='metal',color=IRON,caps=False)
    balustrade(m,(6.36,-18.2),(6.36,-20.34),.62,.95,IRON,.16,'metal');balustrade(m,(6.36,-20.34),(7.3,-20.34),.62,.95,IRON,.16,'metal');balustrade(m,(9.5,-20.34),(10.54,-20.34),.62,.95,IRON,.16,'metal')
    # ---- roofs
    vents(m,B,((5.6,-12.0),(5.6,-3.6),(13.4,4.4),(13.4,11.6)),.45);fan(m,9.5,7.5,7.7,.7,.32)
    for u,v in ((-3.5,4.0),(-9.6,7.2)):unit(m,u,v,5.62,1.8,1.3,1.0)
    pipes(m,((-6.4,2.4),(-19.2,5.2),(-1.0,7.6)),5.62);pipes(m,((-14.5,-4.0),(-18.6,-4.4)),5.76);hatch(m,-12.6,-6.0,5.76)
draw.angle=A
build=turned(draw)
