"""USGS steep core and two shallow outshots. Amherst card 4155, first sketch,
supports the house rather than the parcel's other apartment ranges.
Designed front sash spacing, side stair, rain goods and chimney finish.
"""
import math
from mesh import Mesh

NAME="pomeroy_farmhouse"
IDS=["toa-15217"]


def build(b,lod,m,pieces):
    a=Mesh()
    box=a.box
    siding,trim,shingle,accent,glass=('#c7c5b2', '#eae6d9', '#826c5c', '#744239', '#435661')

    def wall(x,y,angle,length,height,openings,slot='clapboard',color=siding):
        """Opening stations measured from the left as viewed outside."""
        f = Mesh()
        def face(l,r,z,t,depth,material,tint):
            if r-l>.001 and t-z>.001:
                f.poly([(l,depth,z),(r,depth,z),(r,depth,t),(l,depth,t)],material,tint)
        face(0,length,-1.2,.14,0,'concrete','#938e83')
        last=0
        for u,w,z,h,kind in sorted(openings):
            l,r,t=u-w/2,u+w/2,z+h
            below=[v+k for j,_,v,k,_ in openings if j==u and v<z]
            assert (below or l>=last) and r<=length and t<=height,(u,l,r,last,height)
            face(last,l,.14,height,0,slot,color)
            face(l,r,max(below or [.14]),z,0,slot,color)
            if not any(j==u and v>z for j,_,v,_,_ in openings):
                face(l,r,t,height,0,slot,color)
            last=r
            door=kind=='door'
            face(l,r,z,t,.105,'wood' if door else 'glass',accent if door else glass)
            if lod:
                face(l-.06,l,z,t,-.02,'paint',trim)
                face(r,r+.06,z,t,-.02,'paint',trim)
                continue
            for j in (l,r):
                f.box(j-.048,j+.048,-.055,.115,z,t,'paint',trim)
            f.box(l-.069,r+.069,-.075,.12,t,t+.091,'paint',trim)
            f.box(l-.074,r+.074,-.12,.12,z-.067,z,'paint',trim)
            if door:
                face(l+.14,r-.14,z+.94,t-.16,.085,'glass',glass)
                for j in (l+.26,r-.26):
                    f.box(j-.137,j+.137,.067,.102,z+.16,z+.78,'wood',accent)
                f.box(r-.19,r-.105,-.02,.102,z+.89,z+1.13,'metal','#b29765')
                f.box(r-.32,r-.117,-.07,-.02,z+.98,z+1.02,'metal','#dec48f')
                f.box(r+.13,r+.31,-.12,0,z+1.51,z+1.85,'metal','#454640')
                f.box(r+.16,r+.28,-.17,-.12,z+1.56,z+1.78,'lit_glass','#f6dea3')
            else:
                if kind!='fixed':
                    f.box(l+.04,r-.04,.008,.101,z+h*.5-.028,z+h*.5+.028,'wood',trim)
                for j in range(1,int(kind) if kind!='fixed' else 1):
                    v=l+j*w/int(kind)
                    f.box(v-.018,v+.018,.042,.097,z+.01,t-.01,'paint',trim)
        face(last,length,.14,height,0,slot,color)
        if not lod:
            for v in (.068,length-.068):
                f.box(v-.06,v+.06,-.044,.023,.14,height,'paint',trim)
        a.add(f,(x,y,0),math.radians(angle))

    def gable(lo,hi,left,peak,right,eave,ridge,over=.24,turn=0):
        """Ridge along local X, including closed soffits and end returns."""
        q=Mesh()
        slope=(ridge-eave)/(peak-left)
        fall=(ridge-eave)/(right-peak)
        profile=[(left-over,eave-over*slope),(peak,ridge),(right+over,eave-over*fall)]
        q.extrude(profile+[(y,z-.135) for y,z in profile[::-1]],lo-over,hi+over,
                  'roof_asphalt',shingle)
        for y,z in profile[::2]:
            q.box(lo-over+.009,hi+over-.009,y-.053,y+.053,z-.18,z+.012,'paint',trim)
        for end,s in ((lo,-1),(hi,1)):
            q.extrude([(left,eave-.17),(peak,ridge-.13),(right,eave-.17)],
                      end-s*.009,end-s*.09,'clapboard',siding)
            if not lod:
                profile=[(left-over-.022,eave-over*slope),(peak,ridge),(right+over+.022,eave-over*fall)]
                q.extrude([(y,z+.009) for y,z in profile]+[(y,z-.19) for y,z in profile[::-1]],
                          end+s*(over-.032),end+s*(over+.045),'paint',trim)
        a.add(q,yaw=math.radians(turn))


    # Shallow full-width front room, older two-storey core and narrow rear.
    gable(-3.38,5.52,-3.85,0,3.85,5.17,8.34,.28,90)
    for side in (-1,1):
        x=3.85*side
        wall(x,-3.38 if side>0 else 5.52,90*side,8.9,5.03,
             [(u,1.04,z,1.34,2) for u in (1.52,4.38,7.42) for z in (1.01,3.35)])
    wall(-3.85,-3.38,0,7.7,5.013,[])
    wall(3.85,5.52,180,7.7,5.013,[])
    for y,s in ((-3.38,-1),(5.52,1)):
        for x in (-.79,.79):
            box(x-.52,x+.52,y-s*.024,y+s*.096,5.24,6.69,'wood',trim)
            box(x-.44,x+.44,y+s*.096,y+s*.12,5.33,6.6,'glass',glass)
            if not lod:
                box(x-.44,x+.44,y+s*.12,y+s*.16,5.94,6,'paint',trim)
                box(x-.017,x+.017,y+s*.12,y+s*.155,5.35,6.58,'paint',trim)
                box(x-.56,x+.56,y,y+s*.21,5.17,5.24,'wood',trim)
    a.extrude([(-7.73,3.16),(-3.3,3.9),(-3.3,3.75),(-7.73,3.01)],-4.13,4.13,'roof_asphalt',shingle)
    wall(-3.85,-7.43,0,7.7,3.08,[(1.34,1.15,.96,1.5,3),(3.75,1.06,.39,2.1,'door'),(6.26,1.15,.96,1.5,3)])
    a.extrude([(5.43,3.9),(7.64,3.1),(7.64,2.94),(5.43,3.74)],-3.94,4.08,'roof_asphalt',shingle)
    wall(3.85,7.3,180,7.47,3.12,[(1.68,1.22,1.06,1.25,2),(5.31,1.27,1.12,1.19,2)])
    for s in (-1,1):
        x=3.85*s
        wall(x,-7.43 if s>0 else -3.38,s*90,4.05,3.08,[(2,1.07,.92,1.46,2)])
        a.extrude([(-7.43,3.05),(-3.39,3.05),(-3.39,3.76)],x-.012*s,x-.08*s,'clapboard',siding)
        x=3.85 if s>0 else -3.62
        wall(x,5.52 if s>0 else 7.3,s*90,1.78,3.12,[(.91,1,.43,2.08,'door')] if s>0 else [(.91,.75,1.26,1,2)])
        a.extrude([(5.53,3.09),(7.3,3.09),(5.53,3.74)],x-.012*s,x-.08*s,'clapboard',siding)
    for y,z in ((-7.73,3.01),(7.64,2.94)):
        box(-4.05,4.05,y-.05,y+.05,z-.07,z+.15,'paint',trim)
    box(-1.06,.86,-8.48,-7.43,-.45,.34,'concrete','#aba594')
    box(-1.1,.9,-8.84,-8.48,-.46,.17,'stone','#a59e8b')
    box(3.85,4.8,5.71,7.11,-.46,.38,'concrete','#afa999')
    box(4.8,5.15,5.71,7.11,-.43,.21,'concrete','#a29d92')
    box(.07,.52,.98,1.45,7.16,9.19,'brick','#8f5946')
    box(.02,.57,.93,1.50,9.19,9.36,'stone','#a8a195')
    if not lod:
        for x in (-.96,.76):
            for y,z in ((-8.71,.17),(-7.66,.34)):
                box(x-.048,x+.048,y-.048,y+.048,z,z+.91,'paint',trim)
            a.tube((x,-8.8,1.07),(x,-7.58,1.27),.061,n=6,slot='wood',color=trim)
        for x in (-3.61,3.61):
            box(x-.055,x+.055,-7.56,-7.45,.23,2.85,'metal',trim)
            a.tube((x,-7.505,2.8),(x,-7.73,3.03),.07,n=6,slot='metal',color=trim)
        for x in (-2.51,2.41):
            for s in (-1,1):
                u=x+s*.82
                box(u-.16,u+.16,-7.51,-7.43,.94,2.48,'wood','#40554e')
                for z in (1.05,2.27):
                    box(u-.166,u+.166,-7.54,-7.51,z,z+.09,'wood','#52685d')
    m.add(a,yaw=math.radians(3.1))
