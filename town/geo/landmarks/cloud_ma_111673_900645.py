"""Spruce Hill, west-facing double gallery.
MEASURED April 2024 USGS 18TXM699690. Lower asymmetrical north wing,
main ridge, front pitch change, cross-gable and low east return.
FOUND West exterior and 2025 orthophoto linked in the research note.
INFERRED North garage from paved approach. Invented side and rear openings,
utility details, landing dimensions and narrow trim profiles.
"""
from mesh import Mesh
from math import atan2, sin, cos, pi

IDS = ['ma-111673_900645']
NAME = 'spruce_hill_gallery'
mint, white, roof = '#e3e7d1', '#f8f5ec', '#515842'
shadow, glass, stone = '#625e50', '#343c3c', '#999486'


def build(b, lod, m, pieces):
    # u runs south along the street, v points east into the house.
    house = Mesh()
    box = house.box
    def trim(a,b,c,d,e,f,col=white):
        box(a,b,c,d,e,f,'paint',col)

    def sheet(points):
        # Thickness is vertical. Sides carry the fascia through each rake.
        if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1])) < 0:
            points.reverse()
        low = [(x,y,z-.16) for x,y,z in points]
        house.poly(points,'roof_asphalt',roof)
        house.poly(low[::-1],'wood',white)
        for i,a in enumerate(points):
            j=(i+1)%len(points)
            house.poly([low[i],low[j],points[j],a],'paint',white)

    def slope(l,r,a,b):
        sheet([(l,*a),(r,*a),(r,*b),(l,*b)])

    north = [(-5.43,2.82),(-.43,6.95),(4.86,5.82)]
    main = [(-5.52,5.97),(-3.72,6.66),(-.31,8.89),(4.86,5.49)]
    for a,c in zip(north,north[1:]):
        slope(-8.74,-2.06,a,c)
    slope(-2.36,8.49,main[2],main[3])
    # Valley intersection stations of the front roof and the two gable planes.
    valley = [(-5.52,5.97),(-3.72,6.66),(-.66,8.66)]
    def cross(z,sign):
        return 6.06+sign*(8.66-z)/1.115
    for sign,edge in [(-1,-2.36),(1,8.49)]:
        def valleypt(p):
            y,z=p
            return (cross(z,sign),y,z)
        for a,c in zip(valley,valley[1:]):
            sheet([(edge,*a),valleypt(a),valleypt(c),(edge,*c)])
        x=cross(5.97,sign)
        sheet([(x,-6.49,5.97),(6.06,-6.49,8.66)]+[valleypt(p) for p in valley[::-1]])
    slope(-2.36,8.49,valley[-1],main[2])
    slope(-2.12,2.32,(4.12,3.53),(5.68,3.13))

    def height(profile,v):
        for (a,h),(c,k) in zip(profile,profile[1:]):
            if a<=v<=c:
                return h+(k-h)*(v-a)/(c-a)-.16
        raise ValueError(v)

    def end(x,a,c,profile,sign,base):
        path=[(x,a,base),(x,c,base),(x,c,height(profile,c))]
        path += [(x,y,z-.16) for y,z in profile[::-1] if a<y<c]
        path.append((x,a,height(profile,a)))
        house.poly(path if sign>0 else path[::-1],'clapboard',mint)

    # Each facade is drawn looking at its own outside. Wall panels stop
    # at the opening and return to the sash, even in the recessed gallery.
    def wall(x,y,angle,w,h,windows,doors=(),garage=False):
        f=Mesh()
        def part(a,b,l,r,z,t,col=white,slot='paint',skip='b'):
            f.box(a,b,l,r,z,t,slot,col,skip)
        if garage:
            part(0,1.47,0,.17,-.67,.29,stone,'concrete','bdulr')
            part(6.45,w,0,.17,-.67,.29,stone,'concrete','bdulr')
            part(1.47,6.45,0,.17,-.67,.035,stone,'concrete','bdlr')
        else:
            part(0,w,0,.17,-.67,.29,stone,'concrete','bdulr')
        openings=[]
        for u,z in windows:
            openings.append((u,z,.83,1.67,'sash'))
        for u,z in doors:
            openings.append((u,z,4.98 if garage else 1.04,2.19 if garage else 2.1,'bay' if garage else 'door'))
        def panel(a,b,z,t):
            if b-a>.001 and t-z>.001:
                part(a,b,0,.15,z,t,mint,'clapboard','blrud')
        if lod:
            panel(0,w,.04 if garage else .29,h)
        else:
            cuts=sorted({0,w,*[u+k*width/2 for u,z,width,ht,kind in openings for k in (-1,1)]})
            for a,c in zip(cuts,cuts[1:]):
                low=.29
                for u,z,width,ht,kind in sorted(openings,key=lambda o:o[1]):
                    if abs(u-(a+c)/2)<width/2:
                        panel(a,c,low,z)
                        low=z+ht
                panel(a,c,low,h)
        for u,z,width,ht,kind in openings:
            a,c=u-width/2,u+width/2
            t=z+ht
            if lod:
                if kind=="bay":
                    part(a,c,-.08,.15,z-.08,z,stone,"concrete")
                part(a-.07,c+.07,-.035,-.012,z if kind=='bay' else z-.04,t+.06,white,'paint','blrud')
                part(a,c,-.05,-.03,z,t,glass if kind=='sash' else '#bbbeaf','paint','blrud')
                if kind=='door':
                    part(a+.14,c-.14,-.065,-.04,z+.92,t-.16,glass,'glass','blrud')
                if kind!='bay':
                    part(a,c,-.06,-.04,z+.8,z+.85,white,'paint','blrud')
                continue
            if kind!='sash':
                part(a,c,-.08,.16,z-.09,z+.008,stone,'concrete')
            for edge in (a,c):
                part(edge-.048,edge+.048,-.055,.12,z,t)
            part(a-.076,c+.076,-.074,.13,t,t+.093)
            if kind=='sash':
                part(a-.075,c+.075,-.115,.13,z-.064,z)
                part(a,c,.092,.155,z,t,glass,'glass','blrud')
                for edge in (a+.065,c-.065):
                    part(edge-.021,edge+.021,.042,.104,z+.01,t-.012,shadow)
                part(a+.04,c-.04,.023,.097,z+.81,z+.866)
                part(a+.04,c-.04,.03,.10,z+.007,z+.045)
            elif kind=='bay':
                part(a,c,.088,.16,z,t,'#dae1cf')
                for j in range(1,5):
                    part(a+.04,c-.04,.047,.095,z+.43*j,z+.43*j+.028,shadow)
                for j in range(6):
                    l=a+.14+j*.79
                    part(l,l+.66,.052,.09,z+1.43,z+1.63,glass,'glass')
            else:
                part(a,c,.064,.16,z,t,shadow if z>3 else white,'paint','blrud')
                part(a+.16,c-.16,.018,.079,z+.84,t-.16,glass,'glass')
                for dz in (.88,1.42,1.9):
                    part(a+.14,c-.14,-.012,.052,z+dz,z+dz+.033)
                for dx in (-.17,.17):
                    part(u+dx-.012,u+dx+.012,-.01,.05,z+.86,t-.14)
                    part(u+dx-.136,u+dx+.136,.023,.079,z+.13,z+.72,'#e2e0d4')
                f.tube((a+.112,.07,z+.93),(a+.112,-.07,z+.93),.036,n=8,slot='metal',color='#b29257')
                part(a-.26,a-.14,-.11,.02,z+1.55,z+1.86,shadow)
                part(a-.241,a-.159,-.132,-.10,z+1.61,z+1.8,'#ffeac6')
        for l in (0,w-.115):
            part(l+.008,l+.107,-.03,.075,.284,h-.005,white,skip="bd")
        house.add(f,(x,y,0),angle)

    two=lambda xs:[(x,z) for x in xs for z in (.99,3.82)]
    wall(-8.47,-5.03,0,6.33,height(north,-5.03),[(1.43,.84),(4.91,.84)])
    wall(-2.14,-3.43,0,5.91,height(main,-3.43),two([1.04,2.89]),[(4.99,.51),(4.99,3.35)])
    wall(3.77,-6.1,0,4.36,5.94,two([1.22,3.13]))
    wall(-8.47,4.47,-pi/2,9.5,2.9,[(8.48,.81)],[(3.96,.04)],True)
    end(-8.47,-5.03,4.47,north,-1,2.9)
    end(-2.14,-3.43,4.47,main,-1,4.13)
    end(-2.14,-5.03,-3.43,north,1,-.6)
    wall(8.13,-6.1,pi/2,10.57,5.54,two([2.48,5.84,8.95]))
    end(8.13,-5.52,4.47,main,1,5.54)
    # Projecting gable, including the short returns out to the valley.
    def underside(x):
        return 8.50-1.115*abs(x-6.06)
    house.poly([(3.77,-6.1,5.94),(8.13,-6.1,5.94),(8.13,-6.1,underside(8.13)),
                (6.06,-6.1,8.5),(3.77,-6.1,underside(3.77))],'clapboard',mint)
    wall(3.77,-3.43,-pi/2,2.67,underside(3.77),[])
    x=8.13
    e=underside(x)
    y=-5.52+(e-5.81)/(.69/1.8)
    path=[(x,-6.1,5.54),(x,-5.52,5.54),(x,-5.52,5.81),(x,y,e),(x,-6.1,e)]
    house.poly(path,'clapboard',mint)
    wall(8.13,4.47,pi,10.27,height(main,4.47),[(1.55,1),(4.12,1),(1.55,3.62),(4.12,3.62),(6.85,3.62),(9,3.62)])
    wall(-2.14,4.47,pi,6.33,height(north,4.47),two([1.42,4.8]))
    wall(2.18,5.36,pi,4.19,height([(4.12,3.53),(5.68,3.13)],5.36),[(1.02,1),(2.1,1),(3.18,1)])
    for x,sg in [(-2.01,-1),(2.18,1)]:
        end(x,4.47,5.36,[(4.12,3.53),(5.68,3.13)],sg,-.52)
    # Octagonal attic light.
    for radius,v,col in [(.335,-6.12,white),(.26,-6.15,glass)]:
        house.tube((6.06,v+.04,7.34),(6.06,v,7.34),radius,n=8,color=col)
    # Gallery. The first-floor rail stops at the full width of the stair.
    box(-2.12,3.74,-5.482,-3.40,-.55,.485,'brick','#795744')
    trim(-2.15,3.75,-5.51,-3.41,.45,.51)
    trim(-2.15,3.75,-5.49,-3.41,3.11,3.35)
    stations=[-2.03,.04,2.0,3.66]
    for z,t in [(.51,3.11),(3.35,5.81)]:
        trim(-2.13,3.75,-5.45,-5.24,t-.126,t+(.119 if z>1 else .015))
        for x in stations:
            box(x-.072,x+.072,-5.42,-5.27,z,t-.09,'paint',white,'du')
            if not lod:
                for size,h in [(.102,z-.012),(.11,t-.23)]:
                    trim(x-size,x+size,-5.345-size,-5.345+size,h,h+.119)
                for sign in (-1,1):
                    if x+sign*.37< -2.13 or x+sign*.37>3.76:continue
                    house.tube((x,-5.345,t-.49),(x+sign*.42,-5.345,t-.096),.04,n=7,color=white)
        endx=2.0 if z<1 else 3.66
        for h in (.12,.87):
            trim(-2.03,endx,-5.39,-5.3,z+h,z+h+.065)
            trim(-2.07,-1.99,-5.345,-3.43,z+h,z+h+.065)
        if not lod:
            for a,c in zip(stations,stations[1:]):
                if c>endx:break
                for j in range(1,14):
                    u=a+(c-a)*j/14
                    trim(u-.018,u+.018,-5.365,-5.325,z+.18,z+.88)
            for j in range(13):
                v=-5.19+.135*j
                trim(-2.05,-2.01,v-.018,v+.018,z+.18,z+.88)
    for j in range(2):
        box(2.09+.006*j,3.55-.006*j,-6.21+.35*j,-5.86+.395*j,-.27-.01*j,.155+.177*j,'concrete',stone)
    # Concrete apron slopes from the garage sill to the north drive.
    for a,c,h,k in [(-2.03,.51,-.071,-.061),(.51,3.05,-.061,-.061)]:
        house.poly([(-10.12,a,h),(-8.55,a,.04),(-8.55,c,.04),(-10.12,c,k)],'concrete',stone)
    for v,direction,h in [(-2.03,1,-.071),(3.05,-1,-.061)]:
        edge=[(-10.12,v,-.27),(-8.55,v,-.27),(-8.55,v,.04),(-10.12,v,h)]
        house.poly(edge if direction>0 else edge[::-1],'concrete',stone)
    if not lod:
        for x,y,z in [(-8.36,-5.09,2.99),(8.06,4.53,5.65),(-8.39,4.53,5.76),(3.73,-5.98,5.97)]:
            house.tube((x,y,-.4),(x,y,z),.049,n=8,color=white)
        box(7.94,8.23,1.25,1.66,.99,1.58,'metal','#818882')
        house.tube((8.18,1.45,-.36),(8.18,1.45,1.1),.042,n=8,color=shadow)
        house.tube((4.7,2.33,7.11),(4.7,2.33,7.82),.11,n=10,color=shadow)
    m.add(house,yaw=atan2(-.995186,.098))
