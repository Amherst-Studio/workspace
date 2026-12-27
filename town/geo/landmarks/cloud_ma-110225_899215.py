"""Middle Street, 1829 story-and-a-half with a banked west ell.
Measured plan and roof from the 2024 cut. Designed elevations, see the side notes.
"""
from math import atan2,hypot
from mesh import Mesh

IDS=['ma-110225_899215']
NAME='cloud_ma-110225_899215'

def build(b,lod,m,pieces):
    model=Mesh()
    skin,body,trim,accent='clapboard','#e1d8bd','#faf2da','#355149'
    roof,cover='roof_asphalt','#757879'

    def wall(a,b,h,openings,base=.32):
        """Cut bays out of the siding and return jambs to the recessed sash."""
        w=Mesh()
        dx,dy=b[0]-a[0],b[1]-a[1]
        length=hypot(dx,dy)
        def face(l,r,z,t,slot,c,y=0):
            if r-l>.001 and t-z>.001:
                w.poly([(l,y,z),(r,y,z),(r,y,t),(l,y,t)],slot,c)
        def beam(l,r,z,t,c=trim,d=.065,slot='paint'):
            w.box(l,r,-d,.012,z,t,slot,c,skip='b')
        face(0,length,-1.65,base,'concrete','#938a7c')
        last=0
        for x,width,z,t,kind in openings:
            l,r=x-width/2,x+width/2
            assert l>=last and r<=length,(a,l,r,length)
            face(last,l,base,h,skin,body)
            face(l,r,base,z,skin,body)
            face(l,r,t,h,skin,body)
            last=r
            glass=kind in ('sash','picture','pair','slider')
            if lod:
                face(l,r,z,t,'glass' if glass else 'wood','#354957' if glass else accent)
                continue
            face(l,r,z,t,'glass' if glass else 'wood','#364e5c' if glass else accent,.15)
            for u in (l,r):
                w.box(u-.047,u+.047,-.056,.16,z,t,'paint',trim,skip='ud')
            beam(l-.07,r+.07,t,t+.11)
            beam(l-.09,r+.09,z-.07,z,trim,.132)
            w.box(l+.05,r-.05,.02,.16,t-.04,t,'wood',trim)
            w.box(l+.05,r-.05,.02,.16,z,z+.035,'wood',trim)
            if glass:
                for f in {'picture':[.21,.79],'pair':[.5],'slider':[.5],'sash':[]}[kind]:
                    u=l+width*f
                    w.box(u-.032,u+.032,.035,.14,z+.041,t-.045,'paint',trim)
                if kind!='slider':
                    mid=z+(t-z)*(.73 if kind=='picture' else .51)
                    w.box(l+.05,r-.05,.07,.133,mid-.03,mid+.03,'paint',trim)
                if kind=='sash':
                    w.box(x-.013,x+.013,.109,.145,mid+.036,t-.05,'paint',trim)
            elif kind=='entry':
                w.box(l+.14,r-.14,.09,.142,t-.81,t-.15,'glass','#567485')
                for u in (l+.12,x+.04):
                    w.box(u,u+width*.32,.10,.139,z+.16,t-1,'paint',accent)
                w.box(r-.16,r-.09,-.014,.134,z+.91,z+1.01,'metal','#ceaa6c')
                w.box(l-.27,r+.27,-.94,-.01,-.5,z-.08,'stone','#a39b8e')
                for j in range(int((z-base+.18)/.18)):
                    w.box(l-.29,r+.29,-1.24-j*.3,-.95-j*.3,-.52,z-.25-j*.17,'stone','#948e84')
                beam(r+.128,r+.268,t-.42,t-.12,'#e1bd83',.14,'lit_glass')
            elif kind=='garage':
                for j in range(1,5):
                    u=z+(t-z)*j/5
                    w.box(l+.05,r-.05,.08,.14,u,u+.03,'metal',trim)
                for j in range(4):
                    u=l+width*(j+.5)/4
                    w.box(u-.23,u+.23,.05,.14,t-.38,t-.11,'glass','#273945')
        face(last,length,base,h,skin,body)
        if not lod:
            beam(.089,.21,base+.1,h,trim,.078)
            beam(length-.21,length-.089,base+.1,h,trim,.078)
            beam(.058,length-.058,base-.024,base+.036,trim,.048)
            if length>5:
                beam(length-.36,length-.26,base+.12,h,'#777773',.112,'metal')
        model.add(w,(*a,0),atan2(dy,dx))

    def plane(*points):
        model.poly(points,roof,cover)
        for a,b in zip(points,points[1:]+points[:1]):
            if not lod:
                model.poly([a,(a[0],a[1],a[2]-.13),(b[0],b[1],b[2]-.13),b],'paint',trim)

    def pitch(l,r,profile,bottom):
        for (y,z),(v,t) in zip(profile,profile[1:]):
            plane((l-.16,y,z),(r+.16,y,z),(r+.16,v,t),(l-.16,v,t))
            for x in (l,r):
                p=[(x,y,bottom),(x,v,bottom),(x,v,t-.005),(x,y,z-.005)]
                model.poly(p if x==r else p[::-1],skin,body)

    pitch(-17.7,-8.1,[(-2.29,5.16),(.95,6.03),(4.34,3.05),(5.69,2.85)],2.76)
    pitch(-8.1,-5.34,[(-2.29,5.21),(.94,6.54),(5.69,4.14)],2.89)
    pitch(-5.34,-2.9,[(-2.29,5.78),(.94,7.16),(5.69,5.01)],2.89)
    pitch(-2.9,-.16,[(-2.29,4.16),(0,5.3),(3.6,3.27)],3.2)
    pitch(-.16,5.35,[(-5.69,3.39),(-2.57,4.1),(0,5.3),(3.6,3.27)],2.66)
    pitch(5.35,15.7,[(-5.75,4.75),(-1.32,7.34),(3.6,4.21)],4.2)
    pitch(8.1,11.9,[(-7.77,3.9),(-5.36,4.99)],3.5)
    wall((15.7,-5.55),(15.7,3.4),4.2,[(1.64,1.03,1.14,2.86,'sash'),(4.48,1.12,.86,3.08,'entry'),(7.32,1.03,1.14,2.86,'sash')],.54)
    wall((15.7,3.4),(5.35,3.4),4.32,[(1.73,1,1.06,2.8,'sash'),(5.14,1,1.06,2.8,'sash'),(8.57,1,1.06,2.8,'sash')])
    wall((5.35,3.4),(-.16,3.4),3.36,[(1.39,.91,1.2,2.56,'sash'),(4,.91,1.2,2.56,'sash')])
    wall((-.16,3.4),(-2.9,3.4),3.36,[(1.39,1.11,1.3,2.86,'sash')])
    wall((-2.9,3.4),(-2.9,5.5),2.89,[(1.08,.83,1.22,2.45,'sash')])
    wall((-2.9,5.5),(-17.7,5.5),2.88,[(2.44,1.6,1.09,2.34,'pair'),(6.15,.96,.31,2.44,'entry'),(9.3,1,1.09,2.4,'sash'),(12.66,1,1.09,2.4,'sash')],.14)
    wall((-17.7,5.5),(-17.7,-2.1),2.76,[(1.65,.93,.65,2.13,'sash'),(4,1.06,.14,2.25,'entry'),(6.24,.93,.65,2.13,'sash')],.02)
    wall((-17.7,-2.1),(-2.9,-2.1),5.27,[(1.65,1,1.02,2.71,'sash'),(5.1,1,1.02,2.71,'sash'),(8.56,1,1.02,2.71,'sash'),(12.5,1.7,1.14,2.65,'pair')])
    wall((-2.9,-2.1),(-.16,-2.1),4.23,[(1.35,1.04,1.05,2.77,'sash')])
    wall((-.16,-2.1),(-.16,-5.55),2.66,[(1.63,1.12,1.11,2.49,'sash')])
    wall((-.16,-5.55),(5.35,-5.55),3.42,[(1.43,1,.51,2.56,'entry'),(3.98,1.04,1.1,2.5,'sash')],.39)
    wall((5.35,-5.55),(8.1,-5.55),4.86,[(1.31,1,1.14,2.86,'sash')])
    wall((8.1,-5.55),(8.1,-7.6),3.5,[(1,.81,1.32,2.61,'sash')])
    wall((8.1,-7.6),(11.9,-7.6),3.96,[(1.9,2.75,1,2.74,'pair')])
    wall((11.9,-7.6),(11.9,-5.55),3.5,[(1,.81,1.32,2.61,'sash')])
    wall((11.9,-5.55),(15.7,-5.55),4.86,[(1.83,1,1.14,2.86,'sash')])
    # Upper lights and dark shutters above the classical surround.
    for y in (-2.81,.38):
        model.box(15.71,15.78,y-.55,y+.55,3.91,5.57,'wood',trim)
        model.box(15.78,15.81,y-.45,y+.45,4,5.47,'glass','#344c57')
        if not lod:
            for z in (4.34,4.73,5.1):
                model.box(15.81,15.85,y-.45,y+.45,z,z+.032,'wood',trim)
            for v in (y-.16,y+.16):
                model.box(15.818,15.86,v-.018,v+.018,4.015,5.455,'wood',trim)
    for y in (-3.91,1.77):
        for d in (-.82,.82):
            model.box(15.72,15.81,y+d-.19,y+d+.19,1.14,2.86,'wood',accent)
    model.box(15.65,16.08,-2.12,-.02,3.24,3.45,'wood',trim)
    model.box(6.86,7.83,-1.9,-.92,6.16,8.08,'brick','#944f3b')
    model.box(6.78,7.91,-1.98,-.84,8.08,8.21,'stone','#b8af99')
    # Clerestory boarding at the stepped barn connection.
    for x0,x1,h in [(-8.1,-5.34,4.22),(-5.34,-2.9,5.09)]:
        model.poly([(x1,5.5,2.88),(x0,5.5,2.88),(x0,5.5,h),(x1,5.5,h)],skin,body)
    model.poly([(-5.34,-2.1,5.27),(-2.9,-2.1,5.27),(-2.9,-2.1,5.86),(-5.34,-2.1,5.86)],skin,body)
    for x in (-15.8,-12.3,-8.95,-5.11):
        model.box(x-.54,x+.54,-2.18,-2.09,3.46,4.51,'wood',trim)
        model.box(x-.45,x+.45,-2.21,-2.18,3.54,4.43,'glass','#394e59')
        model.box(x-.03,x+.03,-2.24,-2.21,3.55,4.42,'wood',trim)
    for j in range(1,7):
        model.box(-18.63-.3*(j+1),-18.64-.3*j, .64,2.36,-1.67,-.03-.19*j,'stone','#887e6d')
    # Close the knee below the main gable at the low link.
    model.poly([(5.35,3.4,3.21),(5.35,-5.55,3.21),(5.35,-5.55,4.2),(5.35,3.4,4.2)],skin,body)
    m.add(model,yaw=.038)
