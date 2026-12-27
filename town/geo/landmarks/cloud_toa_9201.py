"""North porch and west ell on card 7713. Rear roof geometry from lidar.
Porch side dimensions and grade transition inferred. Hidden faces left plain."""
from mesh import Mesh
from math import radians

NAME='cloud_toa_9201'
IDS=['toa-9201']


def build(b,lod,m,pieces):
    h=Mesh()
    snow,blue,slate='#f9faf7','#c7cfd4','#d1c9c6'
    def box(a,b,c,d,e,f,col=snow,slot='paint'):
        h.box(a,b,c,d,e,f,slot,col)
    def gable(x,w,a,b,e,t,base):
        g=Mesh()
        g.extrude([(-w,base),(w,base),(w,e-.15),(0,t-.15),(-w,e-.15)],a,b,'clapboard',blue)
        for u in [-1,1]:
            r=u*(w+.26)
            z=e-.26*(t-e)/w
            g.extrude([(0,t),(r,z),(r,z-.16),(0,t-.16)],a-.27,b+.25,'roof_asphalt',slate)
            g.extrude([(0,t-.025),(r,z-.025),(r,z-.215),(0,t-.215)],a-.31,a-.27,'paint',snow)
        h.add(g,(x,0,0),radians(90))
    gable(-2.24,3.7,-5.42,4.01,5.14,8.94,-.92)
    gable(-3.77,2.15,3.96,7.67,3.11,4.04,-.96)
    # Taller west addition with a shallow back slope.
    h.extrude([(-1.87,-.94),(3.92,-.94),(3.92,6.25),(1.27,7.97),(-1.87,4.82)],.12,8.86,'clapboard',blue)
    for y,z in [(-2.22,4.64),(4.43,6.11)]:
        h.extrude([(1.27,8.1),(y,z),(y,z-.16),(1.27,7.94)],.09,9.19,'roof_asphalt',slate)
    for left,right in [(1.42,3.16),(4.8,9.13)]:
        box(left,right,-2.24,-1.85,4.39,4.56)
    box(1.41,8.87,-1.9,3.94,-1,.34,'#716c65','stone')
    box(8.84,9.86,1.84,3.96,-1.04,3,blue,'clapboard')
    box(8.77,10.08,1.71,4.13,2.96,3.13,slate,'roof_asphalt')
    gable(3.98,.81,-2.26,.54,5.94,6.87,4.24)
    box(6.33,6.94,.28,.91,6.46,8.82,'#794e46','brick')
    box(6.27,7,.21,.98,8.78,8.97,'#68433a','brick')

    def sash(x,y,z,w,t):
        box(x-w,x+w,y-.026,y+.01,z,z+t,'#293942','glass')
        box(x-w-.1,x+w+.1,y-.162,y+.04,z-.06,z+.01)
        for u in [x-w-.04,x+w+.04]:
            box(u-.045,u+.045,y-.12,y+.02,z+.01,z+t+.02)
        if not lod:
            box(x-w-.105,x+w+.105,y-.135,y+.05,z+t+.02,z+t+.12)
            box(x-w+.02,x+w-.02,y-.085,y-.014,z+t*.52,z+t*.52+.045)
            for s in [-1,1]:
                a=x+s*w/3
                box(a-.011,a+.011,y-.06,y-.008,z+.025,z+t-.01,'#a9b1b6')
    for x in [-3.71,-.88]:
        sash(x,-5.42,4.49,.48,1.39)
    sash(-2.24,-5.42,7.02,.29,.82)
    for x in [-4.48,-2.82]:
        sash(x,-5.42,1.07,.456,1.62)
    for x in [3.2,5.72]:
        sash(x,-1.87,1.01,.536,1.82)
    sash(3.98,-2.26,4.32,.5,1.39)
    for y,z,w,t in [(-4.21,1.86,.43,1.13),(-2.81,3.59,.64,.62)]:
        box(1.44,1.501,y-w,y+w,z,z+t,'#38434c','glass')
        box(1.43,1.61,y-w-.05,y+w+.05,z-.08,z+.01)
    # Covered deck. Shallow front pitch and tapered sides.
    box(-5.98,1.49,-7.49,-5.38,.33,.564,'#847f75','wood')
    box(-5.85,1.37,-7.32,-5.41,-.89,.34,'#827973','stone')
    h.extrude([(-7.85,3.31),(-5.32,4.08),(-5.32,3.93),(-7.85,3.16)],-6.14,1.74,'roof_asphalt',slate)
    box(-6.17,1.77,-7.88,-7.32,3.06,3.25)
    for x in [-5.84,-2.06,1.33]:
        box(x-.069,x+.069,-7.47,-7.33,.52,3.17)
        if not lod:
            for z in [.53,2.94]:
                box(x-.11,x+.11,-7.51,-7.29,z,z+.134)
    # Short balustrade to the right of the door only.
    for x in [.31,1.33]:
        box(x-.074,x+.074,-7.55,-7.36,.51,1.42)
    for z in [.63,1.34]:
        box(.22,1.42,-7.57,-7.35,z,z+.065)
    if not lod:
        for j in range(1,8):
            x=.31+j*.1275
            box(x-.019,x+.019,-7.48,-7.435,.68,1.35)
    for j in range(3):
        start=len(h.v)
        box(-1.59-.012*j,.055+.012*j,-7.81-.32*j,-7.49-.32*j,-1.1-.015*j,.423-.141*j,'#807972','stone')
        for k in range(start,len(h.v)):
            a,d,t=h.v[k]
            if t>0:
                h.v[k]=(a,d,t-.005*(j+1)*(a+.7675))
    # Short apron under the lowest nosing, feathered into the sloping walk.
    # Grade sampled from edge 9 at the actual 1.84 m run.
    def grade(x):
        u=(x+6.05)*4/7.65
        k=int(u)
        z=[.023,.031,.014,-.164,-.296]
        return z[k]+(z[k+1]-z[k])*(u-k)
    for left,right in [(-1.614,-.3125),(-.3125,.079)]:
        def toe(x):
            return -.009-.015*(x+.7675)
        points=[(left,-9.45,grade(left)-.015),(right,-9.45,grade(right)-.015),
                (right,-8.44,toe(right)),(left,-8.44,toe(left))]
        for k in [1,2]:
            h.poly([points[0],points[k],points[k+1]],'concrete','#888580')
        for i in [1,3]:
            if (i==1 and right<0) or (i==3 and left>-.4):
                continue
            u,v=points[i],points[(i+1)%4]
            h.poly([(*u[:2],-.49),(*v[:2],-.49),v,u],'concrete','#827e76')
    box(-1.34,-.3,-5.48,-5.41,.56,2.71,'#914f34','wood')
    for x in [-1.57,-.07]:
        sash(x,-5.42,1.28,.116,1.4)
    box(-1.86,.22,-5.61,-5.36,2.78,2.93)
    box(-1.77,.13,-5.66,-5.4,.515,.578,'#877d72','stone')
    if not lod:
        for x in [-1.05,-.58]:
            for z,t in [(.78,.68),(1.68,.81)]:
                box(x-.17,x+.17,-5.52,-5.47,z,z+t,'#84432c','wood')
        h.tube((-.404,-5.46,1.51),(-.404,-5.66,1.51),.045,color='#bea56b')
        for x in [-2.07,.52]:
            h.tube((x,-5.41,2.61),(x,-5.71,2.61),.043,color='#40362e')
            h.lathe([(.02,2.34),(.095,2.41),(.1,2.63),(.02,2.73)],center=(x,-5.71),color='#47392c')
        for x in [-5.85,1.38]:
            box(x-.081,x+.081,-5.55,-5.39,.38,4.87)
    m.add(h,yaw=radians(171.48))
