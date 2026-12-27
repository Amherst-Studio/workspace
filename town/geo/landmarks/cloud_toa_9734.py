"""Cape with a pair of front dormers and stepped rear shed roofs."""
from mesh import Mesh
from math import radians,pi
NAME='cloud_toa_9734'
IDS=['toa-9734']

def build(b,lod,m,pieces):
    t=Mesh()
    B=t.box
    shingle='#9e9fab'
    roof='#6f626b'
    white='#eceae2'
    def wing(l,r,profile):
        # Profile lists actual outer roof breaks, including the tails.
        underside=[(y,z-.17) for y,z in profile]
        if l==-4.31:
            underside=underside[:-1]+[(2.51,5.40)]
            profile=profile[:-1]+[(2.51,5.57)]
        t.extrude(underside+profile[::-1],l-.25,r+(.76 if l==-4.31 else .25),'roof_asphalt',roof)
        def inset(i,j):
            y,z=underside[i]
            v,w=underside[j]
            return (y+.3*(1 if i==0 else -1),z+.3*(w-z)/abs(v-y))
        a,d=inset(0,1),inset(-1,-2)
        if l==-4.31:d=(1.75,5.714)
        t.extrude([(a[0],.14),(d[0],.14),d]+underside[1:-1][::-1]+[a],l,r,'wall_shingle',shingle)
        B(l,r,a[0],d[0],-1,.14,'stone','#776f62')
        for y,z in profile[::len(profile)-1]:
            B(l-.27,r+(.78 if l==-4.31 else .27),y-.04,y+.04,z-.22,z-.015,'paint',white)
    wing(-4.31,5.13,[(-6.35,3.01),(-5,4.31),(-2.02,7.83),(-1.02,7.03),(2.05,5.76)])
    wing(-9.27,-4.31,[(-3.41,2.62),(-.46,5.98),(1.7,3.21)])
    wing(5.13,9.38,[(-6.25,2.9),(-3,4.08),(-.93,6.27),(1.98,5.21)])
    wing(9.38,11.72,[(-4.23,2.75),(-.97,6.21),(1.84,3.32)])
    wing(-9.26,-5.02,[(1.1,3.86),(9.93,3.51)])
    wing(-5.02,1.71,[(1.45,3.92),(5.55,3.34)])
    wing(5.13,9.44,[(1.38,3.97),(3.48,3.44)])
    B(.76,1.58,-2.63,-1.91,6.7,8.67,'brick','#765b51')
    B(.61,1.66,-2.71,-1.83,8.67,8.86,'stone','#817c73')
    def pane(x,y,z,w=.74,h=1.38,a=0,shutters=False):
        q=Mesh()
        d=w/2
        q.box(-d,d,-.052,.02,0,h,'glass','#262d35',skip='b')
        for j in [-1,1]:
            k=d*j
            q.box(k-.048,k+.048,-.112,.01,-.065,h+.065,'paint',white,skip='b')
            if shutters:
                k+=j*.214
                q.box(k-.131,k+.131,-.093,.012,-.01,h+.02,'paint','#2a282b',skip='b')
        if not lod:
            for u in [0,h]:
                q.box(-d-.11,d+.11,-.137,.013,u-.05,u+.05,'paint',white,skip='b')
            q.box(-d+.03,d-.03,-.083,.01,.5*h-.024,.5*h+.024,'paint',white,skip='b')
            q.box(-.015,.015,-.079,.013,.01,h-.01,'paint',white,skip='b')
        t.add(q,(x,y,z),a)
    for x in [-2.07,3.28]:
        q=Mesh()
        q.extrude([(-.65,3.76),(.65,3.76),(.65,5.6288),(0,6.06),(-.65,5.6288)],-5.22,-3.27,'wall_shingle',shingle)
        q.extrude([(-1.01,5.39),(0,6.06),(1.01,5.39),(1.01,5.56),(0,6.22),(-1.01,5.56)],-5.42,-3.22,'roof_asphalt',roof)
        t.add(q,(x,0,0),pi/2)
        pane(x,-5.22,4.38,.74,1.03)
        for s in [-1,1]:
            t.tube((x,-5.43,6.14),(x+s*1.01,-5.43,5.475),.062,n=6,color=white)
    for x in [-3.19,-1.46,2.36,4.07]:
        pane(x,-6.05,1.01,.76,1.5,shutters=True)
    for x in [6.75,8.47]:
        pane(x,-5.95,.91,.8,1.36,shutters=True)
    pane(10.55,-3.93,.87,1,1.36)
    for y in [-2.69,-.38,1.09]:
        pane(11.72,y,.99,.81,1.26,pi/2)
    for y in [-1.55,.42,3.14,5.81,8.28]:
        pane(-9.27,y,.93,.9,1.29,-pi/2)
    for x,y in [(-8.05,9.63),(-6.2,9.63),(-4.02,5.25),(-1.86,5.25),(.58,5.25),(6.41,3.18),(8.29,3.18),(10.61,1.54)]:
        pane(x,y,.88,1.18,1.52,pi)
    for x in [-2.92,-.84,1.23,3.48]:
        pane(x,1.75,4.21,1.02,1.14,pi)
    pane(3.46,1.75,.99,1.57,1.43,pi)
    # White panelled overhead door on the north wing.
    B(-8.93,-5.65,-3.24,-3.1,-.31,2.44,'paint',white)
    for j in range(6):
        x=-8.75+j*.5
        B(x,x+.41,-3.29,-3.23,1.53,2.09,'glass','#293441')
        if not lod:
            for z in [.06,.76]:
                B(x,x+.41,-3.27,-3.22,z,z+.56,'paint','#dddcd9')
    # Threshold follows edge 1 and rolls down to the apron.
    apron=[(-8.97,-4.63,-.285),(-5.57,-4.63,-.187),(-5.57,-3.24,-.123),(-8.97,-3.24,-.235)]
    t.poly(apron,'concrete','#898984')
    for j in range(4):
        p,q=apron[j-1],apron[j]
        t.poly([p,(*p[:2],-.67),(*q[:2],-.67),q],'concrete','#797974')
    B(-.19,1.17,-6.16,-6.04,.31,2.86,'paint',white)
    B(-.055,1.035,-6.21,-6.16,.32,2.7,'paint','#d3d5cd')
    for x in [.09,.54]:
        for z in [.54,1.54]:
            B(x,x+.34,-6.24,-6.21,z,z+.77,'paint',white)
    B(.83,.9,-6.34,-6.22,1.31,1.46,'metal','#5e4936')
    for x in [-.39,1.36]:
        B(x-.082,x+.082,-6.25,-6.03,1.98,2.27,'lit_glass','#e6d3a4')
    # Small peaked entrance roof over the recorded projecting stoop.
    porch=Mesh()
    porch.extrude([(-1.46,2.82),(0,3.99),(1.46,2.82),(1.46,3),(0,4.17),(-1.46,3)],-8.01,-4.63,"roof_asphalt",roof)
    porch.extrude([(-1.25,2.86),(1.25,2.86),(1.25,2.988),(0,3.99),(-1.25,2.988)],-7.79,-6.05,"wall_shingle",shingle)
    t.add(porch,(.51,0,0),pi/2)
    for x in [-.58,1.6]:
        B(x-.09,x+.09,-7.77,-7.59,.31,2.86,"paint",white)
    B(-.75,1.77,-7.86,-6.05,-.63,.31,'stone','#8c8375')
    for j in range(3):
        B(-.42,1.44,-8.19-.33*j,-7.86-.33*j,-.68,.13-.18*j,'stone','#a29c92')
    m.add(t,yaw=radians(-76.7))
