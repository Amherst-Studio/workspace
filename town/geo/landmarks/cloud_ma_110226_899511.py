"""Middle corridor conversion. East gable and three successive service roofs."""
from mesh import Mesh
from math import pi,cos,sin
NAME='middle_gravel_court'
IDS=['ma-110226_899511']

def build(b,lod,m,pieces):
    trim='#f4f1e6'
    oak='#a87849'
    glass='#28373c'
    def block(x,X,y,Y,e,h,base,col,roof):
        r=-.94
        m.box(x,X,y,Y,base-1.45,base,'stone','#786e61')
        m.extrude([(y,base),(Y,base),(Y,e),(r,h),(y,e)],x,X,'clapboard',col)
        a=(h-e)/(r-y)
        d=(h-e)/(Y-r)
        prof=[(y-.23,e-.23*a),(r,h),(Y+.23,e-.23*d)]
        for u,v in zip(prof,prof[1:]):
            strip=[u,v,(v[0],v[1]+.14),(u[0],u[1]+.14)]
            m.extrude(strip,x-.18,X+.18,'roof_asphalt',roof)
            if not lod:
                for end in (x-.15,X+.15):
                    m.extrude([(i,j-.11) for i,j in strip],end-.04,end+.04,'paint',trim)
        for i in (y,Y):
            m.box(x-.09,X+.09,i-.09,i+.09,e-.22,e,'paint',trim)
            m.box(x+.07,X-.07,i-.04,i+.04,base+.018,base+.14,'paint',trim)
            for j in (x,X):
                if j==X and X<0:continue
                m.box(j-.06,j+.06,i-.065,i+.065,base-.022,e-.04,'paint',trim)
    block(3.15,15.24,-4.64,4.82,6.87,9.8,.19,'#c3c0b6','#a6a197')
    block(-6.33,3.15,-2.47,3.5,3.28,5.63,-.27,'#c4c0b8','#cbcbc2')
    block(-12.05,-6.33,-3.68,3.45,2.12,4.21,-1.08,'#edeae9','#c8c8bc')
    block(-17.63,-12.05,-3.63,3.42,1.45,3.49,-1.63,'#efecef','#c6c5bb')
    # Lower shed over the projecting south portion of the link
    m.extrude([(-4.64,-.43),(-2.47,-.43),(-2.47,4.58),(-4.64,3.69)],-.86,3.15,'clapboard','#908d85')
    m.extrude([(-4.9,3.59),(-2.38,4.63),(-2.38,4.76),(-4.9,3.72)],-1,3.2,'roof_asphalt','#c7c5be')
    m.box(8.1,8.81,-1.25,-.51,9,10.74,'brick','#864e3b')
    m.box(8.04,8.87,-1.31,-.45,10.65,10.82,'brick','#724535')

    def opening(x,y,z,w=1.08,h=1.76,turn=0,door=False):
        q=Mesh()
        def face(a,b,c,d,t,col,slot='paint'):
            q.box(a,b,-t,.025,c,d,slot,col,skip='b')
        u=w/2
        face(-u-.09,u+.09,-.09,h+.1,.062,trim)
        face(-u,u,0,h,.078,(trim if door=='light' else '#413531') if door else glass,'paint' if door else 'glass')
        if door=='oval':
            for rx,rz,depth,slot,col in ((.278,.667,.098,'paint',trim),(.223,.598,.11,'glass',glass)):
                q.poly([(rx*cos(i*pi/10),-depth,1.43+rz*sin(i*pi/10)) for i in range(20)],slot,col)
        elif door:
            face(-u+.12,u-.12,.93,h-.16,.097,glass,'glass')
        if not lod:
            for i in (-u,u):face(i-.045,i+.045,.01,h-.01,.13,trim)
            face(-u-.12,u+.12,-.085,.005,.176,trim)
            face(-u-.1,u+.1,h,h+.12,.15,trim)
            if door:
                face(u-.15,u-.09,.86,.97,.163,'#beaa79','metal')
                for a in (-.35,.03):face(a,a+.31,.14,.79,.095,'#e2ded4' if door=='light' else '#56443d')
            else:
                face(-u+.01,u-.01,h*.5-.032,h*.5+.032,.11,trim)
                if h>1.3:
                    face(-.017,.017,.016,h-.016,.099,trim)
                    face(-u+.01,u-.01,h*.75-.015,h*.75+.015,.1,trim)
        m.add(q,(x,y,z),turn)
    for y in (-2.53,.09,2.7):
        for z in (1.07,4.21):opening(15.24,y,z,1,1.62,pi/2)
    for y in (-.62,.25):opening(15.24,y,7.34,.59,1.19,pi/2)
    m.box(15.22,15.38,-4.74,4.9,6.54,6.81,'paint',trim)
    for x in (5.34,7.69,11.92,13.76):
        opening(x,-4.64,4.34,.89,1.8)
        if x!=11.92:opening(x,-4.64,1.11,.76 if x==13.76 else .89,1.69)
    opening(11.92,-4.64,.31,.95,2.19,door='light')
    opening(9.86,-4.64,.31,1,2.24,door=True)
    opening(1.97,-4.64,.3,1.07,2.32,door="oval")
    for x in (-.52,.29):opening(x,-4.64,1.7,.54,1.06)
    for x in (-2.66,-1.93):opening(x,-2.47,1.85,.46,.72)
    opening(-4.93,-2.47,.54,.88,.98)
    opening(-7.82,-3.68,-.35,.77,1.1)
    for x in (-15.66,-14.89):opening(x,-3.63,-.51,.56,1.08)
    opening(-9.46,-3.68,-.98,.86,1.96,door='light')
    for x,y in ((-14.4,3.42),(-8.36,3.45),(-3.54,3.5)):opening(x,y,.03,.83,1.01,pi)
    opening(-17.63,.38,-.29,.89,1.1,-pi/2)
    for x in (12.97,12.08):opening(x,4.82,2.03,.62,.94,pi)
    opening(10.68,4.82,1.08,turn=pi)
    opening(12.01,4.82,4.22,turn=pi)
    opening(8.47,4.82,3.64,1,2.17,pi,True)
    # South thresholds on edge 7, lower tread follows the drop to the west.
    for x,z,n,width in [(10.89,.31,2,1.91),(1.97,.30,4,.82)]:
        for j in range(n):
            end=-5.49-j*.31
            m.box(x-width,x+width,end,(-4.62 if j==0 else end+.31),-.62,z-j*(.162 if n==2 else .14),'wood',oak)
        if not lod:
            for u in (x-width+.05,x+width-.05):
                for v in (-5.43,-4.76):m.box(u-.045,u+.045,v-.04,v+.04,z,z+.91,'wood',oak)
                m.box(u-.06,u+.06,-5.5,-4.66,z+.86,z+.94,'wood',oak)
            m.box(x-.11,x+.11,-4.87,-4.61,2.93,3.21,'metal','#4c4941')
            m.box(x-.085,x+.085,-4.89,-4.84,2.98,3.14,'glass','#f1dea4')
    m.box(-.85,3.13,-4.63,-2.48,-1.22,-.43,'stone','#837569')
    m.box(-9.99,-8.89,-4.03,-3.67,-1.42,-.98,'stone','#938977')
    # North gallery and descending timber flight
    m.box(7.64,9.37,4.81,6.27,3.44,3.64,'wood',oak)
    for x in (7.69,9.29):
        m.box(x-.068,x+.068,6.1,6.24,-.36,6.19,'wood',oak)
    for j in range(1,25):
        x=7.64-.27*j
        m.box(x,x+.27,5.01,6.24,3.52-.157*j,3.64-.157*j,'wood',oak)
    # Short flared base, edge 1 falls across the tread.
    pad=Mesh()
    pad.extrude([(4.98,-.51),(6.26,-.61),(6.26,-.315),(4.98,-.263)],.79,1.24,'stone','#968979')
    m.add(pad)
    for y in (5.06,6.19):
        for j in (0,8,16,24):
            x=7.64-.27*j
            m.box(x-.055,x+.055,y-.055,y+.055,-.98,6.08-.157*j,'wood',oak)
        for z in (-.14,.43,.67,.94,2.42):
            m.tube((1.16,y,z-.128),(7.64,y,z+3.64),.064,n=4,slot='wood',color=oak)
    m.box(9.22,9.36,4.84,4.98,3.59,6.1,'wood',oak)
    for j in range(5):
        m.box(9.235,9.345,4.87,6.17,3.63+j*.205,3.76+j*.205,'wood',oak)
        m.box(7.61,9.35,6.16,6.25,3.63+j*.205,3.76+j*.205,'wood',oak)
    m.box(7.53,9.52,4.73,6.39,6.02,6.16,'roof_asphalt','#665747')
    q=Mesh()
    q.extrude([(1.04,2.184),(7.65,6.03),(7.65,6.17),(1.04,2.324)],-6.37,-4.88,'roof_asphalt','#665747')
    m.add(q,yaw=-pi/2)
