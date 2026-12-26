"""East Amherst shopping strip.
MEASURED rear returns, roof falls, raised centre, equipment and front skirt.
FOUND salon https://s1.localdatacdn.com/ma/amherst/1207785/original/1tHnCfCqmv.jpg
market https://s3.localdatacdn.com/ma/amherst/2363605/original/EJ3GIbzKh7.jpg
and corner design https://www.amherstindy.org/wp-content/uploads/2024/10/Screen-Shot-2024-10-30-at-2.04.59-PM-1024x537.jpg
INFERRED storefront widths and the execution of the proposed corner treatment.
MADE UP rear loading and service details, unpictured windows and sign blanks.
"""
import os, sys
sys.path.insert(0,os.path.dirname(__file__))
from old_campus_common import (turned, face, wall, W, q, bx, shade, lamp, plant,
                               louvre, downpipe, dumpster)
from letters import sign, width

NAME='codex_east_shops'
IDS=['toa-9143']
FRAME='#d3d2c9'
GLASS='#293539'
BLOCK='#b8ab9c'
IRON='#434449'
BROWN='#805940'
R=[(-31.3,-16.84),(23,-16.84),(23,-15.1),(29.9,-15.1),(29.9,22.7),
   (21.9,22.7),(21.9,4.2),(11.6,4.2),(11.6,6.1),(8.8,6.1),(8.8,6.7),
   (10.3,6.7),(10.3,18.9),(8.7,22.5),(-19.3,22.5),(-19.3,4.3),(-31.3,4.3)]


def pane(x,w,sill=.61,bars=2,glass=GLASS):
    return W(x,w,sill,2.62,head=None,sill=False,depth=.15,frame=FRAME,
             glass=glass,bars=(bars,0))


def door(x,z=.17,w=1.05,leaf="#797972"):
    return W(x,w,z,z+2.1,head=None,depth=.13,door=True,leaf=leaf)


def shops(m,lod):
    # Each tuple is a separate tenancy, ordered west to east.
    runs=[(-31.3,-23.8,[door(1.15),pane(4.6,4.6,.55,2)]),
          (-23.8,-17,[pane(2.82,4.6,.72,1),door(5.95,.22)]),
          (-17,-9.6,[pane(2.42,4.1,.97,5,'#546162'),door(5.92,.25,1.84)]),
          (-9.6,-.6,[door(1.33,.24,1.85),pane(5.56,5.93,.45,2)]),
          (-.6,7.2,[pane(2.43,4.1,.56,1),door(5.53,.2),pane(6.86,1.09,.58,0)]),
          (7.2,16.1,[pane(3.41,6.18,.53,2),door(7.57,.17,1.17)]),
          (16.1,23,[door(.85,.12),pane(4.21,4.69,.92,2)])]
    for j,(a,b,ops) in enumerate(runs):
        def shop(f,L):
            wall(f,L,-1.2,4.39,shade(BLOCK,1-.014*(j%3)),ops,lod,'block')
            if lod:return
            for o in ops:
                l,r=o['x0'],o['x1']
                if o.get('door'):
                    bx(f,l-.06,r+.06,0,.69,-.6,o['z0'],'#a6a49b','concrete','blr')
                    q(f,l,r,o['z1']+.05,2.66,.024,'#3b4242','glass')
                    if j%2:lamp(f,l-.19,2.19)
                else:
                    if j in (2,5,6):
                        q(f,l+.09,r-.09,2.1,2.16,-.107,FRAME,'metal')
                    if j==2:
                        for k in range(4):
                            q(f,l+.09,r-.09,1.19+.24*k,1.22+.24*k,-.098,FRAME,'metal')
                    if j==5:
                        q(f,l+.09,r-.09,2.17,2.52,-.092,'#46849e','paint')
                        for x in (l+.51,r-.51):
                            q(f,x-.33,x+.33,1.61,1.88,-.09,'#a14d47','paint')
                    if j==1:
                        for x in (l+.39,l+1.88,r-1.88,r-.39):
                            q(f,x-.086,x+.086,1.35,1.42,-.073,'#eae4d9','paint')
                            f.poly([(x-.07,.093,1.39),(x+.07,.093,1.39),
                                    (x+.37,.093,2.52),(x-.37,.093,2.52)],'paint','#a4d8d6')
                            f.poly([(x-.13,.094,.83),(x+.13,.094,.83),
                                    (x+.05,.094,1.37),(x-.05,.094,1.37)],'paint','#9ccbcf')
        face(m,(a,-16.84),(b,-16.84),shop)

    # Sloped shingle fascia and light soffit. Keep the western return over the side window.
    profile=[(-18.03,2.93),(-16.86,2.93),(-16.86,4.41),(-17.04,4.41),(-18.03,3.09)]
    m.extrude(profile,-31.98,22.96,'roof_asphalt','#73533e')
    m.box(-32,22.99,-18.08,-16.8,2.84,2.98,'metal',FRAME)
    m.box(-32,23,-17.09,-16.79,4.38,4.47,'metal',FRAME)
    if not lod:
        for j in range(1,9):
            z=3.09+.145*j
            y=-18.045+.75*(z-3.09)
            m.box(-31.96,22.95,y,y+.035,z,z+.019,'roof_asphalt','#543e32','b')
            for k in range(119):
                x=-31.92+k*.456+.2*(j%2)
                col=('#714f3b','#815d44','#795341','#684936')[(j*7+k*3+k//5)%4]
                m.poly([(x,y,z+.021),(x+.441,y,z+.021),(x+.441,y+.09,z+.141),
                        (x,y+.09,z+.141)],'roof_asphalt',col)
    # Lettering only for corroborated shops. Empty faces for closed or uncertain units.
    for x,w,col in [(-27.7,3.96,'#78858b'),(-20.7,4.48,'#eee5d4'),(-13.6,3.94,'#923f38'),
                    (-5.3,3.22,'#d6d2bc'),(3.45,3.79,'#afa48e'),(11.64,6.64,'#ebe0be'),
                    (19.26,2.26,'#dcd6c5')]:
        m.box(x-w/2,x+w/2,-17.97,-17.18,3.23,4.17,'metal','#594e46','b')
        m.box(x-w/2+.04,x+w/2-.04,-18.02,-17.97,3.27,4.13,'paint',col,'b')
    for text,x,c in [('Star',-22.17,'#343c44'),('Nails',-20.98,'#b25245'),('& Spa',-19.57,'#354052')]:
        sign(m,text,x,-18.02,3.57,min(.413,1.26/width(text,1)),color=c,depth=.018,lod=lod)
    sign(m,'NEIGHBOR FOOD MART',11.64,-18.02,3.59,.407,color='#1e4190',depth=.02,lod=lod)
    sign(m,'GROCERY - CANDY - SODA - COFFEE - ATM',11.64,-18.02,3.32,
         .182,color='#b8392e',depth=.012,lod=lod)
    if not lod:
        m.box(9.06,11.99,-18.22,-18.18,1.99,2.81,'paint','#ded9c7')
        m.box(9.07,11.98,-18.23,-18.22,2.42,2.8,'paint','#923643','b')
        for x in (9.16,11.9):
            m.tube((x,-18.2,2.79),(x,-18,2.94),.021,n=6,color=IRON)
        sign(m,'NOW WE CARRY',10.52,-18.23,2.51,.201,depth=.009,color='#eee6dc')
        sign(m,'INDIAN GROCERIES',10.52,-18.22,2.22,.167,depth=.009,color='#8e352b')
        sign(m,'FROZEN FOODS',10.52,-18.22,2.035,.15,depth=.009,color='#285b53')
    if not lod:
        for x in (-22.36,-19.36):
            m.tube((x,-17.92,3.21),(x,-18.62,3.29),.032,n=6,slot='metal',color=IRON)
        m.tube((-22.51,-18.62,3.29),(-19.2,-18.62,3.29),.067,n=8,slot='metal',color=FRAME)
    m.extrude([(-18.92,2.61),(-18.92,2.84),(-17.29,3.21),(-17.29,3.06)],-17,-9.65,'paint','#a24539')


def corner(m,lod):
    def entry(f,L):
        wall(f,L,-1.19,4.33,'#885e42',
             [door(2.68,.12),door(5.82,.12)],lod,'wood')
        if lod:return
        for j in range(14):
            z=.28+j*.17
            for a,b in [(0,2.1),(3.26,5.2),(6.41,L)]:q(f,a,b,z,z+.018,.01,'#664734','wood')
        bx(f,3.32,4.99,0,.09,1.05,2.23,'#7e3128','paint')
    face(m,R[2],R[3],entry)
    face(m,R[1],R[2],lambda f,L:wall(f,L,-1.19,4.33,BLOCK,[pane(.86,1.45,.87,0)],lod,'block'))
    m.box(22.99,29.92,-17.31,-15.09,3.62,4.43,'metal_panel','#6a554a')
    m.box(23,29.95,-17.89,-17.23,-1.13,.72,'stone','#917960')
    m.box(22.94,30,-17.95,-17.17,.72,.81,'stone','#99938c')
    for x in (23.29,29.56):
        for y in (-17.57,-15.45):
            m.box(x-.16,x+.16,y-.16,y+.16,.04,2.94,'paint',FRAME)
    m.extrude([(-18.12,2.77),(-15.03,2.77),(-15.03,3.7),(-17.3,3.7),(-18.12,3.06)],
              22.88,30.73,'metal_panel','#38393c')
    m.box(29.91,30.72,-15.02,-10.8,2.78,3.13,'metal',IRON)
    m.box(25.22,29.34,-17.37,-17.3,3.81,4.34,'metal','#534842','b')


def service(m,lod):
    for i in range(3,len(R)):
        def side(f,L):
            h=4.06 if i in (3,16) else 3.91
            ops={3:[pane(2.03,1.05,.88,0),door(12.1),door(29.8)],
                 4:[door(2.3)],5:[door(12)],6:[door(3.3)],11:[door(7)],
                 13:[door(2),door(20.1),door(25)],14:[door(9)],15:[door(5.2)],
                 16:[door(4,.39),pane(L-2.6,2.81,.79,1)]}.get(i,[])
            if i==13:ops.append(W(11,3.24,.16,3.14,head=None,sill=False,frame=IRON,bars=(0,7),glass='#82837c'))
            wall(f,L,-1.19,h,shade('#b7afa4',1-.021*(i%3)),ops,lod,'block')
            bx(f,0,L,0,.063,h-.1,h+.07,FRAME,'metal','blr')
            if lod:return
            if L>7:
                downpipe(f,.32,h)
                lamp(f,L-1.12,2.38)
            if i in (3,5,13,14,16):
                x=6.7
                louvre(f,x,1.55,2.12,2.98)
                for j in range(3):
                    a=x-1+j*.49
                    bx(f,a,a+.37,0,.2,.85,1.39,'#81837e','metal')
                    bx(f,a+.18,a+.22,0,.07,-.3,.85,IRON,'metal')
            if i==13:
                dumpster(f,15,1.14)
                bx(f,9.1,12.92,0,1.4,3.21,3.37,IRON,'metal')
                for x in (9,13):f.tube((x,-.61,-.2),(x,-.61,1.14),.095,n=8,color='#c89839')
            if i==16:
                f.extrude([(-.92,2.87),(.045,2.87),(.045,4.41),(-.92,3.02)],L-5.26,L+.9,'roof_asphalt','#725846')
                bx(f,L-5.3,L+.92,0,.96,2.78,2.94,FRAME,'metal')
                bx(f,L-4.19,L-.98,.84,.99,3.18,4.02,'#9e9c88','paint')
        face(m,R[i],R[(i+1)%len(R)],side)


def draw(m,b,lod,pieces):
    shops(m,lod)
    corner(m,lod)
    service(m,lod)
    # Low fall toward the rear with distinct resurfaced fields.
    def z(x,y):return 3.817-.0097*y+.002*x
    m.poly([(x,y,z(x,y)) for x,y in R],'roof_membrane','#464746')
    for i,(x,y) in enumerate(R):
        a,c=R[(i+1)%len(R)]
        h=4.39 if i==0 else 4.33 if i<3 else 4.06 if i in (3,16) else 3.91
        m.poly([(x,y,h),(a,c,h),(a,c,z(a,c)),(x,y,z(x,y))],'metal','#696964')
    m.box(-9.78,-.55,-16.82,5.12,3.57,4.22,'roof_membrane','#51514d','d')
    m.box(9.6,23.11,-16.72,-9.93,3.78,4.23,'roof_membrane','#515451','d')
    for x,y in [(-11.55,-10.8),(-11.52,-3.2),(20.2,-6.2),(1,1.8)]:
        plant(m,x,y,z(x,y)-.04,1.19,1.65,.92 if x<0 else 1.23,lod)
    if not lod:
        for x,y in [(-25,2.5),(-17.5,-8),(-17.5,-4),(-17.5,-1),(-2.4,2),(7.9,.6),(20,-3.4),(24,8)]:
            h=4.22 if x==-2.4 else z(x,y)
            m.tube((x,y,h-.08),(x,y,h+.68),.17,n=8,slot='metal',color='#92938f')
            m.tube((x,y,h+.68),(x,y,h+.86),.32,.22,8,'metal',FRAME)


draw.angle=-1.43
build=turned(draw)
