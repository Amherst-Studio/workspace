"""Gorman House, UMass Amherst, toa-10659: an L of red brick with a flat roof on the east hill (Central Area).

MEASURED (2015 public laser scan): roof deck 14.2 m; parapet 15.1 over the entrance part, the courtyard sides, both ends and the
 south-east corner, 14.4 on the rest of the east side and most of the south side; the canopy top at 6.4; three roof units; the ground
 around it, from -1.3 m at the south-west end to 3.4 m at the front door (heights in the model are those of the scan).
MEASURED (record): the outline, the entrance part standing 1.1 m out, the 9.2 x 2.45 m canopy, the steps at the south-east corner.
FOUND (umass.edu/living, Central Area page, one photograph of the east front, looked at): red brick; four floors of dark-framed
 windows in pairs, each sash with a meeting rail and a bar in the upper half; stone sills, and continuous stone bands on the set-back
 part; over the door a stone frame with seven upright fins, three floors of six single windows and ornamental metal grilles
 between the floors; a flat canopy with a dark roof edge and "GORMAN HOUSE" on it, two red posts; stone piers with tall grille panels, a
 brown door with a window and side lights; black iron hand rails,
 a blue light, a yellow box, a red alarm and two wire anchors beside the door.
INFERRED: front = east; storeys of 2.75 m; the same windows on all other sides and a fifth floor where the slope
 falls; window spacing; heights of the parts of the entrance.
MADE UP: the doors on the courtyard, north, south and west-end walls, their lamps and steps, the bicycle rack, the wall vents, the shape of
 the roof units.
SEAT: the model keeps the heights of the scan; the ground file (raised 2.16) reads 2.3 m lower, so the seat is -0.14.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import face,q,bx,shade,uv,turned,bays
from letters import sign

NAME='cloud_umass_halls_gorman';IDS=['toa-10659'];A=3.6;SEAT={'toa-10659':-.14}
BRICK='#a77a6a';BRICK_N='#a07465';BRICK_B='#ac7f6e';STONE='#cdcabd';STONE2='#bdbaae';FRAME='#35302d';DARK='#2a2726';IRON='#232426'
BLIND=('#7f8d91','#76848a','#879296');GL=('#2a353b','#313d44','#252f35');COPE='#3b3f42';MEMB='#77756f';CONC='#a5a197';RED='#6e2229'
WHITE='#dcd9ce';DOOR='#453830';BACK='#77766c';CONC2='#8f8b82'
DECK=14.2;HI=15.12;LO=14.38
SILL=[3.85+2.75*k for k in range(-1,4)];WH=1.5             # sills from the basement (only on the slope) to the top floor

def interp(x,pts):
    if x<=pts[0][0]:return pts[0][1]
    for (a,u),(b,v) in zip(pts,pts[1:]):
        if x<=b:return u+(v-u)*(x-a)/(b-a)
    return pts[-1][1]

def ground(u,v):
    """Scanned ground just outside the wall, building frame."""
    if u>=10.6 and v>-27.3:
        if v>=6.3:return interp(v,[(6.3,3.35),(10,3.1),(17,2.3),(25,1.4),(32,.65),(37,.25),(46,.35)])
        if v>-11.5:return 3.35
        return interp(v,[(-27.5,2.5),(-18,2.95),(-11.5,3.25)])
    if v<-27:return interp(u,[(-31,-1.3),(-27,-.85),(-19,-.5),(-12,-.2),(-4,.3),(2.3,.7),(2.45,1.55),(10.7,2.4)])
    if u<-23.5:return -1.2
    if v<-15:return interp(u,[(-24,-.6),(-8,.05),(-4,.3),(.4,.35)])
    return .38

# ------------------------------------------------------------ openings
def pair(f,x,z0,w,h,k,lod,d=.17,wallcol=BRICK,sill=True,rev=True):
    """Two dark-framed sashes side by side (one if narrow), each with a meeting rail and a bar in the upper half."""
    a,c,z1=x-w/2,x+w/2,z0+h;zm=z0+h*.5
    if lod:q(f,a,c,z0,z1,.03,'#465057','glass');return
    for p,col in (([(a,d,z1),(c,d,z1),(c,0,z1),(a,0,z1)],shade(wallcol,.75)),([(a,0,z0),(c,0,z0),(c,d,z0),(a,d,z0)],shade(wallcol,.9)),
                  ([(a,d,z0),(a,d,z1),(a,0,z1),(a,0,z0)],shade(wallcol,.8)),([(c,0,z0),(c,0,z1),(c,d,z1),(c,d,z0)],shade(wallcol,.8))) if rev else ():
        f.poly(p,'brick' if wallcol.startswith('#a') else 'stone',col)
    q(f,a,c,z0,zm,-d,GL[k%3],'glass');q(f,a,c,zm,z1,-d,BLIND[(k*7)%3] if (k*5)%7<5 else GL[(k+1)%3],'glass')
    e=-d+.02
    for p in ((a,a+.06,z0,z1),(c-.06,c,z0,z1),(a+.06,c-.06,z1-.06,z1),(a+.06,c-.06,z0,z0+.07)):q(f,*p,e,FRAME,'paint')
    two=w>1.3
    if two:q(f,x-.06,x+.06,z0+.07,z1-.06,e+.006,FRAME,'paint')
    q(f,a+.06,c-.06,zm-.04,zm+.04,e+.012,FRAME,'paint')
    q(f,a+.06,c-.06,z0+h*.75-.018,z0+h*.75+.018,e+.018,FRAME,'paint')
    if sill:bx(f,a-.06,c+.06,0,.08,z0-.13,z0,STONE2,'stone','blr')

def wallface(f,L,z0,z1,color,holes,lod,gz,slot='brick'):
    """Brick face with real holes (x0,x1,z0,z1); its foot follows the ground."""
    if lod:holes=[];n=int(L/9)+1
    cuts={0,L,*[h[0] for h in holes],*[h[1] for h in holes]}
    if not lod:n=int(L/3)+1
    cuts.update(L*i/n for i in range(n));cuts=sorted(cuts)
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.002:continue
        z=max(z0,min(gz(a),gz(b))-.7);segs=[]
        for h in sorted((h for h in holes if h[0]<a+.001 and h[1]>b-.001),key=lambda h:h[2]):
            if h[2]>z+.002:segs.append((z,h[2]))
            z=max(z,h[3])
        if z1>z+.002:segs.append((z,z1))
        for s0,s1 in segs:q(f,a,b,s0,s1,0,color,slot)

# ------------------------------------------------------------ one wall
def wall(m,p0,p1,top,lod,cols=None,color=BRICK,band=False,rows=None,w=1.85,doors=(),holes=(),extra=None,pitch=2.75,margin=.25):
    """cols: window centres along the wall (None = even bays). doors: (x, half width, z0, z1) kept free of windows."""
    L=math.dist(p0,p1)
    def gz(x):
        t=min(1,max(0,x/L));u,v=p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t
        # step 0.4 m outwards so that a corner reads the ground of its own side
        return ground(u+(p1[1]-p0[1])/L*.4,v-(p1[0]-p0[0])/L*.4)
    if cols is None:
        n=max(1,round((L-2*margin)/pitch));cols=bays(L,n,margin)
    def fn(f,L):
        ops=[]
        for i,x in enumerate(cols):
            ww=min(w,2*min(x,L-x)-.3)
            if ww<.6:continue
            for k,s in enumerate(SILL):
                if rows is not None and k not in rows:continue
                if s<max(gz(x-ww/2),gz(x),gz(x+ww/2))+.3 or s+WH>top-.7:continue
                if any(abs(x-d[0])<ww/2+d[1]+.15 and s<d[3]+.3 and s+WH>d[2]-.2 for d in doors):continue
                ops.append((x,s,ww,i*5+k*3))
        H=[(x-ww/2,x+ww/2,s,s+WH) for x,s,ww,_ in ops]+list(holes)
        wallface(f,L,-2.4,top,color,H,lod,gz)
        for x,s,ww,k in ops:pair(f,x,s,ww,WH,k,lod,wallcol=color,sill=not band or s not in (SILL[1],SILL[4]))
        if band:
            for s in (SILL[1],SILL[4]):
                if lod:q(f,0,L,s-.17,s,.02,STONE2,'stone');continue
                t=0
                runs=[(x-ww/2,x+ww/2) for x,sv,ww,_ in ops if sv==s]
                for a,b in sorted(runs)+[(L,L)]:
                    if a-t>.01 and s-.17>gz((t+a)/2):bx(f,t,a,0,.05,s-.17,s,STONE2,'stone','blr')
                    if b>a and s-.17>gz((a+b)/2):bx(f,a,b,0,.08,s-.17,s,STONE2,'stone','blr')
                    t=b
        # dark metal coping on the parapet, and its inner face above the roof
        bx(f,0,L,-.02,.06,top,top+.1,COPE,'metal','bd' if not lod else 'bdlr')
        if not lod:
            q_=[(0,.3,DECK),(L,.3,DECK),(L,.3,top),(0,.3,top)];f.poly(q_[::-1],'brick',shade(color,.9))
            f.poly([(0,0,top),(L,0,top),(L,.3,top),(0,.3,top)],'metal',COPE)
            n=max(1,int(L/2.5))
            for i in range(n):                                # concrete plinth strip at the foot
                a,b=L*i/n,L*(i+1)/n;za,zb=gz(a),gz(b)
                if any(a<d[0]+d[1] and b>d[0]-d[1] and d[2]<za+1.2 for d in doors) or any(a<h[1] and b>h[0] and h[2]<za+.6 for h in holes):continue
                f.poly([(a,-.02,za-.6),(b,-.02,zb-.6),(b,-.02,zb+.22),(a,-.02,za+.22)],'concrete',CONC2)
        if extra:extra(f,L,gz)
    face(m,p0,p1,fn)

def rail(f,pts,h=.95,post=1.0):
    """Black iron rail along a path of (x, d, z) points, with thin uprights."""
    for (x0,d0,z0),(x1,d1,z1) in zip(pts,pts[1:]):
        L=math.hypot(x1-x0,d1-d0);n=max(1,round(L/post*5))
        for zz,r in ((h,.035),(.12,.022)):f.tube((x0,-d0,z0+zz),(x1,-d1,z1+zz),r,n=4,slot='metal',color=IRON,caps=True)
        for i in range(n+1):
            t=i/n;x,d,z=x0+(x1-x0)*t,d0+(d1-d0)*t,z0+(z1-z0)*t
            r=.035 if i in (0,n) else .012;bx(f,x-r,x+r,d-r,d+r,z-.05,z+h,IRON,'metal','du')

def lamp(f,x,z):
    bx(f,x-.03,x+.03,0,.14,z+.14,z+.18,IRON,'metal','b');bx(f,x-.1,x+.1,.08,.26,z-.12,z+.12,'#e2d8b0','lit_glass','')
    bx(f,x-.13,x+.13,.06,.29,z+.12,z+.2,IRON,'metal','')

def backdoor(f,x,z,w,gz,lod):
    """A steel door with a small canopy and a step (invented). Opening is cut by the caller."""
    d=.22;a,b=x-w/2,x+w/2
    if lod:q(f,a,b,z,z+2.1,.03,'#4e5254','metal');return
    for p in ([(a,d,z+2.45),(b,d,z+2.45),(b,0,z+2.45),(a,0,z+2.45)],[(a,d,z),(a,d,z+2.45),(a,0,z+2.45),(a,0,z)],
              [(b,0,z),(b,0,z+2.45),(b,d,z+2.45),(b,d,z)],[(a,0,z),(b,0,z),(b,d,z),(a,d,z)]):f.poly(p,'concrete',CONC2)
    n=2 if w>1.4 else 1
    for i in range(n):
        s,t=a+w*i/n+.02,a+w*(i+1)/n-.02
        q(f,s,t,z+.01,z+2.11,-d+.02,'#4e5254','metal');q(f,(s+t)/2-.14,(s+t)/2+.14,z+1.35,z+1.9,-d+.03,GL[0],'glass')
        h=t-.14 if i==0 else s+.1;bx(f,h,h+.04,-d+.02,-d+.09,z+.95,z+1.15,'#a9a9a2','metal','b')
    q(f,a,b,z+2.11,z+2.45,-d+.02,DOOR,'paint')
    bx(f,a-.25,b+.25,0,.85,z+2.55,z+2.7,STONE2,'concrete','b');lamp(f,b+.32,z+1.85)
    g=min(gz(a),gz(b));top=z-.01
    bx(f,a-.2,b+.2,0,1.1,min(g,top)-.5,top,CONC,'concrete','bd')
    k=int((top-g)/.18)
    for i in range(min(k,9)):bx(f,a-.2,b+.2,1.1+.3*i,1.4+.3*i,g-.4,top-(top-g)*(i+1)/(k+1),CONC,'concrete','bd')
    if k>2:
        for e in (a-.14,b+.14):rail(f,[(e,.5,top),(e,1.1+.3*min(k,9),max(g,top-(top-g)*min(k,9)/(k+1)))])

# ------------------------------------------------------------ entrance
def grille(f,a,c,z0,z1,d,lod):
    """Ornamental metal screen: a dull pane with rows of pointed rings, in a dark frame."""
    q(f,a,c,z0,z1,d,BACK,'glass')
    if lod:return
    e=d+.02
    for p in ((a,a+.05,z0,z1),(c-.05,c,z0,z1),(a+.05,c-.05,z1-.05,z1),(a+.05,c-.05,z0,z0+.05)):q(f,*p,e+.012,DARK,'metal')
    nx=max(2,round((c-a-.1)/.21));nz=max(2,round((z1-z0-.1)/.27));w=(c-a-.1)/nx;h=(z1-z0-.1)/nz
    for i in range(nx):
        for j in range(nz):
            x,z=a+.05+w*(i+.5),z0+.05+h*(j+.5)
            O=[(x,z+h/2),(x-w/2,z+h*.12),(x-w/2,z-h*.12),(x,z-h/2),(x+w/2,z-h*.12),(x+w/2,z+h*.12)]
            I=[(x+(px-x)*.66,z+(pz-z)*.74) for px,pz in O]
            for k in range(6):
                n=(k+1)%6;f.poly([(I[k][0],-e,I[k][1]),(O[k][0],-e,O[k][1]),(O[n][0],-e,O[n][1]),(I[n][0],-e,I[n][1])],'metal',DARK)

CV=-2.8;BW=3.7                                             # middle of the door (along v), half width of the stone frame
def frontwall(m,lod):
    v0,v1=-11.5,6.33;p0,p1=(12.7,v0),(12.7,v1);X=CV-v0;Z0,Z1=6.4,14.0
    def extra(f,L,gz):
        a,c=X-BW,X+BW
        # ---- the tall stone frame with its fins
        fw=.24;step=(2*BW-fw)/6
        for i in range(7):
            x=a+fw/2+i*step;bx(f,x-fw/2,x+fw/2,-.14,.2,Z0,Z1-.25,STONE,'stone','bd')
        bx(f,a-.08,c+.08,-.14,.22,Z1-.25,Z1,STONE,'stone','b')
        for i in range(6):
            s,t=a+fw+i*step,a+(i+1)*step;x=(s+t)/2
            for k,(z0,z1) in enumerate(((6.5,8.1),(9.35,10.9),(12.1,13.65))):
                pair(f,x,z0+.02,t-s,z1-z0-.04,i*3+k,lod,d=.12,wallcol=STONE2,sill=False,rev=False)
                if not lod:bx(f,s,t,-.14,.05,z0-.1,z0+.02,STONE,'stone','blr')
                if k:grille(f,s,t,z0-1.19,z0-.1,-.1,lod)
            q(f,s,t,13.65,Z1-.25,-.1,STONE2,'stone');q(f,s,t,Z0,6.4+.01 if lod else 6.42,-.1,STONE2,'stone')
        # ---- under the canopy: piers, grille windows and the door
        g=3.37;H=5.9;d=.22
        sl=[(-3.25,.85),(-1.92,.95),(0,2.1),(1.92,.95),(3.25,.85)]
        t=X-4.05
        for x,w in [(X+o,w) for o,w in sl]+[(X+4.05,0)]:
            e=x-w/2
            if e-t>.01:bx(f,t,e,-d,.05,g-.3,H,STONE,'stone','bdu')
            t=x+w/2
        for o,w in sl:
            x=X+o;s,t=x-w/2,x+w/2
            if o:
                q(f,s,t,g-.3,g+.14,-.1,STONE2,'stone');grille(f,s,t,g+.14,H-.05,-d+.04,lod);q(f,s,t,H-.05,H,-d+.04,STONE2,'stone')
                continue
            q(f,s,t,g,H,-d,DARK,'metal')
            if lod:q(f,x-.5,x+.5,g,g+2.1,-d+.03,DOOR,'wood');continue
            grille(f,s+.02,t-.02,g+2.17,H-.03,-d+.02,lod)
            for e in (-1,1):
                grille(f,*sorted((x+e*.82,x+e*1.03)),g+.05,g+2.12,-d+.02,lod)
                i,j=sorted((x+e*.52,x+e*.78));q(f,i,j,g+.25,g+2.05,-d+.03,GL[1],'glass')
                for zz in (g+.85,g+1.45):q(f,i,j,zz-.025,zz+.025,-d+.05,DARK,'metal')
                bx(f,x+e*.495-.025,x+e*.495+.025,-d,-d+.08,g,g+2.14,'#8b8d8a' if e>0 else DARK,'metal','bd')
            q(f,x-.47,x+.47,g+.01,g+2.11,-d+.04,DOOR,'wood');q(f,x-.3,x+.3,g+1.05,g+1.9,-d+.05,'#4a5a60','glass')
            q(f,x-.34,x+.34,g+1.0,g+1.05,-d+.06,DARK,'metal');q(f,x-.34,x+.34,g+1.9,g+1.95,-d+.06,DARK,'metal')
            bx(f,x+.33,x+.39,-d+.04,-d+.07,g+.9,g+1.2,'#a8915a','metal','b');bx(f,x+.3,x+.34,-d+.07,-d+.12,g+.98,g+1.1,'#a8915a','metal','b')
            bx(f,x-.45,x+.45,-d+.04,-d+.07,g+2.0,g+2.06,'#5a5c5e','metal','b')
            bx(f,x-.6,x+.6,-d,.1,g-.2,g+.015,CONC,'concrete','bd')
        # ---- canopy, posts, lettering
        ca,cc=X-4.6,X+4.6
        bx(f,ca,cc,0,2.45,5.9,6.24,WHITE,'paint','b');bx(f,ca-.04,cc+.04,0,2.49,6.24,6.4,COPE,'metal','b')
        for e in (-2.5,2.45):
            x=X+e
            bx(f,x-.2,x+.2,0,2.3,5.66,5.9,WHITE,'paint','bu')
            f.tube((x,-2.0,3.35),(x,-2.0,5.66),.17,n=10,slot='metal',color=RED,caps=False)
            f.tube((x,-2.0,3.35),(x,-2.0,3.45),.2,n=10,slot='metal',color=DARK)
        sign(f,'GORMAN HOUSE',X,-2.45,5.97,.21,color='#4a4d4f',depth=.02,style='serif',slot='metal',lod=lod)
        # ---- the paved forecourt and rails
        bx(f,X-4.6,X+4.6,0,2.45,2.8,3.37,CONC,'concrete','bd')
        if lod:return
        for x in (X-1.3,X+1.3):bx(f,x-.1,x+.1,1.0,1.2,5.84,5.9,'#e8e0bc','lit_glass','u')
        for e in (-1.3,1.55):rail(f,[(X+e,2.6,3.35),(X+e,4.6,3.35)])
        rail(f,[(X-4.75,.35,3.35),(X-4.75,4.7,3.3)])
        bx(f,X-4.42,X-4.2,0,.08,4.3,4.6,'#c3a63c','metal','b');bx(f,X-4.4,X-4.24,0,.1,5.2,5.45,'#2f5fae','lit_glass','b')
        bx(f,X+4.55,X+4.75,0,.1,5.15,5.4,'#9a3029','metal','b')
        for z in (12.9,10.2):
            bx(f,X+BW+.55,X+BW+.67,0,.09,z,z+.14,DARK,'metal','b');f.tube((X+BW+.61,-.09,z+.07),(X+BW+.9,-.03,z-.6),.012,n=3,slot='metal',color=DARK,caps=False)
    wall(m,p0,p1,HI,lod,cols=[CV-8.9-v0+2.8,CV+6.0-v0],w=1.85,doors=[(X,4.7,2.0,6.4),(X,BW+.05,6.4,14.0)],
         holes=[(X-4.05,X+4.05,3.07,5.9),(X-BW,X+BW,Z0,Z1)],extra=extra)

def draw(m,b,lod,pieces):
    frontwall(m,lod)
    R=lambda *a,**k:wall(m,*a,lod=lod,**k)
    # ---- east side, set back (stone bands), and the south-east corner
    R((11.57,6.33),(11.58,42.39),LO,band=True)
    R((12.7,6.33),(11.57,6.33),HI,cols=[])
    R((11.57,42.39),(10.52,42.38),LO,cols=[])
    R((10.52,42.38),(10.52,46.05),HI,w=1.3)
    R((11.49,-24.74),(11.49,-11.5),LO,band=True)
    R((11.49,-11.5),(12.7,-11.5),HI,cols=[])
    R((10.65,-24.74),(11.49,-24.74),HI,cols=[])
    R((10.65,-27.47),(10.65,-24.74),HI,w=1.0)

    # ---- north end of the long bar, with a service door (invented)
    def northdoor(f,L,gz):backdoor(f,5.1,.4,1.1,gz,lod)
    R((10.52,46.05),(.36,46.06),HI,doors=[(5.1,.75,.0,3.1)],holes=[(4.55,5.65,.4,2.85)],extra=northdoor,cols=[1.6,5.1,8.6],color=BRICK_N)
    R((.36,46.06),(.35,39.86),HI,color=BRICK_N)
    R((.35,39.86),(-.61,39.86),HI,cols=[],color=BRICK_N)
    # ---- courtyard (west) side of the long bar
    L=39.86-2.24;xd=39.86-12.0
    def west(f,L_,gz):
        backdoor(f,xd,.55,1.9,gz,lod)
        if lod:return
        for x in (6.0,15.0,24.0,33.0):
            bx(f,x-.3,x+.3,0,.07,gz(x)+.45,gz(x)+.85,'#6c706e','metal','b')
        for i in range(6):                                    # bicycle rack
            x=xd+2.0+i*.55;z=gz(x)
            f.tube((x,-.9,z-.05),(x,-.9,z+.8),.025,n=4,slot='metal',color='#6c706e',caps=False)
            f.tube((x,-1.5,z-.05),(x,-1.5,z+.8),.025,n=4,slot='metal',color='#6c706e',caps=False)
            f.tube((x,-.9,z+.8),(x,-1.5,z+.8),.025,n=4,slot='metal',color='#6c706e',caps=False)
    R((-.61,39.86),(-.62,2.24),HI,doors=[(xd,1.3,.2,3.3)],holes=[(xd-.95,xd+.95,.55,3.0)],extra=west,color=BRICK_B)
    R((-.62,2.24),(.37,2.24),HI,cols=[],color=BRICK_B)
    R((.37,2.24),(.37,-16.38),HI,color=BRICK_B)
    # ---- courtyard side of the south wing
    xn=14.0
    def court(f,L_,gz):backdoor(f,xn,.15,1.9,gz,lod)
    R((.37,-16.38),(-24.23,-16.36),HI,doors=[(xn,1.3,-.3,2.9)],holes=[(xn-.95,xn+.95,.15,2.6)],extra=court,color=BRICK_N)
    R((-24.23,-16.36),(-24.23,-17.28),HI,cols=[],color=BRICK_N)
    R((-24.23,-17.28),(-30.53,-17.28),HI,color=BRICK_N)
    # ---- west end of the wing
    def westend(f,L_,gz):backdoor(f,5.15,-.75,1.1,gz,lod)
    R((-30.53,-17.28),(-30.53,-27.59),HI,doors=[(5.15,.8,-1.3,2.0)],holes=[(4.6,5.7,-.75,1.7)],extra=westend,cols=[2.0,5.15,8.3],color=BRICK_B)
    R((-30.53,-27.59),(-27.19,-27.59),HI,color=BRICK_B)
    R((-27.19,-27.59),(-27.19,-28.45),HI,cols=[],color=BRICK_B)
    # ---- south side
    R((-27.19,-28.45),(2.4,-28.46),LO,band=True)
    R((2.4,-28.46),(2.39,-27.46),HI,cols=[])
    xs=8.6-2.39
    def south(f,L_,gz):backdoor(f,xs,3.0,1.1,gz,lod)
    R((2.39,-27.46),(10.65,-27.47),HI,doors=[(xs,.85,2.6,5.6)],holes=[(xs-.55,xs+.55,3.0,5.45)],extra=south,cols=[1.5,4.1,6.7])
    # ---- roof
    O=[(10.52,42.38),(10.52,46.05),(.36,46.06),(.35,39.86),(-.61,39.86),(-.62,2.24),(.37,2.24),(.37,-16.38),(-24.23,-16.36),(-24.23,-17.28),
       (-30.53,-17.28),(-30.53,-27.59),(-27.19,-27.59),(-27.19,-28.45),(2.4,-28.46),(2.39,-27.46),(10.65,-27.47),(10.65,-24.74),(11.49,-24.74),
       (11.49,-11.5),(12.7,-11.5),(12.7,6.33),(11.57,6.33),(11.58,42.39)]
    m.poly([(u,v,DECK) for u,v in O],'roof_membrane',MEMB)
    for u,v,w,d,h in ((4.0,-10.0,2.0,2.6,1.35),(3.2,-20.0,.9,.9,1.5),(7.2,21.5,.9,.9,1.6)):
        m.box(u-w/2,u+w/2,v-d/2,v+d/2,DECK,DECK+h-.1,'metal_panel','#9a9c98','d')
        m.box(u-w/2-.08,u+w/2+.08,v-d/2-.08,v+d/2+.08,DECK+h-.1,DECK+h,'metal','#6f7372','')
    if lod:return
    for u,v in ((5,39),(5,30),(5,13),(5,3),(6,-3),(-4,-22),(-12,-22),(-21,-22),(8,-17)):
        m.tube((u,v,DECK),(u,v,DECK+.5),.11,n=6,slot='metal',color='#6f7372')
draw.angle=A
build=turned(draw)
