"""Amity Cape. Local X follows the arcade, with the deep front gable to its right."""
import math
from mesh import Mesh


def face(mesh,a,b,paint):
    panel=Mesh()
    paint(panel,math.dist(a,b))
    mesh.add(panel,at=(*a,0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))


def q(f,l,r,z,t,d,c,slot='wood'):
    f.poly([(l,-d,z),(r,-d,z),(r,-d,t),(l,-d,t)],slot,c)


def bx(f,l,r,d,D,z,t,c,slot='wood',skip='b'):
    f.box(l,r,-D,-d,z,t,slot,c,skip)


def W(x,w,z,t,**options):
    return dict(x0=x-w/2,x1=x+w/2,z0=z,z1=t,**options)


def wall(f,length,base,top,color,openings,lod,slot):
    # Divide the siding at each jamb. Leave the reveals open to the recessed sash.
    cuts=sorted({0,length,*[o[k] for o in openings for k in ('x0','x1')]})
    for l,r in zip(cuts,cuts[1:]):
        low=base
        for o in sorted(openings,key=lambda o:o['z0']):
            if o['x0']<=(l+r)/2<=o['x1']:
                if o['z0']>low:q(f,l,r,low,o['z0'],0,color,slot)
                low=o['z1']
        if top>low:q(f,l,r,low,top,0,color,slot)
    for o in openings:
        l,r,z,t=[o[k] for k in ('x0','x1','z0','z1')]
        d=o.get('depth',.15)
        frame=o.get('frame',color)
        door=o.get('door')
        leaf=o.get('leaf',frame)
        for a,b in [((l,z),(r,z)),((r,z),(r,t)),((r,t),(l,t)),((l,t),(l,z))]:
            f.poly([(a[0],0,a[1]),(b[0],0,b[1]),(b[0],d,b[1]),(a[0],d,a[1])],'wood',color)
        q(f,l,r,z,t,-d,leaf if door else '#283943','wood' if door else 'glass')
        if door:
            q(f,l+.21,r-.21,z+.91,t-.29,.024-d,'#253034','glass')
            bx(f,r-.17,r-.13,-d,.075-d,z+.85,z+1.11,'#ac9064','metal')
        else:
            for a in (l,r-.061):q(f,a,a+.061,z,t,.026-d,frame)
            for a in (z,t-.065):q(f,l,r,a,a+.065,.037-d,frame)
            if not lod:
                bx(f,l-.07,r+.07,-d,.1,z-.071,z-.004,frame,'wood','')
                for n,count in enumerate(o.get('bars',(2,3))):
                    for j in range(1,count+1):
                        u=j/(count+1)
                        x=l+u*(r-l)
                        h=z+u*(t-z)
                        if n:q(f,l,r,h-.018,h+.018,.042-d,frame)
                        else:q(f,x-.017,x+.017,z,t,.051-d,frame)


NAME='cloud_toa_9498'
IDS=['toa-9498']
WHITE='#edecea'
LIME='#dfdfda'
CHAR='#313133'
SLATE='#686f69'

def draw(m,b,lod,pieces):
    def run(a,c,h,windows=(),color=WHITE):
        def side(f,L):
            ops=[W(x,w,z,z+1.39,head=None,frame=WHITE,depth=.11,bars=(3,3)) for x,w,z in windows]
            wall(f,L,.03,h,color,ops,lod,'clapboard')
            bx(f,0,L,-.14,.009,-1.19,.03,'#a59e91','concrete','lr')
            if not lod:
                for x in [.02,L-.14]:bx(f,x,x+.12,0,.035,.04,h,WHITE,'wood')
        face(m,a,c,side)
    def roof(f,a,c,y,Y,e,r):
        mid=(y+Y)/2
        for u,z,v,t in [(y-.19,e-.16,mid,r),(mid,r,Y+.19,e-.16)]:
            f.extrude([(u,z-.11),(v,t-.11),(v,t),(u,z)],a-.18,c+.18,'roof_asphalt',SLATE)
            for x in (a-.21,c+.18):
                f.extrude([(u,z-.145),(v,t-.145),(v,t-.02),(u,z-.02)],x,x+.03,'wood',WHITE)
        for x,d in [(a,-1),(c,1)]:
            f.poly([(x,y,e-.14),(x,Y,e-.14),(x,mid,r-.085)][::d],'clapboard',WHITE)
    # Two north-running ridges, carried into the lower east-west roof.
    for l,r,y,h in [(.05,9.42,-8.46,6.82),(-13.24,-6.37,-1.86,5.91)]:
        f=Mesh()
        roof(f,y,5.16,-r,-l,2.98,h)
        m.add(f,yaw=math.pi/2)
    roof(m,-9.68,11.37,-1.61,5.19,3.03,5.55)
    run((.05,-8.46),(9.42,-8.46),2.84,[(3.25,1.16,.68),(5.86,1.16,.68)])
    run((9.42,-8.46),(9.42,-1.45),2.89,[(1.65,1,.75),(5.41,1,.75)])
    run((.05,-1.86),(.05,-8.46),2.92,[(2.4,.93,.74),(4.93,.93,.74)],LIME)
    run((9.42,-1.45),(11.37,-1.45),2.9,[(.97,.84,.7)])
    run((11.37,-1.45),(11.37,5.19),2.89,[(1.48,.94,.72),(4.88,1.12,.72)])
    run((11.37,5.19),(-4.34,5.18),2.9,[(x,1.08,.8) for x in [1.38,4.79,7.31,10.95,13.91]],LIME)
    run((-4.34,5.18),(-4.34,6.12),2.79)
    run((-4.34,6.12),(-8.1,6.13),2.79,[(1.86,1.58,.76)])
    run((-8.1,6.13),(-8.1,5.16),2.79)
    m.box(-8.16,-4.28,5.12,6.24,2.76,2.87,'roof_membrane','#787773')
    run((-8.1,5.16),(-14.3,5.16),2.84,[(1.76,.87,.74),(4.62,.87,.74)])
    run((-14.3,5.16),(-14.3,-1.86),2.48,[(2.41,.9,.76)],LIME)
    f=Mesh()
    for x in [3.3,5.91]:
        for z,w in [(.68,1.16),(3.63,.92)]:
            if z>3:
                bx(f,x-.53,x+.53,0,.082,z-.08,z+1.48,WHITE,'wood')
                q(f,x-.45,x+.45,z,z+1.39,.09,'#384149','glass')
                if not lod:
                    for k in [-1,0,1]:q(f,x+k*.225-.02,x+k*.225+.02,z,z+1.39,.106,WHITE,'wood')
                    for k in range(1,6):q(f,x-.45,x+.45,z+k*.23-.018,z+k*.23+.018,.11,WHITE,'wood')
            for a in [x-w/2-.58,x+w/2+.13]:
                bx(f,a,a+.44,0,.07,z-.04,z+1.44,CHAR,'wood')
                if not lod:
                    for k in range(16):bx(f,a+.035,a+.405,.07,.092,z+.04+k*.085,z+.066+k*.085,'#454447','wood')
    bx(f,4.44,4.99,0,.04,5.58,6.07,LIME,'wood')
    for j in range(5):q(f,4.5,4.93,5.64+j*.08,5.67+j*.08,.053,CHAR)
    m.add(f,at=(0,-8.46,0))
    m.box(4.62,5.82,-4.28,-3.41,6.09,8.14,'brick','#995f48')
    m.box(4.56,5.88,-4.34,-3.35,8.12,8.37,'stone','#aaa59b')
    # Swept reveals under the porch beam and the wide rounded garage lintel.
    def arch(a,c,z,r,y):
        for x,d in [(a,1),(c,-1)]:
            for j in range(10):
                u,v=[math.pi*k/20 for k in (j,j+1)]
                A=(x+d*r*(1-math.cos(u)),z+r*math.sin(u))
                B=(x+d*r*(1-math.cos(v)),z+r*math.sin(v))
                for depth,sign in [(y,d),(y+.3,-d)]:
                    p=[(A[0],depth,A[1]),(B[0],depth,B[1]),(B[0],depth,2.93),(A[0],depth,2.93)]
                    m.poly(p[::sign],'paint',WHITE)
                m.poly([(A[0],y,A[1]),(A[0],y+.3,A[1]),(B[0],y+.3,B[1]),(B[0],y,B[1])][::d],'paint',LIME)
        m.box(a+r,c-r,y,y+.3,z+r,2.93,'paint',WHITE,'lr')
    for i in range(4):
        x=-6.37+2.04*i
        m.box(x,x+.30,-1.86,-1.56,.12,2.93,'paint','#d8d8d6')
        if i<3:arch(x+.30,x+2.04,1.68,.85,-1.86)
    m.box(-6.37,.05,-1.86,.6,-.59,.12,'stone','#a29885')
    m.box(-6.37,.05,-1.86,.6,2.92,3.02,'wood',LIME)
    def porch(f,L):
        wall(f,L,.12,3.25,WHITE,[W(1.14,1.02,.12,2.28,door=True,leaf='#565b58'),W(3.23,1.44,.84,2.35,head=None,bars=(3,3)),W(5.37,1,.77,2.19,head=None)],lod,'clapboard')
        bx(f,.58,1.69,0,.24,.122,.155,LIME,'stone')
        bx(f,2.19,2.35,0,.21,1.67,2.02,CHAR,'metal')
    face(m,(-6.37,.6),(.05,.6),porch)
    m.box(-6.05,-4.29,-2.24,-1.86,-.52,-.036,'stone','#908775')
    arch(-11.94,-6.97,1.52,.54,-1.86)
    for a,c in [(-13.24,-11.94),(-6.97,-6.37)]:
        m.box(a,c,-1.86,-1.55,-.86,2.94,'clapboard',WHITE)
    m.box(-11.94,-6.97,-1.555,-1.41,-.48,2.18,'paint',LIME)
    if not lod:
        for j in range(5):
            for k in range(8):
                x=-11.88+.61*k;z=-.16+j*.435
                m.box(x,x+.55,-1.578,-1.55,z,z+.37,'paint',WHITE,'b')
    run((-14.3,-1.86),(-13.24,-1.86),2.46,[(.52,.63,.66)])
    wing=Mesh()
    wing.extrude([(-14.44,2.41),(-13.18,2.87),(-13.18,2.99),(-14.44,2.53)],-5.23,1.98,'roof_asphalt',SLATE)
    m.add(wing,yaw=-math.pi/2)
    m.box(-6.52,-6.38,-1.85,4.99,-.58,3.25,'clapboard',LIME)
    m.box(-13.33,-13.22,-1.85,5.15,-.69,2.92,'clapboard',WHITE)
    # Taper toward edge 5, preserving the drive.
    outer=[(-12,-3.36,-.327),(-9.45,-3.36,-.277),(-6.90,-3.36,-.213)]
    inner=[(-12,-1.53,-.298),(-9.45,-1.53,-.208),(-6.90,-1.53,-.165)]
    for k in (0,1):
        a,c,d,e=outer[k],outer[k+1],inner[k+1],inner[k]
        for t in [(a,c,d),(a,d,e)]:m.poly(t,'concrete','#878688')
    loop=outer+inner[::-1]
    for a,c in zip(loop,loop[1:]+loop[:1]):
        m.poly([(*a[:2],-.6),(*c[:2],-.6),c,a],'concrete','#737272')
    m.poly([(-14.3,-1.86,2.46),(-13.24,-1.86,2.46),(-13.24,-1.86,2.89)],'clapboard',WHITE)
    for x,z in [(-9.7,4.89),(-9.88,4.64),(-9.52,4.64)]:
        m.box(x-.04,x+.04,-1.89,-1.85,z,z+.1,'metal',CHAR)
    m.box(-9.61,-9.39,-1.97,-1.85,3.29,3.46,'metal','#c6c3ba')
    cup=Mesh()
    cup.box(-11.59,-10.83,1.36,2.16,5.27,6.52,'wood',WHITE)
    for k in range(5):
        cup.box(-11.48,-10.94,1.34,1.36,6.02+k*.08,6.055+k*.08,'metal','#747372')
    for a,c in zip([(-11.7,1.27),(-10.72,1.27),(-10.72,2.25),(-11.7,2.25)],[(-10.72,1.27),(-10.72,2.25),(-11.7,2.25),(-11.7,1.27)]):
        cup.poly([(*a,6.51),(*c,6.51),(-11.21,1.76,6.96)],'roof_asphalt',SLATE)
    m.add(cup,at=(1.5,0,0))
draw.angle=21.94


def build(b,lod,m,pieces):
    local=Mesh()
    draw(local,b,lod,pieces)
    m.add(local,yaw=math.radians(draw.angle))
