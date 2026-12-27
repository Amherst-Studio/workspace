"""East field, grey drying shed with a high rail and green shutters.
Measured plan and roof from the 2024 cut. Designed elevations, see the side notes.
"""
from math import atan2,hypot
from mesh import Mesh

IDS=['ma-110486_899147']
NAME='cloud_ma-110486_899147'

def build(b,lod,m,pieces):
    model=Mesh()
    skin,body,trim,accent='board_batten','#938370','#c8c2ac','#405449'
    roof,cover='roof_seam','#a9aeac'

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
            if kind=='entry':
                w.box(l+.14,r-.14,.09,.142,t-.81,t-.15,'glass','#567485')
                for u in (l+.12,x+.04):
                    w.box(u,u+width*.32,.10,.14,z+.16,t-1,'paint',accent)
                w.box(r-.16,r-.09,-.014,.14,z+.91,z+1.01,'metal','#ceaa6c')
                w.box(l-.27,r+.27,-.94,-.01,-.5,z-.08,'stone','#a39b8e')
                for j in range(int((z-base+.18)/.18)):
                    w.box(l-.29,r+.29,-1.24-j*.3,-.95-j*.3,-.52,z-.25-j*.17,'stone','#948e84')
                beam(r+.17,r+.33,t-.42,t-.12,'#e1bd83',.14,'lit_glass')
            elif kind=='vent':
                for j in range(8):
                    u=z+.067+j*(t-z)/8
                    w.box(l+.06,r-.06,-.01,.14,u,u+.052,'wood',body)
            elif kind=='slide':
                beam(l-.26,r+.26,t+.14,t+.23,'#343733',.16,'metal')
                for u in (l+.12,x,r-.12):
                    beam(u-.047,u+.047,z+.06,t-.05,body,.04)
                for u in (l+.15,r-.15):
                    w.tube((u,-.065,z+.18),(x,-.065,t-.14),.065,n=4,slot='wood',color=trim)
        face(last,length,base,h,skin,body)
        if not lod:
            beam(.01,.14,base+.1,h,trim,.078)
            beam(length-.14,length-.01,base+.1,h,trim,.078)
            beam(0,length,base,base+.095,trim,.048)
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
                p=[(x,y,bottom),(x,v,bottom),(x,v,t-.01),(x,y,z-.01)]
                model.poly(p if x==r else p[::-1],skin,body)

    pitch(-23.1,23.1,[(-5.16,5.16),(-.37,8.54),(5.16,5.03)],4.99)
    wall((-23.1,4.95),(-23.1,-4.95),4.99,[(2.9,3.45,.34,4.24,'slide'),(6,.95,1.7,3.9,'vent'),(8.1,.95,1.7,3.9,'vent')],.3)
    wall((23.1,-4.95),(23.1,4.95),4.99,[(1.3,1.1,.22,2.42,'entry'),(5.5,4.8,.21,4.65,'slide')],.16)
    wall((-23.1,-4.95),(23.1,-4.95),5.34,[(1.8+j*3.55,.81,2.92,4.74,'vent') for j in range(13)],.42)
    wall((23.1,4.95),(-23.1,4.95),4.99,[(3.3+j*6.6,3.8,.23,4.48,'slide') if j in (1,5) else (3.3+j*6.6,2.22,2.3,4.44,'vent') for j in range(7)],.17)
    for y in [-4.95,4.95]:
        if not lod:
            model.box(-23,23,y-.085,y+.085,2.62 if y<0 else 4.88,2.74 if y<0 else 5,'wood',accent)
            if y>0: continue
            for j in range(1,26):
                x=-23.1+j*1.777
                model.box(x-.056,x+.056,-5.045,-4.93,.59,2.59,'wood','#726955') 
    model.box(-23.22,23.22,-.51,-.23,8.46,8.59,'metal','#717a79')
    m.add(model,yaw=-.035)
