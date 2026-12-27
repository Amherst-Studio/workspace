"""Wanczyk parking row tunnel. Public operator oblique and survey in research.
North portal seen, sliding hardware and closed south end inferred.
"""
from mesh import Mesh
import math

NAME = 'wanczyk_parking_tunnel'
IDS = ['ma-110621_899784']


def build(b, lod, m, pieces):
    tunnel = Mesh()
    film, skirt, frame = '#fafaf6','#fcfbf7','#8a8b7d'
    # Sections move slightly east along the tunnel, flattening on the north pad.
    count = 14 if lod else 32
    sections=[]
    for y,ridge,shift in [(-21.91,3.91,-.05),(-7,3.91,.15),(6,3.88,.3),(15,3.71,.38),(21.91,3.58,.4)]:
        hoop=[]
        for i in range(count+1):
            x=7.69*(i/count-.5)
            t=x-shift*(1-(x/3.845)**2)
            hoop.append((x,y,ridge-.124*t*t-.00045*t**4))
        sections.append([(-3.845,y,-.53),*hoop,(3.845,y,-.53)])
    for row,nxt in zip(sections,sections[1:]):
        for i in range(count+2):
            wall=i in (0,count+1)
            tunnel.poly([row[i],row[i+1],nxt[i+1],nxt[i]],'paint' if wall else 'roof_membrane',skirt if wall else film,not wall)
    for x in (-3.845,3.845):
        tunnel.box(x-.043,x+.043,-21.9,21.9,-.5,.17,'wood','#756f61')
        tunnel.tube((x,-21.94,1.59),(x,21.94,1.25),.082,n=8,slot='paint',color='#e0e2d8')
        if not lod:
            for j in range(19):
                y=-21.8+43.6*j/18
                tunnel.box(x-.032,x+.032,y-.022,y+.022,-.52,1.54-.008*y,'metal','#b3b9b6')
    for sign,section in [(-1,sections[0]),(1,sections[-1])]:
        y=section[0][1]
        # Timber cheeks and dark mesh on the north end, opaque panels to the south
        edge=section+[(1.42,y,-.53),(1.42,y,2.53),(-1.42,y,2.53),(-1.42,y,-.53)]
        tunnel.poly(edge[::sign],'paint','#797d73' if sign>0 else '#d9deda')
        for x in (-1.43,1.43):
            tunnel.box(x-.075,x+.075,y-.115,y+.115,-.55,2.66,'wood',frame)
        tunnel.box(-1.55,1.55,y-.13,y+.13,2.52,2.65,'wood','#8b8776')
        sill=-.38 if sign>0 else .05
        # The parking-side grade falls west across the door.
        start=len(tunnel.v)
        tunnel.box(-1.4,1.4,y-sign*.28,y+sign*.12,-.59,sill,'concrete','#979484')
        for idx in range(start,len(tunnel.v)):
            u,v,h=tunnel.v[idx]
            if h==sill:
                tunnel.v[idx]=(u,v,h+.006+u*(.008 if sign>0 else .017))
        for side in (-1,1):
            face=y-sign*(.12 if side<0 else .18)
            tunnel.box(0,side*1.41,face,face-sign*.07,sill-.06,2.57,'paint','#273028' if sign>0 else '#acbab6')
            for x in (side*.037,side*1.31):
                tunnel.box(x-.032,x+.032,face+sign*.032,face-sign*.01,sill-.06,2.57,'metal',frame)
            if not lod:
                for z in (sill+.09,1,2.44):
                    tunnel.box(0,side*1.34,face+sign*.04,face+sign*.01,z,z+.052,'paint',frame)
                x=side*.15
                tunnel.tube((x,face,1.14),(x,face+sign*.09,1.14),.025,n=6,slot='metal',color=frame)
                tunnel.tube((x,face+sign*.09,1.2),(x,face+sign*.09,.93),.022,n=6,slot='metal',color=frame)
        if not lod:
            for a,c in zip(section,section[1:]):
                tunnel.tube(a,c,.038,n=6,slot='paint',color='#b1b7ab')
            for x in (-2.68,2.68):
                tunnel.box(x-.06,x+.06,y-.09,y+.09,-.55,2.38,'wood','#716d5f')
    m.add(tunnel,yaw=math.atan2(.41,7.67))
