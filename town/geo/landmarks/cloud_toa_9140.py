"""West-facing Cape. Coordinates along frontage and back from the drive."""
from mesh import Mesh

NAME, IDS = 'cloud_toa_9140', ['toa-9140']


def build(b, lod, m, pieces):
    s = Mesh()
    trim, vinyl, roof = '#eeeef0', '#cfcbd1', '#c9c4c6'
    shut, glass = '#283d50', '#2b3742'

    def box(a,b,c,d,e,f,col=trim,mat='paint'):
        s.box(a,b,c,d,e,f,mat,col)

    # Survey sections defined at the drip, break and return. Cut walls at
    # the underside of that section at the actual inset of each facade.
    def range_roof(x,X,l,r,section):
        def underside(y):
            for (u,h),(v,k) in zip(section,section[1:]):
                if u<=y<=v:
                    return h+(y-u)*(k-h)/(v-u)-.145
        line=[(l,underside(l))]+[(y,z-.145) for y,z in section if l<y<r]+[(r,underside(r))]
        s.extrude([(l,-.46),(r,-.46)]+line[::-1],x,X,'clapboard',vinyl)
        box(x,X,l,r,-1.6,-.46,'#918e89','concrete')
        profile=section+[(y,z-.145) for y,z in reversed(section)]
        left=x if x==-7.25 else x-.14
        right=X if X==-7.25 else X+.14
        s.extrude(profile,left,right,'roof_asphalt',roof)
        for a in (left-.02,right):
            if abs(a+7.25)<.05: continue
            s.extrude(profile,a,a+.02,'paint',trim)
        for (u,h),(v,k) in (section[:2],section[::-1][:2]):
            e=.04 if u<v else -.04
            box(left,right,u-e,u,h-.19,h-.01)

    range_roof(-4.09,7.23,-6.78,1.42,[(-7.02,2.88),(-2.55,7.22),(1.76,5.32)])
    range_roof(7.23,12.19,-6.74,1.4,[(-7.04,2.53),(-2.74,3.99),(1.74,2.52)])
    range_roof(-11.6,-7.25,.64,9.18,[(.35,2.34),(4.89,6.03),(9.46,2.36)])
    range_roof(-7.25,-3.74,.64,9.17,[(.35,2.34),(4.89,6.03),(5.45,5.64),(9.46,5.25)])
    range_roof(-4.12,.43,1.42,3.72,[(1.22,3.85),(4,2.89)])


    box(7,7.64,-3.04,-2.23,3.34,8.04,'#875648','brick')
    box(6.96,7.68,-3.08,-2.19,8.04,8.15,'#61514d')

    # Assessor solar entry and contiguous dark rectangle in spring imagery.
    def array_height(y):
        return 2.88+(y+7.02)*4.34/4.47+.135
    section=[(-6.57,array_height(-6.57)),(-2.93,array_height(-2.93))]
    s.extrude(section+[(y,z-.105) for y,z in section[::-1]],-3.58,6.73,'metal','#242f39')

    # Two four-light garage leaves. The threshold follows the surveyed crossfall.
    for a in (-11.02,-7.81):
        box(a,a+2.82,.58,.66,-.71,1.87,'#aeb6bf')
        for j in range(4):
            x=a+.17+j*.65
            box(x,x+.5,.54,.61,.93,1.2,glass,'glass')
        for x in (a-.075,a+2.82):
            box(x,x+.075,.51,.65,-.72,1.88)
        box(a-.09,a+2.91,.49,.66,1.88,1.98)
        if not lod:
            for j in range(4):
                box(a+.02,a+2.8,.563,.59,-.06+j*.48,-.04+j*.48,'#8b929a')
    stations=[(-11.07,-.33,-.39),(-9.58,-.44,-.51),(-8.1,-.52,-.59),
              (-7.86,-.54,-.61),(-6.43,-.60,-.66),(-4.94,-.61,-.68)]
    for x,z,h in (stations[0], stations[-1]):
        side=[(x,-.45,-1.4),(x,.61,-1.4),(x,.61,z),(x,-.45,h)]
        s.poly(side[::1 if x>-6 else -1],'concrete','#78797a')
    for (x,z,h),(X,Z,H) in zip(stations,stations[1:]):
        a,b,c,d=(x,-.45,h),(X,-.45,H),(X,.61,Z),(x,.61,z)
        s.poly([(x,-.45,-1.4),(X,-.45,-1.4),b,a],'concrete','#737477')
        s.poly([a,b,c],'concrete','#77777a')
        s.poly([a,c,d],'concrete','#77777a')

    # Centered storm door, sidelights and paired lamps.
    box(.57,2.61,-6.88,-6.77,-.571,2.1)
    box(1.23,1.95,-6.913,-6.86,.16,1.81,glass,'glass')
    box(.48,2.7,-6.98,-6.76,2.1,2.24)
    for x in (.91,2.27):
        box(x-.071,x+.071,-6.919,-6.87,.54,1.86,glass,'glass')
        for z in (.87,1.2,1.53):
            box(x-.08,x+.08,-6.95,-6.91,z,z+.04)
    for x in (.34,2.84):
        box(x-.058,x+.058,-7,-6.77,1.41,1.68,shut)
        box(x-.045,x+.045,-7.02,-6.99,1.47,1.61,'#dcc293')
    box(.51,2.67,-7.92,-6.77,-1.48,-.746,'#5d5b58','stone')
    box(.55,2.63,-7.6,-6.765,-.746,-.571,'#696365','stone')
    for x in (-2.71,-.88,4.03,5.86):
        box(x-.42,x+.42,-6.84,-6.77,.21,1.89)
        box(x-.36,x+.36,-6.87,-6.83,.29,1.82,glass,'glass')
        box(x-.35,x+.35,-6.91,-6.86,1.02,1.085)
        box(x-.47,x+.47,-6.95,-6.75,.16,.21)
        for d in (-.6,.6):
            box(x+d-.165,x+d+.165,-6.92,-6.77,.24,1.88,shut)
            if not lod:
                for j in range(16):
                    box(x+d-.13,x+d+.13,-6.94,-6.90,.3+j*.097,.323+j*.097,'#41404c')
        if not lod:
            for d in (-.12,.12):
                box(x+d-.012,x+d+.012,-6.895,-6.855,1.085,1.81)
            for z in (1.32,1.56):
                box(x-.347,x+.347,-6.926,-6.875,z,z+.022)
    for x in (-4.02,7.15):
        box(x-.065,x+.065,-6.86,-6.765,-.49,2.86)
    box(7.89,9.73,-6.8,-6.73,.11,1.94,glass,'glass')
    for x in (7.87,8.81,9.75):
        box(x-.04,x+.04,-6.86,-6.72,.07,2)
    if not lod:
        for j in range(25):
            z=-.39+j*.13
            box(-3.94,7.07,-6.796,-6.772,z,z+.012,'#a9b0b8')
    m.add(s,yaw=-1.2823)
