"""East Street Commons, pale cross-gabled house.
MEASURED: offset front ridge, shallow east shed and higher rear roof.
FOUND: three sash group, side meter, single porch column and dark wood entry
https://kuhnriddle.com/work/east-street-commons/
INFERRED: west shared access, service door and rear glazing. MADE UP: hardware.
"""
NAME='cloud_ma_111066_900123'
IDS=['ma-111066_900123']
ANGLE=12.35
WALL='#e7e6e0'
ROOF='#a19783'
DOOR='#88482c'
import math

TRIM='#f4f1e7'
PANE='#263442'
BASE='#a59e92'
IRON='#423e39'

def build(b,lod,m,pieces):
    # Local coordinates parallel to the eaves. Wall stations are absolute.
    def slab(x0,x1,y0,y1,z0,z1,colour=TRIM,slot='paint'):
        m.box(x0,x1,y0,y1,z0,z1,slot,colour)
    def sheet(corners,shared=None):
        bottom=[(x,y,z-.16) for x,y,z in corners]
        m.poly(corners,'roof_asphalt',ROOF)
        m.poly(bottom[::-1],'paint','#d6d1c6')
        for i in range(len(corners)):
            if i==shared: continue  # adjoining roof shares top and soffit edges
            m.poly([bottom[i-1],bottom[i],corners[i],corners[i-1]],'paint',TRIM)
    def plane(l,r,f,h,zl,zr):
        sheet([(l,f,zl),(r,f,zr),(r,h,zr),(l,h,zl)])
    def pitch(l,r,f,h,zf,zh):
        sheet([(l,f,zf),(r,f,zf),(r,h,zh),(l,h,zh)])
    def approach(inner,outer):
        """Two sections across the fall, with the outside row at the walk."""
        def face(p):
            m.poly(p,'concrete',BASE)
        for i in (0,1):
            a,b,c,d=inner[i],outer[i],outer[i+1],inner[i+1]
            face([a,b,c])
            face([a,c,d])
        edge=[inner[0],*outer,inner[2],inner[1]]
        for a,b in zip(edge,edge[1:]+edge[:1]):
            face([(*a[:2],-.32),(*b[:2],-.32),b,a])
    def wall(side,line,l,r,windows=(),top=3.3,peak=None):
        # Cut openings in the siding. Positive depth points outdoors.
        sg=1 if side in 'SW' else -1
        def xyz(s,z,d):
            return (s,line-sg*d,z) if side in 'SN' else (line-sg*d,s,z)
        def panel(a,b,z,t,colour=WALL,slot='clapboard',depth=0):
            if b-a<.001 or t-z<.001:return
            p=[xyz(a,z,depth),xyz(b,z,depth),xyz(b,t,depth),xyz(a,t,depth)]
            m.poly(p if side in 'SE' else p[::-1],slot,colour)
        def block(a,b,z,t,d,e,col=TRIM,slot='paint'):
            x,y,_=xyz(a,z,d); X,Y,_=xyz(b,t,e)
            slab(x,X,y,Y,z,t,col,slot)
        base=min([.01]+[z-.07 for _,_,z,_,n in windows if n<0])
        panel(l,r,-.45,base,BASE,'concrete')
        if not lod:
            for s in (l+.073,r-.073):
                block(s-.055,s+.055,.025 if side in "SN" else .01,top,.009,.047)
        last=l
        for s,w,z,h,n in sorted(windows):
            a=s-w/2; e=s+w/2; t=z+h
            assert a>=last and e<=r and t<=top,(side,line,s)
            panel(last,a,base,top);panel(a,e,base,z);panel(a,e,t,top)
            last=e
            if lod:
                panel(a,e,z,t,PANE if n>0 else (DOOR if n==0 else TRIM),'glass' if n>0 else 'paint')
                continue
            # Casing, deep jambs, stepped sill and drip cap
            for u in (a,e):block(u-.046,u+.046,z,t,-.17,.07)
            block(a-.055,e+.055,t,t+.096,-.17,.088)
            block(a-.076,e+.076,t+.096,t+.12,-.02,.109)
            block(a-.06,e+.06,z-.068,z,-.17,.125,TRIM if n>0 else BASE,'paint' if n>0 else 'concrete')
            if n>0:
                panel(a,e,z,t,PANE,'glass',-.14)
                for j in range(n):
                    u=a+j*w/n;v=u+w/n
                    if j:block(u-.045,u+.045,z,t,-.15,.016)
                    block(u+.03,v-.03,z+.49*h,z+.49*h+.052,-.148,-.055)
                    block((u+v)/2-.013,(u+v)/2+.013,z+.5*h,t,-.145,-.112)
                    block(u+.04,v-.04,z+.75*h,z+.75*h+.024,-.14,-.109)
            elif n==0:
                block(a+.04,e-.04,z+.004,t-.004,-.18,-.122,DOOR,'wood')
                panel(a+.13,e-.13,t-.68,t-.13,PANE,'glass',-.09)
                for u in (s-.12,s+.12):block(u-.017,u+.017,t-.68,t-.13,-.108,-.066,DOOR)
                block(a+.13,e-.13,t-.42,t-.39,-.097,-.058,DOOR)
                for u in (a+.16,s+.06):
                    block(u,u+.29,z+.17,t-.81,-.115,-.09,'#82432b','wood')
                    block(u+.025,u+.265,z+.2,t-.84,-.088,-.07,DOOR,'wood')
                block(a+.085,a+.15,z+.84,z+1.12,-.125,-.06,IRON,'metal')
                block(a+.11,a+.25,z+.92,z+.96,-.065,.008,'#ad9866','metal')
                u=e+.24
                block(u-.08,u+.08,t-.45,t-.21,0,.18,'#ffdea3','lit_glass')
                for j in (t-.49,t-.21):block(u-.11,u+.11,j,j+.055,-.01,.2,IRON,'metal')
            else:
                panel(a,e,z,t,'#dfded7','paint',-.125)
                for j in range(4):
                    for k in range(-n):
                        u=a+w*k/(-n);v=u+w/(-n);q=z+h*j/4
                        block(u+.06,v-.06,q+.04,q+h/4-.04,-.13,-.084)
                        if j==3:
                            for i in range(4):
                                c=u+.1+(v-u-.2)*i/4
                                panel(c,c+(v-u-.2)/4-.03,q+.13,q+.37,PANE,'glass',-.07)
        panel(last,r,base,top)
        if peak:
            c,z=peak
            p=[xyz(l,top,0),xyz(r,top,0),xyz(c,z,0)]
            m.poly(p if side in 'SE' else p[::-1],'clapboard',WALL)
    def post(x,y,base,head):
        slab(x-.082,x+.082,y-.082,y+.082,base+.006,head)
        if not lod:
            for z in (base+.015,head-.139):slab(x-.11,x+.11,y-.11,y+.11,z,z+.13)
    def pipe(x,y,z):
        if not lod:
            slab(x-.04,x+.04,y-.048,y+.048,-.26,z,TRIM,'metal')
            for h in (.34,2.35):slab(x-.047,x+.047,y-.055,y+.055,h,h+.035,BASE,'metal')
    def flue(x,y,z):
        if not lod:
            m.tube((x,y,z-.29),(x,y,z+.39),.078,n=10,slot='metal',color='#928e89')
            m.tube((x,y,z+.38),(x,y,z+.45),.107,n=10,slot='metal',color=IRON)
    # Transverse roof with the forward gable shifted east of the rear ridge.
    pitch(-6.7,8.58,-7.66,-3.37,3.27,6.81)
    plane(-4.76,-.42,-3.45,9.77,3.22,6.81)
    plane(-.42,3.97,-3.36,9.77,6.79,3.2)
    # Keep the measured pitch through the intersection with the rear gable.
    def shed(x):
        return 5.18 - (x-1.95)*1.85/7.13
    def main_east(x):
        return 6.79 - (x+.42)*3.59/4.39
    # Run the head inside the main roof. The front follows the transverse
    # valley. Mitre both soffits too so neither eave projects through the other.
    def valley(x):
        return -3.37 + (6.81-shed(x))*4.4/3.62
    head=(1.25,valley(1.25),shed(1.25))
    foot=(8.58,valley(8.58),shed(8.58))
    sheet([(-6.7,-3.37,6.81),(8.58,-3.37,6.81),foot,head,
           (1.25,1.03,3.19),(-6.7,1.03,3.19)],shared=3)
    sheet([head,foot,(9.08,.99,shed(9.08)),(9.08,5.06,shed(9.08)),
           (1.25,5.06,shed(1.25))],shared=1)
    plane(-2.3,.77,-8.51,-4.04,3.27,6.25)
    plane(.77,3.84,-8.51,-4.04,6.25,3.27)
    pitch(-8.33,-5.2,-5.39,-2.19,3.27,5.94)
    pitch(-8.33,-5.2,-2.19,.99,5.94,3.21)
    # Return beside the recessed entrance
    wall('W',-7.99,-5.03,.72,[(-2.33,.93,.94,1.52,1)],3.43,(-2.19,5.81))
    wall('S',-5.03,-7.99,-1.98,[(-7.17,.86,.88,1.58,1),(-5.28,.85,.94,1.53,1),(-2.89,1.07,.095,2.1,0)],3.51)
    wall('W',-1.98,-7.98,-5.03,[(-5.97,.93,.91,1.53,1)],3.46)
    wall('S',-7.98,-1.98,3.52,[(.79,2.72,.88,1.61,3)],3.46,(.77,6.15))
    slab(.28,1.26,-8.05,-7.98,3.68,4.76)
    slab(.37,1.17,-8.07,-8.04,3.78,4.68,PANE,'glass')
    if not lod:
        slab(.75,.79,-8.09,-8.06,3.79,4.67)
        slab(.36,1.18,-8.104,-8.065,4.2,4.24)
        slab(.21,1.33,-8.13,-7.97,3.61,3.7)
    wall('E',3.52,-7.98,-7.22,[],3.48)
    wall('S',-7.22,3.52,8,[(5.77,.94,.95,1.55,1)],3.5)
    wall('E',8,-7.22,4.74,[(-5.93,.78,1.53,.87,1),(-3.82,.78,1.53,.87,1),
                           (2.58,1.77,.9,1.55,2)],3.5)
    m.poly([(8,-7.22,3.5),(8,valley(8),3.5),(8,-3.37,6.71)],'clapboard',WALL)
    wall('N',4.74,3.16,8,[(5.15,1,.09,2.1,0)],3.49)
    # North cheek spans the service wall and continues inboard over the
    # main slope. Both seams land inside the 160 mm roof thickness.
    def cheek(l,r,zl,zr):
        m.poly([(r,4.74,zr),(l,4.74,zl),(l,4.74,shed(l)-.08),
                (r,4.74,shed(r)-.08)],'clapboard',WALL)
    cheek(1.36,3.16,main_east(1.36)-.12,main_east(3.16)-.12)
    cheek(3.16,8,3.49,3.49)
    wall('E',3.16,4.74,9.42,[(7,.88,1,1.42,1)],main_east(3.16)-.08)
    wall('N',9.42,-4.38,3.16,[(-1,1.88,1.05,1.47,2)],3.47,(-.42,6.69))
    wall('W',-4.38,.72,9.42,[(5.92,4.8,-.066,2.29,-4)],3.42)
    wall('N',.72,-7.99,-4.38,[],3.46)
    # Front walk turns toward the shared west drive.
    post(-6.18,-7.23,.066,3.41)
    slab(-6.37,-1.96,-7.36,-5.02,-.35,.065,'#b8b5aa','concrete')
    slab(-6.38,-1.99,-7.42,-7.18,3.01,3.29)
    slab(-6.37,-6.14,-7.2,-5,3.02,3.3)
    slab(-6.32,-2.02,-7.24,-5.08,3.09,3.14)
    if not lod:
        slab(-8.18,-7.98,-4.48,-4.12,.78,1.28,'#919391','metal')
        slab(-8.13,-8.04,-4.34,-4.25,-.28,.79,IRON,'metal')
        slab(-4.8,-4.5,-6.5,-6.2,3.06,3.1,'#ffdfaa','lit_glass')
        slab(-3.68,-2.23,-5.95,-5.26,.066,.086,IRON,'wood')
    pipe(-7.96,-5.1,3.46)
    pipe(8.04,-7,3.47)
    pipe(3.22,9.29,3.88)
    flue(-2.72,-2.73,6.3)
    flue(-2.23,-2.73,6.3)
    # Rake over the recessed corner
    m.poly([(-6.28,.72,3.29),(-6.28,-7.31,3.29),(-6.28,-3.37,6.7)],'clapboard',WALL)
    m.poly([(-6.19,-7.31,3.29),(-6.19,.72,3.29),(-6.19,-3.37,6.7)],'paint',TRIM)
    if not lod:
        slab(-7.96,-6.36,-5.11,-5.04,.08,.22)
        slab(-6.6,-2.3,-7.74,-7.65,3.12,3.24,TRIM,'metal')
        slab(3.67,8.54,-7.74,-7.65,3.12,3.24,TRIM,'metal')
    if not lod:
        # Dark line under the front fascia and a low threshold joining the walk.
        slab(-6.33,-2.12,-7.45,-7.39,2.97,3.015,'#b3ada3','metal')
        slab(-3.51,-2.27,-5.24,-5.01,.065,.092,BASE,'concrete')
    # Short west garage apron. Order stations north to south.
    ys=(8.32,5.92,3.52)
    approach([(-4.505,y,-.067) for y in ys],
             [(-5.5,y,z) for y,z in zip(ys,(-.185,-.144,-.112))])
    xs=(-4.49,-3.8,-3.16)
    approach([(x,-7.36,.064) for x in xs],
             [(x,-8.17,z) for x,z in zip(xs,(.011,0,-.01))])
    a=math.radians(ANGLE)
    c,s=math.cos(a),math.sin(a)
    m.v=[(c*x-s*y,s*x+c*y,z) for x,y,z in m.v]
