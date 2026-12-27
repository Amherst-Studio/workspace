"""Stepped utility range. USGS fixes the three pitches and short east bay.
Storage and garages on the Amherst card suggest this workshop treatment.
Positions of lights, overhead doors and service entry are designed.
"""
import math
from mesh import Mesh

NAME='pomeroy_workshop'
IDS=['toa-15236']


def build(b,lod,m,pieces):
    a=Mesh()
    siding,trim,shingle='#b6b9a6','#e1ddcb','#65625a'
    box=a.box
    def gable(lo,hi,left,peak,right,eave,ridge,over=.24,turn=0):
        """Ridge along local X, including closed soffits and end returns."""
        q=Mesh()
        slope=(ridge-eave)/(peak-left)
        fall=(ridge-eave)/(right-peak)
        profile=[(left-over,eave-over*slope),(peak,ridge),(right+over,eave-over*fall)]
        q.extrude(profile+[(y,z-.135) for y,z in profile[::-1]],lo-(over if lo<0 else 0),hi+(over if hi>7 else 0),
                  'roof_asphalt',shingle)
        for y,z in profile[::2]:
            q.box(lo-(over if lo<0 else 0)+.009,hi+(over if hi>7 else 0)-.009,y-.053,y+.053,z-.18,z+.035,'paint',trim)
        for end,s in ((lo,-1),(hi,1)):
            if s<0 and lo>0:continue
            q.extrude([(left,eave-.17),(peak,ridge-.13),(right,eave-.17)],
                      end-s*.008,end-s*.09,'clapboard',siding)
            if not lod:
                if s==1 and hi<7:continue
                profile=[(left-over-.022,eave-over*slope),(peak,ridge),(right+over+.022,eave-over*fall)]
                q.extrude([(y,z+.009) for y,z in profile]+[(y,z-.19) for y,z in profile[::-1]],
                          end+s*(over-.033),end+s*(over+.045),'paint',trim)
        a.add(q,yaw=math.radians(turn))

    # All three front planes lie on the same slope.
    for l,r,y,ridge in [(-6.24,2.38,4.75,4.56),(2.38,4.54,3.8,4.36),(4.54,7.11,1.79,3.94)]:
        gable(l,r,-4.2,(y-4.2)/2,y,2.7,ridge,.18)
        box(l,r,-4.2,y,-1.15,2.56,'clapboard',siding,skip="du" + ("l" if l>0 else ""))
        if not lod:
            box(l+.012,r-.012,y,y+.04,-.4,.22,'block','#8c887d')
    for x in (-4.1,.16,3.44,5.84):
        width=1.57 if x<2 else .56
        box(x-width-.08,x+width+.08,-4.285,-4.2,.08,2.42,'paint',trim)
        box(x-width,x+width,-4.305,-4.285,.13,2.32,'metal_panel','#637672')
        if not lod:
            for j in range(5 if x<2 else 2):
                u=x+(j-(2 if x<2 else .5))*.58
                box(u-.244,u+.244,-4.33,-4.305,1.55,1.96,'paint',trim)
                box(u-.205,u+.205,-4.346,-4.33,1.59,1.92,'glass','#394952')
            for z in ([.51,1,1.48,2.05] if x<2 else [.33,1.28]):
                box(x-width,x+width,-4.34,-4.305,z,z+.025,'metal','#464d4a')
            u=x if x<2 else x+.4
            box(u-.095,u+.095,-4.395,-4.31,.86,.92,'metal','#bbb6a7')
            box(x-width-.09,x+width+.09,-4.69,-4.19,-.31,.12,'concrete','#aaa79b')
    for x in (-6.06,-1.98,2.21,6.94):
        box(x-.08,x+.08,-4.35,-4.2,.09,2.54,'wood',trim)
        if not lod:
            box(x-.14,x+.14,-4.42,-4.35,1.9,2.24,'metal','#374842')
            box(x-.1,x+.1,-4.48,-4.42,1.95,2.16,'lit_glass','#f4dfae')
    for x,y,angle,n in [(7.11,-4.2,90,2),(-6.24,4.75,-90,3),(2.38,4.75,180,3)]:
        f=Mesh()
        for j in range(n):
            u=1.47+j*2.82
            f.box(u-.64,u+.64,-.083,0,1.18,2.12,'wood',trim)
            f.box(u-.57,u+.57,-.096,-.083,1.26,2.04,'glass','#465456')
            if not lod:
                for v in (u-.19,u+.19):
                    f.box(v-.022,v+.022,-.124,-.096,1.26,2.04,'wood',trim)
                f.box(u-.69,u+.69,-.16,-.04,1.12,1.18,'paint',trim)
        if angle!=180:
            u=2.98 if n==2 else 4.47
            f.box(u-.46,u+.46,-.065,.01,2.86,3.41,'metal','#47504d')
            if not lod:
                for j in range(5):
                    z=2.91+j*.105
                    f.box(u-.45,u+.45,-.12,-.065,z,z+.04,'paint',trim)
        a.add(f,(x,y,0),math.radians(angle))
    if not lod:
        box(5.16,6.59,1.79,1.88,1.26,2.16,"paint",trim)
        box(5.24,6.51,1.88,1.91,1.34,2.08,"glass","#394952")
        for u in (5.67,6.08):
            box(u-.027,u+.027,1.91,1.95,1.34,2.08,"paint",trim)
        box(2.85,3.53,3.8,4.01,.89,1.74,'metal','#80837c')
        for x in (3,3.34):
            a.tube((x,3.9,-.3),(x,3.9,.89),.036,n=6,slot='metal',color='#636862')
    m.add(a,yaw=math.radians(1.4))
