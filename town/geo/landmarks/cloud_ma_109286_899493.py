"""Big Y Express, Hadley. Measured canopy pan, high rim and lower shop with roof plant.
Found paired islands, headers and glazed corner at https://www.loc8nearme.com/massachusetts/hadley/big-y-express/2287859/
Inferred island clearances, door position and wrap. Rear service fittings invented.
"""
from math import atan2, pi
from mesh import Mesh
from letters import sign

NAME = 'hadley_express'
IDS = ['ma-109286_899493']
WHITE, BLUE, RED = '#ecebe3', '#13379d', '#c53c46'
SAND, POST, DARK = '#e6e4d0', '#ccc6b3', '#302f32'


def build(b, lod, m, pieces):
    a = Mesh()
    box = a.box
    # Local X follows the long roadside eave. The canopy is open all the way through.
    box(-23.17,23.32,-3.12,5.97,4.32,4.55,'metal_panel',WHITE)
    for y in (-3.24,5.97):
        box(-23.29,23.44,y,y+.12,4.39,5.27,'metal_panel',WHITE)
        box(-23.32,23.47,y-.02,y+.14,4.27,4.39,'metal',BLUE)
    for x in (-23.29,23.32):
        box(x,x+.12,-3.12,5.97,4.39,5.27,'metal_panel',WHITE)
        box(x-.02,x+.14,-3.10,5.95,4.27,4.39,'metal',BLUE)
    # Straight painted bands on the end faces, clear of the lower reveal.
    for x, direction in ((23.45,1),(-23.30,-1)):
        for color, z in ((RED,4.94),(BLUE,4.64)):
            a.poly([(x,-3.1,z+.13),(x,3.92,z-.14),(x,3.92,z+.05),
                    (x,-3.1,z+.32)][::direction],'paint',color)
    if not lod:
        for x in range(-22,23,2):
            box(x,x+.07,-3.1,5.94,4.55,4.64,'metal','#bbbabe')
        for y in (-2.8,1.5,5.6):
            box(-23,23,y,y+.07,4.64,4.69,'metal','#98999c')
        for x in (-16,16):
            sign(a,'BIG Y EXPRESS',x,6.105,4.62,.39,pi,.018,'paint',BLUE)
    # Four pairs of dispensers. The small concrete bases follow the crossfall.
    for j,(x,h) in enumerate(((-19.8,.07),(-9.9,.12),(10,.04),(19.9,-.11))):
        box(x-.61,x+.61,-3.08,5.95,-.55,h,'concrete','#a09d95')
        box(x-.45,x+.45,-2.75,5.62,2.36,2.89,'metal_panel',WHITE)
        box(x-.26,x+.26,-3.1,5.95,4.13,4.32,'metal',POST)
        for side in (-1,1):
            if not lod:
                sign(a,'SELF',x,5.63 if side>0 else -2.76,2.51,.21,
                     pi if side>0 else 0,.012,'paint',DARK)
            y=1.44+side*1.42
            box(x-.25,x+.25,y-.44,y+.44,-.57,4.13,'metal_panel',POST)
            box(x-.265,x+.265,y-.46,y+.46,h+.01,h+.23,'metal','#65666a')
            y=1.44+side*3.48
            box(x-.29,x+.29,y-.61,y+.61,h,h+.51,'metal_panel',WHITE)
            box(x-.31,x+.31,y-.64,y+.64,h+.51,2.36,'metal',DARK)
            if lod:
                continue
            for dx in (-1,1):
                def panel(d,z,w,t,c,sl='paint',v=0):
                    u=x+d*dx
                    box(u-.014,u+.014,y+v-w/2,y+v+w/2,z,z+t,sl,c)
                panel(.46,2.43,1.61,.39,BLUE)
                number = j*4+(2 if side>0 else 4)-(dx<0)
                sign(a,str(number),x+.48*dx,y+side*.47,2.51,.21,dx*pi/2,.012,'paint',WHITE)
                panel(.325,h+1.31,.78,.43,'#92abb5','glass')
                panel(.325,h+.93,.24,.29,'#73747b','metal')
                for k,c in enumerate(('#d9ad38',RED,'#468650')):
                    panel(.33,h+.7,.17,.15,c,v=.23*(k-1))
                panel(.30,h+.19,.74,.1,RED)
                panel(.34,h+1.81,.99,.07,'#d8d5c5')
                box(x+dx*1.7-.21,x+dx*1.7+.21,y-.19,y+.19,4.26,4.32,'lit_glass','#fff5d6')
                hose=[(x+dx*u,y+side*v,h+z) for u,v,z in
                      ((.2,.56,1.94),(.35,.75,1.85),(.5,.74,.36),(.5,.65,.21),(.5,.47,.23),(.42,.44,.98))]
                for p,q in zip(hose,hose[1:]):
                    a.tube(p,q,.023,n=6,color='#232327')
                panel(.41,h+.93,.11,.26,'#4c5655','metal',side*.44)
            guard=y+side*.91
            for dx in (-.45,.45):
                a.tube((x+dx,guard,-.52),(x+dx,guard,h+.51),.05,n=8,slot='metal',color=WHITE)
            a.tube((x-.48,guard,h+.51),(x+.48,guard,h+.51),.05,n=8,slot='metal',color=WHITE)
    # The island headers alternate with shallow recessed luminaires.
    if not lod:
        for x in (-15,-5,5,15):
            for y in (-1.7,1.4,4.6):
                box(x-.29,x+.29,y-.25,y+.25,4.25,4.32,'metal',POST)
                box(x-.23,x+.23,y-.19,y+.19,4.23,4.25,'lit_glass',WHITE)
    # Shop elevations, local -Y faces out. Sills undercut the glazing.
    def wall(x,y,angle,length,openings):
        w=Mesh()
        def run(l,r,z,t):
            if r>l:
                start = .2 if angle in (pi/2,-pi/2) else 0
                w.box(max(start,l),min(length-start,r),0,.2,z,t,'clapboard',SAND,'lrud' if start else 'ud')
        last=0
        for l,r,sill in openings:
            run(last,l,-.65,3.25)
            run(l,r,-.65,sill)
            door=sill<.3
            head=sill+2.10 if door else 2.22
            run(l,r,head,3.25)
            w.box(l,r,.13,.17,sill+.04,head,'glass','#405159')
            for u in (l,r):
                w.box(u-.05,u+.05,-.04,.18,sill-.01,head+.06,'paint',DARK if door else WHITE)
            for z in (sill,head-.03):
                w.box(l+.04,r-.04,-.055,.16,z,z+(.012 if door and z==sill else .07),'paint',WHITE)
            if door:
                w.box(l+.05,r-.05,-.02,.14,sill+.012,sill+.24,'metal',DARK)
            if not lod:
                if door:
                    w.box(l+.17,l+.40,-.105,.11,1.02,1.06,'metal',WHITE)
                    w.box(l+.14,l+.18,-.12,.14,.94,1.33,'metal',WHITE)
                    w.box(l+.07,r-.07,-.16,.12,2.15,2.25,'metal',DARK)
                else:
                    for k in range(1,5):
                        u=l+(r-l)*k/5
                        w.box(u-.015,u+.015,.07,.125,sill+.07,2.18,'metal',WHITE)
                    for z in (1.24,1.56,1.88):
                        w.box(l,r,.05,.07,z,z+.03,'metal',WHITE)
            last=r
        run(last,length,-.65,3.25)
        for outer,inner,z,t,slot,color in (
                (.03,.21,-.66,-.04,'concrete','#86837d'),
                (.12,.21,3.18,3.38,'metal',RED),
                (0,.13,3.38,3.97,'metal_panel','#765852'),
                (.04,.16,3.97,4.04,'metal',RED)):
            end = inner if angle in (pi/2,-pi/2) else -outer
            w.box(end,length-end,-outer,inner,z,t,slot,color,'lr' if end>0 else 'b')
            if end<=0:
                w.poly([(.23,inner,z),(.23,inner,t),(length-.23,inner,t),(length-.23,inner,z)],slot,color)
        a.add(w,(x,y,0),angle)
    wall(5.6,-2.32,pi,10.24,[(.58,3.9,.83),(4.52,5.58,.19),(6,9.65,.83)])
    wall(-4.64,-2.32,-pi/2,11.55,[(.53,2.9,.83)])
    wall(5.6,-13.87,pi/2,11.55,[])
    wall(-4.64,-13.87,0,10.24,[])
    box(-4.63,5.59,-13.86,-2.33,3.68,3.87,'roof_membrane','#717578')
    # Raised skirt at the kiosk with a flush centre bay. Fan the apron
    # down to the measured crossfall without projecting into the pump lane.
    def strip(xs, ya, yb, start, end):
        for i,(x,u) in enumerate(zip(xs,xs[1:])):
            corners=[(x,ya,start[i]),(u,ya,start[i+1]),(u,yb,end[i+1]),(x,yb,end[i])]
            a.poly(corners[:3],'concrete','#bdb4a5')
            a.poly([corners[k] for k in (0,2,3)],'concrete','#bdb4a5')
            for k in range(4):
                if (k==1 and i<len(xs)-2) or (k==3 and i) or (k==0 and ya==-1.5):
                    continue
                if k==2 and yb==-1.5 and -.58<=x<1.39:
                    continue
                p,q=corners[k],corners[(k+1)%4]
                a.poly([(*p[:2],-.55),(*q[:2],-.55),q,p],'concrete','#aba395')
    levels=[.135,.15,.175,.19,.19,.19,.19,.15,.10]
    strip([-4.8,-3,-1.5,-.58,.405,1.39,3,4.5,5.75],-2.32,-1.5,levels,levels)
    strip([-.58,.405,1.39],-1.5,-.48,[.19]*3,[.111,.123,.132])
    box(-3.72,-2.45,-14.13,-13.87,-.55,-.25,'concrete','#99928a')
    box(-3.6,-2.55,-13.98,-13.83,-.25,1.85,'metal','#817972')
    box(-.8,1,-9.5,-7.1,3.82,5.4,'metal_panel','#bdc0b9')
    for x in (-4.57,5.39):
        box(x,x+.12,-2.36,-2.25,-.36,3.18,'paint',WHITE)
    if not lod:
        for x in (-2.5,.5,3.5):
            box(x-.21,x+.21,-2.31,-2.14,2.63,2.77,'metal',DARK)
            box(x-.18,x+.18,-2.24,-2.13,2.59,2.63,'lit_glass',WHITE)
        box(-.88,1.08,-9.55,-7,5.38,5.46,'metal',WHITE)
        for j in range(8):
            box(-.71,.94,-9.56,-9.5,4.19+.12*j,4.25+.12*j,'metal',DARK)
        for x in (-4.43,5.36):
            box(x,x+.12,-14,-13.85,-.48,3.95,'metal',WHITE)
        box(-2.79,-2.74,-14.06,-13.96,.64,.83,'metal',WHITE)
        box(-3.64,-2.5,-14.1,-13.88,2.03,2.17,'metal',DARK)
    m.add(a,yaw=atan2(10.66,45.5))
