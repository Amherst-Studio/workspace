"""Mullins Center (toa-10741), Mullins Community Ice Rink (toa-10768) and UMass Recreation Center (toa-10715).
All three are drawn in a frame turned 17 degrees with the record rings (u across, v along), then rotated back.

KNOWN (record rings, heights; roofs.json lidar for the rink and Recreation Center):
 rink: low west annex 4.06 m; hall with eaves 6.1-6.3 m rising both sides to a flat centre strip 11.46 m; south block 13.43 m,
       11.42 m, and a low south front 5.34 m. Recreation Center: one flat roof 18.48 m. Mullins: height 21.6 m, plan only.
READ (Wikipedia, UMass planning, Sasaki/trade press snippets): arena opened 1993 (Cambridge Seven; one source says otherwise),
 rink attached to it; Recreation Center 2009 by Sasaki, three storeys, red brick, wide glass, aluminium shading, fritted glass
 on the south, light membrane roof, 241 kW solar array, three 36.6 m triangular steel trusses with exterior tension members.
INFERRED: brick on the arena; which fronts face Commonwealth Avenue (arena east, Recreation Center west); the arena's four
 regular west-side ring bumps as brick stair towers; the curved south end of the Recreation Center as its sunshaded glass wall.
INVENTED: the arena's vaulted metal roof, lobbies, window layout (including the tall concourse windows, buttresses,
 banners and bollards), precast colour of the north link, doors, canopies; the rink's cladding, rounded north lobby
 and vestibule; the Recreation Center's bay layout, the expression of the truss ties on the walls, roof units; all colours.
 No photograph of any of the three was seen.
"""
import math
from mesh import Mesh

NAME='mullins_rec'
IDS=['toa-10741','toa-10768','toa-10715']
A=math.atan2(.2971,.9548)

BRICK='#8e4b3a';BRICK2='#9a5642';BRICKD='#74392d';STONE='#c2baa8';CONC='#aba69b';SHADE='#7d776d'
GLASS='#2e4350';GLASS2='#3b5462';FROST='#6d8791';ALU='#b9bdbf';ALUD='#7f8588';DARK='#3f4347';DOOR='#4a5257'
METAL='#aeb4b8';METAL2='#9ca3a8';SEAM='#646e76';BUFF='#d6c9ad';BUFFD='#b5a88f';BANNER='#762738';MEMB='#c9c8c2';MEMB2='#8c8b86';PV='#27344a'

def uv(p):
    c,s=math.cos(A),math.sin(A);return (p[0]*c+p[1]*s,-p[0]*s+p[1]*c)

# ------------------------------------------------------------------ wall tools
def q(f,x0,x1,z0,z1,d,color,slot='brick'):
    if x1-x0<.002 or z1-z0<.002:return
    f.poly([(x0,-d,z0),(x1,-d,z0),(x1,-d,z1),(x0,-d,z1)],slot,color)
def bx(f,x0,x1,d0,d1,z0,z1,color,slot='concrete',skip='b'):
    f.box(x0,x1,-d1,-d0,z0,z1,slot,color,skip)
def face(m,p0,p1,fn):
    """Wall coordinates: x from p0 to p1 (left to right seen from outside), -y outward, z up."""
    f=Mesh();L=math.dist(p0,p1);fn(f,L);m.add(f,at=(p0[0],p0[1],0),yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0]))
def O(x0,x1,z0,z1,depth=.25,nx=0,nz=(),glass=GLASS,frame=ALU):
    """Opening: nx = number of panes across (mullions between), nz = transom heights."""
    return (x0,x1,z0,z1,depth,nx,nz,glass,frame)

def wall(f,L,z0,z1,color,lod,ops=(),slot='brick',sill=STONE):
    if lod:
        q(f,0,L,z0,z1,0,color,slot)
        for a,b,za,zb,d,nx,nz,g,fr in ops:q(f,a,b,za,zb,.04,g,'glass')
        return
    zs=sorted({z0,z1,*[o[2] for o in ops],*[o[3] for o in ops]})
    for za,zb in zip(zs,zs[1:]):
        x=0
        for o in sorted(o for o in ops if o[2]<zb-1e-6 and o[3]>za+1e-6):
            q(f,x,o[0],za,zb,0,color,slot);x=o[1]
        q(f,x,L,za,zb,0,color,slot)
    for a,b,za,zb,d,nx,nz,g,fr in ops:
        if za>z0+.02:f.poly([(a,0,za),(b,0,za),(b,d,za),(a,d,za)],'concrete',sill)
        f.poly([(a,d,zb),(b,d,zb),(b,0,zb),(a,0,zb)],'concrete',SHADE)
        f.poly([(a,d,za),(a,d,zb),(a,0,zb),(a,0,za)],slot,color)
        f.poly([(b,0,za),(b,0,zb),(b,d,zb),(b,d,za)],slot,color)
        q(f,a,b,za,zb,-d,g,'glass')
        for i in range(1,nx):
            x=a+(b-a)*i/nx;bx(f,x-.035,x+.035,-d,-d+.09,za,zb,fr,'metal','bud')
        for z in nz:bx(f,a,b,-d,-d+.06,z-.04,z+.04,fr,'metal','blr')
        if za>z0+.02:bx(f,a-.08,b+.08,0,.07,za-.1,za,sill,skip='b')

def door(f,x,z,lod,n=2,d=.04,w=1.0):
    """Doors centred on x, proud of whatever is at depth -d."""
    W=n*w
    q(f,x-W/2-.1,x+W/2+.1,z,z+2.25,d,ALUD,'metal')
    for i in range(n):
        a=x-W/2+i*w
        q(f,a+.05,a+w-.05,z+.06,z+2.15,d+.012,DOOR,'metal')
        if lod:continue
        q(f,a+.16,a+w-.16,z+.85,z+2.0,d+.024,GLASS2,'glass')
        bx(f,a+w-.2,a+w-.15,d+.012,d+.08,z+.95,z+1.3,ALU,'metal')

def offset(P,d):
    out=[];n=len(P)
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n]
        def nl(p,r):
            L=math.dist(p,r);return (-(r[1]-p[1])/L,(r[0]-p[0])/L)      # inward for a ccw ring
        u,v=nl(a,b),nl(b,c);k=max(.8,1+u[0]*v[0]+u[1]*v[1])
        out.append((b[0]+(u[0]+v[0])*d/k,b[1]+(u[1]+v[1])*d/k))
    return out

def flatroof(m,P,z,top,lod,color=MEMB,cope=STONE,wallc=CONC,slot='roof_membrane'):
    """Roof at z inside a parapet whose outside walls reach top."""
    if lod:m.poly([(*p,z) for p in P],slot,color);return
    I=offset(P,.35);m.poly([(*p,z) for p in I],slot,color);n=len(P)
    for i in range(n):
        a,b,c,d=P[i],P[(i+1)%n],I[(i+1)%n],I[i]
        m.poly([(*a,top),(*b,top),(*c,top),(*d,top)],'concrete',cope)
        m.poly([(*c,z),(*d,z),(*d,top),(*c,top)],'concrete',wallc)

def ring(m,P,fn):
    for i,p in enumerate(P):
        r=P[(i+1)%len(P)];face(m,p,r,lambda f,L,i=i:fn(i,f,L))

def unit(m,u,v,w,d,z,h,lod,color=METAL):
    m.box(u-w/2,u+w/2,v-d/2,v+d/2,z,z+h,'metal_panel',color,'d')
    if lod:return
    for x in (-w/4,w/4):m.lathe([(min(d,w)*.22,z+h),(min(d,w)*.22,z+h+.25),(0,z+h+.25)],8,(u+x,v),'metal',DARK,False)
    for k in range(3):m.box(u-w/2+.15,u+w/2-.15,v-d/2-.04,v-d/2,z+.3+k*.25,z+.4+k*.25,'metal',ALUD,'bd')

def pipes(f,x,z0,z1):
    f.tube((x,-.14,z0),(x,-.14,z1),.08,n=6,slot='metal',color=DARK,caps=False)
    bx(f,x-.2,x+.2,0,.3,z1-.05,z1+.3,DARK,'metal')

def louvre(f,a,b,z0,z1,lod,d=0):
    q(f,a,b,z0,z1,d+.02,DARK,'metal_panel')
    if lod:return
    z=z0+.12
    while z<z1-.1:bx(f,a+.08,b-.08,d+.02,d+.09,z,z+.07,ALUD,'metal','blr');z+=.28

def plinth(f,x0,x1,lod,gaps=(),z=.95,d=.14,color=CONC):
    """Concrete base course, broken at doors. gaps = [(centre, half width)]."""
    if lod:return
    x=x0
    for c,h in sorted(gaps):
        if c-h>x:bx(f,x,c-h,0,d,-1.2,z,color,skip='bd')
        x=max(x,c+h)
    if x1>x:bx(f,x,x1,0,d,-1.2,z,color,skip='bd')

def bollard(f,x,d):
    f.tube((x,-d,-.3),(x,-d,.95),.11,n=8,slot='metal',color=DARK,caps=False)
    bx(f,x-.13,x+.13,d-.13,d+.13,.95,1.02,ALU,'metal','d')

def lamp(f,x,z,d=0):
    bx(f,x-.14,x+.14,d,d+.22,z,z+.42,DARK,'metal')
    bx(f,x-.09,x+.09,d+.22,d+.25,z+.06,z+.3,'#e5e0cc','metal')

# ------------------------------------------------------------------ Mullins Center
def mullins(b,lod,m):
    R=[uv(p) for p in b['ring']]
    P=[R[i] for i in (0,3,4,6,7,8,9,10,11,12,14,15,17,18,*range(19,49),50,51,*range(52,59),60,61)]
    idx=(0,3,4,6,7,8,9,10,11,12,14,15,17,18,*range(19,49),50,51,*range(52,59),60,61)
    H=11.6;TOP=12.4;Z0=-1.2
    def base(f,L):
        bx(f,0,L,0,.09,.55,.75,STONE,skip='blr')
    def band(f,L,z=9.6):
        bx(f,0,L,0,.14,z,z+.45,STONE,skip='blr')
    def plain(f,L,color=BRICK,slits=True,top=TOP):
        ops=[]
        n=int(L//4.6)
        if slits and n:
            w=L/n
            for i in range(n):
                c=(i+.5)*w
                ops+=[O(c-.6,c+.6,6.3,8.9,.3,2),O(c-.45,c+.45,10.45,11.35,.2)]
        wall(f,L,Z0,top,color,lod,ops)
        if not lod:
            base(f,L);band(f,L)
            bx(f,0,L,0,.07,5.2,5.45,BRICKD,'brick','blr')
    def east(f,L):
        n=12;w=L/n;ops=[];lobby=range(2,10)
        for i in range(n):
            x=i*w
            if i in (5,6):continue
            if i in lobby:
                ops+=[O(x+.55,x+w-.55,.12,4.0,.8,4,(2.5,),GLASS2),O(x+.55,x+w-.55,4.9,9.1,.55,4,(7.0,))]
            else:
                ops+=[O(x+1.6,x+w-1.6,1.3,3.6,.3,3),O(x+1.6,x+w-1.6,5.8,8.9,.3,3)]
        cx0,cx1=5*w,7*w
        ops+=[O(cx0+.8,cx1-.8,.12,4.0,.9,10,(2.5,),GLASS2),O(cx0+.8,cx1-.8,4.9,11.2,.7,10,(7.0,9.1))]
        wall(f,L,Z0,TOP,BRICK,lod,ops)
        # raised glazed frontispiece with a segmental arch head, echoing the roof
        N=4 if lod else 10
        arc=[(cx0+(cx1-cx0)*i/N,TOP+.9+2.6*(1-(2*i/N-1)**2)) for i in range(N+1)]
        for (xa,za),(xb,zb) in zip(arc,arc[1:]):
            f.poly([(xa,0,TOP),(xb,0,TOP),(xb,0,zb),(xa,0,za)],'glass',GLASS)
            f.poly([(xa,-.3,za),(xb,-.3,zb),(xb,.9,zb),(xa,.9,za)],'metal',ALU)
            f.poly([(xa,-.3,za-.35),(xb,-.3,zb-.35),(xb,-.3,zb),(xa,-.3,za)],'metal',ALU)
            f.poly([(xb,.9,TOP),(xa,.9,TOP),(xa,.9,za),(xb,.9,zb)],'metal_panel',METAL2)
        for x,s in ((cx0,-1),(cx1,1)):
            bx(f,x-.35,x+.35,-.96,.32,TOP,TOP+1.05,STONE,skip='d')
        if not lod:
            for i in range(1,N):
                x,z=arc[i];bx(f,x-.04,x+.04,.005,.08,TOP,z-.36,ALU,'metal','bud')
        for i in range(n+1):
            x=min(max(i*w,.45),L-.45)
            if i!=6 and 2<=i<=10:bx(f,x-.42,x+.42,0,.3,Z0,TOP+.25 if i in(5,7) else 9.6,BRICK2,'brick','bd')
        if not lod:
            base_cuts=[(0,2*w),(10*w,L)]
            for a,c in base_cuts:bx(f,a,c,0,.09,.55,.75,STONE,skip='blr')
        band(f,cx0) if not lod else None
        if not lod:bx(f,cx1,L,0,.14,9.6,10.05,STONE,skip='blr')
        bx(f,2*w,10*w,0,2.8,4.25,4.65,ALU,'metal','b')            # long entrance canopy
        if not lod:
            for i in range(2,11):
                x=i*w
                f.tube((x,-2.5,4.6),(x,-.1,6.6),.05,n=5,slot='metal',color=DARK,caps=False)
                f.tube((x,-2.45,-.2),(x,-2.45,4.25),.11,n=8,slot='metal',color=ALUD,caps=False)
        bx(f,2*w-.1,10*w+.1,2.8,2.95,4.05,4.8,ALUD,'metal')                      # canopy fascia
        if not lod:
            for i in range(2,10):
                c=(i+.5)*w;bx(f,c-.25,c+.25,1.3,1.8,4.2,4.25,'#e5e0cc','metal','u')
                bollard(f,c-w*.28,2.55);bollard(f,c+w*.28,2.55)
            for i in (3,4,8,9):
                x=i*w;q(f,x-.34,x+.34,5.5,9.0,.34,BANNER,'metal_panel')
                for z in (5.45,9.0):bx(f,x-.4,x+.4,.3,.42,z,z+.07,ALU,'metal','b')
            for x in (w,11*w):lamp(f,x,3.1)
            plinth(f,0,2*w-.45,lod,d=.11);plinth(f,10*w+.45,L,lod,d=.11)
        for c in (3*w,4*w,6*w,8*w,9*w):
            door(f,c+(0 if c==6*w else w/2 if c<6*w else -w/2),.12,lod,4,(-.9 if c==6*w else -.8)+.03)
        bx(f,2*w,10*w,-.9,1.4,-1.2,.09,CONC,skip='bd')
    def bowl(f,L,a):
        door_=a%3==0 and L>5
        ops=[]
        if L>4.2:
            ops=[O(1.15,L-1.15,5.9,10.5,.6,max(2,round((L-2.3)/1.25)),(7.1,9.5),GLASS2 if a%2 else GLASS),
                 O(1.15,L-1.15,11.15,11.75,.2,max(2,round((L-2.3)/1.25)))]
        wall(f,L,Z0,TOP,BRICK,lod,ops)
        if not lod:
            plinth(f,0,L,lod,[(L/2,1.2)] if door_ else ())
            bx(f,0,L,0,.1,4.7,4.95,STONE,skip='blr');bx(f,0,L,0,.06,5.2,5.45,BRICKD,'brick','blr')
            if L>4.2:bx(f,.95,L-.95,0,.12,10.5,10.95,BRICKD,'brick','b')      # soldier-course head
            bx(f,0,L,0,.22,TOP-.3,TOP,STONE,skip='blr')
        bx(f,-.34,.34,0,.6,Z0,5.2,BRICK2,'brick','bd');bx(f,-.28,.28,0,.34,5.2,TOP-.3,BRICK2,'brick','bd')
        if not lod:
            bx(f,-.42,.42,0,.68,5.2,5.4,STONE,skip='b');bx(f,-.38,.38,0,.44,TOP-.3,TOP+.1,STONE,skip='bd')
        if door_:
            door(f,L/2,0,lod,2);bx(f,L/2-1.5,L/2+1.5,0,1.1,2.55,2.8,METAL2,'metal');bx(f,L/2-1.6,L/2+1.6,0,1.2,-1.2,.04,CONC,skip='bd')
            if not lod:lamp(f,L/2-1.45,2.0);lamp(f,L/2+1.45,2.0)
        elif a%3==1 and L>5:louvre(f,L/2-1.4,L/2+1.4,1.5,3.6,lod)
        elif L>5 and not lod:
            for x in (L/2-1.4,L/2+1.4):q(f,x-.6,x+.6,2.6,3.5,.02,GLASS,'glass');bx(f,x-.7,x+.7,0,.1,2.45,2.6,STONE,skip='b')
    def rotunda(f,L):
        ops=[]
        n=max(1,round(L/6));w=L/n
        for i in range(n):ops.append(O(i*w+.22,(i+1)*w-.22,.3,11.0,.45,max(2,round(w/1.5)),(3.0,4.4,7.3,8.4),GLASS2 if i%2 else GLASS))
        wall(f,L,Z0,TOP,BUFF,lod,ops,'concrete')
        if not lod:
            bx(f,0,L,0,.55,11.0,11.25,ALU,'metal','blr');bx(f,0,L,-.45,.2,3.95,4.45,METAL2,'metal','blr')
            bx(f,0,L,0,.16,TOP-.35,TOP,BUFFD,skip='blr');bx(f,0,L,0,.12,-1.2,.17,BUFFD,skip='blr')
            for i in range(n+1):
                x=min(max(i*w,.2),L-.2);bx(f,x-.16,x+.16,0,.24,.3,TOP-.35,BUFF,skip='bd')
    def tower(f,L,front):
        ops=[]
        if front:ops=[O(L/2-.7,L/2+.7,3.3,13.0,.35,2,(5.2,7.1,9.0,10.9),FROST)]
        wall(f,L,Z0,14.6,BRICK2,lod,ops)
        bx(f,-.1,L+.1,0,.12,14.6,15.0,STONE,skip='')
        if not lod:base(f,L);band(f,L,13.4)
    west={(20,21):0,(21,22):1,(22,23):0,(24,25):0,(25,26):1,(26,27):0,(28,29):0,(29,30):1,(30,31):0,(32,33):0,(33,34):1,(34,35):0}
    def edge(i,f,L):
        a,c=idx[i],idx[(i+1)%len(idx)]
        if a==60:east(f,L)
        elif 52<=a<=58:rotunda(f,L)
        elif (a,c) in west:tower(f,L,west[(a,c)])
        elif a in (19,23,27,31):                                   # bays between the west towers
            mid=L/2;ops=[O(1.3,L-1.3,5.9,9.3,.55,max(2,round((L-2.6)/1.3)),(8.3,),GLASS2),O(1.2,L-1.2,10.3,11.2,.25,max(2,int(L/1.6)))]
            wall(f,L,Z0,TOP,BRICK,lod,ops)
            door(f,mid,.15,lod,3 if L>12 else 2);bx(f,mid-2.2,mid+2.2,0,1.5,2.75,3.05,STONE)
            bx(f,mid-2.4,mid+2.4,0,1.3,-1.2,.11,CONC,skip='bd')
            if not lod:
                bx(f,1.05,L-1.05,0,.12,9.3,9.6,BRICKD,'brick','b');plinth(f,0,mid-2.4,lod,d=.12,z=.5);plinth(f,mid+2.4,L,lod,d=.12,z=.5)
                lamp(f,mid-2.0,2.0);lamp(f,mid+2.0,2.0)
                band(f,L);base_l=mid-2.4;bx(f,0,base_l,0,.09,.55,.75,STONE,skip='blr');bx(f,mid+2.4,L,0,.09,.55,.75,STONE,skip='blr')
                pipes(f,.5,0,11.6)
        elif a in (18,61):                                         # north: the service side
            wall(f,L,Z0,TOP,BRICK,lod,[O(2+i*4.0,4.4+i*4.0,7.4,8.9,.25,2) for i in range(int((L-3)//4))])
            for x in (7.,13.):
                q(f,x-2,x+2,.1,4.6,.03,ALUD,'metal_panel')
                if not lod:
                    for k in range(13):q(f,x-1.9,x+1.9,.4+k*.31,.45+k*.31,.042,DARK,'metal')
                    for s in (-2.25,2.25):bx(f,x+s-.15,x+s+.15,0,.3,-.2,4.8,'#c9a227','metal')
                bx(f,x-2.4,x+2.4,0,1.2,4.8,5.0,METAL2,'metal')
            louvre(f,L-9,L-4,2.0,5.0,lod);door(f,L-12,.0,lod,1)
            if not lod:
                for i in range(int((L-3)//8)+1):
                    x=1.2+i*8+(4.0 if i else 0)
                    if x<L-.5:bx(f,x-.45,x+.45,0,.38,5.3,TOP-.3,BRICK2,'brick','bd');bx(f,x-.55,x+.55,0,.46,5.15,5.35,STONE,skip='b')
                bx(f,0,L,0,.2,TOP-.3,TOP,STONE,skip='blr');plinth(f,0,L,lod,[(7,2.3),(13,2.3),(L-12,.65)],z=.6,d=.1)
                band(f,L)
                for x in (1.0,L/2+4,L-1.0):pipes(f,x,0,11.6)
                for k in range(3):bx(f,L-18+k*1.1,L-17.2+k*1.1,0,.35,.6,1.9,ALUD,'metal')
        elif a in (43,45,47):
            if L>7:
                wall(f,L,Z0,TOP,BRICK,lod,[O(1,L-1,9.0,10.4,.25,int(L/1.4))])
                louvre(f,1.2,4.2,.8,3.6,lod);door(f,L-2,.0,lod,2)
                if not lod:band(f,L,11.0)
            else:plain(f,L,BRICK2,False)
        elif a<=17:                                                # link towards the ice rink: glass
            if L>2.6:
                wall(f,L,Z0,TOP,BUFF,lod,[O(.3,L-.3,.15,8.6,.35,max(2,round(L/1.3)),(2.7,4.4,6.5),GLASS2)],'concrete')
                if not lod:
                    bx(f,0,L,0,.14,TOP-.35,TOP,BUFFD,skip='blr')
                    for z in (9.4,10.4,11.4):q(f,0,L,z,z+.05,.012,BUFFD,'concrete')
                if a in (8,9):door(f,L/2,.15,lod,2,-.31)
                
                if L>6:bx(f,0,L,0,1.2,3.4,3.65,ALU,'metal','blr')
            else:wall(f,L,Z0,TOP,BUFF,lod,(),'concrete')
        elif L>2.5:bowl(f,L,a)
        else:plain(f,L,BRICK,False)
    ring(m,P,edge)
    flatroof(m,P,H,TOP,lod,MEMB2,STONE,CONC)
    for k in (20,24,28,32):                                       # close the stair towers above the concourse roof
        T=[R[k+i] for i in range(4)]
        def rear(f,L):
            wall(f,L,H,14.6,BRICK2,lod);bx(f,-.1,L+.1,0,.12,14.6,15.0,STONE,skip='')
        face(m,T[3],T[0],rear)
        m.poly([(*q_,14.6) for q_ in T],'roof_membrane',MEMB2)
    # ---- the arena: a clerestory drum and a long segmental vault above the concourse roof
    U,V0,V1,EAVE,CROWN=33.0,-48.0,46.0,16.2,20.7
    N=6 if lod else 14
    arc=[(-U+2*U*i/N,EAVE+(CROWN-EAVE)*(1-(2*i/N-1)**2)) for i in range(N+1)]
    for p0,p1 in (((U,V0),(U,V1)),((-U,V1),(-U,V0))):
        def side(f,L):
            n=14;w=L/n
            wall(f,L,H,EAVE,METAL,lod,[O(i*w+.9,(i+1)*w-.9,13.2,15.2,.3,3) for i in range(n)],'metal_panel',ALU)
            if not lod:
                for i in range(n+1):
                    x=min(max(i*w,.3),L-.3);bx(f,x-.28,x+.28,0,.45,H,EAVE-.05,STONE)
        face(m,p0,p1,side)
    for v,s in ((V0,1),(V1,-1)):                                  # tympanum ends
        for (ua,za),(ub,zb) in zip(arc,arc[1:]):
            pts=[(ua,v,H),(ub,v,H),(ub,v,zb),(ua,v,za)]
            m.poly(pts if s>0 else pts[::-1],'metal_panel',METAL2)
        for k in range(1,8):
            u=-U+2*U*k/8;z=EAVE+(CROWN-EAVE)*(1-(u/U)**2)
            if not lod:m.box(u-.12,u+.12,v-.14*s,v,H,z-.5,'metal',ALU,'b' if s>0 else 'f')
    V0o,V1o=V0-1.1,V1+1.1
    ext=[(-U-1.0,EAVE-.25),*arc[1:-1],(U+1.0,EAVE-.25)]
    for (ua,za),(ub,zb) in zip(ext,ext[1:]):
        m.poly([(ua,V0o,za+.3),(ub,V0o,zb+.3),(ub,V1o,zb+.3),(ua,V1o,za+.3)],'roof_seam',SEAM,True)
        for v,s in ((V0o,1),(V1o,-1)):
            pts=[(ua,v,za-.25),(ub,v,zb-.25),(ub,v,zb+.3),(ua,v,za+.3)]
            m.poly(pts if s>0 else pts[::-1],'metal',ALU)
        pts=[(ua,V0o,za-.25),(ua,V1o,za-.25),(ub,V1o,zb-.25),(ub,V0o,zb-.25)]
        m.poly(pts,'metal',ALUD)                                   # soffit, faces down
    for u,z,s in ((-U-1.0,EAVE-.25,-1),(U+1.0,EAVE-.25,1)):
        pts=[(u,V0o,z-.25),(u,V1o,z-.25),(u,V1o,z+.3),(u,V0o,z+.3)]
        m.poly(pts if s>0 else pts[::-1],'metal',ALU)
    if not lod:                                                    # raised roof ribs
        for k in range(9):
            v=V0+1+k*(V1-V0-2)/8
            for (ua,za),(ub,zb) in zip(ext,ext[1:]):
                m.poly([(ua,v-.2,za+.52),(ub,v-.2,zb+.52),(ub,v+.2,zb+.52),(ua,v+.2,za+.52)],'metal',ALU)
                for y,s in ((v-.2,1),(v+.2,-1)):
                    pts=[(ua,y,za+.3),(ub,y,zb+.3),(ub,y,zb+.52),(ua,y,za+.52)]
                    m.poly(pts if s>0 else pts[::-1],'metal',ALUD)
    m.box(-3,3,V0+6,V1-6,CROWN,21.6,'metal_panel',METAL2,'d')
    # concourse roof plant
    for u,v,w,d in ((-40,44,5,8),(-40,24,4,6),(-40,4,5,7),(-40,-16,4,5),(40,40,5,8),(40,-6,4,7),(-20,52,8,4),(12,53,6,4),(30,52,5,5),(-8,-55,7,4),(14,-55,6,4)):
        unit(m,u,v,w,d,H,1.8,lod)
    if not lod:
        for k in range(6):
            u=-30+k*12;m.tube((u,50,H),(u,50,H+1.1),.25,n=8,slot='metal',color=ALUD)

# ------------------------------------------------------------------ community ice rink
def rink(b,lod,m):
    Z0=-1.2
    W,E,VS,VN=-12.0,29.9,-35.4,24.3
    prof=[(W,6.1),(3.5,11.1),(3.5,11.46),(12.2,11.46),(E,6.3)]
    def hallside(p0,p1,eave,back=False):
        def fn(f,L):
            n=10;w=L/n
            ops=[O(i*w+1.3,(i+1)*w-1.3,4.3,5.4,.2,3,(),FROST) for i in range(n)]
            wall(f,L,Z0,3.4,BRICK,lod)
            wall(f,L,3.4,eave,METAL,lod,ops,'metal_panel',ALU)
            if not lod:
                bx(f,0,L,0,.12,3.3,3.55,STONE,skip='blr')
                for i in range(n*3):
                    x=(i+.5)*w/3;bx(f,x-.03,x+.03,0,.05,3.55,4.25,ALUD,'metal','bud')
                    if i%3!=1:bx(f,x-.03,x+.03,0,.05,5.5,eave-.15,ALUD,'metal','bud')
                plinth(f,.12,L,lod,[(4.5*w,1.2)],z=.6,d=.09)
                for i in range(n+1):
                    x=min(max(i*w,.3),L-.3);bx(f,x-.2,x+.2,0,.32,Z0,eave-.15,BRICK2,'brick','bd')
                for i in (1,5,9):pipes(f,i*w+.5,0,eave-.3)
                for i in (2,7):louvre(f,i*w+1.6,i*w+3.8,.9,2.7,lod)
                door(f,4.5*w,0,lod,2);bx(f,4.5*w-1.6,4.5*w+1.6,0,1.1,2.5,2.7,STONE)
        face(m,p0,p1,fn)
    face(m,(W,VS),(-5.0,VS),lambda f,L:(louvre(f,1.0,3.6,.7,2.8,lod),door(f,L-1.6,0,lod,1)))
    hallside((E,VS),(E,VN),6.3)
    hallside((W,VN),(W,VS),6.1,True)
    # gable ends following the measured profile
    for v,s in ((VS,1),(VN,-1)):
        for (ua,za),(ub,zb) in zip(prof,prof[1:]):
            if ub-ua<.01:continue
            def quad(z0a,z1a,z0b,z1b,col,slot):
                pts=[(ua,v,z0a),(ub,v,z0b),(ub,v,z1b),(ua,v,z1a)];m.poly(pts if s>0 else pts[::-1],slot,col)
            quad(Z0,3.4,Z0,3.4,BRICK,'brick');quad(3.4,za,3.4,zb,METAL,'metal_panel')
            if not lod:
                pts=[(ua,v-.12*s,za-.3),(ub,v-.12*s,zb-.3),(ub,v-.12*s,zb+.12),(ua,v-.12*s,za+.12)];m.poly(pts if s>0 else pts[::-1],'metal',ALU)
                top=[(ua,v-.12*s,za+.12),(ub,v-.12*s,zb+.12),(ub,v,zb+.12),(ua,v,za+.12)];m.poly(top if s>0 else top[::-1],'metal',ALU)
                bot=[(ua,v,za-.3),(ub,v,zb-.3),(ub,v-.12*s,zb-.3),(ua,v-.12*s,za-.3)];m.poly(bot if s>0 else bot[::-1],'metal',ALUD)
    for (ua,za),(ub,zb) in zip(prof,prof[1:]):
        slot,col=('roof_membrane',MEMB2) if abs(zb-za)<.01 else ('roof_seam',SEAM)
        if ub-ua<.01:m.poly([(ua,VS,za),(ua,VS,zb),(ua,VN,zb),(ua,VN,za)],'metal',ALUD)   # faces -u
        else:m.poly([(ua,VS,za),(ub,VS,zb),(ub,VN,zb),(ua,VN,za)],slot,col)
    # standing ribs on the two slopes
    if not lod:
        for k in range(1,12):
            v=VS+k*(VN-VS)/12
            for (ua,za),(ub,zb) in ((prof[0],prof[1]),(prof[3],prof[4])):
                m.poly([(ua,v-.06,za+.1),(ub,v-.06,zb+.1),(ub,v+.06,zb+.1),(ua,v+.06,za+.1)],'metal',ALU)
                m.poly([(ua,v-.06,za),(ub,v-.06,zb),(ub,v-.06,zb+.1),(ua,v-.06,za+.1)],'metal',ALUD)
                m.poly([(ub,v+.06,zb),(ua,v+.06,za),(ua,v+.06,za+.1),(ub,v+.06,zb+.1)],'metal',ALUD)
        unit(m,7.8,-14,4.6,7.0,11.46,1.9,lod);unit(m,7.4,13,3.2,3.2,11.46,1.1,lod,METAL2);unit(m,8.6,18,2.2,2.4,11.46,.8,lod)
        for u,v0,v1 in ((5.6,-10.5,11.0),(10.2,-10.5,4.0)):
            m.box(u-.45,u+.45,v0,v1,11.75,12.35,'metal',ALUD)
            for v in range(int(v0)+1,int(v1),3):m.box(u-.3,u+.3,v-.1,v+.1,11.46,11.75,'metal',DARK,'du')
        for v in (-2,3,8):m.lathe([(.35,11.46),(.35,12.2),(.55,12.25),(0,12.55)],8,(7.9,v),'metal',METAL2,False)
    # south block (plant and offices) rising above the hall
    def block(u0,u1,v0,v1,z0,z1,col,ops_n):
        P=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
        def fn(i,f,L):
            ops=[]
            if ops_n:
                n=max(1,int(L//3.2));w=L/n
                ops=[O(j*w+.7,(j+1)*w-.7,z1-2.9,z1-1.3,.25,2) for j in range(n)]
            wall(f,L,z0,z1,col,lod,ops)
            if not lod:bx(f,0,L,0,.1,z1-.55,z1-.3,STONE,skip='blr')
        ring(m,P,fn);flatroof(m,P,z1-.3,z1,lod)
    block(2.2,23.0,-35.95,-27.3,5.0,13.43,BRICK2,True)
    block(2.25,13.3,-27.3,-22.0,9.0,11.62,METAL2,False)
    unit(m,8,-31,4,3,13.13,1.1,lod);unit(m,18,-31,3,3,13.13,1.4,lod)
    # low south front: glazed vestibule with the skaters' doors
    south=[(2.2,-35.4),(2.2,-40.7),(9.7,-41.8),(15.9,-40.7),(15.9,-35.4)]
    def sf(i,f,L):
        if i==4:return
        wall(f,L,Z0,5.34,STONE,lod,[O(.45,L-.45,.15,3.6,.3,max(2,round(L/1.3)),(2.5,),GLASS2)],'stone')
        bx(f,0,L,0,.12,4.6,4.85,BRICK,'brick','blr')
        if i in (1,2):
            door(f,L/2,.15,lod,3,-.26);bx(f,.3,L-.3,0,1.7,3.7,3.95,ALU,'metal')
        bx(f,0,L,-.3,1.0,-1.2,.11,CONC,skip='bdlr')
    ring(m,south,sf);flatroof(m,south,5.0,5.34,lod)
    for u0,u1,v0 in ((-5.0,1.9,-40.7),(17.4,23.5,-40.7)):         # brick end blocks
        P=[(u0,v0),(u1,v0),(u1,-35.4),(u0,-35.4)]
        def fn(i,f,L):
            wall(f,L,Z0,4.9,BRICK,lod,[O(L/2-.9,L/2+.9,1.4,3.0,.25,2)] if i==0 else ())
            if i==1 and not lod:louvre(f,.9,L-.9,2.0,3.6,lod)
        ring(m,P,fn);flatroof(m,P,4.6,4.9,lod)
    # west annex: locker rooms, one storey
    ann=[(-36.1,-25.2),(-22.5,-25.2),(-22.5,-22.0),(W,-22.0),(W,24.3),(-22.7,24.3),(-22.7,27.3),(-36.1,27.3)]
    def af(i,f,L):
        if i==3:return
        ops=[]
        if i in (0,7,6):
            n=int(L//4.2);w=L/max(n,1)
            ops=[O(j*w+.75,(j+1)*w-.75,1.7,3.05,.4,3,(),GLASS if j%3 else FROST) for j in range(n)]
        wall(f,L,Z0,4.06,BRICK,lod,ops)
        if not lod:
            plinth(f,0,L,lod,[(L*.5+1.7,.75)] if i==7 else (),z=.6,d=.1)
            for j in range(len(ops)+1 if ops else 0):
                x=min(max(j*L/len(ops),.25),L-.25);bx(f,x-.22,x+.22,0,.2,.6,3.45,BRICK2,'brick','bd')
            bx(f,0,L,0,.1,3.45,3.65,STONE,skip='blr')
            if i==7:
                door(f,L*.5+1.7,.0,lod,1);louvre(f,3.0,5.0,.5,2.4,lod)
                for x in (.6,L-.6):pipes(f,x,0,3.6)
    ring(m,ann,af);flatroof(m,ann,3.75,4.06,lod,MEMB2)
    unit(m,-30,-14,3.2,4.0,3.75,1.2,lod);unit(m,-19,14,2.4,2.6,3.75,.9,lod,METAL2)
    # screened refrigeration yard on the annex roof
    for x0,x1,y0,y1 in ((-33,-21,1.0,1.2),(-33,-21,11.0,11.2),(-33,-32.8,1.2,11.0),(-21.2,-21,1.2,11.0)):
        m.box(x0,x1,y0,y1,3.75,5.6,'metal_panel',METAL2,'d')
    for u in (-30,-24):unit(m,u,6,3.6,6.0,3.75,2.1,lod)
    if not lod:
        for v in (4,8):m.tube((-21,v,4.5),(W-.1,v,4.5),.18,n=8,slot='metal',color=ALUD)
    # rounded north lobby
    R=[uv(p) for p in b['ring']]
    N=[(29.9,24.3),*[R[i] for i in range(21,33)]]
    def nf(i,f,L):
        if i==len(N)-1:return
        if L<2:wall(f,L,Z0,5.9,BRICK,lod);return
        glass=i not in (0,)
        wall(f,L,Z0,.6,BRICK,lod)
        wall(f,L,.6,5.9,STONE,lod,[O(.22,L-.22,.62,4.7,.3,max(2,round(L/1.4)),(2.8,),GLASS2)] if glass else (),'stone')
        if not lod:bx(f,0,L,0,.6,4.95,5.2,ALU,'metal','blr')
        if i==len(N)//2-1:door(f,L/2,0,lod,2,-.24 if not lod else .06);bx(f,0,L,0,1.6,3.3,3.55,ALU,'metal')
    ring(m,N,nf);flatroof(m,N,5.5,5.9,lod)
    unit(m,6,32,5,3.5,5.5,1.2,lod)

# ------------------------------------------------------------------ Recreation Center
def rec(b,lod,m):
    R=[uv(p) for p in b['ring']]
    idx=(1,3,4,5,6,7,8,9,10,11,12,14,15,16,17,18,19,20,21,22,0)
    P=[R[i] for i in idx]
    H,TOP,Z0=17.6,18.48,-1.2
    def parts(f,L):
        if not lod:bx(f,0,L,0,.1,TOP-.42,TOP-.12,ALU,'metal','blr')
    def shades(f,a,c,z,d,lod,posts=True):
        """Aluminium sunshade: blades over a window head."""
        if lod:bx(f,a,c,0,d,z,z+.14,ALU,'metal');return
        for k in range(4):bx(f,a,c,.12+k*d/4,.12+k*d/4+d/9,z,z+.07,ALU,'metal','')
        n=max(1,round((c-a)/2.6))
        for i in range(n+1):
            x=a+(c-a)*i/n;bx(f,x-.035,x+.035,0,d+.12,z-.12,z,ALUD,'metal','b')
    def tie(f,x,foot=None):
        """End of a roof truss shown outside: three tube stubs and the tension rod down to a footing."""
        z0=Z0 if foot is None else foot
        if lod:bx(f,x-.2,x+.2,.8,1.2,max(z0,0),TOP-.6,ALU,'metal');return
        a=(x,-1.0,TOP-2.0)
        T=((x-2.1,-.2,TOP-.75),(x+2.1,-.2,TOP-.75),(x,-.2,TOP-4.4))           # the triangular truss end
        for i in range(3):
            f.tube(T[i],T[(i+1)%3],.19,n=8,slot='metal',color=ALU,caps=False);f.tube(T[i],a,.14,n=6,slot='metal',color=ALU,caps=False)
        f.tube(a,(x,-1.0,.35 if foot is None else foot),.2,n=10,slot='metal',color=ALU,caps=False)
        for z in (5.3,10.9):f.tube((x,0,z),(x,-1.0,z),.08,n=5,slot='metal',color=ALUD,caps=False)
        if foot is None:bx(f,x-.5,x+.5,.5,1.5,Z0,.45,CONC,skip='bd')
        else:bx(f,x-.3,x+.3,.7,1.3,foot,foot+.25,ALUD,'metal')
    def curved(f,L,k):
        n=max(1,round(L/1.7))
        if L<1.8:wall(f,L,Z0,TOP,ALU,lod,(),'metal_panel');return
        col=GLASS if k%2 else GLASS2
        ops=[O(.1,L-.1,.6,5.0,.35,n,(3.0,),col),O(.1,L-.1,5.8,10.5,.35,n,(6.7,9.6),col),O(.1,L-.1,11.3,16.9,.35,n,(12.2,15.9),col)]
        wall(f,L,Z0,TOP,ALU,lod,ops,'metal_panel',ALU)
        if not lod:
            for z0,z1 in ((6.75,7.5),(12.25,12.95)):                # frit bands on the southern glass
                for j in range(3):q(f,.1,L-.1,z0+j*.26,z0+j*.26+.12,-.34,FROST,'glass')
        for z in (4.55,9.75,15.9):shades(f,0,L,z,1.25,lod)
        bx(f,-.05,L+.05,0,1.5,TOP-.45,TOP-.15,MEMB,'metal','b')     # thin projecting roof blade
    def west(f,L):
        w=L/7;ops=[]
        for i in range(1,6):
            a,c=i*w+.3,(i+1)*w-.3
            ops+=[O(a,c,.15,4.3,.7,3,(2.6,),GLASS2),O(a,c,5.9,10.3,.35,3,(7.0,)),O(a,c,11.3,16.3,.35,3,(12.4,15.2))]
        for i in (0,6):
            ops+=[O(i*w+1.3,i*w+w-1.3,z,z+2.6,.55,2,(z+1.9,)) for z in (1.4,6.6,12.4)]
        wall(f,L,Z0,TOP,BRICK,lod,ops)
        parts(f,L)
        if not lod:plinth(f,0,w-.3,lod);plinth(f,6*w+.3,L,lod);lamp(f,w-.6,2.4);lamp(f,6*w+.6,2.4)
        for i in range(1,7):
            x=i*w;bx(f,x-.3,x+.3,0,.3,Z0,16.9,BRICK2,'brick','bd')
        for z in (10.5,16.45):shades(f,w+.3,6*w-.3,z,1.1,lod)
        bx(f,w,6*w,0,3.2,4.55,5.0,ALU,'metal','b')                  # entrance canopy
        if not lod:
            for i in (1,2,3,4,5,6):
                f.tube((i*w,-2.9,-.2),(i*w,-2.9,4.55),.12,n=8,slot='metal',color=ALU,caps=False)
                bx(f,i*w-.18,i*w+.18,2.75,3.05,-1.2,.16,CONC,skip='bd')
            for i in (1,2,3,4,5):bx(f,i*w+w/2-.12,i*w+w/2+.12,1.4,1.64,4.5,4.55,'#e5e0cc','metal','u')
        for i in (2,3,4):door(f,(i+.5)*w,.15,lod,3 if i==3 else 2,-.66)
        bx(f,w,6*w,-.7,3.4,-1.2,.11,CONC,skip='bd')
        if not lod:
            bx(f,w+.5,6*w-.5,3.4,3.75,-1.2,-.03,STONE,skip='bd')
            for i in (1,6):bx(f,i*w-.5,i*w+.5,0,.12,.55,.8,STONE)
    def east(f,L):
        n=9;w=L/n;ops=[]
        for i in range(n):
            a=i*w
            if 2<=i<=6:
                ops+=[O(a+.35,a+w-.35,.6,4.4,.35,4,(3.0,)),O(a+.35,a+w-.35,6.0,16.4,.4,4,(8.2,10.4,12.0,14.6),GLASS2)]
            else:
                ops+=[O(a+w/2-1.5,a+w/2+1.5,z,z+2.8,.55,3,(z+2.1,)) for z in (1.3,6.8,12.4)]
        wall(f,L,Z0,TOP,BRICK,lod,ops);parts(f,L)
        plinth(f,0,L,lod,[(1.2,.65)],z=.55,d=.1)
        for i in range(2,8):
            x=i*w;bx(f,x-.3,x+.3,0,.35,Z0,16.9,BRICK2,'brick','bd')
        for z in (10.35,16.5):shades(f,2*w+.3,7*w-.3,z,1.0,lod)
        if not lod:
            for a,c in ((0,2*w-.3),(7*w+.3,L)):
                for z in (5.4,11.0):bx(f,a,c,0,.09,z,z+.3,STONE,skip='blr')
            door(f,1.2,0,lod,1);bx(f,.3,2.1,0,.9,2.45,2.6,ALU,'metal')
            for x in (.45,L-.45):pipes(f,x,0,17.4)
    def north(f,L):
        ops=[O(4+i*6.4,7.2+i*6.4,13.0,16.2,.3,3,(14.6,),FROST) for i in range(int((L-6)//6.4))]
        ops+=[O(4+i*6.4,6.4+i*6.4,7.2,8.8,.3,2) for i in range(int((L-6)//6.4))]
        wall(f,L,Z0,TOP,BRICK,lod,ops);parts(f,L)
        for x in (6.0,11.6):
            q(f,x-2,x+2,.1,4.4,.03,ALUD,'metal_panel')
            if not lod:
                for k in range(12):q(f,x-1.9,x+1.9,.4+k*.31,.45+k*.31,.042,DARK,'metal')
                for s in (-2.3,2.3):f.tube((x+s,-.8,-.3),(x+s,-.8,1.1),.13,n=8,slot='metal',color='#c9a227')
            bx(f,x-2.4,x+2.4,0,1.0,4.6,4.8,METAL2,'metal')
        for i in range(int((L-6)//6.4)+1):
            x=min(2.4+i*6.4,L-.5)
            bx(f,x-.4,x+.4,0,.36,5.7,17.2,BRICK2,'brick','bd');bx(f,x-.5,x+.5,0,.44,5.55,5.75,STONE,skip='b')
        if not lod:
            for o in ops:bx(f,o[0]-.15,o[1]+.15,0,.12,o[3],o[3]+.3,BRICKD,'brick','b')
            bx(f,0,L,0,.33,17.2,17.55,STONE,skip='blr')
        louvre(f,17,23,.8,4.4,lod);louvre(f,25,28,.8,3.0,lod);door(f,31,0,lod,2);door(f,L-4,0,lod,1)
        if not lod:
            bx(f,0,L,0,.09,5.4,5.7,STONE,skip='blr');bx(f,0,L,0,.09,11.0,11.3,STONE,skip='blr')
            for x in (.6,15.0,29.2,L-.6):pipes(f,x,0,17.2)
            plinth(f,0,L,lod,[(6,2.3),(11.6,2.3),(31,1.2),(L-4,.65)],z=.6,d=.1)
            for k in range(4):bx(f,34.5+k*.9,35.2+k*.9,0,.3,.7,1.8,ALUD,'metal')
    def other(f,L,a):
        if L<2.6:
            wall(f,L,Z0,TOP,BRICK2,lod);parts(f,L)
            if not lod:plinth(f,0,L,lod);bx(f,0,L,0,.3,17.2,17.55,STONE,skip='blr')
            return
        n=max(1,int(L//5.2));w=L/n;ops=[]
        if L<6:ops=[O(L/2-.8,L/2+.8,1.3,16.3,.55,2,(3.9,5.7,7.6,9.5,11.4,13.3,15.1),GLASS2)]
        else:
            for i in range(n):
                c=(i+.5)*w;h=min(1.6,w/2-.9)
                ops+=[O(c-h,c+h,z0,z1,.55,3,(t,),GLASS if i%2 else GLASS2) for z0,z1,t in ((1.3,4.4,3.5),(6.3,9.9,9.0),(11.9,16.2,15.1))]
        wall(f,L,Z0,TOP,BRICK,lod,ops);parts(f,L)
        if not lod:
            plinth(f,0,L,lod);bx(f,0,L,0,.3,17.2,17.55,STONE,skip='blr')
            for z in (5.4,11.0):bx(f,0,L,0,.09,z,z+.3,STONE,skip='blr') if L>=6 else None
            if L>=6:
                for i in range(n+1):
                    x=min(max(i*w,.3),L-.3);bx(f,x-.28,x+.28,0,.22,.95,17.2,BRICK2,'brick','bd')
                for o in ops:bx(f,o[0]-.12,o[1]+.12,0,.11,o[3],o[3]+.3,BRICKD,'brick','b')
    def edge(i,f,L):
        a=idx[i]
        if a in (1,3,4,5,6,7,8):curved(f,L,i)
        elif a==9:curved(f,L,1)
        elif a==11:
            east(f,L)
            for x in (L*.18,L*.5,L*.82):tie(f,x)
        elif a==14:north(f,L)
        elif a==21:
            west(f,L)
            tie(f,L/7);tie(f,L/2,5.0);tie(f,L*6/7)
        else:other(f,L,a)
    ring(m,P,edge)
    flatroof(m,P,H,TOP,lod,MEMB,ALU,CONC)
    # solar array: tilted rows facing south
    for u0,u1 in ((-22,-5),(-2,17)):
        v=-27.0
        while v<19:
            m.poly([(u0,v,H+.35),(u1,v,H+.35),(u1,v+1.5,H+.95),(u0,v+1.5,H+.95)],'glass',PV)
            if not lod:
                m.poly([(u1,v+1.5,H+.95),(u1,v+1.5,H),(u0,v+1.5,H),(u0,v+1.5,H+.95)],'metal',ALUD)
                m.poly([(u0,v,H),(u1,v,H),(u1,v,H+.35),(u0,v,H+.35)],'metal',ALU)
                m.poly([(u0,v,H),(u0,v,H+.35),(u0,v+1.5,H+.95),(u0,v+1.5,H)],'metal',ALUD)
                m.poly([(u1,v,H+.35),(u1,v,H),(u1,v+1.5,H),(u1,v+1.5,H+.95)],'metal',ALUD)
            v+=3.0 if not lod else 6.0
    # plant yard at the north end behind a screen
    for u,v,w,d in ((-20,30,7,5),(-9,31,5,5),(2,30,6,4),(11,31,5,4),(21,26,3,5),(21,6,3,6),(21,-12,3,4)):
        unit(m,u,v,w,d,H,1.6,lod)
    m.box(-25,-23,22,38,H,19.4,'metal_panel',METAL2,'d')
    m.box(-21,14,36.5,36.8,H,19.3,'metal_panel',METAL2,'d')
    if not lod:
        for u in (-15,-3,7):m.tube((u,27,H+.6),(u,23,H+.6),.35,n=8,slot='metal',color=ALUD)

# ------------------------------------------------------------------
def build(b,lod,m,pieces):
    f=Mesh()
    {'toa-10741':mullins,'toa-10768':rink,'toa-10715':rec}[b['id']](b,lod,f)
    m.add(f,yaw=A)
