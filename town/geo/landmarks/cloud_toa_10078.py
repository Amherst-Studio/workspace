"""Pray Street lot, long office range against the cemetery.
MEASURED USGS Western B24. Two cross roofs intersect a stepped longitudinal ridge.
FOUND Amherst assessor oblique (gis.amherstma.gov/images/cards/248.pdf), foreground.
INFERRED parking elevation and south end. MADE UP concealed joinery and service details.
"""
import math
import numpy as np
from mesh import Mesh

NAME='cloud_toa_10078'
IDS=['toa-10078']
SLATE='#75716d'
WHITE='#ebe8de'
BRICK='#8d5968'
SASH='#d7d4ca'
PANE='#36454a'
RED='#801124'


def build(b,lod,m,pieces):
    q=Mesh()
    a=math.radians(48.5)
    c,s=math.cos(a),math.sin(a)
    ring=np.array(b['ring'])@[[c,-s],[s,c]]
    # The roof spans the narrow recesses, but the two-storey walls turn at each one.
    for i,(p,r) in enumerate(zip(ring,np.roll(ring,-1,axis=0))):
        dx,dy=r-p
        length=math.hypot(dx,dy)
        x=(r[0]+p[0])/2
        h=5.57 if x<-15 else 5.42 if x<0 else 5.08
        base=.18 if x<-24 else -.1 if x<-3 else -.31 if x<12 else -.53
        face=Mesh()
        def panel(l,u,z,t,d,slot,col):
            face.poly([(l,d,z),(u,d,z),(u,d,t),(l,d,t)],slot,col)
        panel(0,length,-.94,base+.15,0,'concrete','#928e87')
        panel(0,length,base+.15,2.61,0,'brick',BRICK)
        panel(0,length,2.61,h,0,'clapboard' if i in (24,60,40,42) else 'brick',WHITE if i in (24,60,40,42) else '#8f5c63')
        if not lod:
            face.box(.077,length-.077,-.06,.02,2.55,2.65,'wood',WHITE)
        def bay(u,z,w,height,door=False,lights=False):
            l,t=u-w/2,u+w/2
            panel(l,t,z,z+height,-.031,'paint' if door else 'glass',RED if door else PANE)
            if door:
                # Keep the approach in both LODs, 15 mm below the sill.
                face.box(l-.12,t+.12,-.38,.02,z-.36,z-.015,'concrete','#aaa49b')
            if lod:return
            for v in [l,t]:
                face.box(v-.05,v+.05,-.168,.025,z-.04,z+height+.07,'wood',WHITE)
            for v in [z,z+height]:
                face.box(l-.08,t+.08,-.19,.034,v-.045,v+.045,'wood',SASH)
            if door:
                face.box(l+.045,t-.045,-.064,-.026,z+.07,z+.19,'metal','#b5aa94')
                face.box(l+.1,t-.1,-.072,-.043,z+1.46,z+1.5,'wood',RED)
                face.box(l+.03,l+.2,-.127,.01,z+2.31,z+2.48,'metal','#494847')
                face.box(l+.05,l+.18,-.136,-.07,z+2.19,z+2.34,'lit_glass','#efe2ba')
                face.box(l+.11,t-.11,-.052,-.03,z+.91,z+1.91,'glass',PANE)
                face.box(t-.17,t-.13,-.135,-.04,z+.84,z+1.14,'metal',SASH)
            else:
                face.box(l,t,-.093,-.018,z+height*.48,z+height*.52,'wood',WHITE)
                if lights:
                    for v in (u-w/6,u+w/6):
                        face.box(v-.014,v+.014,-.078,-.015,z,z+height,'wood',WHITE)
        if i in (24,60):
            for j in range(6):
                u=length*(j+.5)/6
                bay(u,3.21,.83,1.32,lights=True)
                door=j in (2,3) if i==24 else j==2
                bay(u,(-.345 if i==24 else -.29) if door else .49,1.07,2.13 if door else 1.37,door)
        elif i in (28,56,34):
            for u in ([.95,2.18,3.39] if length>4 else [.66,1.92]):
                bay(u,2.96,.83,1.14,lights=True)
                bay(u,.36,.86,1.1)
        elif i in (0,83,40,42,41,84):
            count={0:5,83:6,40:3,42:3,41:4,84:3}[i]
            for j in range(count):
                u=(j+.5)*length/count
                door=(i,j) in [(83,3),(42,1),(0,4)]
                bay(u,{0:.165,83:.025,42:-.49}[i] if door else base+.74,1.05,2.11 if door else 1.22,door)
                bay(u,3.13,.9,1.16)
        elif i in (4,8,12,16,20,30,36,46,50,54,64,68,72,76,80):
            bay(length/2,3.02,.83,1.26,lights=True)
            door=i in (12,30,54,68)
            bay(length/2,{12:-.09,30:-.545,54:-.455,68:-.15}[i] if door else base+.69,.94,2.12 if door else 1.36,door)
        q.add(face,(*p,0),math.atan2(dy,dx))
    # Northwest walk. The B24 cross section rises from 2.67 to 3.34 m
    # then drops again over edge 68, beyond the main eave.
    porch=Mesh()
    porch.extrude([(-7.83,2.56),(-5.98,3.23),(-4.19,2.56),(-4.19,2.69),
                   (-5.98,3.36),(-7.83,2.69)],-7.54,-5.51,'roof_asphalt',SLATE)
    porch.extrude([(-7.79,2.52),(-4.23,2.52),(-5.98,3.22)],-7.44,-7.32,'clapboard',WHITE)
    q.add(porch,yaw=-math.pi/2)
    q.box(-7.76,-4.26,5.69,7.42,2.47,2.58,'wood',WHITE)
    for x in (-7.59,-4.42):
        q.box(x-.077,x+.077,7.17,7.33,-.54,2.51,'wood',WHITE)
        q.box(x-.112,x+.112,7.13,7.37,-.58,.02,'concrete','#9b958a')
        if not lod:
            q.box(x-.13,x+.13,7.12,7.38,2.34,2.48,'wood',SASH)
    # Southwest hip, with a separate short ridge stack.
    for pts in [[(-32.24,-6,5.55),(-26.2,0,7.63),(-32.24,6,5.55)],
                [(-32.24,-6,5.55),(-15,-6,5.55),(-15,0,7.63),(-26.2,0,7.63)],
                [(-26.2,0,7.63),(-15,0,7.63),(-15,6,5.55),(-32.24,6,5.55)]]:
        q.poly(pts,'roof_asphalt',SLATE)
    q.poly([(-15,6,5.55),(-15,-6,5.55),(-15,0,7.63)][::-1],'clapboard',WHITE)
    q.box(-32.24,-31.85,-6,6,5.43,5.55,'wood',WHITE)
    for y in [-6,5.77]:
        q.box(-31.85,-15,y,y+.23,5.41,5.54,'wood',WHITE)
    q.box(-23.85,-22.92,-.47,.46,7.28,8.38,'clapboard',WHITE)
    q.box(-23.93,-22.84,-.55,.54,8.36,8.46,'metal',SLATE)
    for l,r,h in [(-15,4.8,7.42),(4.8,28.1,7.03)]:
        q.extrude([(-6,h-2.12),(0,h-.14),(6,h-2.12),(6,h-1.98),(0,h),(-6,h-1.98)],l,r,'roof_asphalt',SLATE)
        q.extrude([(-5.82,h-2.12),(5.82,h-2.12),(0,h-.1)],l,r,'clapboard',WHITE)
    for l,mid,r,e,peak in [(-2.45,4.68,11.8,5.39,8.38),(23.85,28.1,32.43,4.91,6.36)]:
        g=Mesh()
        g.extrude([(l,e-.16),(r,e-.16),(mid,peak-.13)],-5.85,5.85,'clapboard',WHITE)
        g.extrude([(l,e-.16),(mid,peak-.13),(r,e-.16),(r,e),(mid,peak),(l,e)],-6.11,6.11,'roof_asphalt','#807c77')
        q.add(g,yaw=-math.pi/2)
    q.box(4.21,5.34,-.46,.61,8.07,9.08,'clapboard',WHITE)
    for j in range(4):
        cap=Mesh()
        cap.poly([(-.73,-.73,9.06),(.73,-.73,9.06),(0,0,9.62)],'roof_asphalt',SLATE)
        if not lod:
            for z in np.arange(8.57,8.98,.087):
                cap.box(-.31,.31,-.586,-.514,z,z+.045,'wood','#716e66')
        q.add(cap,(4.775,.075,0),j*math.pi/2)
    if not lod:
        for u in [-13,-10,-6,.35,9,14,20]:
            q.box(u-.46,u+.46,-6.55,-5.32,-.87,.54,'metal_panel','#999894')
            q.box(u-.34,u+.34,-6.58,-6.53,-.03,.43,'metal','#424748')
            for z in np.arange(.01,.44,.075):
                q.box(u-.37,u+.37,-6.61,-6.54,z,z+.022,'metal',SASH)
        for u in [-20,16,26]:
            q.tube((u,1.8,6.19),(u,1.8,7.25),.077,slot='metal',color='#898886')
    m.add(q,yaw=a)
