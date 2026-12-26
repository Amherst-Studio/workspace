"""Harold F. Johnson Library Center, Hampshire College (record toa-477).

MEASURED (record ring and 2015 scan): plan; main flat roof 15.4 m; low strips on the north side and the south-west 6.85 m;
 rooftop storey to 19.25 m with a sunken court and two boxes in it; sloped roof hatch; end towers 17.7 m; low east block 3.3 m;
 raised walkway leaving to the east, top 6.9 m, 2.7 m wide; ground about 1.4 m along the south side and -1 m along the north.
FOUND (photos, looked at only): red brick between wide bands of warm grey concrete; tall narrow windows, staggered floor to
 floor; ribbon window in the low south-west wing with a dark recessed strip under it; the south-east block carried on paired
 concrete columns with a collar, a tall dark glass wall behind them; entrance on the left under it, with a lettered concrete
 lintel between brick piers and a concrete balcony above; a sculpted concrete element left of the doors; a brick wall with a
 sloped dark metal roof and a name plate; a low concrete seat wall and bike racks in front. The college's library pages
 record a glassed-in walkway to the Robert Crown Center. Sources are in out/research/toa-477.md.
INFERRED: heights of floors and bands (photo proportions held to the scan heights); west tower like the east one; which
 window counts go with which face where a tree hides them.
MADE UP: every opening on the north and west sides and on the east side north of the tower, service doors, roof units, the
 exact colours.
LEFT OUT the raised walkway: a model may reach 6 m past its outline and the neighbour is about 17 m away, so it would end in the air.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *
from letters import sign

NAME='cloud_hampshire_college_library';IDS=['toa-477'];A=.84

BRK='#b05b50';BRK2='#a8564c';CON='#bfbaab';CON2='#b4afa0';CON3='#c6c1b3';DK='#2b2e30';WIN='#5a707d';CURT='#26343a'
ROOF='#77766f';MET='#4a4643';MULL='#43474a';BLIND='#a9aea6';DOORC='#3a3432';BAND_C='#8a5438';INK='#3a3835'

def win(x,z0,z1,w=.85,**k):
    return W(x,w,z0,z1,frame=DK,glass=WIN,sill=False,head=None,bars=(0,1),depth=.28,**k)

def draw(m,b,lod,pieces):
    nb=[0]
    def seg(p0,p1,z0,z1,ops=(),color=BRK,slot='brick'):
        """One wall from p0 to p1; outside is on the right."""
        def fn(f,L):wall(f,L,z0,z1,color,ops,lod,slot)
        face(m,p0,p1,fn)
    def band(p0,p1,z0,z1,out=.28,color=CON,ea=None,eb=None,back=.22,joints=True):
        """Concrete band or parapet along a wall, standing proud of it; ea/eb: how far it runs past each end."""
        nb[0]+=1;j=(nb[0]%7)*.0047                           # bands that cross or abut must not share a face
        out+=j;back+=j;z0-=j;z1+=j
        def fn(f,L,z0=z0,z1=z1):
            a=-(out if ea is None else ea or -.013);e=L+(out if eb is None else eb or -.013)
            bx(f,a,e,-back,out,z0,z1,color,'concrete','')
            if not lod and joints and z1-z0>.6:                     # panel joints of the precast band
                n=max(1,round(L/3.15))
                for i in range(1,n):q(f,L*i/n-.015,L*i/n+.015,z0+.02,z1-.02,out+.005,shade(color,.8),'concrete')
        face(m,p0,p1,fn)
    def deck(u0,u1,v0,v1,z,color=ROOF,slot='roof_membrane'):
        m.poly([(u0,v0,z),(u1,v0,z),(u1,v1,z),(u0,v1,z)],slot,color)
    def box(u0,u1,v0,v1,z0,z1,color,slot='concrete',skip='d'):m.box(u0,u1,v0,v1,z0,z1,slot,color,skip)

    def row(p0,p1,xs,z0,z1,w=.85):return [win(x,z0,z1,w) for x in xs]
    def upper(p0,p1,top_xs,mid_xs,ea=None,eb=None,low=6.83):
        """The two brick floors over the low roofs, their bands and the parapet."""
        seg(p0,p1,low,15.3,row(p0,p1,mid_xs,7.4,9.9)+row(p0,p1,top_xs,10.9,13.55))
        band(p0,p1,low-.02,7.35,.2,CON2,ea,eb,joints=False)
        band(p0,p1,9.95,10.85,.28,CON,ea,eb)
        band(p0,p1,13.6,15.5,.3,CON,ea,eb)
    def spread(L,n,a,e):return [a+(e-a)*i/(n-1) for i in range(n)] if n>1 else [(a+e)/2]

    # ---- south: west wing, upper floors set back ----------------------------------------------------------
    upper((-23.92,-10.6),(-4.49,-10.6),spread(19.43,6,1.6,17.0),spread(19.43,6,2.75,18.15))
    upper((-4.49,-9.5),(1.43,-9.5),[1.4,4.4],[1.4,4.4],ea=0,eb=0,low=0)
    seg((-4.49,-10.6),(-4.49,-9.5),6.83,15.3);band((-4.49,-10.6),(-4.49,-9.5),9.95,10.85,.28,CON,0,0);band((-4.49,-10.6),(-4.49,-9.5),13.6,15.5,.3,CON,0,0)

    # ---- low strips -----------------------------------------------------------------------------------------
    def lowface(p0,p1,ribbon=None,basedoors=(),basewins=(),ea=None,eb=None,zb=-1.6,win0=.6):
        L=math.dist(p0,p1);ops=[]
        if ribbon:
            a,e=ribbon;n=max(1,round((e-a)/1.55));w=(e-a)/n
            ops=[W(a+w*(i+.5),w-.1,4.1,5.5,frame=DK,glass=BLIND if i%5 else WIN,sill=False,head=None,bars=(0,0),depth=.2) for i in range(n)]
        seg(p0,p1,2.2,6.75,ops)
        base=[W(x,w,win0 if z is None else z,1.9 if z is not None and z<1.45 else 2.18,frame=DK,glass=CURT,sill=False,head=None,bars=(1,0),depth=.3) for x,w,z in basewins]
        base+=[W(x,w,z,z+2.15,door=True,frame=DK,leaf=DOORC,depth=.25) for x,w,z in basedoors]
        seg(p0,p1,zb,2.2,base,CON2,'concrete')
        band(p0,p1,2.25,2.65,.18,CON,ea,eb,joints=False)
        band(p0,p1,5.55,6.93,.22,CON,ea,eb)
    # south-west wing: recessed dark strip at the plaza, ribbon window above, solid brick at the entrance end
    lowface((-23.92,-15.78),(-4.49,-15.78),(.6,16.0),basewins=[(x,2.5,1.5) for x in spread(19.43,6,1.8,16.6)],eb=.22,zb=0)
    if not lod:
        face(m,(-23.92,-15.78),(-4.49,-15.78),lambda f,L:[bx(f,x-.22,x+.22,0,.1,.0,5.55,CON,'concrete','b') for x in (16.45,)])
    lowface((-4.49,-15.78),(-4.49,-9.5),basewins=[(3.2,2.0,1.5)],ea=0,eb=0,zb=0)
    lowface((-23.92,-10.6),(-23.92,-15.78),(1.0,4.2),ea=0,eb=0,zb=-.2)
    deck(-23.92,-4.49,-15.78,-10.6,6.79)
    # north strips (no photo)
    lowface((-4.47,16.77),(-23.9,16.77),(1.2,18.2),basewins=[(x,1.6,None) for x in (3.0,7.2,11.4)],basedoors=[(16.0,1.1,-1.2)])
    lowface((20.92,16.77),(1.14,16.77),(1.5,18.3),basewins=[(x,1.6,None) for x in (4.0,8.5,13.0)],basedoors=[(17.0,2.0,-.65)])
    lowface((-23.9,16.77),(-23.9,13.7),ea=0,eb=0);lowface((-4.47,13.7),(-4.47,16.77),ea=0,eb=0)
    lowface((1.14,16.77),(1.14,13.7),ea=0,eb=0);lowface((20.92,13.7),(20.92,16.77),ea=0,eb=0)
    lowface((1.14,15.17),(-4.47,15.17),(1.0,4.6),ea=0,eb=0)
    for u0,u1,v0,v1 in ((-23.9,-4.47,13.7,16.77),(1.14,20.92,13.7,16.77),(-4.47,1.14,13.7,15.17)):deck(u0,u1,v0,v1,6.79)

    # ---- north, west and east faces of the main block (openings invented except the south part of the east) ----
    upper((20.92,13.7),(-23.92,13.7),spread(44.84,13,2.2,42.6),spread(44.84,13,3.4,43.6))
    # west: main wall beside the tower, from the ground
    for p0,p1,xs in (((-23.92,13.7),(-23.92,8.55),[2.5]),((-23.92,-.2),(-23.92,-10.6),[2.2,5.3,8.4])):
        upper(p0,p1,xs,xs,0,0)
        lowface(p0,p1,(1.0,math.dist(p0,p1)-1.0),ea=0,eb=0)
    # east, north of the tower
    upper((20.92,8.51),(20.92,13.7),[2.6],[2.6],0,None);lowface((20.92,8.51),(20.92,13.7),ea=0,eb=0)
    # east face of the south-east block: two windows (seen), then solid to the tower
    seg((20.67,-18.57),(20.67,-6.11),10.0,15.3,[win(3.8,10.9,13.55),win(9.4,10.9,13.55,.4)])
    band((20.67,-18.57),(20.67,-6.11),10.0,10.85,.28,CON,eb=0);band((20.67,-18.57),(20.67,-6.11),13.6,15.5,.3,CON,eb=0)
    seg((20.67,-6.11),(20.92,-.46),3.3,15.3,[win(2.8,7.4,9.9)])
    band((20.67,-6.11),(20.92,-.46),9.95,10.85,.28,CON,0,0);band((20.67,-6.11),(20.92,-.46),13.6,15.5,.3,CON,0,0)

    # ---- south-east block on columns ------------------------------------------------------------------------
    xs=[1.7+i*3.15 for i in range(6)]
    seg((1.43,-18.57),(20.67,-18.57),10.0,15.3,[win(x,10.9,13.55) for x in xs])
    band((1.43,-18.57),(20.67,-18.57),10.0,10.85,.28);band((1.43,-18.57),(20.67,-18.57),13.6,15.5,.3)
    seg((1.43,-9.5),(1.43,-18.57),10.0,15.3,[win(6.3,10.9,13.55)])
    band((1.43,-9.5),(1.43,-18.57),10.0,10.85,.28,CON,0,None);band((1.43,-9.5),(1.43,-18.57),13.6,15.5,.3,CON,0,None)
    m.poly([(1.43,-9.5,10.0),(20.67,-9.5,10.0),(20.67,-18.57,10.0),(1.43,-18.57,10.0)],'concrete',CON3)   # soffit
    columns=(3.4,8.9,14.4,19.8)
    for u in columns:
        if not lod:box(u-.12,u+.12,-18.3,-12.13,9.72,10.0,CON,skip='u')                                      # soffit beams
        for du in (-.37,.37):box(u+du-.22,u+du+.22,-18.15,-17.7,.2,10.0,CON,skip='du')
        box(u-.62,u+.62,-18.18,-17.67,6.1,6.75,CON3,skip='')                                                  # collar
        if not lod and u>7:box(u-.27,u+.27,-13.0,-12.5,1.2,10.0,CON2,skip='du')
    # tall glass wall behind them, and round the east corner
    def glasswall(p0,p1,z0,z1,step=1.05,heights=(3.5,5.7,7.9)):
        def fn(f,L):
            q(f,0,L,z0,z1,-.1,CURT,'glass')
            n=max(1,round(L/step))
            for i in range(n+1):
                x=min(max(L*i/n,.04),L-.04)
                if lod and i%4:continue
                bx(f,x-.035,x+.035,-.1,0 if i%3 else .08,z0,z1,DK,'metal','bdu')
            for z in heights:
                if z0<z<z1:bx(f,0,L,-.1,.02,z-.045,z+.045,DK,'metal','blr')
        face(m,p0,p1,fn)
    glasswall((1.43,-12.13),(20.67,-12.13),.8,10.0)
    glasswall((20.67,-12.13),(20.67,-6.11),.8,10.0)
    deck(1.43,20.67,-18.57,-12.13,1.405,'#8a5a4a','brick') if not lod else None                             # brick paving

    # ---- entrance -------------------------------------------------------------------------------------------
    for u0,u1 in ((2.8,3.6),(7.8,8.6)):box(u0,u1,-13.7,-12.13,.6,4.9,BRK2,'brick')
    box(3.6,7.8,-13.5,-12.13,3.9,4.95,CON3,skip='')
    def doors(f,L):
        wall(f,L,1.4,3.9,DK,[W(1.15,1.95,1.42,3.75,door=True,frame=DK,leaf=DOORC,depth=.12),W(3.05,1.75,1.42,3.75,door=True,frame=DK,leaf=DOORC,depth=.12)],lod,'metal')
        if not lod:
            bx(f,.12,4.08,0,.03,2.3,2.55,BAND_C,'metal','b')
            for x in (.98,1.32,2.9,3.2):bx(f,x-.02,x+.02,.02,.08,2.2,2.85,'#b9bcbc','metal')
    face(m,(3.6,-12.75),(7.8,-12.75),doors)
    if not lod:
        box(3.6,7.8,-13.9,-12.75,1.4,1.45,CON2,skip='d')                                                    # threshold
        sign(m,'HAROLD F. JOHNSON LIBRARY CENTER',5.7,-13.52,4.32,.15,style='serif',depth=.02,slot='paint',color=INK,lod=lod)
    else:sign(m,'HAROLD F. JOHNSON',5.7,-13.52,4.3,.2,depth=.02,slot='paint',color=INK,lod=1)
    # balcony over the doors
    box(1.43,9.35,-14.0,-12.13,6.3,7.4,CON,skip='');box(9.0,9.5,-14.15,-12.13,5.9,8.45,CON3,skip='')
    if not lod:
        box(1.43,9.0,-13.98,-13.86,8.25,8.42,'#3b2e2b','metal','')
        for i in range(14):
            u=1.6+i*.54;box(u-.025,u+.025,-13.95,-13.89,7.4,8.25,DK,'metal','du')
        box(1.43,9.0,-13.95,-13.9,7.85,7.9,DK,'metal','')
    # sculpted concrete element left of the doors: a shaft with a slanted top
    u0,u1,v0,v1,za,zb=-1.25,1.43,-12.13,-9.5,5.8,10.6
    for p,c in (([(u0,v0,.6),(u1,v0,.6),(u1,v0,za),(u0,v0,za)],CON),([(u1,v1,.6),(u0,v1,.6),(u0,v1,zb),(u1,v1,zb)],CON),
                ([(u0,v1,.6),(u0,v0,.6),(u0,v0,za),(u0,v1,zb)],CON2),([(u1,v0,.6),(u1,v1,.6),(u1,v1,zb),(u1,v0,za)],CON2),
                ([(u0,v0,za),(u1,v0,za),(u1,v1,zb),(u0,v1,zb)],CON3)):m.poly(p,'concrete',c)
    if not lod:
        box(-.95,1.1,-12.35,-12.13,2.6,5.5,CON2,skip='b')
        box(-.2,.05,-12.38,-12.35,3.1,4.9,DK,'glass','b')

    # ---- brick wall with the sloped metal roof, under the block ---------------------------------------------
    u0,u1=9.7,20.5
    box(u0,u1,-16.6,-16.2,.6,3.9,BRK,'brick','du')
    m.poly([(u0,-16.8,3.75),(u1,-16.8,3.75),(u1,-15.1,5.0),(u0,-15.1,5.0)],'metal',MET)
    m.poly([(u1,-16.8,3.75),(u0,-16.8,3.75),(u0,-16.8,3.6),(u1,-16.8,3.6)][::-1],'metal',MET)
    m.poly([(u1,-15.1,5.0),(u0,-15.1,5.0),(u0,-15.1,.8),(u1,-15.1,.8)],'brick',BRK2)                          # back
    for u,d in ((u0,1),(u1,-1)):
        p=[(u,-16.6,3.9),(u,-15.1,5.0),(u,-15.1,.8),(u,-16.6,.8)]
        m.poly(p if d>0 else p[::-1],'brick',BRK2)
    if not lod:
        for i in range(20):
            u=u0+.25+i*(u1-u0-.5)/19
            m.poly([(u-.02,-16.81,3.79),(u+.02,-16.81,3.79),(u+.02,-15.11,5.04),(u-.02,-15.11,5.04)],'metal','#5d5954')
        box(14.7,17.5,-16.66,-16.6,2.25,2.95,CON3,skip='b')
        sign(m,'HAROLD F. JOHNSON',16.1,-16.67,2.66,.18,style='serif',depth=.012,slot='paint',color=INK,lod=lod)
        sign(m,'LIBRARY CENTER',16.1,-16.67,2.37,.18,style='serif',depth=.012,slot='paint',color=INK,lod=lod)
    box(9.25,10.25,-16.85,-16.2,.6,4.7,BRK,'brick')
    box(21.0,22.75,-7.91,-6.11,-.5,5.5,BRK,'brick')                                                           # tall brick pier

    # ---- low east block -------------------------------------------------------------------------------------
    seg((20.67,-7.92),(29.89,-7.92),-.8,3.3,[W(2.9,1.6,.55,2.75,door=True,frame=DK,leaf='#26282a',depth=.45)])
    seg((29.89,-7.92),(29.89,-.46),-.8,3.3,[W(3.7,1.1,.1,2.25,door=True,frame=DK,leaf=DOORC,depth=.2)])
    seg((29.89,-.46),(23.61,-.46),-.8,3.3)
    for p0,p1 in (((20.67,-7.92),(29.89,-7.92)),((29.89,-7.92),(29.89,-.46)),((29.89,-.46),(23.61,-.46))):
        band(p0,p1,3.02,3.34,.1,CON,back=.25,joints=False)
    deck(20.67,29.89,-7.92,-.46,3.22)

    # ---- end towers: brick shafts with concrete tops --------------------------------------------------------
    def tower(u0,u1,v0,v1,outer):
        C=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
        for i,(p0,p1) in enumerate(zip(C,C[1:]+C[:1])):
            inner=(i==3 and outer=='E') or (i==1 and outer=='W')
            ops=[]
            if i==0 and outer=='E':ops=[win(1.45,z,z+2.0,.45) for z in (7.6,11.0)]
            if i==(1 if outer=='E' else 3):ops=[win(math.dist(p0,p1)/2,z,z+2.0,.45) for z in (7.6,11.0)]+([] if outer=='E' else [W(2.0,1.1,-.75,1.4,door=True,frame=DK,leaf=DOORC,depth=.2)])
            seg(p0,p1,15.3 if inner else -1.4,14.45,ops)
            band(p0,p1,14.45,17.7,.15,CON,back=.25)
        deck(u0,u1,v0,v1,17.66)
    tower(20.75,23.61,-.46,8.51,'E');tower(-26.58,-23.92,-.2,8.55,'W')

    # ---- roof -----------------------------------------------------------------------------------------------
    Z=15.36
    for u0,u1,v0,v1 in ((-23.92,-4.49,-10.6,13.7),(-4.49,1.43,-9.5,13.7),(1.43,20.67,-18.57,13.7),(20.67,20.92,-6.11,13.7)):deck(u0,u1,v0,v1,Z)
    # rooftop storey: a U-shaped plan with a sunken court at its west end
    pu0,pu1,pv0,pv1=-18.0,8.1,0.0,10.6;cu0,cu1,cv0,cv1=-17.4,-8.7,.9,9.7
    for a,c,d_ in (((pu0,pv0),(pu1,pv0),0),((pu1,pv0),(pu1,pv1),0),((pu1,pv1),(pu0,pv1),0),((pu0,pv1),(pu0,pv0),0)):
        seg(a,c,Z,19.0,color=CON2,slot='concrete');band(a,c,18.9,19.25,.1,CON,back=.3,joints=False)
    deck(cu1,pu1,pv0,pv1,19.0)
    for u0,u1,v0,v1 in ((pu0,cu1,pv0,cv0),(pu0,cu1,cv1,pv1),(pu0,cu0,cv0,cv1)):deck(u0,u1,v0,v1,19.22,CON,'concrete')
    for a,c in (((cu1,cv0),(cu0,cv0)),((cu0,cv0),(cu0,cv1)),((cu0,cv1),(cu1,cv1)),((cu1,cv1),(cu1,cv0))):seg(a,c,15.45,19.22,color=CON2,slot='concrete')
    deck(cu0,cu1,cv0,cv1,15.5)
    for u0,u1 in ((-16.4,-14.1),(-11.9,-9.1)):box(u0,u1,4.7,9.0,15.5,18.05,'#8f938f','metal_panel')
    # sloped roof hatch / skylight
    u0,u1,v0,v1=9.0,13.0,-4.9,-.4
    m.poly([(u0,v0,17.4),(u1,v0,17.4),(u1,v1,19.4),(u0,v1,19.4)],'glass','#56666c')
    for p,sl in (([(u0,v0,Z),(u1,v0,Z),(u1,v0,17.4),(u0,v0,17.4)],0),([(u1,v1,Z),(u0,v1,Z),(u0,v1,19.4),(u1,v1,19.4)],0),
                 ([(u0,v1,Z),(u0,v0,Z),(u0,v0,17.4),(u0,v1,19.4)],0),([(u1,v0,Z),(u1,v1,Z),(u1,v1,19.4),(u1,v0,17.4)],0)):m.poly(p,'metal_panel','#8d9190')
    if not lod:
        for u,v in ((-12,-5),(3,-7)):plant(m,u,v,Z,1.6,1.2,.45)
        for u,v in ((15,6),(16,-12)):m.tube((u,v,Z),(u,v,Z+.4),.25,n=8,slot='metal',color='#8d9190')

    # ---- in front -------------------------------------------------------------------------------------------
    box(8.6,19.0,-19.7,-19.25,.4,1.85,CON2,skip='d')                                                          # seat wall
    if not lod:
        box(8.55,19.05,-19.75,-19.2,1.85,1.93,CON3,skip='d')
        f=Mesh();bikes(f,9.6,4,0,1.35);m.add(f,at=(0,-14.6,0))
        face(m,(20.92,16.77),(1.14,16.77),lambda f,L:(lamp(f,15.3,1.4),downpipe(f,.5,5.5),downpipe(f,19.3,5.5)))
        face(m,(-4.47,16.77),(-23.9,16.77),lambda f,L:(lamp(f,14.6,1.4),louvre(f,18.3,1.2,.2,1.6)))

draw.angle=A
build=turned(draw)
