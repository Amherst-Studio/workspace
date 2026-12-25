"""Hampshire Mall, 367 Russell Street (Route 9), Hadley. Record ma-113698_901191.

Drawn in a frame turned 34.12 degrees with the record ring (u runs toward the north-east end, v toward Route 9),
then rotated back.

KNOWN (record): footprint ring, area 48,058 m2, one storey, Shopping Centers/Malls. No height, no laser roof.
READ (Wikipedia, deadmalls.com, records/facts/hampshire-mall.json): opened 1978, primarily one storey with a small
 second floor (skating rink / laser tag), anchors Target (former Kmart, rebuilt 2003), JCPenney, Dick's Sporting
 Goods, PetSmart; 12-screen Cinemark; Dick's and the pet store have their own outside doors.
READ (OpenStreetMap points, one per tenant): Target at the north-east end, JCPenney at the south-west end, PetSmart
 and Dick's on the Route 9 side (PetSmart in the 48 m bay, Dick's west of it), Cinemark in the south-east block.
INFERRED: that the 25 m recess between Dick's and PetSmart is the main mall entrance; that the south-east block is
 the taller cinema volume; the long south-east walls as the service side; which wall each anchor's door is on.
INVENTED: every height, parapet step and portal (each anchor given its own shape: red frame, stepped head with
 colonnade, tall window under a cornice, arched gable); the raised food-court roof, auditorium roof blocks, walks,
 benches, planters, lamps, cart corral, roof patches and plant; all materials and colours; all windows, doors, docks, canopies,
 poster cases, the entrance gable and skylights; the position of the upper level; every roof unit. No photograph of
 the outside was seen. The two compactors and the entrance canopies stand just outside the ring.
"""
import math,random
import numpy as np
import shapely
from shapely.geometry import Polygon,Point,box
from shapely.geometry.polygon import orient
from mesh import Mesh
from letters import sign,width

NAME='hampshire_mall'
IDS=['ma-113698_901191']
A=0.5955679978867486
Z0=-1.2

TAN=['#c4ae8a','#bba481','#cab693'];CREAM='#d8ccaf';BASE='#8d7b66';BRICK='#94573f';BRICK2='#86503d';STONE='#bdb4a0'
TRIMD='#6e5c4a';ALU='#aeb3b4';ALUD='#62686c';GLASS='#2c3d47';GLASS2='#415866';DARK='#3b3e40';DOCK='#8f9294'
MEMB='#a9a79f';MEMB2='#97968f';UNIT='#b4b7b5';UNIT2='#8f9496';BAND='#efe8d6';YEL='#c8a62c'

# zone: parapet height, rectangle in (u,v); the rest of the footprint is the mall itself
# (box edges sit 0.3 m off the ring's own walls, so no zone leaves a sliver along one)
ZONES=dict(jcp=(9.2,box(-260,-60,-143.1,100)),target=(8.8,box(113.6,-70,260,100)),cinema=(11.6,box(-70,-140,45,-76.7)),
    dicks=(8.4,box(-95.0,56.5,-32.7,100)),entry=(8.0,box(-32.7,47,-8.3,100)),pets=(7.7,box(-8.3,55,40.6,100)))
MALLH=6.8
ZWALL=dict(mall=(TAN,CREAM,'block'),jcp=(['#b59b7c','#ae9475','#bba283'],CREAM,'block'),
    target=(['#cdbb99','#c6b391','#d2c1a0'],'#ded3b8','block'),cinema=(['#b08f70','#a8876a','#b89878'],'#c9b294','stucco'),
    dicks=(['#bcab90','#b4a388','#c3b298'],'#d5cab0','block'),entry=(TAN,CREAM,'stucco'),pets=(['#c9b692','#c0ad8a','#d0bd99'],CREAM,'block'))

def uv(p):
    c,s=math.cos(A),math.sin(A);return (p[0]*c+p[1]*s,-p[0]*s+p[1]*c)

# ------------------------------------------------------------------ wall tools (wall frame: x along, -y outward)
def q(f,x0,x1,z0,z1,d,color,slot):
    if x1-x0<.002 or z1-z0<.002:return
    f.poly([(x0,-d,z0),(x1,-d,z0),(x1,-d,z1),(x0,-d,z1)],slot,color)
def bx(f,x0,x1,d0,d1,z0,z1,color,slot='concrete',skip='b'):
    if z0<=Z0 and 'd' not in skip:skip+='d'
    f.box(x0,x1,-d1,-d0,z0,z1,slot,color,skip)

def field(f,x0,x1,bands,ops,lod):
    """Wall from x0 to x1 made of colour bands (z0,z1,colour,slot), with real holes for ops
    (a,b,za,zb,depth,nx,transom,glass,frame)."""
    for z0,z1,color,slot in bands:
        if lod:q(f,x0,x1,z0,z1,0,color,slot);continue
        zs=sorted({z0,z1,*[z for o in ops for z in(o[2],o[3]) if z0<z<z1]})
        for za,zb in zip(zs,zs[1:]):
            x=x0
            for o in sorted(o for o in ops if o[2]<zb-1e-6 and o[3]>za+1e-6):
                q(f,x,o[0],za,zb,0,color,slot);x=o[1]
            q(f,x,x1,za,zb,0,color,slot)
    for a,b,za,zb,d,nx,tr,g,fr in ops:
        if lod:q(f,a,b,za,zb,.05,g,'glass');continue
        f.poly([(a,d,zb),(b,d,zb),(b,0,zb),(a,0,zb)],'concrete',TRIMD)
        f.poly([(a,0,za),(b,0,za),(b,d,za),(a,d,za)],'concrete',STONE)
        f.poly([(a,d,za),(a,d,zb),(a,0,zb),(a,0,za)],'concrete',BASE)
        f.poly([(b,0,za),(b,0,zb),(b,d,zb),(b,d,za)],'concrete',BASE)
        q(f,a,b,za,zb,-d,g,'glass')
        for i in range(1,nx):
            x=a+(b-a)*i/nx;bx(f,x-.04,x+.04,-d,-d+.09,za,zb,fr,'metal','bud')
        if tr:bx(f,a,b,-d,-d+.07,tr-.05,tr+.05,fr,'metal','blr')

def door_set(f,x,w,d,lod,n):
    """n pairs-worth of glazed doors across width w, standing 2 cm in front of glass at depth -d."""
    if lod:return
    pw=w/n
    for i in range(n):
        a=x-w/2+i*pw+.08;b=a+pw-.16
        for s0,s1 in((a,a+.07),(b-.07,b)):q(f,s0,s1,.05,2.3,-d+.03,ALU,'metal')
        q(f,a+.07,b-.07,2.2,2.3,-d+.03,ALU,'metal');q(f,a+.07,b-.07,.05,.3,-d+.03,ALUD,'metal')
        q(f,(a+b)/2-.035,(a+b)/2+.035,.3,2.2,-d+.03,ALU,'metal')
        for s in(-.13,.09):bx(f,(a+b)/2+s,(a+b)/2+s+.04,-d+.03,-d+.1,.95,1.35,DARK,'metal')

def bollards(f,x0,x1,d,n,lod):
    if lod:return
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n
        bx(f,x-.1,x+.1,d-.1,d+.1,0,1.02,YEL,'paint','d')

WALK=['#aaa69c','#a29e94','#b0aca2']
def walk(f,x0,x1,d,z,k=0):
    """Raised concrete walk along a shop front."""
    bx(f,x0,x1,0,d,Z0,z,WALK[k%3],'concrete','bdlr')

def bench(f,x,d):
    bx(f,x-.9,x+.9,d,d+.5,.4,.5,'#7a5a3c','wood','blr')
    bx(f,x-.9,x+.9,d-.06,d+.02,.62,.98,'#7a5a3c','wood','dlr')
    for s in(-.75,.75):bx(f,x+s-.05,x+s+.05,d,d+.44,0,.4,DARK,'metal','budf')

def planter(f,x,d,r=.65):
    bx(f,x-r,x+r,d,d+1.0,0,.55,STONE,'concrete','d')
    cx,cy=x,-(d+.5);t=[(cx+math.cos(k*math.pi/3)*r*.8,cy+math.sin(k*math.pi/3)*.45) for k in range(6)]
    for k in range(6):f.poly([(*t[k],.55),(*t[(k+1)%6],.55),(cx,cy,1.45)],'paint',['#4a5e31','#56693a'][k%2])

def bin_(f,x,d):
    f.tube((x,-d,0),(x,-d,.95),.3,n=6,slot='metal',color='#3f4a44',caps=False)
    f.tube((x,-d,.95),(x,-d,1.12),.34,.12,n=6,slot='metal',color=DARK,caps=False)

def lamp(f,x,d):
    f.tube((x,-d,0),(x,-d,4.6),.08,n=4,slot='metal',color=DARK,caps=False)
    bx(f,x-.3,x+.3,d-.25,d+.25,4.6,4.85,DARK,'metal','')
    bx(f,x-.22,x+.22,d-.18,d+.18,4.52,4.6,'#efe3b0','lit_glass','u')

def cart_corral(f,x,d,n=4):
    for dd in(d,d+1.5):
        bx(f,x-1.8,x+1.8,dd-.03,dd+.03,.85,.92,ALU,'metal','lr')
        for xx in(-1.75,1.75):bx(f,x+xx-.04,x+xx+.04,dd-.04,dd+.04,0,.85,ALU,'metal','du')
    for i in range(n):
        xx=x-1.2+i*.45
        bx(f,xx,xx+.55,d+.3,d+1.2,.5,.95,['#8b9094','#a2a7aa'][i%2],'metal','')
        bx(f,xx+.02,xx+.06,d+.35,d+1.15,0,.5,DARK,'metal','du')

def arch(f,x0,x1,z,rise,d0,d1,color,slot,n,rim=STONE):
    """Segmental gable standing on z: front face at d1, back at d0, coping strip on top."""
    P=[(x0+(x1-x0)*i/n,z+rise*(1-(2*i/n-1)**2)) for i in range(n+1)]
    for (a,za),(b,zb) in zip(P,P[1:]):
        f.poly([(a,-d1,z),(b,-d1,z),(b,-d1,zb),(a,-d1,za)],slot,color)
        f.poly([(b,-d0,z),(a,-d0,z),(a,-d0,za),(b,-d0,zb)],slot,color)
        f.poly([(a,-d1-.2,za+.22),(b,-d1-.2,zb+.22),(b,-d0,zb+.22),(a,-d0,za+.22)],'concrete',rim)
        f.poly([(a,-d1-.2,za-.04),(b,-d1-.2,zb-.04),(b,-d1-.2,zb+.22),(a,-d1-.2,za+.22)],'concrete',rim)

def portal(f,xc,w,top,name,H,lod,pier,head,ink,sub=None,style='sans',canopy=True,kind='target'):
    """Anchor entrance. Each anchor has its own shape: target a deep red frame, jcp a stepped head over a
    colonnade, dicks a tall window under a heavy cornice, pets an arched gable over a barrel canopy."""
    a,b=xc-w/2,xc+w/2;pw=min(1.5,w*.11);hz=4.7;front=.4
    deep=dict(target=1.25,jcp=.75,dicks=.9,pets=.55)[kind]
    for x0 in(a,b-pw):
        bx(f,x0,x0+pw,-.3,deep,Z0,top-.5 if kind!='target' else top-.9,pier,'brick','d')
        if not lod:
            bx(f,x0-.08,x0+pw+.08,-.3,deep+.11,Z0,1.5 if kind=='dicks' else .75,'#7f786b' if kind=='dicks' else BASE,'stone' if kind=='dicks' else 'concrete','bd')
            if kind!='target':bx(f,x0-.1,x0+pw+.1,-.4,deep+.13,top-.5,top-.2,STONE,'concrete','')
    bx(f,a+pw,b-pw,-.7,front,hz,top,head,'stucco','lrd' if lod else 'lr')
    if not lod:
        bx(f,a+pw,b-pw,.4,.52,hz+.02,hz+.3,TRIMD,'concrete','blr')
        for x0 in(a+pw*.5,b-pw*.5):bx(f,x0-.14,x0+.14,deep,deep+.13,3.0,3.7,'#e8d9a8','lit_glass','b')
    room=w-2*pw-1.2
    low=hz+.3;high=top
    if kind=='target':
        bx(f,a-.05,b+.05,-.35,deep+.06,top-.9,top+.25,pier,'brick','')
        if not lod:bx(f,a-.12,b+.12,-.4,deep+.14,top+.25,top+.45,STONE,'concrete','')
        high=top-.9
    elif kind=='jcp':
        c0,c1=xc-w*.3,xc+w*.3
        bx(f,c0,c1,-.7,front+.14,hz+.45,top+1.3,head,'stucco','b')
        if not lod:
            bx(f,c0-.15,c1+.15,-.8,front+.34,top+1.3,top+1.55,STONE,'concrete','')
            bx(f,a+pw,c0-.15,-.8,.62,top,top+.28,STONE,'concrete','')
            bx(f,c1+.15,b-pw,-.8,.62,top,top+.28,STONE,'concrete','')
        for x in(c0+.36,c1-.36):bx(f,x-.3,x+.3,front,front+.35,hz,top+1.22,pier,'brick','bd')
        room=c1-c0-2.0;high=top+1.0
    elif kind=='dicks':
        wz=6.9
        q(f,a+pw+.5,b-pw-.5,hz+.55,wz,front+.012,GLASS2,'glass')
        if not lod:
            for i in range(9):
                x=a+pw+.5+(w-2*pw-1.0)*i/8;bx(f,x-.05,x+.05,front,front+.12,hz+.5,wz+.05,ALU,'metal','bud')
            bx(f,a+pw+.4,b-pw-.4,front,front+.14,wz,wz+.16,ALU,'metal','blr')
        bx(f,a-.3,b+.3,-.5,deep+.45,top,top+.55,'#8d8578','concrete','')
        low=wz+.3;high=top-.1
    else:
        arch(f,a+pw,b-pw,top,1.9,-.7,front,head,'stucco',10 if not lod else 3)
    cap=min((high-low-.4)*(.55 if sub else .7),room/width(name,1,style))
    if kind=='pets':cap=min(cap*1.1,room/width(name,1,style));high=top+.9
    zc=low+(high-low-cap)/2
    if sub:
        sc=min(cap*.45,room/width(sub,1,style));zc=low+.25+sc+.25
        sign(f,sub,xc,-front,low+.25,sc,depth=.08,color=ink,lod=lod)
    face=front+.14 if kind=='jcp' else front
    sign(f,name,xc,-face,zc,cap,depth=.14,color=ink,style=style,lod=lod)
    x0,x1=a+pw+.02,b-pw-.02
    if kind=='jcp':
        bx(f,a-.2,b+.2,0,3.0,3.75,4.3,'#d9cfb8','concrete','b')
        for i in range(4 if not lod else 2):
            x=a+.3+(w-.6)*i/(3 if not lod else 1)
            bx(f,x-.28,x+.28,2.35,2.9,0,3.75,pier,'brick','du')
    elif kind=='pets':
        n=6 if not lod else 2
        P=[(2.4*math.sin(i/n*math.pi/2),3.7+.9*math.cos(i/n*math.pi/2)) for i in range(n+1)]
        for (d0,z0),(d1,z1) in zip(P,P[1:]):f.poly([(x0,-d1,z1),(x1,-d1,z1),(x1,-d0,z0),(x0,-d0,z0)],'roof_seam','#54687a')
        f.poly([(x0,-2.4,3.45),(x1,-2.4,3.45),(x1,-2.4,3.7),(x0,-2.4,3.7)],'metal',BAND)
        f.poly([(x0,0,3.45),(x1,0,3.45),(x1,-2.4,3.45),(x0,-2.4,3.45)],'metal',ALUD)
        for x,sg in((x0,-1),(x1,1)):
            f.poly([(x,0,3.45),*[(x,-d,z) for d,z in reversed(P)]][::-sg],'metal',BAND)
    elif kind=='dicks':
        f.poly([(x0,-2.5,3.75),(x1,-2.5,3.75),(x1,0,4.55),(x0,0,4.55)],'roof_seam','#4f6258')
        f.poly([(x0,-2.5,3.5),(x1,-2.5,3.5),(x1,-2.5,3.75),(x0,-2.5,3.75)],'metal','#2f4a3d')
        f.poly([(x0,0,3.5),(x1,0,3.5),(x1,-2.5,3.5),(x0,-2.5,3.5)],'metal',ALUD)
        for x,sg in((x0,-1),(x1,1)):f.poly([(x,0,3.5),(x,0,4.55),(x,-2.5,3.75),(x,-2.5,3.5)][::-sg],'metal','#2f4a3d')
    else:
        bx(f,x0,x1,0,2.8,3.75,4.25,'#a9523f','metal','b')
        if not lod:bx(f,x0,x1,2.8,2.9,3.82,4.18,BAND,'metal','blr')
    if not lod:
        # projecting glazed vestibule with its own doors
        v=min(6.0,w*.42)
        bx(f,xc-v/2,xc+v/2,-1.0,1.5,3.0,3.3,ALU,'metal','')
        for x in(xc-v/2,xc,xc+v/2):bx(f,x-.08,x+.08,1.34,1.5,0,3.0,ALU,'metal','bud')
        for x in(xc-v/2+.08,xc+v/2-.08):
            for y0,y1 in((-1.0,1.36),):
                g=[(x,-y1,.05),(x,-y0,.05),(x,-y0,3.0),(x,-y1,3.0)]
                f.poly(g,'glass',GLASS2);f.poly(g[::-1],'glass',GLASS2)
        q(f,xc-v/2+.1,xc+v/2-.1,2.45,2.95,1.42,'#d9c48e','lit_glass')
        for x in(xc-v/4,xc+v/4):
            u=v/4-.12
            q(f,x-u,x+u,.08,2.4,1.42,GLASS,'glass')
            for xx in(x-u,x,x+u):q(f,xx-.035,xx+.035,.08,2.4,1.43,ALU,'metal')
            q(f,x-u,x+u,2.34,2.43,1.436,ALU,'metal')
        walk(f,a-1.0,b+1.0,4.2,.075)
        for x in(a+pw+1.0,b-pw-1.0):
            planter(f,x,1.2) if kind in('jcp','dicks') else bin_(f,x,1.5)
        bench(f,a-.0,3.0) if kind!='target' else cart_corral(f,b+3.6,1.2)
        lamp(f,a-.9,3.8);lamp(f,b+.9,3.8)
    n=max(3,int(w/3.2))
    if kind=='target' and not lod:
        for i in range(n):
            x=a+pw+(w-2*pw)*(i+.5)/n
            f.lathe([(.14,0),(.34,.2),(.34,.46),(0,.72)],n=5,center=(x,-3.7),slot='paint',color='#9d3a2e',smooth=True)
    else:bollards(f,a+pw,b-pw,3.7,n,lod)

def portal_ops(xc,w):
    pw=min(1.5,w*.11)
    return (xc-w/2+pw+.45,xc+w/2-pw-.45,0,3.5,1.1,max(4,int(w/1.6)),2.55,GLASS,ALU)

EDGE=[0]
def wall(m,p0,p1,zone,H,lod,pieces,rng,feat=()):
    """One exterior edge of a zone. feat: portals (xc,width,top,name,opts) in wall x."""
    L=math.dist(p0,p1);EDGE[0]+=1
    if L<.05:return
    f=Mesh();yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0]);dx,dy=math.cos(yaw),math.sin(yaw);ny=-dx   # outward v component
    front=ny>.7;back=ny<-.7
    tones,upper,slot=ZWALL[zone]
    nb=max(1,round(L/(7.6 if not back else 9.5))) if not lod else 1;bw=L/nb
    pw=.5
    for i in range(nb):
        x0,x1=i*bw,(i+1)*bw;tone=tones[(i*2+int(abs(p0[0])))%3];ops=[]
        clear=[(c-w/2,c+w/2) for c,w,*_ in feat]
        busy=any(x1>a-.3 and x0<b+.3 for a,b in clear)
        for c,w,*_ in feat:
            o=portal_ops(c,w)
            if x0<=c<x1 or lod:ops.append(o)
        cuts=[o for c,w,*_ in feat for o in[portal_ops(c,w)] if o[1]>x0 and o[0]<x1]
        kind=None
        if not busy and bw>4.5:
            r=(i+int(abs(p0[1])))%6
            if zone=='cinema':kind='poster' if L>20 and i%2==0 else ('exit' if i%4==1 else None)
            elif back:kind=['dock','service','louvre','dock','blank','service'][r] if bw>5 else 'service'
            elif front:kind=['glaze','panel','glaze','high','panel','service'][r] if zone=='mall' else ['panel','high','panel'][r%3]
            else:kind=['panel','high','blank','service','panel','louvre'][r]
        cx=(x0+x1)/2
        if kind=='glaze':cuts=ops=[(x0+1.2,x1-1.2,.35,3.4,.3,4,2.55,GLASS,ALU)]
        elif kind=='high':cuts=ops=[(x0+1.3,x1-1.3,3.5,4.6,.28,5,0,GLASS2,ALUD)]
        top=H-.3
        bands=[(Z0,.9,BASE,'block'),(.9,4.9,tone,slot),(4.9,5.35,BRICK if zone!='cinema' else '#6e3f37','brick'),(5.35,top,upper,'stucco'),(top,H,STONE,'concrete')]
        if back:bands=[(Z0,.6,BASE,'block'),(.6,5.35,tone,'block'),(5.35,H,tones[0],'block')]
        if lod:bands=[(Z0,.9,BASE,'block'),(.9,4.9,tone,slot),(4.9,5.35,BRICK,'brick'),(5.35,H,upper,'stucco')] if not back else [(Z0,H,tone,'block')]
        # holes may reach into two bays for wide portals, so every bay gets every cut that crosses it
        holes=[(max(o[0],x0),min(o[1],x1),*o[2:]) for o in cuts]
        for z0,z1,color,sl in bands:
            if lod:q(f,x0,x1,z0,z1,0,color,sl);continue
            zs=sorted({z0,z1,*[z for o in holes for z in(o[2],o[3]) if z0<z<z1]})
            for za,zb in zip(zs,zs[1:]):
                x=x0
                for o in sorted(o for o in holes if o[2]<zb-1e-6 and o[3]>za+1e-6):
                    q(f,x,o[0],za,zb,0,color,sl);x=o[1]
                q(f,x,x1,za,zb,0,color,sl)
        field(f,x0,x1,[],ops,lod)
        if not lod and not back and L>3:
            bx(f,x0,x1,0,.13,top,H+.04,STONE,'concrete','blr')
            if not busy:bx(f,x0,x1,0,.06,.78,.9,STONE,'concrete','blr')
        if not lod:
            # weathering: run-off below the coping and repainted patches
            h=(i*7+int(abs(p0[0]*3+p0[1])))%11
            if not busy and bw>3:
                dirt='#%02x%02x%02x'%tuple(int(int(tones[0][j:j+2],16)*(.91,.94)[h%2]) for j in(1,3,5))
                sx=x0+.9+(h%5)*(bw-2)/6
                if back:
                    q(f,sx,sx+.16+(h%3)*.07,H-2.2-(h%3)*.9,H-.3,.011,dirt,'block')
                    if h%3==0 and zone!='cinema':q(f,x0+bw*.55,min(x1-.5,x0+bw*.55+3.2),.75,2.4+(h%2),.007,tones[(h+1)%3],'paint')
                    if h%4==1 and bw>5:bx(f,x0+.5,x1-.5,-.35,.12,H,H+.7,tones[h%3],'block','bd')
            if back and zone!='cinema':
                bx(f,x0,x1,0,.07,4.55+.012*(i%2),4.68+.012*(i%2),ALUD,'metal','blr')
                if i%5==2 and bw>6:                                            # roof ladder
                    lx=x0+1.0
                    for s_ in(-.28,.28):bx(f,lx+s_-.03,lx+s_+.03,.16,.22,2.3,H+1.0,DARK,'metal','d')
                    for k_ in range(int((H-1.6)/.6)):bx(f,lx-.28,lx+.28,.17,.21,2.5+k_*.6,2.54+k_*.6,DARK,'metal','blr')
            if front and not busy:
                walk(f,x0,x1,2.2,.035+.006*(EDGE[0]%4),i)
                if kind in('panel','high') and bw>5:
                    (bench if (i+EDGE[0])%2 else planter)(f,cx,.45)
                    if i%2==0:bin_(f,cx+1.6,.6)
        if kind=='glaze':
            if not lod:
                q(f,x0+1.35,x1-1.35,2.65,3.3,-.27,'#c9b98c','lit_glass')
                bx(f,x0+1.0,x1-1.0,0,1.15,3.6,3.82,['#3e5b4a','#7a3b32','#38506a'][i%3],'metal','b')
        elif kind=='panel':
            if not lod:
                bx(f,x0+1.3,x1-1.3,0,.07,1.5,4.4,tones[(i+1)%3],'block','bd')
                bx(f,x0+1.2,x1-1.2,0,.14,4.4,4.6,STONE,'concrete','b')
                for s in(x0+1.9,x1-1.9):
                    bx(f,s-.12,s+.12,.07,.2,2.9,3.35,'#e8d9a8','lit_glass','bud')
        elif kind=='dock':
            w=min(3.0,bw-2)
            q(f,cx-w/2,cx+w/2,1.1,4.1,.012,DOCK,'metal')
            if not lod:
                for k in range(1,6):bx(f,cx-w/2,cx+w/2,.012,.04,1.1+k*.5,1.14+k*.5,ALUD,'metal','blrd')
                for s in(-1,1):bx(f,cx+s*(w/2+.15)-.15,cx+s*(w/2+.15)+.15,0,.32,.6,1.25,DARK,'metal','b')
                bx(f,cx-w/2-.35,cx+w/2+.35,0,.5,.92,1.08,YEL,'metal','b')
                bx(f,cx-w/2-.2,cx+w/2+.2,0,.45,4.15,4.55,ALUD,'metal','b')
                walk(f,cx-w/2-.6,cx+w/2+.6,3.2,.028+.006*(EDGE[0]%3),1)
                if i%2==0:                                                     # screen wall and pallets
                    bx(f,cx+w/2+.55,cx+w/2+.85,0,2.6,Z0,3.0,tones[1],'block','bd')
                    for k_ in range(3):bx(f,cx-w/2-1.4+k_*.04,cx-w/2-.4+k_*.04,.5,1.6,.06+k_*.22,.22+k_*.22,'#8d7350','wood','')
                pieces.append(('dock_door',p0,yaw,cx,.045,1.1,w/3,.94))
        elif kind in('service','exit'):
            s=cx-bw*.18
            q(f,s-.55,s+.55,0,2.15,.012,'#6d6f6b' if back else '#59504a','metal')
            if not lod:
                bx(f,s-.2,s+.2,0,.2,2.85,3.15,'#efe3b0','lit_glass','b')
                bx(f,s-.9,s+.9,0,.9,2.45,2.58,ALUD,'metal','b');bx(f,s-.85,s+.85,0,1.2,Z0,.02,STONE,'concrete','bd')
                pieces.append(('service_door',p0,yaw,s,.022,0,1,1))
                pieces.append(('sconce',p0,yaw,s+.95,0,1.7,1,1))
                if back:pieces.append(('electric_meter' if i%2 else 'gas_meter',p0,yaw,cx+bw*.2,0,0,1,1))
        elif kind=='louvre':
            for s in(-1.5,1.5):
                q(f,cx+s-.8,cx+s+.8,2.4,3.9,.012,DARK,'metal')
                if not lod:
                    for k in range(4):bx(f,cx+s-.8,cx+s+.8,.012,.09,2.55+k*.34,2.65+k*.34,ALU,'metal','blrd')
            if not lod:
                bx(f,cx-.45,cx+.45,0,.55,.0,1.2,UNIT2,'metal','bd')
                f.tube((cx+.1,-.25,1.2),(cx+.1,-.25,H-.4),.11,n=6,slot='metal',color=UNIT,caps=False)
        elif kind=='blank' and back and bw>6:
            # compactor against the wall with its chute, stands a little outside the ring
            bx(f,cx-2.3,cx+.7,0,1.9,.15,2.1,'#46604e','metal','b')
            if not lod:
                for x in(cx-1.7,cx-.8,cx+.1):bx(f,x-.06,x+.06,1.9,1.97,.3,2.0,'#38503f','metal','b')
                bx(f,cx+.7,cx+2.1,.0,1.5,.15,1.4,UNIT2,'metal','l')
                bx(f,cx-1.9,cx-.4,0,.9,2.1,3.0,ALUD,'metal','bd')
                for dx in(-2.0,.3,1.8):bx(f,cx+dx-.1,cx+dx+.1,.2,1.3,Z0,.15,DARK,'metal','bu')
        elif kind=='poster':
            for s in(-1.55,1.55):
                if bw<6.6 and s>0:continue
                c=cx+(s if bw>=6.6 else 0)
                q(f,c-.8,c+.8,1.0,3.4,.012,DARK,'metal')
                q(f,c-.68,c+.68,1.12,3.28,.024,['#b9563f','#3f6f8e','#8a6d9c','#c29a45'][(i+int(s>0))%4],'lit_glass')
                q(f,c-.55,c+.55,1.25,1.65,.031,'#e8dfc4','paint');q(f,c-.3,c+.35,1.85,2.95,.038,'#2f2a30','paint')
        # piers between bays; on the service side only downpipes
        if i and not any(a-.6<x0<b+.6 for a,b in clear):
            if back and zone!='cinema':
                if not lod:
                    bx(f,x0-.06,x0+.06,0,.1,.1,H-.35,ALUD,'metal','bd');bx(f,x0-.18,x0+.18,0,.2,H-.4,H-.1,ALUD,'metal','b')
            else:
                t=H+(.35 if zone!='cinema' else .0)
                if not lod:
                    bx(f,x0-pw,x0+pw,-.1,.24,Z0,t,BRICK2 if zone!='cinema' else '#94705a','brick','bud')
                    bx(f,x0-pw-.07,x0+pw+.07,-.12,.33,t,t+.18,STONE,'concrete','bd')
                    bx(f,x0-pw-.04,x0+pw+.04,0,.3,Z0,1.0,BASE,'concrete','bdlr')
    if zone=='cinema' and L>60:
        for k_ in range(1,int(L/19)):
            x=k_*L/int(L/19)
            if abs(x-L/2)<15:continue
            bx(f,x-5.5,x+5.5,0,.42+.0,7.3,H+1.1,'#9a7b60','stucco','b')
            bx(f,x-5.7,x+5.7,-.2,.55,H+1.1,H+1.35,STONE,'concrete','')
        # the long south face: a red band over the posters and the name once more, for the rail trail side
        bx(f,0,L,0,.36,6.6,7.3,'#7d3b34','stucco','b')
        bx(f,L/2-9,L/2+9,0,.45,7.9,10.9,'#7d3b34','stucco','b')
        sign(f,'CINEMARK',L/2,-.45,8.5,min(1.8,15/width('CINEMARK',1)),depth=.14,color='#f4ead0',lod=lod)
    for c,w,top,name,o in feat:
        portal(f,c,w,top,name,H,lod,o.get('pier',BRICK),o.get('head',CREAM),o.get('ink','#2c2a28'),o.get('sub'),o.get('style','sans'),o.get('canopy',True),o['kind'])
    m.add(f,at=(p0[0],p0[1],0),yaw=yaw)

def on_wall(m,p0,p1,fn):
    f=Mesh();fn(f,math.dist(p0,p1));m.add(f,at=(p0[0],p0[1],0),yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0]))

def offset(P,D):
    """Offset a counter-clockwise ring inward, edge i by D[i]."""
    n=len(P);out=[]
    def line(i):
        a,b=P[i],P[(i+1)%n];d=math.dist(a,b);nx,ny=-(b[1]-a[1])/d,(b[0]-a[0])/d
        return (a[0]+nx*D[i],a[1]+ny*D[i]),(b[0]-a[0],b[1]-a[1]),(nx,ny)
    for i in range(n):
        (p,r,n0),(s,t,n1)=line(i-1),line(i);den=r[0]*t[1]-r[1]*t[0]
        if abs(den)<1e-3*math.hypot(*r)*math.hypot(*t):out.append((P[i][0]+n1[0]*D[i],P[i][1]+n1[1]*D[i]));continue
        k=((s[0]-p[0])*t[1]-(s[1]-p[1])*t[0])/den;out.append((p[0]+r[0]*k,p[1]+r[1]*k))
    return out

def zones_of(ring):
    F=Polygon(ring);out=[];rest=F
    for k,(h,r) in ZONES.items():
        z=F.intersection(r);rest=rest.difference(r)
        for g in getattr(z,'geoms',[z]):
            if g.geom_type=='Polygon' and g.area>5:out.append((k,h,orient(g,1.)))
    for g in getattr(rest,'geoms',[rest]):
        if g.geom_type=='Polygon' and g.area>5:out.append(('mall',MALLH,orient(g,1.)))
    return F,out

# where the portals go: a point on the outer wall (u,v) -> (width, top, name, options)
PORTALS={
 (188.2,-1.0):(22,11.6,'TARGET',dict(kind='target',pier='#a9523f',head='#e4dac2',ink='#a52a24')),
 (143.8,64.1):(18.6,11.0,'TARGET',dict(kind='target',pier='#a9523f',head='#e4dac2',ink='#a52a24')),
 (-201.3,21.0):(16.2,11.8,'JCPenney',dict(kind='jcp',pier=BRICK2,head='#e2d8c0',ink='#8e2f2a',style='serif')),
 (-189.0,62.4):(15,11.2,'JCPenney',dict(kind='jcp',pier=BRICK2,head='#e2d8c0',ink='#8e2f2a',style='serif',canopy=False)),
 (-59.6,87.1):(14.4,11.4,"DICK'S",dict(kind='dicks',pier='#5d6a62',head='#d9d0b8',ink='#1f4d3a',sub='SPORTING GOODS')),
 (16.0,81.3):(20,10.4,'PetSmart',dict(kind='pets',pier='#54687a',head='#e3dac4',ink='#1f4f86')),
}

def cinema_front(f,L,lod):
    """Marquee and doors on the west face of the cinema block (x from the north end to the south end)."""
    a,b=6.0,28.0;c=(a+b)/2
    bx(f,a,b,-.6,.55,5.6,13.0,'#7d3b34','stucco','')
    if not lod:
        for x0 in(a-.1,b-1.5):bx(f,x0-.12,x0+1.72,-.12,.88,13.6,13.85,STONE,'concrete','')
        bx(f,a+1.5,b-1.5,.55,.7,12.4,12.75,'#e7b84a','metal','b')
    # poster cases and pilasters on the rest of the face
    for i,x in enumerate((2.7,31.5,35.6,39.7)):
        if x>L-1.6:continue
        q(f,x-1.0,x+1.0,.95,3.75,.012,DARK,'metal');q(f,x-.85,x+.85,1.1,3.6,.024,['#b9563f','#3f6f8e','#8a6d9c','#c29a45'][i],'lit_glass')
        q(f,x-.7,x+.7,1.25,1.7,.031,'#e8dfc4','paint');q(f,x-.45,x+.4,2.0,3.3,.038,'#2f2a30','paint');q(f,x-.15,x+.6,1.85,2.6,.045,'#d9c08a','paint')
        if not lod:bx(f,x-1.1,x+1.1,0,.45,3.85,4.0,ALUD,'metal','b')
    for x in(.5,30.0,33.55,37.65,41.75,L-.5):
        if 0<x<L:
            bx(f,x-.4,x+.4,0,.3,Z0,11.6,'#94705a','brick','bd')
            if not lod:bx(f,x-.47,x+.47,0,.38,11.6,11.8,STONE,'concrete','b')
    for x0 in(a-.1,b-1.5):bx(f,x0,x0+1.6,0,.75,Z0,13.6,'#5f302d','brick','bd')
    sign(f,'CINEMARK',c,-.55,9.4,min(2.4,(b-a-5)/width('CINEMARK',1)),depth=.18,color='#f4ead0',lod=lod)
    bx(f,a+1.6,b-1.6,0,2.8,4.2,5.6,BAND,'metal','b')
    if not lod:
        for z in(4.2,5.45):bx(f,a+1.55,b-1.55,2.8,2.9,z,z+.16,'#e7b84a','lit_glass','b')
        sign(f,'NOW SHOWING',c,-2.82,4.55,.6,depth=.04,color='#7d2a24')
        for x in(a+2.4,c,b-2.4):f.tube((x,-2.5,0),(x,-2.5,4.2),.12,n=8,slot='metal',color=ALU,caps=False)
        for k in range(8):
            x=a+2.3+k*(b-a-4.6)/7
            bx(f,x-.75,x+.75,0,.06,.05,3.2,DARK,'metal','b');q(f,x-.65,x+.65,.3,2.4,.072,GLASS,'glass');q(f,x-.02,x+.02,.3,2.4,.084,ALU,'metal')
            q(f,x-.65,x+.65,2.55,3.1,.072,'#d9c48e','lit_glass')
        bx(f,a+1.6,b-1.6,0,3.4,Z0,.02,STONE,'concrete','bd')
    bollards(f,a,b,4.0,9,lod)

def entrance(m,u0,u1,v,lod):
    """Main mall entrance in the recess: a two-storey glass front under a gable, canopy on columns."""
    def fn(f,L):
        a,b=2.5,L-2.5;c=L/2;d=.5
        for x0,x1 in((0,a),(b,L)):
            field(f,x0,x1,[(Z0,.9,BASE,'block'),(.9,8.0,CREAM,'stucco')],[],lod)
        for x0 in(a-.7,b-.1):
            bx(f,x0,x0+.8,-.6,.5,Z0,9.2,BRICK,'brick','d');bx(f,x0-.1,x0+.9,-.7,.6,9.2,9.5,STONE,'concrete','')
        q(f,a+.1,b-.1,Z0,.05,-d,BASE,'block')
        q(f,a+.1,b-.1,.05,7.3,-d,GLASS,'glass')
        bx(f,a+.1,b-.1,-d-.2,.2,7.3,8.25,BAND,'metal','')
        if not lod:
            n=12
            for i in range(1,n):
                x=a+(b-a)*i/n;bx(f,x-.05,x+.05,-d,-d+.14,.05,7.3,ALU,'metal','bud')
            for z in(2.55,3.6,5.5):bx(f,a+.1,b-.1,-d,-d+.11,z-.06,z+.06,ALU,'metal','blr')
            for x in(c-4.6,c,c+4.6):door_set(f,x,3.8,d,lod,2)
        # gable over the middle
        g0,g1,zb,zt=c-7,c+7,8.25,11.8
        f.poly([(g0,-.12,zb),(g1,-.12,zb),(c,-.12,zt)],'glass',GLASS2)
        f.poly([(c,-.12,zt),(c,13,zt),(g0,13,zb),(g0,-.12,zb)],'roof_seam','#6f7f78')
        f.poly([(g1,-.12,zb),(g1,13,zb),(c,13,zt),(c,-.12,zt)],'roof_seam','#6f7f78')
        f.poly([(g1,13,zb),(g0,13,zb),(c,13,zt)],'stucco',CREAM)
        for s in(-1,1):
            f.poly([(c,-.35,zt+.3),(c+s*7.4,-.35,zb+.1),(c+s*7.4,-.35,zb-.2),(c,-.35,zt-.05)][::s],'metal',BAND)
        if not lod:
            for k in(-4.6,-2.3,0,2.3,4.6):bx(f,g0+7+k-.05,g0+7+k+.05,.12,.2,zb,zt-abs(k)/7*(zt-zb)-.05,ALU,'metal','bud')
        # canopy and name
        bx(f,a-.5,b+.5,.45,4.6,3.75,4.15,ALUD,'metal','' )
        bx(f,a-.4,b+.4,4.6,4.72,3.65,4.25,'#2f4a3d','metal','b')
        if not lod:bx(f,a-.2,b+.2,4.72,4.76,4.02,4.1,'#e7b84a','metal','b')
        sign(f,'HAMPSHIRE MALL',c,-.2,7.45,.65,depth=.08,color='#2f4a3d',lod=lod)
        for x in(a,a+(b-a)/3,b-(b-a)/3,b):f.tube((x,-4.2,0),(x,-4.2,3.75),.14,n=8 if not lod else 4,slot='metal',color=ALU,caps=False)
        bollards(f,a,b,5.6,9,lod)
        if not lod:
            walk(f,.2,L-.2,6.6,.066)
            for x in(c-4.6,c,c+4.6):
                bx(f,x-2.0,x+2.0,-d,1.1,2.75,3.05,'#2f4a3d','metal','')
                for x_ in(x-1.95,x+1.95):bx(f,x_-.07,x_+.07,.96,1.1,0,2.75,ALU,'metal','bud')
            for x in(2.6,L-2.6):bench(f,x,2.4);lamp(f,x,5.9);bin_(f,x+(1.6 if x<c else -1.6),2.4)
            for x in(1.2,L-1.2):
                bx(f,x-.9,x+.9,.4,1.8,0,.6,STONE,'concrete','d');bx(f,x-.75,x+.75,.55,1.65,.6,1.15,'#44592f','paint','d')
    on_wall(m,(u1,v),(u0,v),fn)

def unit(m,u,v,z,w,d,h,lod,col):
    m.box(u-w/2,u+w/2,v-d/2,v+d/2,z,z+h,'metal',col,'d')
    if not lod and w>3:
        m.box(u-w*.3,u-w*.05,v-d*.3,v+d*.3,z+h,z+h+.22,'metal',DARK,'d')
        m.box(u+w*.1,u+w*.45,v-d/2-.35,v-d/2,z+.1,z+h*.6,'metal',UNIT2,'b')

def roofscape(m,zones,lod,rng):
    up=box(2,-32,62,28);court=box(-40,-16,-10,4)
    for k,H,P in zones:
        rz=H-.6;inner=P.buffer(-4.5)
        if inner.is_empty:continue
        x0,y0,x1,y1=inner.bounds
        keep=lambda g,k=k,inner=inner:inner.contains(g) and not(k=='mall' and (g.intersects(up.buffer(1.5)) or g.intersects(court.buffer(1)) or (g.bounds[1]<-2 and g.bounds[3]>-12)))
        # patched membrane: whole bays relaid in other greys
        if not lod:
            for n in range(int(P.area/900)):
                w,d=rng.uniform(8,22),rng.uniform(5,13);u,v=rng.uniform(x0,x1),rng.uniform(y0,y1)
                if keep(box(u,v,u+w,v+d)):
                    z=rz+.012+.005*(n%5)
                    m.poly([(u,v,z),(u+w,v,z),(u+w,v+d,z),(u,v+d,z)],'roof_membrane',['#8c8b85','#bbb9b0','#7f7e79','#b0a99a'][n%4])
        if k=='cinema':
            # auditorium roofs: stepped blocks over the screens, the tall ones at the back
            n=5;bw=(x1-x0)/n
            for i in range(n):
                u0,u1=x0+i*bw+.6,x0+(i+1)*bw-.6;h=(1.5,2.7,2.0,3.0,1.7)[i]
                g=box(u0,y0+1,u1,y0+(y1-y0)*.62)
                if not inner.contains(g):continue
                a_,b_,c_,d_=g.bounds
                m.box(a_,c_,b_,d_,rz,rz+h,'metal_panel',['#a8947d','#9c8873'][i%2],'d')
                if not lod:
                    m.box(a_-.15,c_+.15,b_-.15,d_+.15,rz+h,rz+h+.18,'concrete',STONE,'d')
                    unit(m,(a_+c_)/2,b_+6,rz+h+.18,3.2,2.0,1.3,lod,UNIT)
        # plant: no two neighbouring groups alike
        step=(27,22) if k!='cinema' else (24,60)
        y=y0+3
        if k=='cinema':y=y1-5
        while y<y1:
            x=x0+3+rng.random()*14
            while x<x1:
                u,v=x+rng.uniform(-7,7),y+rng.uniform(-7,7);x+=step[0]*rng.uniform(.75,1.25)
                if not keep(box(u-6,v-4,u+6,v+4)):continue
                t_=rng.randrange(6);col=rng.choice([UNIT,UNIT2,'#a49f92'])
                if lod:
                    if t_<3:unit(m,u,v,rz,6,3,1.8,lod,col)
                    continue
                if t_==0:                                    # big unit and its duct
                    unit(m,u-2,v,rz,rng.uniform(4.5,7),2.6,rng.uniform(1.6,2.4),lod,col)
                    m.box(u+1.8,u+rng.uniform(5,6),v-.35,v+.35,rz+.25,rz+.85,'metal','#8e9497','l')
                elif t_==1:                                  # a row of small condensers
                    for i in range(rng.randrange(3,6)):m.box(u-4+i*1.7,u-2.9+i*1.7,v-.55,v+.55,rz+.15,rz+.95,'metal',col,'d')
                elif t_==2:                                  # screened plant well
                    for a_,b_,c_,d_ in((-4,4,-3,-2.85),(-4,4,2.85,3),(-4,-3.85,-2.85,2.85),(3.85,4,-2.85,2.85)):
                        m.box(u+a_,u+b_,v+c_,v+d_,rz,rz+1.7,'metal_panel','#c3b59a','d')
                    unit(m,u-1,v,rz,3.6,2.4,2.1,lod,col)
                elif t_==3:                                  # unit turned the other way
                    unit(m,u,v,rz,2.4,rng.uniform(3.5,5),1.5,lod,col)
                    m.box(u-.3,u+.3,v+2.5,v+rng.uniform(5,8),rz+.2,rz+.7,'metal','#8e9497','d')
                elif t_==4:                                  # exhaust fans
                    for i in range(3):
                        cx_,cy_=u+i*2.3-2,v+rng.uniform(-1,1)
                        m.tube((cx_,cy_,rz),(cx_,cy_,rz+.7),.5,.35,n=5,slot='metal',color=UNIT,caps=False)
                        m.poly([(cx_+.45*math.cos(j*1.2566),cy_+.45*math.sin(j*1.2566),rz+.7) for j in range(5)],'metal',DARK)
                else:                                        # hatch and a walkway pad
                    m.box(u-.8,u+.8,v-.8,v+.8,rz,rz+.45,'metal','#7d8285','d')
                    m.poly([(u+1,v-.35,rz+.04),(u+11,v-.35,rz+.04),(u+11,v+.35,rz+.04),(u+1,v+.35,rz+.04)],'concrete','#6d6c68')
            y+=step[1]*rng.uniform(.8,1.2)
    # raised food court roof with a ring of high windows beside the entrance
    z0,z1=MALLH-.6,9.4
    R=[(-40,-16),(-10,-16),(-10,4),(-40,4)]
    for i in range(4):
        def fn(f,L):
            ops=[(x+.5,x+3.7,7.5,8.7,.2,2,0,GLASS2,ALU) for x in np.arange(1,L-4,6.3)]
            field(f,0,L,[(z0,z1-.3,CREAM,'stucco'),(z1-.3,z1,BRICK2,'brick')],ops,lod)
        on_wall(m,R[i],R[(i+1)%4],fn)
    for a_,b_ in(((-40,-16),(-10,-16)),((-10,4),(-40,4))):
        m.poly([(*a_,z1),(*b_,z1),(b_[0],-6,z1+2.2),(a_[0],-6,z1+2.2)],'roof_seam','#6f7f78')
    for u,o in((-10,1),(-40,-1)):
        m.poly([(u,-16,z1),(u,4,z1),(u,-6,z1+2.2)][::o],'stucco',CREAM)
    # skylights along the mall concourse
    for u in range(-134,110,13):
        if -5<u<66 or -44<u<-6:continue
        v0,v1,z=-10.5,-3.5,MALLH-.6
        a,b=u-3.5,u+3.5;mid=(v0+v1)/2
        m.box(a,b,v0,v1,z,z+.45,'concrete',STONE,'du')
        m.poly([(a,v0,z+.45),(b,v0,z+.45),(b,mid,z+1.7),(a,mid,z+1.7)],'glass',GLASS2)
        m.poly([(b,v1,z+.45),(a,v1,z+.45),(a,mid,z+1.7),(b,mid,z+1.7)],'glass',GLASS2)
        m.poly([(a,v1,z+.45),(a,v0,z+.45),(a,mid,z+1.7)],'glass',GLASS)
        m.poly([(b,v0,z+.45),(b,v1,z+.45),(b,mid,z+1.7)],'glass',GLASS)
    # the small upper level
    z0,z1=MALLH-.6,10.8
    R=[(2,-32),(62,-32),(62,28),(2,28)]
    for i in range(4):
        def fn(f,L):
            ops=[(x+1.2,x+5.6,7.8,9.3,.25,3,0,GLASS,ALUD) for x in np.arange(2,L-7,7.5)]
            field(f,0,L,[(z0,z1-.4,'#c2ad8c','stucco'),(z1-.4,z1,BRICK2,'brick')],ops,lod)
        on_wall(m,R[i],R[(i+1)%4],fn)
    m.poly([(x,y,z1-.15) for x,y in R],'roof_membrane',MEMB2)
    for u in(14,32,50):unit(m,u,-8,z1-.15,5,2.4,1.6,lod,UNIT)

def build(b,lod,m,pieces):
    ring=[uv(p) for p in b['ring']];F,zones=zones_of(ring);rng=random.Random(1978)
    t=Mesh();pp=[]
    used=set()
    for k,H,P in zones:
        P=P.simplify(.02);R=[(x,y) for x,y in list(orient(P,1.).exterior.coords)[:-1]];n=len(R);D=[]
        for i in range(n):
            p0,p1=R[i],R[(i+1)%n];L=math.dist(p0,p1);mid=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2)
            ex,ey=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
            if F.exterior.distance(Point(mid))<.08:
                D.append(.4 if L>1 else 0)
                if k=='entry':continue
                feat=[]
                for key,(w,top,name,o) in PORTALS.items():
                    x=(key[0]-p0[0])*ex+(key[1]-p0[1])*ey;off=abs(-(key[0]-p0[0])*ey+(key[1]-p0[1])*ex)
                    if off<1.0 and 0<x<L and key not in used:
                        used.add(key);w=min(w,L-.3);feat.append((min(max(x,w/2+.1),L-w/2-.1),w,top,name,o))
                if k=='cinema' and p0[0]<-55 and p1[0]<-55:
                    on_wall(t,p0,p1,lambda f,L,H=H:(field(f,0,L,[(Z0,.9,BASE,'block'),(.9,H-.3,'#b08f70','stucco'),(H-.3,H,STONE,'concrete')],
                        [],lod),cinema_front(f,L,lod)))
                    continue
                wall(t,p0,p1,k,H,lod,pp,rng,feat)
            else:
                nb=Point(mid[0]+ey*.15,mid[1]-ex*.15)
                other=next(((kk,h) for kk,h,Q in zones if Q.contains(nb)),None)
                h=other[1] if other else 0
                if H>h:
                    D.append(.4)
                    on_wall(t,p0,p1,lambda f,L,h=h,H=H,k=k:(q(f,0,L,h-.6,H-.3,0,ZWALL[k][0][1],ZWALL[k][2]),q(f,0,L,H-.3,H,0,STONE,'concrete')))
                else:D.append(0)
        rz=H-.6;I=offset(R,D)
        for tri in shapely.constrained_delaunay_triangles(P).geoms:
            t.poly([(x,y,rz) for x,y in list(orient(tri,1.).exterior.coords)[:3]],'roof_membrane',MEMB if k in('mall','target','pets') else MEMB2)
        for i in range(n):
            j=(i+1)%n
            if not D[i]:continue
            t.poly([(*R[i],H),(*R[j],H),(*I[j],H),(*I[i],H)],'concrete',STONE)
            if not lod:t.poly([(*I[j],rz),(*I[i],rz),(*I[i],H),(*I[j],H)],'block','#9d9485')
    missing=set(PORTALS)-used
    assert not missing,f'portals not placed {missing}'
    entrance(t,-33,-8,62.4,lod)
    roofscape(t,zones,lod,rng)
    m.add(t,(0,0,0),A)
    if not lod:
        c,s=math.cos(A),math.sin(A)
        for name,p0,yaw,x,d,z,sx,sz in pp:
            u=p0[0]+x*math.cos(yaw)+d*math.sin(yaw);v=p0[1]+x*math.sin(yaw)-d*math.cos(yaw)
            pieces.append((name,u*c-v*s,u*s+v*c,z,(yaw+A)%(2*math.pi),sx,sz))
