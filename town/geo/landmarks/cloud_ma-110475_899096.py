"""Kosior, 1978 low hip ranch with a cross ridge behind the hearth.
Measured plan and roof from the 2024 cut. Designed elevations, see the side notes.
"""
from math import atan2,hypot
from mesh import Mesh

IDS=['ma-110475_899096']
NAME='cloud_ma-110475_899096'

def build(b,lod,m,pieces):
    model=Mesh()
    skin,body,trim,accent='clapboard','#988573','#e6ddcb','#383f40'
    roof,cover='roof_asphalt','#85827c'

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

    # Main hip terminates in two short ridges. A transverse gable runs to the garden.
    a=(-11.83,-7.72,3.18)
    b0=(11.41,-7.72,3.18)
    c=(11.41,4.19,3.18)
    d=(-11.83,4.19,3.18)
    u=(-6.13,-1.94,5.49)
    v=(5.71,-1.94,5.49)
    plane(a,b0,v,u)
    plane(b0,c,v)
    plane(c,d,u,v)
    plane(d,a,u)
    plane((-6.06,-1.9,3.1),(-.97,-1.9,5.26),(-.97,11.81,5.26),(-6.06,11.81,3.1))
    plane((-.97,-1.9,5.26),(4,-1.9,3.1),(4,11.81,3.1),(-.97,11.81,5.26))
    model.poly([(3.8,11.6,3.18),(-5.9,11.6,3.18),(-.97,11.6,5.23)],skin,body)
    # Smaller front hip over the projecting sitting room.
    f=(3.5,-10.42,3.12)
    g=(11.45,-10.42,3.12)
    p=(7.45,-6.42,4.66)
    q=(7.45,-2,4.66)
    plane(f,g,p)
    plane(g,(11.45,-2,3.12),q,p)
    plane((3.5,-2,3.12),f,p,q)
    wall((-11.6,-7.5),(-4.4,-7.5),3.26,[(3.6,5.62,.64,2.86,'garage')],.58)
    wall((-4.4,-7.5),(-4.4,-6.3),3.28,[])
    wall((-4.4,-6.3),(3.7,-6.3),3.58,[(2.18,1.12,.59,2.77,'entry'),(3.23,.48,.75,2.75,'sash'),(6.03,2.27,1.15,2.53,'pair')],.38)
    wall((3.7,-6.3),(3.7,-10.2),3.19,[(2.51,1.11,1.19,2.55,'sash')])
    wall((3.7,-10.2),(11.2,-10.2),3.2,[(3.78,4.52,.86,2.61,'picture')])
    wall((11.2,-10.2),(11.2,3.8),3.21,[(2.35,1.08,1.02,2.51,'sash'),(7.11,1.76,1.17,2.52,'pair'),(11.58,1.76,1.17,2.52,'pair')])
    wall((11.2,3.8),(3.8,3.8),3.29,[(1.73,1.7,1.12,2.5,'pair'),(5.45,.78,1.58,2.51,'sash')])
    wall((3.8,3.8),(3.8,11.6),3.19,[(2.4,2.36,1.14,2.43,'pair'),(6,1.31,1.24,2.43,'pair')])
    wall((3.8,11.6),(-5.9,11.6),3.18,[(2.5,2.57,1.02,2.52,'picture'),(6.93,3.16,.74,2.73,'slider')],.64)
    wall((-5.9,11.6),(-5.9,4.1),3.16,[(1.55,1.3,1.12,2.46,'pair'),(5.14,2.07,1.12,2.46,'pair')])
    wall((-5.9,4.1),(-11.6,4.1),3.21,[(1.81,.95,.43,2.49,'entry'),(4.22,1.17,1.5,2.49,'pair')])
    wall((-11.6,4.1),(-11.6,-7.5),3.24,[(2.1,1.16,1.5,2.43,'sash'),(6.52,1.16,1.5,2.43,'sash'),(9.24,1.16,1.5,2.43,'sash')])
    model.box(-4.41,3.73,-7.56,-6.22,2.99,3.2,'wood',accent)
    for x in (-3.91,-.37,3.25):
        model.box(x-.091,x+.091,-7.47,-7.29,-.3,3,'wood',trim)
    model.box(-3.74,-2.62,-2.91,-1.97,4.72,6.64,'brick','#814635')
    model.box(-3.81,-2.55,-2.98,-1.90,6.64,6.78,'concrete','#c8c2af')
    # Drive lip and dark stone veneer below the west bay.
    model.box(-11.04,-4.96,-7.94,-7.51,-.6,.56,'concrete','#a09d91')
    model.box(-11.5,-4.51,-7.58,-7.49,-.94,.5,'stone','#7c7266')
    m.add(model,yaw=-.005)
