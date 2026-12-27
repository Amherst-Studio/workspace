"""The MassGIS images and 3DEP show a small hip on the north pitch.
The town deck and parcel common building suggest a shared entrance.
Designed the doors, screens, rail spacing and service windows.
"""
import math
from mesh import Mesh

NAME="pomeroy_common_room"
IDS=["toa-15233"]


def build(b,lod,m,pieces):
    a=Mesh()
    box=a.box
    siding,trim,shingle,accent,glass=('#d4c5a8', '#f0ebdc', '#927b69', '#315a62', '#425465')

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
            assert l>=last and r<=length and t<=height,(u,l,r,last,height)
            face(last,l,.14,height,0,slot,color)
            face(l,r,.14,z,0,slot,color)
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
            for v in (.061,length-.061):
                f.box(v-.06,v+.06,-.044,.012,.14,height,'paint',trim,skip='du')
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
                      end,end-s*.09,'clapboard',siding)
            if not lod:
                profile=[(left-over-.022,eave-over*slope),(peak,ridge),(right+over+.022,eave-over*fall)]
                q.extrude([(y,z+.009) for y,z in profile]+[(y,z-.19) for y,z in profile[::-1]],
                          end+s*(over-.024),end+s*(over+.045),'paint',trim)
        a.add(q,yaw=math.radians(turn))


    gable(-6.5,8.09,-4.82,.09,5,2.81,5.61,.26)
    # Lower west return has the same front pitch and a shorter reverse pitch.
    a.extrude([(-5.08,2.65),(-.81,5.1),(3.48,2.64),(3.48,2.49),
               (-.81,4.95),(-5.08,2.5)],-8.67,-6.43,'roof_asphalt',shingle)
    a.extrude([(-4.82,2.64),(-.81,4.98),(3.23,2.64)],-8.41,-8.32,'clapboard',siding)
    # North cross hip. The valleys die into the long ridge.
    p=(-2.4,.68,5.31)
    q=(-2.4,2.72,5.31)
    l=(-6.47,5.24,2.59)
    r=(1.94,5.24,2.59)
    for points in ((p,q,l),(q,r,l),(p,r,q)):
        a.poly(points,'roof_asphalt',shingle)
    wall(-8.41,-4.82,0,16.5,2.68,[(1.36,1,.93,1.36,2),(3.19,1.16,.86,1.43,2),
         (4.87,1.13,.45,2.08,'door'),(6.55,1.16,.86,1.43,2),(9.62,1.23,.83,1.51,2),
         (11.06,1.23,.83,1.51,2),(14.36,1.74,.93,1.36,3)])
    wall(8.09,-4.82,90,9.82,2.68,[(1.9,1.15,.91,1.4,2),(4.91,2.24,.86,1.48,3),(7.92,1.15,.91,1.4,2)])
    wall(8.09,5,180,14.59,2.68,[(1.55,1.01,.95,1.28,2),(4.66,1.05,.25,2.1,'door'),
         (7.21,.83,1.43,.79,1),(8.37,.83,1.43,.79,1),(12.15,1.63,1,1.25,2)])
    wall(-6.5,5,-90,1.77,2.68,[])
    wall(-6.5,3.23,180,1.91,2.68,[(.96,.87,1.33,.88,1)])
    wall(-8.41,3.23,-90,8.05,2.68,[(1.67,1.07,1,1.29,2),(5.14,1.12,.93,1.36,2),(6.52,1.12,.93,1.36,2)])
    box(-6.28,-.75,-6.35,-4.82,.21,.41,'wood','#886b51')
    box(-4.43,-2.65,-6.72,-6.35,-.32,.22,'wood','#917560')
    box(2.68,4.15,5,5.88,-.45,.21,'concrete','#a8a397')
    for x in (-6.16,-.87):
        box(x-.065,x+.065,-5.11,-4.96,-.46,.21,'wood','#756248')
    for l,r in ((-6.24,-4.48),(-2.6,-.8)):
        for x in (l,r):
            box(x-.055,x+.055,-6.34,-6.23,-.37,1.36,'wood',trim)
        for z in (.55,1.27):
            box(l,r,-6.32,-6.25,z,z+.075,'wood',trim)
        if not lod:
            for j in range(1,11):
                x=l+(r-l)*j/11
                box(x-.022,x+.022,-6.31,-6.26,.625,1.27,'wood',trim)
    for x in (-6.24,-.8):
        box(x-.046,x+.046,-6.23,-4.82,1.27,1.345,'wood',trim)
        if not lod:
            for j in range(9):
                y=-6.17+j*.15
                box(x-.022,x+.022,y,y+.044,.41,1.27,'wood',trim)
    if not lod:
        for j in range(3):
            x=-4.42+j*1.18
            z=5.555-.56*2.35
            a.extrude([(-2.84,z-.32),(-1.86,z+.22),(-1.86,z+.38),(-2.84,z-.16)],
                      x-.42,x+.42,'metal','#655e54')
            a.extrude([(-2.77,z-.128),(-1.93,z+.33),(-1.93,z+.38),(-2.77,z-.078)],
                      x-.36,x+.36,'glass','#94a3a5')
        for x in (-5.87,7.77):
            box(x-.055,x+.055,5,5.13,.19,2.52,'metal',trim)
            a.tube((x,5.07,2.51),(x,5.27,2.61),.067,n=6,slot='metal',color=trim)
        for x,y,s in ((8.09,.05,1),(-8.41,-.81,-1)):
            box(x-s*.018,x+s*.09,y-.73,y+.73,3.12,4.12,'wood',trim)
            box(x+s*.09,x+s*.11,y-.65,y+.65,3.21,4.03,'metal','#65594e')
            for j in range(7):
                z=3.26+j*.11
                box(x+s*.11,x+s*.19,y-.65,y+.65,z,z+.055,'wood',trim)
    m.add(a,yaw=math.radians(1.6))
