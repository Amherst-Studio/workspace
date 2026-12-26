"""Longview farm, connected livestock buildings.
MEASURED: oblique gambrel, long link, cross barn and staggered lean-tos.
FOUND: https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
and farm media library (link omitted for privacy): red cross gable, brown
west end, tan gambrel, open rail line, pale roofs, feed bins, red wings.
INFERRED: curtain divisions and roof junctions. MADE UP: unseen ends,
service door locations, glazing, lamps, panel details. Separate silo excluded.
"""
from math import radians, pi
from mesh import Mesh

NAME = 'codex_longview'
IDS = ['ma-109308_894235']
RED = '#a03230'
CROSS_GABLE = '#f40000'
CREAM = '#d8d3c5'
IRON = '#706e68'


def yard_entry(s):
    s.box(.63,2.46,-1.12,.2,-.38,.1,'concrete','#aba599','bd')
    s.box(.92,2.18,-.11,.21,.1,.13,'metal',IRON,'bd')
    for x in (.95,2.15):
        s.box(x-.061,x+.061,-.06,.25,.13,2.23,'paint',CREAM,'bud')
    s.box(.86,2.24,-.21,.19,2.2,2.27,'metal',IRON,'b')
    # Insulated leaf with recessed vision panel and a stainless kick plate.
    s.box(1,2.1,.12,.22,.13,2.21,'metal_panel',CREAM,'lrud')
    s.box(1.04,2.06,.095,.12,.15,.41,'metal','#898781','b')
    s.box(1.2,1.9,.09,.11,1.16,1.96,'glass','#42555c','b')
    for t in (1.17,1.93):
        s.box(t-.04,t+.04,.024,.13,1.1,2.02,'metal',IRON,'b')
    for z in (1.12,1.56,2):
        s.box(1.21,1.89,.03,.117,z-.04,z+.04,'metal',IRON,'blr')
    s.box(1.08,2.02,-.03,.12,1.055,1.1,'metal',CREAM,'b')
    s.box(1.89,2.025,.08,.13,.81,1.065,'metal',IRON,'b')
    s.tube((1.96,.09,.96),(1.96,-.012,.96),.036,n=8,slot='metal',color=IRON)
    s.tube((1.81,-.012,.96),(1.97,-.012,.96),.022,n=8,slot='metal',color=IRON)
    s.box(1.1,1.39,.04,.125,2.06,2.16,'metal',IRON,'b')
    s.tube((1.25,.03,2.12),(1.53,-.08,2.21),.017,n=6,slot='metal',color=IRON)
    for z in (.29,1.03,1.89):
        s.tube((1.02,.063,z),(1.02,.063,z+.13),.027,n=8,slot='metal',color=IRON)
    s.box(.41,.64,-.13,.02,1.73,2.01,'lit_glass','#eed6a0','b')
    s.box(.37,.68,-.19,.01,2.01,2.09,'metal',IRON,'b')
    s.box(2.51,2.96,-.19,.01,.94,1.58,'metal','#818279','b')
    s.tube((2.73,-.18,1.4),(2.73,-.26,1.4),.129,n=14,slot='metal',color=IRON)
    s.tube((2.73,-.25,1.4),(2.73,-.29,1.4),.105,n=14,slot='glass',color='#64767a')
    for x in (2.6,2.82):
        s.tube((x,-.09,-.23),(x,-.09,.96),.032,n=8,slot='metal',color=IRON)


def build(b, lod, m, pieces):
    yard = Mesh()

    def shed(x, y, run, profile, wall, roof, angle=0, open_side=True, other=None, seam=None, service=False):
        # Cross section in metres. Vertical steps are clerestory faces.
        f = Mesh()
        left, right = profile[0][0], profile[-1][0]
        for (a,h),(c,k) in zip(profile,profile[1:]):
            if c == a:
                f.poly([(a,0,h),(c,0,k),(c,run,k),(a,run,h)],'metal_panel',CREAM)
                continue
            # Exposed standing seams and coated panels weather differently.
            slot, tint = ('roof_seam', seam[a]) if seam and a in seam else ('metal_panel', roof)
            f.poly([(a,-.13,h),(c,-.13,k),(c,run+.13,k),(a,run+.13,h)],slot,tint)
            if not lod:
                for t in (-.13,run+.13):
                    f.tube((a,t,h-.06),(c,t,k-.06),.09,n=6,color=CREAM)
                for j in range(1,int(run/1.3)):
                    t = j*1.3
                    f.tube((a,t,h+.012),(c,t,k+.012),.021,n=4,slot='metal',color='#9f9e96',caps=False)

        for sign,(u,h) in zip((-1,1),(profile[0],profile[-1])):
            s = Mesh()
            if service and sign < 0 and not lod:
                for a,c in ((0,.94),(2.16,run)):
                    s.box(a,c,0,.18,-1,.38,'concrete','#948e83','lrdu')
            else:
                s.box(0,run,0,.18,-1,.38,'concrete','#948e83','lrdu')
            s.box(0,run,-.11,.14,h-.18,h,'metal',CREAM,'lru')
            if open_side:
                s.box(0,run,.24,.3,.38,h-.18,'metal_panel','#392f29','lrud')
                count = round(run/3.7)
                for j in range(count+1):
                    p = .11+(run-.22)*j/count
                    s.box(p-.075,p+.075,-.06,.17,.37,h-.17,'wood','#85634c','du')
                if h>4:
                    s.box(0,run,.015,.13,2.85,h-.18,'metal_panel','#ccc8ba','lru')
                if not lod:
                    if run > 30:
                        for j in range(count+1):
                            p = .11+(run-.22)*j/count
                            s.box(p-.094,p+.094,-.078,.16,.31,.54,'metal',IRON,'bud')
                            for z in (.69,1.06,1.43):
                                s.box(p-.08,p+.08,-.125,-.03,z-.05,z+.066,'metal',IRON,'b')
                                if j % 4 == 0:
                                    s.tube((p,-.15,z),(p,-.12,z),.024,n=6,slot='metal',color=CREAM)
                    for z in (.67,1.04,1.41):
                        s.box(0,run,-.1,-.045,z,z+.06,'metal','#a8a49a','lr')
            else:
                if service and sign < 0 and not lod:
                    # Recess the yard door between the wall sections.
                    for a,c in ((0,.94),(2.16,run)):
                        s.box(a,c,0,.18,.38,h-.18,'board_batten',wall,'lrud')
                    s.box(.94,2.16,0,.18,2.23,h-.18,'board_batten',wall,'lrud')
                    yard_entry(s)
                else:
                    s.box(0,run,0,.16,.38,h-.18,'board_batten',wall,'lrud')
                if not lod and run>5 and not (service and sign < 0):
                    s.box(1,2.1,-.09,.04,.08,2.18,'paint',CREAM,'b')
                    s.box(1.1,2,-.13,-.08,1.12,1.96,'glass','#455155','b')
                    s.box(.9,2.2,-.2,.05,2.19,2.28,'metal',IRON,'b')
                    s.box(2.45,2.93,-.17,.02,1,1.62,'metal','#878581','b')
            f.add(s,(u,0 if sign==1 else run,0),sign*pi/2)

        for end in (0,run):
            colour = other if end and other else wall
            g = Mesh()
            base = min(profile[0][1],profile[-1][1])-.24
            outline = [(left+right-u,h) for u,h in profile] if end else reversed(profile)
            g.poly([(left,0,base),(right,0,base)]+[(a,0,h) for a,h in outline],'board_batten',colour)
            mid = (left+right)/2
            if right-left>7 and base>2.12 and (end or run not in (36.3,31.9)):
                half = min(2.2,(right-left)*.21)
                top = min(3.7,base-.05)
                for a,c in ((left,mid-half),(mid+half,right)):
                    g.box(a,c,0,.16,-1,base,'board_batten',colour,'udlr')
                g.box(mid-half,mid+half,0,.16,top,base,'board_batten',colour,'ulr')
                g.box(mid-half,mid+half,.22,.28,-.4,top,'wood','#443933','udlr')
                if not lod:
                    for p in (mid-half,mid+half):
                        g.box(p-.07,p+.07,-.08,.23,-.2,top,'paint',CREAM,'du')
                    g.box(mid-half-.2,mid+half+.2,-.16,.03,top,top+.16,'metal',CREAM,'b')
                    for p in (mid-.7,mid+.7):
                        g.box(p-.51,p+.51,.1,.2,1.32,1.96,'metal',IRON,'b')
                        g.box(p-.43,p+.43,.08,.09,1.39,1.89,'glass','#566469','b')
            else:
                g.box(left,right,0,.13,-1,base,'board_batten',colour,'udlr')
            f.add(g,(left+right if end else 0,end,0),pi if end else 0)
        yard.add(f,(x,y,0),angle)

    # Main barn, west and east sheds and high transverse bay.
    shed(0,-68.5,72,[(-2,6.2),(6.4,8.96),(13.35,6.55)],'#894937','#e0dbd0')
    shed(0,-68.45,36.8,[(-12.3,2.76),(-2,5.38)],RED,'#d4d0c6')
    shed(0,-68.4,68.5,[(13.35,5.54),(21.5,2.82)],RED,'#aaa99f',seam={13.35:'#aaa99f'})
    shed(19.4,0,36.3,[(-.25,5.92),(6.8,8.85),(16,5.16)],CROSS_GABLE,'#d9d8d4',pi/2,other='#715347')
    shed(0,15.8,61.7,[(-12.1,2.2),(-4.8,4.64),(1.9,2.18)],'#77513d','#cdc9bf',seam={-4.8:'#a8a79f'})
    shed(-14.9,62.6,31.9,[(-6.5,3.45),(-4.4,7.24),(0,9.73),(4.4,7.24),(6.5,3.45)],
         '#b79c7a','#e0dfd9',radians(-13.05),False)
    shed(0,-26,26.1,[(-16.5,2.45),(-12.35,3.88),(-8.75,2.53)],RED,'#a5a7a3',open_side=False)
    shed(0,-17.65,5.9,[(-25.5,2.45),(-16.5,2.62)],'#963f38','#cfcec6',open_side=False,service=True)
    shed(-26.9,76,6.1,[(0,2.32),(8.4,3.55)],RED,CREAM,radians(-13),False)
    # Pale replacement sheets run over the northern part of the link.
    yard.poly([(-4.8,55,4.71),(2,55,2.22),(2,77.5,2.22),(-4.8,77.5,4.71)],'roof_seam','#b3bbb8')
    # Bright end panels on the southern slopes.
    for a,h,c,k in [(-12.3,2.76,-2,5.38),(-2,6.2,6.4,8.96),(13.35,5.54,21.5,2.82)]:
        yard.poly([(a,-68.35,h+.06),(c,-68.35,k+.06),(c,-60,k+.06),(a,-60,h+.06)],
                  'roof_seam','#dfded6')
    yard.box(19.38,21.35,1,8,2.5,2.72,'paint','#e0e3e5','d')
    yard.box(19.41,21.18,1.18,7.82,-.7,2.5,'board_batten',RED,'ud')
    if not lod:
        for y in (1.2,7.8):
            yard.box(21.2,21.32,y,y+.11,-.35,2.5,'wood',CREAM,'ud')
        yard.box(-4.7,-2,-27,-9,2.63,2.81,'metal',CREAM,'d')
        for y in range(-27,-8,3):
            yard.box(-4.62,-4.5,y,y+.12,-.22,2.64,'wood','#89604e','ud')
        # Paired galvanised feed hoppers beside the cross barn.
        for x,y in ((7.6,19.5),(4.8,22)):
            yard.lathe([(.18,1.22),(1.23,3.08),(1.23,7.35),(.28,8.07),(0,8.07)],
                       n=12,center=(x,y),slot='metal',color='#a5aba9')
            for dx in (-.73,.73):
                for dy in (-.73,.73):
                    yard.box(x+dx-.06,x+dx+.06,y+dy-.06,y+dy+.06,-.42,3.3,'metal',IRON,'ud')
    m.add(yard,yaw=radians(-2.5))
