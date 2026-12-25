"""Commonwealth Honors College Residential Community, corner hall north of Boyden (ma-115122_904570). The record has no name.

READ (UMass and architect pages, text only): seven residence buildings by William Rawn Associates, opened 2013, on a hillside round
 courtyards; large windows and curtain walls. The place fits this complex; which of its halls this is was not found.
MEASURED (2015 public laser scan): a west wing at 16.5 m and an east wing at 13.45 m, both flat; a plant room at 18.7 m, one roof unit at
 15.2 m; the ground climbs 4 m from west to east. MEASURED (record): the outline. The scan stands 0.9 m east and 1.3 m south of it; the
 outline was kept, as in the neighbouring halls of the umass-center batch, whose wall code (dorm) is used here so that they match.
 A bridge at 14.9 m runs 8 m from the east end to the next hall. It lies outside both outlines and is not modelled.
INFERRED: storeys of 3.3 m, five in the west wing and four in the east; doors on the court side and at the low west side.
INVENTED: brick, zinc and trim colours, all windows and panels, the glazed stairs, doors, canopies, vents, louvres, benches, bicycle racks.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads .79 m lower, so the seat is -.79.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import *

NAME='cloud_umass_north_honors';IDS=['ma-115122_904570'];A=17;SEAT={IDS[0]:-.79}
G={0:[-0.86,-0.97,-1.15,-1.27],1:[-1.27,-1.28,-1.28,-1.24],2:[-1.24,-1.15,-1.14,-1.3,-1.35],3:[-1.35,-1.06,-0.78,-0.66],4:[-0.66,-1.26],5:[-1.26,-1.69,-1.76,-1.74,-0.75,0.42,1.02,1.39,1.79,1.99],
   6:[1.99,1.97,2.08,2.45],7:[2.45,0.69,-0.35,-0.68,-0.73,-0.75,-0.89,-0.9,-0.84,-0.9],8:[-0.9,-0.85,-0.85,-0.85,-0.86]}
BR='#9a604b';BR2='#7f4c3c';STO='#bfb8a8';FL=[.1+3.3*i for i in range(6)]

def draw(m,b,lod,pieces):
    r=uv(b['ring'],A);g=slope(r,G,-.79);fl=dict(cope=(ZINC,.08,.28))
    pc=(-13.6,-1.25);t=math.radians(-13.5);pent=[(pc[0]+x*math.cos(t)-y*math.sin(t),pc[1]+x*math.sin(t)+y*math.cos(t)) for x,y in ((-2.3,-1.95),(2.3,-1.95),(2.3,1.95),(-2.3,1.95))]
    Z=zones(r,[('plant',pent,18.62,dict(top=.1)),('west',[r[0],r[1],r[2],r[3],r[4],r[5],r[8]],16.47,dict(fl,top=.2))],('east',13.44,dict(fl,top=.14)))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];ga=along(g,p0,p1);out=nb is None;top=min(ztop(z,p0),ztop(z,p1));doors=[];st=[];ex=[]
        if n=='plant':return dict(layers=[(99,'#8d9598','metal_panel')],ops=[O(x,1.6,17.0,18.3,'louv') for x in bays(L,max(1,round(L/2.4)),.3)])
        if n=='west' and out:
            if s=='N':st=[(L*.5,2.6,.3,top-1.1)]
            elif s=='S' and L>10:st=[(L*.52,2.6,.6,top-1.1)]
            elif s=='W' and L>20:doors=[(L*.3,ga(L*.3)+.55,2.0)];st=[(L*.3,3.6,3.75,top-1.1)]
            elif s=='E' and L>10:doors=[(L*.72,ga(L*.72)+.12,2.0)];st=[(L*.72,3.4,3.75,top-1.1)]
        if n=='east' and out:
            if s=='N' and L>20:x=L*.62;doors=[(x,max(ga(x)+.12,.1),2.2)];st=[(x,4.6,3.75,top-1.1),(L*.12,2.4,ga(L*.12)+.8,top-1.1)]
            elif s=='S' and L>20:x=L*.17;doors=[(x,.1,2.0),(L*.6,ga(L*.6)+.15,2.0)];st=[(x,3.4,3.75,top-1.1)]
            elif s=='E' and L>10:x=L*.35;doors=[(x,hi(ga,x-1.5,x+1.5)+.12,2.0)];st=[(L*.75,2.6,hi(ga,L*.75-1.3,L*.75+1.3)+.6,top-1.1)]
        if out and not lod and L>12:
            ex.append(lambda f,L:fins(f,[x+e*(w/2+.16) for x,w,a,c in st for e in (-1,1)],3.7,top-.45,.28,.12,ZINC))
        return dorm(z,nb,L,p0,p1,low,g,FL,lod,BR,BR2,3.42,STO,unit=3.4,doors=doors,strips=st,ext=ex)
    shell(m,Z,lod,-2.6,look,cope=ZINC,gap=1.0)
    rtu(m,14.6,-6.5,13.44,2.8,1.7,1.75,lod);rtu(m,-20,-9,16.47,3,2,.5,lod)
    if not lod:
        for u,v in ((-14,18),(-9,9),(-18,10),(-22,-2),(-24,-12)):vent(m,u,v,16.47)
        for u,v in ((0,-8),(6,0),(20,-9),(27,-1),(33,-8)):vent(m,u,v,13.44)
        hatch(m,-12,14,16.47);hatch(m,30,-3,13.44)
        face(m,(26,4.4),(2,4.4),lambda f,L:(bikes(f,3,6,1.5,g(20,4.5)),bench(f,19,1.4,g(6,4.5)),bench(f,22,1.4,g(4,4.5))))
draw.angle=A
build=turned(draw)
