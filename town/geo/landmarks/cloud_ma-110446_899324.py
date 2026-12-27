"""Maple, split ridgelines on a 1957 ranch with a masonry hearth.
Measured plan and roof from the 2024 cut. Designed elevations, see the side notes.
"""
from math import atan2,hypot
from mesh import Mesh

IDS=['ma-110446_899324']
NAME='cloud_ma-110446_899324'

def build(b,lod,m,pieces):
    model=Mesh()
    skin,body,trim,accent='wall_shingle','#b59b75','#eadfc1','#3d5349'
    roof,cover='roof_asphalt','#5d6164'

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

    pitch(-16.9,-2.9,[(-8,3.16),(-3.72,5.09),(1.52,2.94)],2.93)
    pitch(-2.9,3.58,[(-8,3.17),(-4.2,5.07),(-1.44,6.41),(7.18,2.87)],2.86)
    pitch(3.58,13.6,[(-4.08,3.12),(2.15,6.47),(9.56,2.62)],2.61)
    pitch(8.5,12,[(9.32,2.65),(11.98,2.32)],2.31)
    wall((-16.9,-7.8),(3.58,-7.8),3.22,[(2,1.72,1.24,2.53,'pair'),(5.7,1.72,1.24,2.53,'pair'),(9.9,1,.57,2.69,'entry'),(14.25,3.56,.97,2.61,'picture'),(18.7,1.17,1.16,2.56,'sash')],.41)
    wall((3.58,-7.8),(3.58,-3.9),2.86,[(1.75,1.28,1.51,2.43,'pair')])
    wall((3.58,-3.9),(13.6,-3.9),3.18,[(2.4,2.94,1.02,2.57,'picture'),(6.6,1.14,.59,2.71,'entry'),(8.61,.8,1.16,2.56,'sash')],.44)
    wall((13.6,-3.9),(13.6,9.4),2.61,[(2.81,2.04,1.07,2.39,'pair'),(7,3.32,.2,2.38,'garage'),(10.91,3.32,.19,2.37,'garage')],.16)
    wall((13.6,9.4),(12,9.4),2.69,[])
    wall((12,9.4),(12,11.8),2.31,[(1.2,.86,1.1,2,'sash')])
    wall((12,11.8),(8.5,11.8),2.34,[(1.72,2.36,.95,2.11,'pair')])
    wall((8.5,11.8),(8.5,9.4),2.31,[(1.19,.92,.09,2.14,'entry')],.04)
    wall((8.5,9.4),(3.58,9.4),2.69,[(2.48,1.93,1.24,2.29,'pair')])
    wall((3.58,9.4),(3.58,7),2.61,[])
    wall((3.58,7),(-2.9,7),2.94,[(2.19,2.81,.37,2.46,'slider'),(5.18,.94,1.53,2.43,'sash')])
    wall((-2.9,7),(-2.9,1.3),2.86,[(2.55,2.24,1.2,2.41,'pair')])
    wall((-2.9,1.3),(-16.9,1.3),3.01,[(2.42,1.8,1.14,2.4,'pair'),(5.8,.75,1.61,2.43,'sash'),(9.22,1.78,1.11,2.44,'pair'),(12.41,1.01,1.11,2.44,'sash')])
    wall((-16.9,1.3),(-16.9,-7.8),2.93,[(2,1.02,1.21,2.39,'sash'),(6.66,1.02,1.21,2.39,'sash')])
    model.box(-10,-8.8,-7.94,-7.76,-.5,3.43,'brick','#975943')
    model.box(-9.85,-8.95,-7.91,-7.15,3.41,5.83,'brick','#975943')
    model.box(-9.94,-8.86,-8,-7.06,5.83,5.97,'stone','#beb39b')
    model.box(-8.39,-5.46,-9.08,-7.72,2.93,3.07,'wood',accent)
    for x in (-8.2,-5.68):
        model.box(x-.072,x+.072,-8.98,-8.84,-.6,2.93,'wood',trim)
    m.add(model,yaw=-.0255)
