"""Hip house with west ell, north gallery and outside east stair.
MEASURED B24 hip and transverse ell, shallow wrap roof.
FOUND Homes.com exterior views, listing updated 2021, adjacent listing 2023.
INFERRED east landing, rear openings, stair runs and skirt extent.
"""
from math import pi
from mesh import Mesh

NAME = 'Russell lattice porch'
IDS = ['ma-109424_899534']
GREY, WHITE, WOOD = '#a49e99', '#eeeae0', '#706e68'
SLATE, GLASS = '#525455', '#232d36'


def build(b, lod, m, pieces):
    h = Mesh()
    box = h.box

    def face(x, y, yaw, length, top, bays, colour=GREY):
        w = Mesh()
        w.box(0,length,.01,.23,-.94,.41,'concrete','#767470','ud')
        def panel(l,r,s,t):
            if r>l and t>s:
                w.poly([(l,0,s),(r,0,s),(r,0,t),(l,0,t)],'wall_shingle',colour)
        start = 0
        for centre, width, lights in bays:
            left,right=centre-width/2,centre+width/2
            panel(start,left,.41,top)
            start=right
            bottom=.41
            for sill,height in lights:
                head=sill+height
                panel(left,right,bottom,sill)
                bottom=head
                door=height>2
                if lod:
                    w.poly([(left,0,sill),(right,0,sill),(right,0,head),(left,0,head)],'glass',GLASS)
                    continue
                for a in (left-.067,right-.04):
                    w.box(a,a+.107,-.05,.14,sill-.02,head+.04,'wood',WHITE)
                w.box(left+.04,right-.04,-.044,.135,head-.064,head+.04,'paint',WHITE)
                w.box(left-.08,right+.08,-.09,.13,sill-.055,sill+.035,'stone','#cecac0')
                w.box(left+.04,right-.04,.108,.14,sill+.03,head-.06,'glass',GLASS)
                if door:
                    w.box(left+.05,right-.05,.04,.105,sill+.04,sill+.72,'wood','#443d37')
                    w.box(centre-.02,centre+.02,.04,.105,sill+.72,head-.065,'wood',WOOD)
                    for dz in (1.15,1.59):
                        w.box(left+.05,right-.05,.035,.10,sill+dz,sill+dz+.035,'wood',WOOD)
                    w.box(left+.08,left+.145,-.064,.045,sill+.87,sill+1.02,'metal','#b99a65')
                    w.box(right+.16,right+.32,-.18,-.01,head-.39,head-.14,'metal','#413d33')
                    w.box(right+.18,right+.3,-.188,-.17,head-.34,head-.19,'lit_glass','#e1d6bd')
                else:
                    w.box(left+.04,right-.04,.041,.106,sill+height*.49,sill+height*.49+.04,'paint',WHITE)
                    if width==.96 and sill<2:
                        w.box(centre-.047,centre+.047,-.018,.107,sill+.04,head-.07,'wood',WHITE)
            panel(left,right,bottom,top)
        panel(start,length,.41,top)
        if not lod:
            w.box(.012,length-.012,-.048,.012,top-.17,top-.02,'paint',WHITE)
        h.add(w,(x,y,0),yaw)

    low=(1.13,1.54)
    high=(4.14,1.58)
    entry=(.65,2.1)
    face(5.68,3.33,pi,8.44,6.29,[
        (.83,.93,[entry]),(2.19,.92,[low,high]),(5.96,1.12,[low,high])])
    face(-2.76,3.33,-pi/2,7.73,6.29,[
        (1.22,1.12,[low,high]),(2.58,.91,[entry]),(4.175,.96,[low,high])])
    face(5.68,-4.4,pi/2,7.73,6.29,[
        (1.31,1.01,[low,high]),(4.83,.98,[(3.5,2.12)]),(6.84,.92,[low])])
    face(-2.76,-4.4,0,8.44,6.29,[
        (.91,.9,[low,high]),(4.91,.9,[high]),(7.17,.89,[low,high])])
    # Return adjoining the low west projection.
    face(-2.76,-1.44,pi,9.18,3.68,[
        (1.48,.9,[low]),(3.69,.55,[(1.55,1.08)]),(6.31,.93,[low])],'#707577')
    face(-11.94,-1.44,-pi/2,3.17,3.68,[(1.98,.88,[low])])
    face(-11.94,-4.61,0,9.18,3.68,[(2.12,.92,[low]),(6.43,.89,[low])])
    box(-1.01,1.10,-5.73,-4.38,-.61,2.89,'clapboard',GREY)
    box(-1.1,1.19,-5.81,-4.37,2.89,3.02,'roof_membrane',SLATE)

    # The short high ridge runs east-west. Each roof panel has a closed soffit.
    def roof(points, colour=SLATE, thickness=.13):
        under=[(x,y,z-thickness) for x,y,z in points]
        h.poly(points,'roof_asphalt',colour)
        h.poly(under[::-1],'wood',WHITE)
        for i in range(len(points)):
            j=(i+1)%len(points)
            h.poly([under[i],under[j],points[j],points[i]],'wood',WHITE)
    a,b,c,d=(-3.38,-5.68,6.22),(7.27,-5.68,6.22),(7.27,4.15,6.22),(-3.38,4.15,6.22)
    l,r=(.79,-.95,8.09),(2.61,-.95,8.09)
    for p in ([a,b,r,l],[b,c,r],[c,d,l,r],[d,a,l]):
        roof(p,'#787563')
    for u,v,z,t in [(-4.93,-3.77,4.45,5.27),(-3.77,-1.15,5.27,3.62)]:
        roof([(-12.15,u,z),(-2.67,u,z),(-2.67,v,t),(-12.15,v,t)],'#202122')
    box(-11.94,-2.76,-4.61,-4.55,3.68,4.59,'clapboard',GREY,'lr')
    h.poly([(-11.94,-1.44,3.64),(-11.94,-4.61,3.64),(-11.94,-4.61,4.6),
            (-11.94,-3.77,5.24)],'clapboard',GREY)
    # The ell projects 21 cm beyond the rear face. Close its east cheek
    # under the raking south roof and return the foundation into the joint.
    h.poly([(-2.76,-4.61,.41),(-2.76,-4.4,.41),(-2.76,-4.4,4.72),
            (-2.76,-4.61,4.58)],'clapboard',GREY)
    box(-7.16,-6.68,-3.62,-3.14,4.62,6.34,'brick','#854b36')
    box(-.77,-.29,-1.81,-1.32,7.03,8.56,'brick','#925e4b')
    # Street gallery, folding around the northwest corner.
    roof([(-4.87,6.23,3.29),(-2.73,3.27,3.92),(5.71,3.27,3.92),(8.31,6.23,3.29)])
    roof([(-4.87,-.48,3.29),(-2.73,-.48,3.92),(-2.73,3.27,3.92),(-4.87,6.23,3.29)])
    for lo,hi,end in [(-4.48,-.42,-.42),(1.27,3.27,6.23)]:
        roof([(5.71,hi,3.92),(5.71,lo,3.92),(8.31,lo,3.29),(8.31,end,3.29)])
    box(-4.66,6.48,3.3,5.42,.43,.63,'wood',WHITE)
    box(-4.66,-2.74,-.29,3.3,.43,.63,'wood',WHITE)
    box(5.66,6.48,-4.39,3.3,.43,.63,'wood',WHITE)

    def gallery(x,y,angle,L,count):
        g=Mesh()
        g.box(0,L,-.061,.061,1.55,1.625,'wood',WHITE)
        g.box(0,L,-.049,.049,.76,.826,'wood',WHITE)
        g.box(.01,L-.01,-.081,.081,3.08,3.26 if x>7 else (3.29 if angle!=pi else 3.37),'wood',WHITE)
        g.box(.022,L-.022,.013,.082,.386,.474,'wood',WHITE)
        g.box(.023,L-.023,.014,.085,-.135,-.055,'wood',WHITE)
        g.box(.034,L-.034,.089,.12,-.72,.46,'wood','#423f39')
        for j in range(count+1):
            p=j*L/count
            g.box(p-.069,p+.069,-.069,.069,-.73,3.25,'wood',WHITE)
            if not lod:
                g.box(p-.102,p+.102,-.102,.102,.642,.835,'wood','#d6d1c9')
        if not lod:
            n=round(L/.14)
            for j in range(n):
                p=(j+.5)*L/n
                g.box(p-.018,p+.018,-.023,.023,.821,1.56,'paint',WHITE)
            for j in range(round((L-.47)/.17)):
                p=.08+j*.17
                for s in (-1,1):
                    g.tube((p,.04,.19+s*.29),(p+.39,.04,.19-s*.29),.022,n=4,color=WHITE,caps=False)
        h.add(g,(x,y,0),angle)
    gallery(6.31,5.25,pi,10.80,5)
    gallery(-4.49,5.06,-pi/2,3.53,2)

    for x,y in [(-4.49,5.16),(6.39,5.25),(8.065,5.175)]:
        box(x-.084,x+.084,y-.092,y+.092,-.76,.51,'wood',WHITE)
    # A gate opening to the west stair, with a return at the wing.
    box(-4.49,-2.79,-.25,-.17,1.51,1.59,'wood',WHITE)
    box(-4.56,-4.43,-.28,-.15,-.65,3.25,'wood',WHITE)
    box(-4.53,-4.42,-.29,1.53,3.09,3.29,'wood',WHITE)
    for y0,y1 in ((-.19,.26),(1.23,1.55)):
        box(-4.61,-4.44,y0,y1,-.755,.47,'wood',WHITE)
        box(-4.69,-4.46,y0,y1,1.516,1.582,'wood',WHITE)
    box(6.48,8.19,3.34,5.41,.44,.62,'wood',WHITE)
    gallery(8.01,5.25,pi,1.54,1)
    gallery(8.1,3.42,pi/2,1.67,1)
    # West steps descend to the lawn. East flight rises to a separate door.
    def flight(x0,x1,y,run,n,z0,z1,yaw=0):
        stairs=Mesh()
        box=stairs.box
        step=(z1-z0)/n
        for j in range(n-1):
            y0=y+j*run
            top=z0+(j+1)*step
            box(x0,x1,y0,y0+run,top-.18,top,'wood',WOOD,'b' if run>0 else 'f')
        for x in (x0+.06,x1-.06):
            end=y+(n-1)*run
            for z in (z0+.02,z0+.97):
                stairs.tube((x,y,z),(x,end,z+step*(n-1)),.072,n=4,color=WHITE if z>z0+.5 else GREY)
            # Embed the top newels in both the stair stringer and deck rim.
            box(x-.066,x+.066,end-.068,end+.068,z1-.29,z1+1.01,'wood',WHITE)
            if not lod:
                box(x-.081,x+.081,end-.082,end+.082,z1+1.01,z1+1.055,'wood',WHITE)
            for j in range(0,n-1,4):
                p=y+j*run
                box(x-.049,x+.049,p-.05,p+.05,z0+step*j-.12,z0+step*j+1,'wood',WHITE)
            if not lod:
                for j in range(n-1):
                    p=y+(j+.5)*run
                    box(x-.024,x+.024,p-.024,p+.024,z0+step*j,z0+step*j+1,'wood',WHITE)
        h.add(stairs,yaw=yaw)
    flight(-1.29,-.2,-5.50,.28,4,-.055,.63,-pi/2)
    flight(8.36,9.47,7.08,-.27,23,-.46,3.48)
    box(5.65,9.51,-.34,1.14,3.29,3.48,'wood',WOOD)
    for x in (6.82,9.39):
        for y in (-.23,1.02):
            box(x-.065,x+.065,y-.065,y+.065,-.78,3.32,'wood',GREY)
    for y in (-.29,1.10):
        end=9.48 if y<0 else 8.34
        box(5.72,end,y-.044,y+.044,4.36,4.44,'wood',GREY)
        for x in (5.81,7.41,end-.06):
            box(x-.045,x+.045,y-.045,y+.045,3.45,4.4,'wood',GREY)
    box(9.38,9.47,-.27,1.13,4.34,4.42,'wood',GREY)
    for y in (-4.24,-.62,1.47):
        box(8.02,8.18,y-.08,y+.08,-.76,3.24,'wood',WHITE)
    for x in (5.98,6.35):
        box(x-.06,x+.06,-4.29,-4.15,-.64,.48,'wood',GREY)
    if not lod:
        for z in (1.1,1.84):
            box(-2.94,-2.74,-.245,.095,z,z+.42,'metal','#606466')
        for y in (-.215,-.106):
            box(-2.87,-2.82,y,y+.04,-.21,5.98,'metal','#4a4c4d')
        for i in range(4):
            box(-12.01,-11.93,-3.63+i*.06,-2.98-i*.06,4.19+i*.12,4.25+i*.12,'wood',WHITE)
        for j in range(11):
            x=-4.37+j*.14
            box(x,x+.034,-.23,-.19,.62,1.52,'paint',WHITE)
        for x in (-7.16,-.77):
            z=6.34 if x<-2 else 8.56
            y=-3.62 if x<-2 else -1.81
            box(x-.04,x+.52,y-.04,y+.52,z,z+.089,'brick','#704733')
    m.add(h,yaw=.203)
