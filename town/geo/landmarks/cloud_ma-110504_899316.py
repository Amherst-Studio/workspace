"""Maple, 1950 ranch with a low breezeway and broad living-room light.
Measured plan and roof from the 2024 cut. Designed elevations, see the side notes.
"""
from math import atan2,hypot
from mesh import Mesh

IDS=['ma-110504_899316']
NAME='cloud_ma-110504_899316'

def build(b,lod,m,pieces):
    model=Mesh()
    skin,body,trim,accent='clapboard','#a4b6ad','#f2ebd9','#804333'
    roof,cover='roof_asphalt','#666662'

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

    pitch(-11.8,-4,[(-4.19,3.13),(-.58,5.1),(4.72,2.77)],2.76)
    pitch(-4,-1.5,[(-4.17,3.35),(-2.1,4.61),(4.68,2.22)],2.21)
    pitch(-1.5,11.2,[(-5.11,3.15),(-.89,5.56),(4.71,2.77)],2.76)
    wall((-11.8,-4),(-4,-4),3.18,[(2.25,3.25,.28,2.55,'garage'),(6,1.63,1.33,2.48,'pair')],.26)
    wall((-4,-4),(-1.5,-4),3.41,[(1.26,1.02,.49,2.63,'entry')],.25)
    wall((-1.5,-4),(-1.5,-4.9),2.76,[])
    wall((-1.5,-4.9),(11.2,-4.9),3.22,[(2.81,3.66,.81,2.52,'picture'),(7.44,1.52,1.14,2.49,'pair'),(10.57,1.52,1.14,2.49,'pair')])
    wall((11.2,-4.9),(11.2,4.5),2.76,[(2.7,1.1,1.18,2.54,'sash'),(7,1.1,1.18,2.54,'sash')])
    wall((11.2,4.5),(-1.5,4.5),2.87,[(2,1.82,1.13,2.4,'pair'),(5,.76,1.58,2.4,'sash'),(9,2.6,.4,2.46,'slider')])
    wall((-1.5,4.5),(-4,4.5),2.28,[(1.2,1.48,1.2,2.02,'pair')])
    wall((-4,4.5),(-11.8,4.5),2.87,[(2,1,.34,2.48,'entry'),(5.7,1.75,1.48,2.48,'pair')],.18)
    wall((-11.8,4.5),(-11.8,-4),2.76,[(2.2,1.4,1.35,2.4,'pair'),(5.3,1.4,1.35,2.4,'pair')])
    # Shallow eyebrow and iron porch supports on the recessed link.
    model.box(-4.05,-1.57,-5.19,-3.89,2.83,2.99,'metal',accent)
    for x in (-3.86,-1.78):
        model.box(x-.044,x+.044,-5.12,-5.04,-.3,2.83,'metal','#383d3c')
    model.box(3.68,4.46,-1.77,-.99,4.68,6.12,'brick','#974e39')
    model.box(3.61,4.53,-1.84,-.92,6.12,6.24,'stone',trim)
    m.add(model,yaw=-.006)
