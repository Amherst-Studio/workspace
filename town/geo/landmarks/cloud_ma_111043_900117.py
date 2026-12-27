"""East Street Commons, olive porch.
MEASURED: longitudinal ridge 7.60, transverse 6.92, low west shed.
FOUND: paired attic sash, four posts, side bay and rails in the drone pass
https://kuhnriddle.com/work/east-street-commons/
INFERRED: garage hand and east landing from paving. MADE UP: rear openings and fixtures.
"""
NAME='cloud_ma_111043_900117'
IDS=['ma-111043_900117']
ANGLE=12.75
WALL='#d4cfae'
ROOF='#a19783'
DOOR='#995131'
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
    # Through ridge and lower cross roof, with the west bay set down.
    plane(-4,.41,-8.67,11.58,3.26,7.61)
    plane(.41,4.83,-8.67,11.58,7.61,3.24)
    pitch(-8.46,7.65,-7.52,-3.03,3.25,6.94)
    pitch(-8.46,7.65,-3.03,1.42,6.94,3.27)
    plane(-8.12,-2.12,-1.4,5.54,3.49,5.19)
    pitch(-9.74,-6.2,-4.04,-1.47,3.31,5.48)
    pitch(-9.74,-6.2,-1.47,1.33,5.48,3.19)
    pitch(6.55,8.98,-4.08,-1.49,3.3,5.46)
    pitch(6.55,8.98,-1.49,1.35,5.46,3.17)
    # Porch canopy and the high paired lights
    sheet([(-3.94,-11.24,3.38),(4.82,-11.24,3.38),(3.47,-8.54,4.48),(-2.64,-8.54,4.48)])
    for x,u in ((-3.94,-2.64),(4.82,3.47)):
        p=[(x,-11.24,3.38),(u,-8.54,4.48),(x,-8.54,3.38)]
        sheet(p if x<0 else p[::-1])
    wall('S',-8.55,-3.38,4.34,[(-2.06,.9,1,1.6,1),(.27,.9,1,1.55,1),(2.7,1.06,.24,2.1,0)],3.73,(.41,7.51))
    def attic(y):
        slab(-.54,1.36,y-.07,y,4.64,5.99)
        for x in (-.02,.84):
            slab(x-.377,x+.377,y-.085,y-.065,4.75,5.87,PANE,'glass')
            if not lod:
                slab(x-.019,x+.019,y-.106,y-.08,4.76,5.86)
                slab(x-.38,x+.38,y-.108,y-.084,5.29,5.33)
    attic(-8.55)
    wall('W',-3.38,-8.55,-6.7,[(-7.66,.84,.99,1.54,1)],3.72)
    wall('S',-6.7,-8.1,-3.38,[(-6.55,.83,1.56,.94,1)],3.67)
    wall('W',-8.1,-6.7,-3.55,[(-5.79,.81,1.52,.94,1)],3.6)
    wall('S',-3.55,-9.24,-8.1,[],3.58)
    wall('W',-9.24,-3.55,.78,[(-1.56,1.89,.93,1.53,2)],3.56,(-1.47,5.35))
    wall('N',.78,-9.24,-7.56,[],3.6)
    wall('W',-7.56,.78,5.18,[(3.2,1.76,1,1.5,2)],3.52)
    wall('N',5.18,-7.56,-3.24,[(-5.18,1.1,.09,2.1,0)],3.5)
    m.poly([(-3.24,5.18,3.5),(-7.56,5.18,3.5),(-3.24,5.18,4.76)],'clapboard',WALL)
    wall('W',-3.24,5.18,11.22,[(7.17,.89,1.16,1.31,1),(9.67,.89,1.16,1.31,1)],3.87)
    wall('N',11.22,-3.24,4.34,[(.65,2.28,.91,1.62,3)],3.65,(.41,7.47))
    wall('E',4.34,1,11.22,[(6.55,4.88,.022,2.3,-4)],3.54)
    wall('N',1,4.34,8.55,[(6.78,1.48,1.14,1.25,2)],3.46)
    wall('E',8.55,-3.54,1,[(-1.5,1.7,1,1.5,2)],3.48,(-1.48,5.3))
    wall('S',-3.54,7.24,8.55,[],3.49)
    wall('E',7.24,-6.85,-3.54,[],3.6)
    wall('S',-6.85,4.34,7.24,[(5.89,.9,1,1.47,1)],3.59)
    wall('E',4.34,-8.55,-6.85,[],3.55)
    # The porch is open to the east. Keep its approach out of the drive.
    slab(-3.4,4.35,-10.8,-8.53,-.38,.19,'#c9c4b7','concrete')
    slab(-3.45,4.4,-10.86,-8.54,.18,.225)
    slab(-3.45,4.4,-10.845,-10.595,3.05,3.51)
    for x in (-3.31,-.83,1.68,4.25):post(x,-10.72,.22,3.1)
    for z in (.33,1.1):
        slab(-3.31,4.25,-10.77,-10.67,z,z+.064)
        slab(-3.37,-3.25,-10.6,-8.61,z,z+.064)
    if not lod:
        for j in range(55):
            x=-3.16+.134*j
            if min(abs(x-p) for p in (-.83,1.68,4.25))>.1:slab(x-.021,x+.021,-10.74,-10.7,.39,1.105)
        for j in range(14):
            y=-10.54+j*.14
            slab(-3.33,-3.29,y,y+.043,.39,1.105)
        slab(-3.9,4.78,-11.33,-11.23,3.23,3.36,TRIM,'metal')
    pipe(-8.16,-6.72,3.57)
    pipe(4.39,10.96,3.51)
    flue(-5.13,-3.6,6.48)
    # Full cross-gable cheeks continue above the small paired windows.
    for x in (-8.1,7.24):
        p=[(x,-7.01,3.6),(x,.92,3.6),(x,-3.03,6.85)]
        m.poly(p if x>0 else p[::-1],'clapboard',WALL)
    if not lod:
        slab(-2.61,3.43,-8.645,-8.55,4.43,4.53)
        slab(-3.34,4.25,-10.74,-8.57,3.01,3.06,'#ece4d2')
        for x in (-1.62,2.68):
            slab(x-.13,x+.13,-9.67,-9.41,2.988,3.015,'#ffe0b2','lit_glass')
        slab(-9.29,-9.23,-2.1,-1.04,.16,.35,IRON,'metal')
        slab(-8.19,-3.37,-6.78,-6.71,.04,.2)
        slab(4.33,4.53,2.12,2.49,.77,1.36,'#878980','metal')
        slab(4.4,4.48,2.24,2.32,-.23,.8,IRON,'metal')
    # East-facing garage, a metre from sill to crossfall.
    ys=(4.11,6.55,8.99)
    approach([(4.465,y,.021) for y in ys],
             [(5.5,y,z) for y,z in zip(ys,(-.026,-.069,-.124))])
    # One intermediate tread, then a short splayed landing.
    slab(4.35,4.94,-10.47,-8.99,-.38,.082,BASE,'concrete')
    ys=(-10.47,-9.74,-8.99)
    approach([(4.94,y,-.035) for y in ys],
             [(5.51,y,z) for y,z in zip(ys,(-.144,-.087,-.049))])
    a=math.radians(ANGLE)
    c,s=math.cos(a),math.sin(a)
    m.v=[(c*x-s*y,s*x+c*y,z) for x,y,z in m.v]
