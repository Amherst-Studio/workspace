"""East Street Commons, yellow house at the bend.
MEASURED: 7.52 ridge and short 6.64 continuation to the north.
FOUND: paired window beside inward-facing single, warm siding and shaded entry
https://kuhnriddle.com/work/east-street-commons/
INFERRED: four posts and two singles from the L type (film 2.24 s) and 8.2 m canopy.
MADE UP: exact spacing and rear openings. See research for the limits of the view.
"""
NAME='cloud_ma_111089_900133'
IDS=['ma-111089_900133']
ANGLE=12.4
WALL='#fff8d5'
ROOF='#b5ad82'
DOOR='#87472b'
import math

TRIM='#f4f1e7'
PANE='#263442'
BASE='#a59e92'
IRON='#423e39'

def build(b,lod,m,pieces):
    # Local coordinates parallel to the eaves. Wall stations are absolute.
    def slab(x0,x1,y0,y1,z0,z1,colour=TRIM,slot='paint'):
        m.box(x0,x1,y0,y1,z0,z1,slot,colour)
    def sheet(corners):
        bottom=[(x,y,z-.16) for x,y,z in corners]
        m.poly(corners,'roof_asphalt',ROOF)
        m.poly(bottom[::-1],'paint','#d6d1c6')
        for i in range(len(corners)):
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
    # L plan. The east pitch continues over the narrower rear gable.
    pitch(-12.03,3.24,-5.54,-1.22,3.29,6.85)
    pitch(-12.03,3.24,-1.22,3.1,6.85,3.27)
    plane(-1,3.19,-9.72,4.45,3.33,7.53)
    plane(3.19,7.44,-9.72,4.45,7.53,3.31)
    plane(.75,4.08,4.45,10.42,3.32,6.65)
    plane(4.08,7.44,4.45,10.42,6.65,3.3)
    wall('N',4.31,-.55,7.04,[],3.55,(3.19,7.42))
    wall('N',10.11,1.1,7.04,[(3.52,1.99,.86,1.65,2),(5.99,.8,1.33,1.04,1)],3.58,(4.08,6.54))
    wall('W',1.1,4.31,10.11,[(6.22,1.06,.1,2.1,0),(8.65,.86,.96,1.48,1)],3.54)
    wall('W',-.55,2.79,4.31,[],3.7)
    wall('N',2.79,-11.51,-.55,[(-9.35,.94,1.48,1.01,1),(-5.2,1.05,.1,2.1,0),(-2.27,1.79,.89,1.58,2)],3.44)
    wall('W',-11.51,-4.86,2.79,[(-2.78,.85,1.41,1.07,1),(.12,.85,1.41,1.07,1)],3.48,(-1.22,6.75))
    wall('S',-4.86,-11.51,-.55,[(-8.36,5.01,-.014,2.25,-4),(-2.22,1.87,.84,1.61,2)],3.75)
    wall('W',-.55,-9.62,-4.86,[(-8.61,1.05,.061,2.1,0),(-6.19,1.03,.89,1.52,1)],3.71)
    wall('S',-9.62,-.55,7.04,[(1.98,.97,.93,1.52,1),(5.13,.97,.93,1.52,1)],3.63,(3.19,7.44))
    wall('E',7.04,-9.62,10.11,[(-7.69,.87,1.41,1.02,1),(-4.58,.87,1.41,1.02,1),(.87,1.85,.93,1.53,2),(7.25,.92,1,1.52,1)],3.59)
    # Shallow canopy wrapped around the entry, with trimmed hips.
    sheet([(-1.06,-12.1,3.42),(7.52,-12.1,3.42),(6.28,-9.61,4.35),(.15,-9.61,4.35)])
    sheet([(-1.06,-12.1,3.42),(.15,-9.61,4.35),(-1.06,-9.61,3.42)])
    sheet([(7.52,-9.61,3.42),(6.28,-9.61,4.35),(7.52,-12.1,3.42)])
    slab(-.68,7.09,-11.78,-9.61,-.4,.066,'#b9b6af','concrete')
    slab(-1.96,-.54,-9.61,-7.7,-.39,.031,'#b9b6af','concrete')
    slab(-.73,7.15,-11.79,-11.53,3.03,3.46)
    slab(-.65,7.08,-11.6,-9.6,3.1,3.18)
    for x in (-.54,1.98,4.44,6.94):post(x,-11.66,.06,3.08)
    slab(2.13,4.26,-9.7,-9.61,4.67,6)
    for x in (2.72,3.67):
        slab(x-.426,x+.426,-9.717,-9.68,4.77,5.9,PANE,'glass')
        if not lod:
            slab(x-.021,x+.021,-9.747,-9.71,4.78,5.89)
            slab(x-.431,x+.431,-9.754,-9.72,5.32,5.36)
    if not lod:
        slab(.35,6.04,-9.74,-9.61,4.36,4.45)
        slab(-1.53,-.8,-9.36,-7.94,.032,.049,'#625848','wood')
        slab(-12,0,-5.64,-5.53,3.14,3.27,TRIM,'metal')
        slab(-11.66,-11.5,1.36,1.73,.89,1.4,'#979589','metal')
        slab(-11.62,-11.54,1.45,1.54,-.26,.91,IRON,'metal')
        for x in (-10.06,-6.65):
            slab(x-.11,x+.11,-5.06,-4.86,2.58,2.74,IRON,'metal')
            slab(x-.084,x+.084,-5.02,-4.9,2.46,2.59,'#fbe6ba','lit_glass')
    pipe(-11.57,-4.77,3.65)
    pipe(6.89,10.17,3.55)
    pipe(-.61,3.91,3.65)
    flue(-3.18,-1.96,6.25)
    # Measured approach samples on the apron facing the paired sash, short of the garage.
    if not lod:
        slab(-.71,-.55,-9.21,-8.02,.032,.056,BASE,'concrete')
        slab(-1.02,7.48,-12.18,-12.09,3.28,3.41,TRIM,'metal')
        for x in (1.7,4.68):
            slab(x-.11,x+.11,-10.84,-10.62,3.08,3.12,'#ffdfb3','lit_glass')
    flue(2.46,-4.53,6.82)
    # Grade samples across the garage toe, then the entry return.
    xs=(-10.865,-8.36,-5.855)
    approach([(x,-4.985,-.015) for x in xs],
             [(x,-6.08,z) for x,z in zip(xs,(-.142,-.107,-.06))])
    ys=(-7.93,-8.38,-8.83)
    approach([(-1.96,y,.03) for y in ys],
             [(-3.61,y,z) for y,z in zip(ys,(-.072,-.087,-.101))])
    a=math.radians(ANGLE)
    c,s=math.cos(a),math.sin(a)
    m.v=[(c*x-s*y,s*x+c*y,z) for x,y,z in m.v]
