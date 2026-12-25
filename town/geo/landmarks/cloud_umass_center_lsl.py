"""Life Science Laboratories, UMass Amherst (ma-115711_905124). The record has no name.

READ (campus, architect and trade pages, text only): Wilson Architects, opened 2013, about 310,000 square feet, seven
 storeys, laboratories, LEED Gold; joined below ground to the Integrated Science Building, with which it frames a
 courtyard; the outer wall is a unit curtain wall. The size, the place and the height fit this footprint. No page
 describes the other wall materials.
MEASURED (2015 public laser scan): a curved north wing at 22.4 m with a 15.1 m strip on its east side; a south wing at
 27.3 m with a raised strip at 28.6 m, four sunk wells at 24.4 m and a 19.9 m shoulder on the east and west; a plant
 house across the middle, walls 31.6 m, roof 30.2 m, its south row about 36 m; a second one at the north end, walls 26.6 m,
 with plant to 32 m and sunk decks at 25.3 and 22.4 m; a west lobe at 20.0 m and 15.0 m; a terrace at 0.3 m; ground falling 7 m from south to north-west.
MEASURED (record): the outline. North of the plant house the scan stands 5 to 8 m west of the outline, elsewhere they
 agree; the outline was kept and the roof edges stand where the scan has them, so the 15 m strip is wider than in life.
INFERRED: storeys at -4.6, 0.3, 5.2, 10.15, 15.07 and 19.92 m from the roof levels, the top one of each wing taller.
INVENTED: brick, stone and metal and their colours, the size and rhythm of the glazing, fins, doors, dock, louvres,
 stacks and roof units.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import *

NAME='cloud_umass_center_lsl';IDS=['ma-115711_905124'];A=25
SEAT={IDS[0]:5.35}
BR='#8c5744';STO='#c0b8a6';MP='#a9afae';MP2='#6f797d'
FL=[-4.6,.3,5.2,10.15,15.07,19.92]

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A),1.0);g=site(IDS[0],R,SEAT[IDS[0]]);cp=(ALU,.08,.25);D=dict(cope=cp)
    f0=dict(top=0,cope=cp);met=lambda c=MP2:[(99,c,'metal_panel')]
    Z=zones(R,[
        # plant house across the middle: its south row, a raised west edge and two sunk yards
        ('tall',[(-14.3,-16.5),(-9,-15.9),(-3,-14.4),(1.6,-13),(1.8,-11.3),(-4,-11.8),(-14,-14)],36.2,dict(top=.1,cope=cp)),
        ('yard',(-1,1.2,-6.8,-1.2),27.3,f0),('yard',(-8.3,-4.5,-7.8,-4.8),27.6,f0),
        ('rim',[(-21,-4.9),(-15.2,-17.4),(-14.4,-17.4),(-14.4,-14),(-12.8,-14),(-18,-4.4)],31.55,f0),
        ('plant',[(-21,-4.3),(-15.2,-17.4),(-9,-16.5),(3.9,-13.9),(3.2,-9),(1.5,.2)],30.2,dict(top=1.4,cope=cp)),
        # north end: high rim, plant row and sunk decks
        ('c22',[(-2.6,74.2),(-.5,74),(1,75.6),(2.6,75.4),(2.6,73.8),(5.6,73.3),(5.8,71.9),(8.5,71.3),(10.4,70),(10.2,68),(8.5,68.3),(2.4,70),(-2.6,71.6)],22.4,f0),
        ('b25',[(2.6,73.8),(5.6,73.3),(7.2,73.3),(7.2,76.5),(2.6,76.5)],25.3,f0),('b25',[(-6,70.5),(-2.6,71.6),(2.4,70),(8.5,68.3),(8.3,66.6),(7.5,64.6),(3,66),(-2,67.7),(-6,68.6)],25.3,f0),
        ('nplant',[(-2.6,64.9),(-2.4,67.2),(7.8,63.9),(7.4,62)],31.9,dict(top=.1,cope=cp)),('b25',[(-5,66.4),(-5,64.4),(-1,62.6),(2.5,61.9),(4.5,60.9),(6.4,60.9),(6.4,62.3),(-2.6,64.9)],25.3,f0),
        ('pent',[(-9,62.6),(-3.6,61.4),(1.8,59.2),(5,57.6),(8.4,57),(8.8,60.5),(9.6,63),(10.4,65),(11.6,66),(12.3,67.4),(10.7,67.8),(10.7,69),(12.4,69.8),(12.6,74),(8,74.4),(8,90),(-11,90)],26.5,dict(top=.1,cope=cp)),
        # south wing: raised rims round sunk decks
        ('well',(-7.8,-.9,-63.8,-51),24.35,f0),('well',(-10,-5,-37.6,-32.8),24.45,f0),('well',(-9.6,-7.9,-47.2,-42),24.35,f0),('well',(-11.6,-10.5,-31.5,-26.5),24.45,f0),
        ('hi',[(-30,-12),(-8.6,-18.5),(-7.6,-21),(-6.3,-25),(-4.9,-31),(-3.6,-37),(-3.6,-44),(-2,-50),(.6,-51),(.6,-64.4),(-7.7,-64.4),(-8.9,-63),(-9.3,-52),(-10.4,-47),(-10.6,-39),(-12,-37),(-14.5,-28),(-20,-28)],28.6,dict(top=.05,cope=cp)),
        ('south',[(-30,-12),(2,-4.5),(4.8,-5.6),(6.2,-9),(8.3,-14),(9.2,-22),(10.8,-30),(12.2,-38),(13,-46),(13,-69.6),(10.8,-69.6),(10.8,-71.2),(2.9,-71.2),(2.9,-90),(-20,-90),(-20,-71.2),(-4.8,-71.2),(-4.8,-64.4),(-7.7,-64.4),(-8.9,-63),(-9.3,-52),(-10.4,-47),(-10.6,-39),(-12,-37),(-14.5,-28),(-20,-28)],27.3,dict(top=1.1,cope=cp)),
        ('shw',(-20,-8.9,-66,-50),21.0,dict(top=.1,cope=cp)),
        ('north',[(-15.4,-6),(4.2,-6),(4.2,8.6),(3.3,8.6),(3.3,27),(4.9,32),(5.4,43),(7.2,48),(9,52.5),(9.6,56),(11.6,57.5),(11.6,60),(12.8,61),(13,63.6),(9,63.8),(-40,90),(-40,7.4),(-16.7,7.4),(-16.7,5.6),(-15.4,5.2)],22.4,dict(top=.9,cope=cp)),
        ('strip',(3,60,8.6,90),15.07,dict(top=.3,cope=cp)),('lobe',(-20.9,-14,-6.8,-.1),15.05,dict(top=.3,cope=cp)),
        ('ter',(-40,-19.6,-20,-6.8),.3,dict(top=.9,cope=(STO,.05,.2),roofslot='concrete',roofc='#a39f95'))],('sh',19.92,dict(top=.95,cope=cp)))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];ga=along(g,p0,p1);out=nb is None;top=min(ztop(z,p0),ztop(z,p1));o=[];ex=[]
        r=lambda f,L:[e(f,L) for e in ex]
        if n in('c22','b25','well','yard','rim','nplant') and (not out or n in('rim','nplant','yard')):return dict(layers=met())
        if n in('tall','plant','pent') and not out:           # plant rooms: louvred metal
            z0,z1=dict(tall=(32.2,35.2),plant=(28.0,30.8),pent=(23.7,25.9))[n]
            return dict(layers=met(),ops=[O(x,3.0,max(z0,low+.4),z1,'louv',color='#5f686b') for x in bays(L,max(1,round(L/4.2)),.4)] if L>3.8 and z1-low>2 else [])
        if n=='hi' and not out and nb['name'] not in('sh','shw'):return dict(layers=met(MP))
        if n=='ter':return dict(layers=[(99,STO,'stone')])
        north=n in('north','strip','pent','c22','b25');south=n in('south','hi','sh','shw','tall','plant')
        # what the wall is made of, from the ground up
        if n in('north','pent','c22','b25'):layers=[(.2,STO,'stone'),(20.0,MP,'metal_panel'),(99,MP2,'metal_panel')]
        elif n in('strip','lobe'):layers=[(.2,STO,'stone'),(99,MP,'metal_panel')]
        else:layers=[(5.1,STO,'stone'),(20.0,BR,'brick'),(99,MP,'metal_panel')]
        if L<2.6:return dict(layers=layers)
        U=5.7 if south else 5.4;k=max(1,round((L-.6)/U));w=(L-.6)/k;B=bays(L,k,.3);dr={}
        c=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2)
        if out:
            if abs(c[0]-12.2)<1.2 and abs(c[1]+4)<6 and L>15:dr={k-1:'main',k-2:'main'}      # by the courtyard
            if s=='S' and c[1]<-70 and L>10:dr={0:'door',1:'dock'}
            if s=='W' and 30<c[1]<45 and L>8:dr={k//2:'side'}
            if s=='W' and c[1]<-45 and L>20:dr={k//2:'side'}
            if s=='E' and c[1]<-50 and L>12:dr={1:'side'}
            if s in'EN' and 45<c[1]<60 and L>8:dr={0:'side'}
        for i,x in enumerate(B):
            gz=hi(ga,max(0,x-w/2),min(L,x+w/2)) if out else -9;t=dr.get(i);clr=-99
            if t:
                a=ga(x)+.06
                if t=='dock':o.append(O(x,3.4,a,a+3.7,'dock'));clr=a+4.3
                else:
                    o.append(O(x,3.0 if t=='main' else 2.0,a,a+2.8,'door'));clr=a+3.5
                    if t!='main':ex.append(lambda f,L,x=x,a=a:entry(f,x,2.0,a,ga(x),lod,2.0,2.95,ALU,False))
            for j,f0 in enumerate(FL):
                last=(n in('north','pent','b25','c22') and j==4) or j==5
                h=5.75 if last else 3.95;z0,z1=f0+.95,f0+h
                if z1+.5>top or z1<low+1.5:continue
                if not out and z0<low+.35:z0=low+.4
                if out and z0<gz+.35:z0=gz+.4
                if z0<clr:z0=clr
                if z1-z0<1.2:continue
                zs=[v for v in (f0+3.0,) if v>z0+.4]+([f0+4.4] if last else [])
                if north and (s in'EW' or n!='strip' and s!='S'):         # long glass bands between fins
                    o.append(O(x,w-.45,z0,z1,'cw',mul=1.65,zs=zs))
                elif north:o.append(O(x,w-1.8,z0,z1,'cw',mul=1.65,zs=zs))
                elif last:o.append(O(x,w-.7,z0,z1,'cw',mul=1.6,zs=zs))
                else:
                    if L>12 and i%5==4:o.append(O(x,w-1.0,z0,z1+.35,'cw',mul=1.6,zs=zs,glass=GLS[1]))
                    else:o+=[O(x+d*w*.23,min(1.75,w*.36),z0,z1-.1,'win',nv=1,zs=zs,blind=True,sill=False) for d in (-1,1)]
        if out:o=clear(o,p0,p1,g,.04)
        if not lod and L>4:
            zt=top-.35
            if north and out:ex.append(lambda f,L:fins(f,[.3+w*i for i in range(k+1)][(0 if L>8 else 1):],max(hi(ga,0,L)+3.6 if dr else hi(ga,0,L)+.5,.4),zt,.32,.12,ALU))
            if south and out:
                for h in (5.1,10.05,14.95):
                    if h<top-2:ex.append(lambda f,L,h=h:band(f,h-.1,h+.12,.05,STO,'stone',o))
            if n in('south','hi') and out or (n in('south','hi') and nb is not None and L>6):ex.append(lambda f,L:fins(f,[.3+w*i for i in range(1,k)],20.3,zt,.25,.12,MP2))
        if 'main' in dr.values():
            x0,x1=B[k-2]-w/2,B[k-1]+w/2;a=ga(B[k-1])
            ex.append(lambda f,L:bx(f,x0+.2,x1-.2,0,3.2,a+3.05,a+3.35,ALU,'metal_panel','b'))
            if not lod:ex.append(lambda f,L:[f.tube((x,-2.9,a-.4),(x,-2.9,a+3.05),.1,n=8,slot='metal',color=ALU,caps=False) for x in (x0+.6,x1-.6)]+[bench(f,x0-2,1.2,ga(max(.1,x0-2)))])
        if 'dock' in dr.values():ex.append(lambda f,L:bx(f,B[1]-2.2,B[1]+2.2,0,2.0,ga(B[1])+4.1,ga(B[1])+4.3,ALU,'metal_panel','b'))
        return dict(layers=layers,ops=o,extra=r)
    shell(m,Z,lod,-8.5,look,cope=ALU,gap=1.0)
    if not lod:
        for i in (1,2,4,5):
            u,v=-13+i*2.4,-15.2+i*.5;m.tube((u,v,36.2),(u,v,37.6),.5,.42,n=12,slot='metal',color=METAL)
        for u,v,z,w,d,h in ((-6,-9.6,30.2,3,2,1.6),(-11.2,-11,30.2,3,2,1.2),(-11,1.2,22.4,2,1.4,1.0),(4,-37,27.3,5,2.4,1.1),(4,-20,27.3,2.2,1.6,.7),(7,-55,27.3,2.4,1.6,.7),(-13,14,22.4,1.8,1.6,1.0),(-2,55,22.4,1.6,1.4,1.2),(9.5,36,15.07,2.2,1.6,.7),(16,66,15.07,2.2,1.6,.7)):rtu(m,u,v,z,w,d,h)
        for u,v,z in ((-8,8,22.4),(-3,12,22.4),(-12,22,22.4),(-5,28,22.4),(-10,36,22.4),(0,40,22.4),(-4,48,22.4),(3,50,22.4),(3,-27,27.3),(6,-44,27.3),(2,-60,27.3),(9,-64,27.3),(-6,-74,27.3),(-10,-26,28.6),(-8,-46,28.6),(15,-34,19.92),(16,-56,19.92),(-23,3,19.92)):vent(m,u,v,z)
        hatch(m,-6,20,22.4);hatch(m,2,-48,27.3)
draw.angle=A
build=turned(draw)
