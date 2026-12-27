"""West drive Cape. Field observations and remaining gaps in out/research/toa-9432.md."""
from math import radians, sin, cos, pi
from mesh import Mesh

NAME='cloud_toa_9432'
IDS=['toa-9432']


def build(b,lod,m,pieces):
    h=Mesh()
    butter,white,asphalt='#efe6d0','#f3f3ec','#978c8a'

    def cross(l,r,y,Y,summit,e,z,floor):
        h.box(l,r,y,Y,floor,.03,'concrete','#89847d')
        h.extrude([(y,.03),(Y,.03),(Y,e),(summit,z),(y,e)],l,3.45 if y < -14 else r,'clapboard',butter)
        for v in [y,Y]:
            end=v+(.22 if v>summit else -.22)
            toe=e-.22*(z-e)/abs(v-summit)
            stop = 3.5 if y < -14 and v == Y else r
            h.extrude([(end,toe-.02),(end,toe+.13),(summit,z+.13),(summit,z-.02)],
                      l-.21,stop+.21,'roof_asphalt',asphalt)
            for x in (l-.22,stop+.22):
                h.tube((x,end,toe+.04),(x,summit,z+.04),.105,n=6,color=white)
            h.box(l-.23,stop+.23,end-.04,end+.04,toe-.1,toe+.085,'paint',white)

    cross(-4.95,5.84,-14.25,-6.84,-10.93,3.12,4.97,-.51)
    cross(-6.18,-1.65,7.46,16.09,11.06,2.32,4.92,-1.25)
    cross(-1.65,3.04,9.85,14.75,11.93,2.75,4.39,-.79)
    # Long house roof and lower north connector. Heights on opposite
    # slopes are independent because of the tall east shed dormer.
    def ridge(l,r,y,Y,c,left,right,peak,foot):
        h.box(l,r,y,Y,foot,.04,'stone','#938e82')
        h.box(l,r,y,Y,.04,min(left,right),'clapboard',butter,skip='u')
        for v in (y,Y):
            p=[(l,v,min(left,right)),(r,v,min(left,right))]
            if right>left:
                p.append((r,v,right))
            p.append((c,v,peak))
            if left>right:
                p.append((l,v,left))
            h.poly(p if v==y else p[::-1],'clapboard',butter)
        for x,e in [(l,left),(r,right)]:
            if e>min(left,right):
                h.box(x-.018,x+.018,y+.01,Y-.01,min(left,right),e,'clapboard',butter)
            a=x+(.21 if x>c else -.21)
            toe=e-.21*(peak-e)/abs(c-x)
            q=[(a,y-.13,toe+.13),(c,y-.13,peak+.13),(c,Y+.13,peak+.13),(a,Y+.13,toe+.13)]
            if x>c:
                q.reverse()
            h.poly(q,'roof_asphalt',asphalt)
            bottom=[(u,v,w-.15) for u,v,w in q]
            h.poly(bottom[::-1],'wood',white)
            for j in range(4):
                h.poly([bottom[j-1],bottom[j],q[j],q[j-1]],'paint',white)
            h.box(a-.055,a+.055,y-.18,Y+.18,toe-.06,toe+.08,'metal',white)
    ridge(-4.27,5.86,-10.96,5.45,.67,2.78,2.84,6.57,-.54)
    ridge(-4.41,3.10,5.45,12.05,-.57,2.41,2.64,5.53,-.77)
    cross(-4.41,.63,.55,5.39,3,5.36,7.36,-.48)
    h.box(3.45,5.84,-14.25,-10.93,.03,3.12,"clapboard",butter)
    h.extrude([(-14.25,3.12),(-10.93,3.12),(-10.93,4.97)],3.45,5.84,"clapboard",butter)
    h.extrude([(-10.26,2.81),(1.06,2.81),(1.06,5.45),(-10.26,5.45)],1,5.87,'clapboard',butter)
    h.poly([(1,-10.4,6.65),(6.04,-10.4,5.59),(6.04,1.21,5.59),(1,1.21,6.65)],'roof_asphalt',asphalt)
    for y in (-10.26,1.06):
        q=[(1,y,5.45),(5.87,y,5.45),(5.87,y,5.63),(1,y,6.65)]
        h.poly(q if y<0 else q[::-1],'clapboard',butter)
    h.box(5.82,6.04,-10.41,1.22,5.42,5.6,'wood',white)
    h.poly([(1,1.21,6.5),(6.04,1.21,5.44),(6.04,-10.4,5.44),(1,-10.4,6.5)],'wood',white)
    for y in (-10.4,1.21):
        edge=[(1,y,6.5),(6.04,y,5.44),(6.04,y,5.59),(1,y,6.65)]
        h.poly(edge if y<0 else edge[::-1],'paint',white)

    def curb(q):
        for j in range(4):
            a,b=q[j-1],q[j]
            h.poly([(*a[:2],a[2]-.14),(*b[:2],b[2]-.14),b,a],'metal','#383b42')

    # South array and six west skylights.
    for j in range(9):
        for v,V in [(-14.14,-13.16),(-13.1,-12.16)]:
            if j==8 and v>-14:continue
            l=-4.4+j*1.04
            q=[(x,y,5.21+.557*(y+10.93)) for x,y in [(l,v),(l+1,v),(l+1,V),(l,V)]]
            curb(q)
            h.poly(q,'glass','#25313a')
    for y in (-5.45,-3.21,-.97):
        for x in (-2.64,-1.01):
            q=[(u,v,6.81+.767*(u-.67)) for u,v in [(x,y),(x+.82,y),(x+.82,y+1.09),(x,y+1.09)]]
            curb(q)
            h.poly(q,'glass','#657889')
            if not lod:
                for j in range(4):
                    h.tube(q[j-1],q[j],.044,n=7,caps=False,slot='metal',color='#42484b')
    h.box(.21,1.08,-3.91,-3.04,6,7.69,'brick','#c1b9ae')
    h.box(.13,1.16,-3.99,-2.96,7.69,7.84,'metal','#514f51')

    def light(x,y,angle,z,w,H,door=False):
        f=Mesh()
        a=w/2
        f.box(-a-.079,a+.079,-.06,.025,z-.065,z+H+.08,'paint',white)
        f.box(-a,a,-.077,-.052,z,z+H,'glass','#405264' if not door else '#27323b')
        if not lod:
            for u in (-a,a):
                f.box(u-.045,u+.045,-.15,-.05,z,z+H,'wood',white)
            f.box(-a-.095,a+.095,-.185,-.05,z-.079,z+.017,'paint',white)
            f.box(-a-.1,a+.1,-.153,-.05,z+H,z+H+.095,'paint',white)
            if door:
                f.box(-a,a,-.11,-.07,z+.023,z+.65,'wood','#364148')
                f.tube((.37,-.08,z+.97),(.37,-.22,z+.97),.045,n=8,slot='metal',color='#ae9466')
        h.add(f,(x,y,0),radians(angle))

    for y in (-13.27,-10.98,-8.69):
        light(-4.95,y,-90,.59,.85,1.74)
    for y in (-4.04,-3.14,-2.24,-1.34):
        light(-4.27,y,-90,.56,.73,1.82)
    light(-4.27,-5.59,-90,.007,1,2.13,True)
    for z in (.54,3.43):
        for y in (1.71,2.57,3.43,4.29):
            light(-4.41,y,-90,z,.67,1.79)
    for z in (.58,3.36):
        for y in (-8.15,-6.23,-3.26,-.51):
            light(5.87,y,90,z,1.15,1.51)
    for x in (-3.26,-.81,1.64,4.09):
        light(x,-14.25,0,.86,1.04,1.41)
    for y in (2.34,4.11):
        light(5.86,y,90,.72,.89,1.39)
    for y in (7.26,10.11):
        light(3.1,y,90,.79,1.14,1.34)
    light(-4.41,6.39,-90,.58,.83,1.54)
    light(.64,14.75,180,.69,1.46,1.28)
    # Half-round transom and louvred vent in the forward gable.
    for x,y,z,r,col in [(-4.41,3,5.36,1.01,'#3a4851'),(-4.95,-10.93,3.71,.57,'#96968f')]:
        arc=[(x-.05,y+r*cos(j*pi/14),z+r*sin(j*pi/14)) for j in range(15)]
        h.poly(arc[::-1],'glass' if y>0 else 'metal',col)
        if not lod:
            for a,A in zip(arc,arc[1:]):
                h.tube(a,A,.053,n=6,color=white)
            if y<0:
                for j in range(6):
                    d=(r*r-(.086*j)**2)**.5
                    h.box(x-.09,x-.044,y-d,y+d,z+.086*j,z+.086*j+.028,'metal',white)
    h.box(-5.96,-4.27,-6.31,-4.87,-.32,-.009,'stone','#9f9280')
    for y in (9.37,12.56):
        z=-.725 if y<10 else -.835
        h.box(-6.24,-6.16,y-1.38,y+1.38,z,z+2.39,'metal_panel',white)
        if not lod:
            for j in range(1,5):
                h.box(-6.257,-6.238,y-1.37,y+1.37,z+.47*j,z+.47*j+.025,'metal','#b5b6b1')
        for v in (y-1.41,y+1.41):
            h.box(-6.32,-6.17,v-.06,v+.06,z-.14,z+2.46,'paint',white)
        low=(-.814,-.885) if y<10 else (-.897,-.99)
        top=[(-7.69,y-1.34,low[0]-.01),(-6.18,y-1.34,z),(-6.18,y+1.34,z),(-7.69,y+1.34,low[1]-.01)]
        for j in (1,2):
            h.poly([top[0],top[j],top[j+1]],'concrete','#85817b')
        for j in range(4):
            u,v=top[j-1],top[j]
            h.poly([(*u[:2],-1.19),(*v[:2],-1.19),v,u],'stone','#898276')
    if not lod:
        h.box(-4.53,-4.26,-4.86,-4.68,1.72,1.99,'metal','#4a4643')
        h.box(-4.56,-4.53,-4.84,-4.7,1.77,1.95,'lit_glass','#ebd6a4')
        for x,y,base in [(-4.97,-14.18,-.28),(-4.44,.61,-.49),(-6.2,7.6,-.93)]:
            h.tube((x,y,base),(x,y,2.91 if y<7 else 2.24),.054,n=8,color=white)
        for j in range(19):
            h.box(-4.965,-4.94,-14.24,-6.85,.17+j*.144,.183+j*.144,'clapboard','#c8bea7')
        h.box(5.87,6.06,-4.99,-4.56,.72,1.24,'metal','#777675')
        h.tube((5.94,-4.8,-.26),(5.94,-4.8,.78),.035,n=8,color='#777675')
    m.add(h,yaw=radians(13))
