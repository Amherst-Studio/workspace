"""Whately field shed 274. USGS class 6 ridge and slopes, mapped wall bounds.
MassGIS orthos show the long uninterrupted gable. Tobacco drying use inferred.
Vent boards, siding, sliding doors and hardware invented. See research for evidence.
"""
from math import pi
from mesh import Mesh

NAME = "whately_274"
IDS = ["na312-274"]


def build(b, lod, m, pieces):
    hall = Mesh()
    length, width = 16.25, 4.69  # half spans
    peak, crown, pitch = 8.16, -0.54, 0.673
    wood, metal = "#644c40", "#bbc2c1"
    dark, trim = "#392f29", "#95816b"
    south = peak - (width + crown) * pitch
    north = peak - (width - crown) * pitch
    hall.extrude([(-width, -1.2), (width, -1.2), (width, north-.09),
                  (crown, peak-.09), (-width, south-.09)],
                 -length, length, "board_batten", wood)
    for edge, height in [(-width-.22, south-.22*pitch), (width+.22, north-.22*pitch)]:
        section = [(edge, height), (crown, peak), (crown, peak-.13), (edge, height-.13)]
        hall.extrude(section, -length-.18, length+.18, "roof_seam", metal)
        if not lod:
            for k in range(-int(length), int(length)+1):
                hall.extrude([(edge,height+.03),(crown,peak+.03),(crown,peak-.01),(edge,height-.01)],
                             k-.016, k+.016, "metal", "#858782")
    hall.box(-length-.2,length+.2,crown-.11,crown+.11,peak-.09,peak+.045,"metal","#777975")
    for x in []:
        hall.box(x-1.5,x+1.5,crown-.24,crown+.24,peak-.12,peak+.11,"metal","#d1d4d1")

    def slider(face, x, w, h, sill):
        face.box(x-w,x+w,-.095,-.01,sill-.055,h,"wood",dark)
        if lod:
            return
        for sign in (-1, 1):
            a = x + sign*w/2
            face.box(a-w/2+.025,a+w/2-.025,-.14,-.09,sill,h-.05,"board_batten",wood)
            for z in (sill+.22, h-.24):
                face.box(a-w/2,a+w/2,-.18,-.14,z,z+.12,"wood",trim)
            face.box(x+sign*.14-.03,x+sign*.14+.03,-.22,-.14,sill+1,sill+1.34,"metal","#282727")
        face.box(x-w*1.8,x+w*1.8,-.23,-.04,h,h+.1,"metal","#534f48")

    for yaw, eave, entries in [(0,south,[-8.86, 8.86]),(pi,north,[-8.86, 8.86])]:
        side = Mesh()
        side.box(-length+.04,length-.04,-.06,.03,-1.22,.17,"concrete","#76726a")
        side.box(-length+.03,length-.03,-.16,0,eave-.3,eave-.14,"wood",trim)
        for x in entries:
            sill = (-.41 if x<0 else -.15) if yaw==0 else -.055
            slider(side,x,1.32,3.63,sill)
        bays = 11
        for k in range(bays):
            x = length*((2*k+1)/bays-1)
            if min(abs(x-j) for j in entries)<2.5:
                continue
            for d in (-.94,0,.94):
                a = x+d
                side.box(a-.19,a+.19,-.035,0,.36,eave-.43,"wood",dark)
                if not lod:
                    side.box(a-.14,a+.22,-.092,-.035,.38,eave-.46,"wood",wood if k%3 else "#675246")
                    for z in (.67,eave-.8):
                        side.box(a-.2,a+.04,-.115,-.09,z,z+.055,"metal","#433e39")
        hall.add(side,(0, -width if yaw==0 else width,0),yaw)
    for sign in (-1,1):
        end = Mesh()
        slider(end,0,1.85,4.18,.09 if sign<0 else -.04)
        for x in (-width+.1,width-.1):
            end.box(x-.09,x+.09,-.08,.02,-.72,min(south,north)-.15,"wood",trim)
        end.box(-.57,.57,-.06,.02,peak-2.26,peak-1.14,"wood",dark)
        if not lod:
            for j in range(8):
                z=peak-2.25+j*.14
                end.box(-.59,.59,-.14,-.06,z,z+.07,"wood",trim)
        hall.add(end,(sign*length,0,0),sign*pi/2)

    # Set all four wall corners on the survey. The lidar ridge is slightly
    # oblique to the field boundary, so interpolate the two slopes separately.
    nw, sw, se, ne = b["ring"]

    def along(a, b, t):
        return tuple(u+(v-u)*t for u,v in zip(a,b))

    def survey(x, y, z):
        t = (x+length)/(2*length)
        low = along(sw,se,t)
        high = along(nw,ne,t)
        mid = (width+crown+(0.002)*x)/(2*width)
        ridge = along(low, high, mid)
        if y < crown:
            q = along(low,ridge,(y+width)/(crown+width))
        else:
            q = along(ridge,high,(y-crown)/(width-crown))
        return (*q,z)

    hall.v = [survey(*point) for point in hall.v]
    m.add(hall)
