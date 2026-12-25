"""Commonwealth Honors College Residential Community, one of its halls (ma-115063_904684). The record has no name.

READ (UMass and architect pages, text only): seven residence buildings by William Rawn Associates, opened 2013, on a hillside round
 courtyards; large windows and curtain walls. The place fits this complex; which of its halls this is was not found.
MEASURED (2015 public laser scan): a west wing at 16.75 m and an east wing at 13.7 m, both flat; a plant room at 18.95 m; a two-storey
 bay at 6.8 m round the south-east corner, 1.7 m outside the outline; the ground climbs 4 m from west to east.
 MEASURED (record): the outline. The scan stands about 2 m south of it; the outline was kept, as in the neighbouring halls of the
 umass-center and umass-north batches, whose wall code (dorm) is used here so that they match.
INFERRED: storeys of 3.3 m, five in the west wing and four in the east; the corner bay is glazed; doors on the court side and at the low west side.
INVENTED: brick, zinc and trim colours, all windows and panels, the glazed stairs, doors, canopies, vents, louvres, benches, bicycle racks.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads 1.15 m lower, so the seat is -1.15.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_south import *

NAME='cloud_umass_south_honors';IDS=['ma-115063_904684'];A=17.3;SEAT={IDS[0]:-1.15}
G={0:[0.13,-0.05,-0.48,-0.74],1:[-0.74,-0.79,-0.77,-1.04],2:[-1.04,-0.89,-1.08,-1.08,-1.07],3:[-1.07,-1.27,-1.24,-1.04],4:[-1.04,-1.22,-1.32,-1.02],5:[-1.02,-1.03,-1.12,-0.95,-0.34,0.88],
   6:[0.88,2.01,2.34,2.11],7:[2.11,1.66,1.35,0.95,0.64,0.43,0.25],8:[0.25,0.13]}
BR='#9a604b';BR2='#7f4c3c';STO='#bfb8a8';FL=[.1+3.3*i for i in range(6)]

def draw(m,b,lod,pieces):
    r=uv(b['ring'],A);g=slope(r,G,-1.15);fl=dict(cope=(ZINC,.08,.28));y=r[5][1];x=r[6][0]
    bay=[(13.1,y),(13.1,y-1.7),(x+1.8,y-1.7),(x+1.8,3.5),(x,3.5),(x,r[6][1])]
    R=r[:6]+bay[:5]+r[7:]
    Z=zones(R,[('plant',[(-7.35,.55),(-2.6,.55),(-2.6,4.9),(-7.35,4.9)],18.9,dict(top=.1)),('west',r[:6]+[r[8]],16.75,dict(fl,top=.2)),('bay',bay,6.82,dict(cope=(ZINC,.08,.3),top=.1))],('east',13.72,dict(fl,top=.13)))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];ga=along(g,p0,p1);out=nb is None;top=min(ztop(z,p0),ztop(z,p1));doors=[];st=[];ex=[]
        if n=='plant':return dict(layers=[(99,'#8d9598','metal_panel')],ops=[O(x,1.6,17.3,18.5,'louv') for x in bays(L,max(1,round(L/2.4)),.3)])
        if n=='bay':                                           # glass between slim zinc piers, brick foot
            z0=max(.35,hi(ga,0,L)+.35);o=[]
            if L>10:o=[O(L*.3,2.0,.1,2.5,'door')]
            for x in bays(L,max(1,round(L/3.0)),.35):
                w=L/max(1,round(L/3.0))-.75
                if w>.8 and not any(abs(x-d['x0']/2-d['x1']/2)<w/2+1.1 for d in o if d.get('door')):o.append(O(x,min(w,2.5),z0,6.1,'cw',mul=1.2,zs=[2.9],span=[(3.05,3.5)]))
            if L>10:ex=[lambda f,L:entry(f,L*.3,2.0,.1,ga(L*.3),lod,1.8,2.75,ZINC,False)]
            return dict(layers=[(.35 if L>10 else z0,BR2,'brick'),(99,ZINC,'metal_panel')],ops=o,extra=lambda f,L:[e(f,L) for e in ex])
        if n=='west' and out:
            if s=='N':st=[(L*.5,2.6,hi(ga,L*.5-1.3,L*.5+1.3)+.5,top-1.1)]
            elif s=='S' and L>10:st=[(L*.52,2.6,hi(ga,L*.52-1.3,L*.52+1.3)+.5,top-1.1)]
            elif s=='W' and L>20:doors=[(L*.3,ga(L*.3)+.4,2.0)];st=[(L*.3,3.6,3.75,top-1.1)]
            elif s=='W':st=[(L*.55,2.6,hi(ga,L*.55-1.3,L*.55+1.3)+.5,top-1.1)]
            elif s=='E' and L>10:doors=[(L*.72,max(ga(L*.72)+.12,.1),2.0)];st=[(L*.72,3.4,3.75,top-1.1)]
        if n=='east' and out:
            if s=='N' and L>20:x=L*.6;doors=[(x,ga(x)+.12,2.2)];st=[(x,4.6,3.75,top-1.1),(L*.1,2.4,hi(ga,L*.1-1.2,L*.1+1.2)+.6,top-1.1)]
            elif s=='S' and L>10:x=L*.2;doors=[(x,.1,2.0)];st=[(x,3.4,3.75,top-1.1)]
            elif s=='S':doors=[(L*.5,.1,2.0)] if L>4 else []
            elif s=='E' and L>8:x=L*.3;doors=[(x,hi(ga,x-1.5,x+1.5)+.12,2.0)];st=[(L*.72,2.6,hi(ga,L*.72-1.3,L*.72+1.3)+.6,top-1.1)]
        if out and not lod and L>9:
            ex.append(lambda f,L:fins(f,[x+e*(w/2+.16) for x,w,a,c in st for e in (-1,1)],3.7,top-.45,.28,.12,ZINC))
        return dorm(z,nb,L,p0,p1,low,g,FL,lod,BR,BR2,3.42,STO,unit=3.4,doors=doors,strips=st,ext=ex)
    shell(m,Z,lod,-2.9,look,cope=ZINC,gap=1.0)
    rtu(m,-12.5,-12,16.75,3,2,.5,lod);rtu(m,14,6,13.72,2.4,1.8,.5,lod)
    if not lod:
        for u,v in ((-14,10),(-9,13),(-13,-6),(-7,-16),(-3,-20)):vent(m,u,v,16.75)
        for u,v in ((3,9),(9,2),(20,10),(23,1)):vent(m,u,v,13.72)
        hatch(m,-10,-20,16.75);hatch(m,8,10,13.72);hatch(m,22,-4.0,6.82)
        face(m,(12,y-1.2),(2,y-1.2),lambda f,L:(bench(f,2,1.4,g(3,y)),bench(f,5,1.4,g(6,y)),bikes(f,8,5,0,g(10,y))))
draw.angle=A
build=turned(draw)
