"""Whately Elementary School, Whately.
MEASURED  West hall 11.6 m, lower aprons, crossing north and east classroom ridges around 8.5 m.
FOUND  Green roofs, brick, pale trim, recessed doors, open gable grille and columns.
https://www.frsu38.org/whately/
INFERRED  Entry depth, opening widths and clerestory spacing from the district photograph.
MADE UP  Unseen elevations, window divisions, hardware, roof cap details.
"""
import math
import os
import sys
import numpy as np
import shapely as sh
from mesh import Mesh

sys.path.insert(0,os.path.dirname(__file__))
from cloud_na312_213 import planar_shell

NAME='na312_220'
IDS=['na312-220']
BRICK='#cf7958'
TRIM='#ece0aa'
GREEN='#7adac6'


def pitches(x,y):
    # East classroom range and north returns intersect along diagonal valleys.
    def gable(u,ridge,peak,pitch,along_x=True):
        s=pitch if u<ridge else -pitch
        return (s,0,peak-s*ridge) if along_x else (0,s,peak-s*ridge)
    def high(*planes):
        return max(planes,key=lambda p:p[0]*x+p[1]*y+p[2])
    spine=gable(x,-14.55,8.51,.5)
    east=gable(y,-11.3,8.51,.5,False)
    west=gable(y,-3.53,8.51,.5,False)
    if y< -20.84 and -21.4<x< -5.04:
        result=gable(x,-14.16,8.47,.595 if x< -14.16 else .55)
    elif x< -22.84 and -12.54<y<5.38:
        result=gable(y,-3.53,11.62,.5,False)
    elif x< -21.4 and y< -12.54:
        result=(0,.329,9.73)
    elif x< -25.15 and 5.38<y<11.55:
        result=high((0,-.334,6.84),gable(x,-34.41,7.08,.64))
    elif x< -14.55:
        result=high(spine,west)
    elif y>0.45:
        result=high(spine,gable(y,6,5.43,.48,False)) if x> -10 else spine
    else:
        result=high(spine,east)
        if x>36 and y> -10.4:
            result=high(result,gable(y,-6.05,6.02,.5,False))
        if y< -16:
            result=high(result,gable(x,26.55,5.75,.57))
    return *result,'roof_seam',GREEN


def porch(m,lod):
    # Covered entry extends south past the glazed vestibule. Leave the path clear.
    y=-28.48
    for a,b in [(-21.04,-14.16),(-14.16,-5.1)]:
        def h(u):
            return 8.47-abs(u+14.16)*(.595 if u< -14.16 else .55)
        face=[(a,y,h(a)),(b,y,h(b)),(b,-22.98,h(b)),(a,-22.98,h(a))]
        m.poly(face,'roof_seam',GREEN)
        m.poly([(x,v,z-.18) for x,v,z in reversed(face)],'paint',TRIM)
        for i in (0,1 if b> -14 else 3):
            p,q=face[i],face[(i+1)%4]
            m.poly([(*p[:2],p[2]-.18),(*q[:2],q[2]-.18),q,p],'metal','#356b63')
    # Pierced white tympanum with a four-over-six pattern.
    screen=sh.Polygon([(-20.93,4.08),(-14.16,8.39),(-6.72,4.08)])
    for n,z in [(6,4.36),(4,5.68)]:
        for j in range(n):
            x=-14.16+(j-(n-1)/2)*1.04
            screen=screen.difference(sh.box(x-.39,z,x+.39,z+1.1))
    for t in sh.constrained_delaunay_triangles(screen).geoms:
        pts=[(x,y+.24,z) for x,z in list(sh.orient_polygons(t).exterior.coords)[:-1]]
        m.poly(pts,'paint','#ece2cb')
        m.poly([(x,v+.23,z) for x,v,z in reversed(pts)],'paint',TRIM)
    for boundary in [screen.exterior,*screen.interiors]:
        coords=list(boundary.coords)
        for (x,z),(u,h) in zip(coords,coords[1:]):
            m.poly([(x,y+.24,z),(u,y+.24,h),(u,y+.47,h),(x,y+.47,z)],'paint',TRIM)
    for x in (-20.61,-16.09,-12.15,-6.98):
        m.box(x-.155,x+.155,y+.18,y+.53,-.45,4.27,'paint',TRIM)
        if not lod:
            m.box(x-.205,x+.205,y+.13,y+.58,-.52,.42,'concrete','#aaa290')
    m.box(-20.79,-6.78,y+.12,y+.57,3.92,4.12,'paint',TRIM)
    if not lod:
        for x in (-18.45,-9.31):
            m.box(x-1,x+1,-23.96,-23.47,.59,.69,'wood','#86452f')
            for u in (x-.79,x+.79):
                m.box(u-.06,u+.06,-23.91,-23.5,-.23,.6,'metal','#65332b')


def build(b,lod,m,pieces):
    a=.11
    local=Mesh()
    ring=np.array(b['ring'])@np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
    ring[10:12,1]=-22.98
    cuts=[((-55,y),(55,y)) for y in (-20.84,-16,-12.54,-11.3,-10.4,-6.05,-3.53,.45,5.38,6,11.55)]
    cuts+=[((x,-36),(x,36)) for x in (-40.5,-34.41,-28.32,-25.15,-22.84,-21.4,-14.55,-14.16,-10,-5.04,22.65,26.55,30.45,36)]
    for x,y in [(-14.55,-11.3),(-14.55,-3.53)]:
        for d in (-1,1):
            cuts.append(((x-50,y-50*d),(x+50,y+50*d)))
    # Intersections of each subordinate gable with the longer pitch.
    for d in (-1,1):
        cuts.append([(26.55+d*(5.75-(8.51+.5*(y+11.3)))/.57,y) for y in (-25,-16)])
        cuts.append([(-34.41+d*(7.08-(6.84-.334*y))/.64,y) for y in (5.38,11.55)])
    for y1,y2,d in ((.45,6,1),(6,11.55,-1)):
        cuts.append([(-14.55+(8.51-5.43-.48*d*(y-6))/.5,y) for y in (y1,y2)])
    cuts.append([(36,-6.185),(50,-6.185)])
    def row(*xs,width=2.34):
        return [(x,width,.83,2.37,'window') for x in xs]
    def door(x,width=1.8,sill=.16):
        return (x,width,sill,sill+2.10,'door')
    openings={
        0:row(2,5,8,11),1:row(2.5,6.1,10.7,14.3)+[door(18)],
        2:row(2.8,6.2,12.6,16.2)+[door(9.4)],
        3:[door(2.7,1.13)],5:row(2,5.4,22.7,25.5)+[door(13.2)],
        6:row(2.2,5.6,9.2,11.6,width=1.95),
        8:row(1.95,7.09,9.5,width=2.1)+[door(4.47)],
        10:[door(5.5),door(7.8)]+[(x,1.43,.42,3.56,'window') for x in (1.9,10.7)]
           +[(x,1.78,2.79,3.64,'window') for x in (5.5,7.8)],
        12:row(2.22),14:row(1.96,4.71,7.44),
        16:row(1.84,4.61,8.59,11.44,14,width=2.07),
        18:[door(2.3,sill=.06),*row(5.12,width=1.78)],20:row(1.66,4.53,7.29,10.13),
        21:row(2,5.22,8.7),23:row(2.5,5.42,8.62),
        24:row(2.3,5.4,8.5,14.2,17.3,20.6,24,27.22,30.4,36,39.1,42.3,45.5)
           +[door(11.39,sill=-.06),door(33.2,sill=-.01)],
        29:row(2.11,5.16,8.34,11.4,14.5,17.7),
        30:[door(2.2,sill=-.08),*row(5.13,7.57,width=1.86)]}
    planar_shell(local,ring,cuts,pitches,[('brick',BRICK),('brick','#ca7655')],openings,TRIM,lod)
    porch(local,lod)
    local.box(-45.5,-23.1,-12.646,-12.53,5.41,7.0,"paint","#dfd9c2")
    for x in (3.12,26.33):
        local.box(x-.79,x+.79,-12.26,-10.45,7.88,9.87,'metal_panel','#47675e',skip='d')
        local.box(x-.95,x+.95,-12.4,-10.3,9.83,10.13,'metal',GREEN)
    if not lod:
        for x in (-41.6,-36.3,-31.1,-25.8):
            local.box(x-.97,x+.97,-12.67,-12.52,5.69,6.84,'paint',TRIM)
            local.box(x-.84,x+.84,-12.7,-12.65,5.81,6.72,'glass','#485758')
        for x in (-42,-38,-34,-30,-26):
            local.box(x-.61,x+.61,-17.2,-16.45,3.99,4.44,'metal','#8c9b92')
            local.box(x-.54,x+.54,-17.12,-16.5,4.41,4.49,'glass','#9cadad')
    m.add(local,yaw=a)
