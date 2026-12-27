"""Clock bank. The long glazed wall faces the park, edge 9."""
from math import pi, radians, sin, cos
from mesh import Mesh

NAME='cloud_toa_10032'
IDS=['toa-10032']
PANEL='#c9be99'
SASH='#262523'
BRICK='#dda379'
GLASS='#222832'
CAP='#484340'


def build(b,lod,m,pieces):
    t=Mesh()
    B=t.box
    # Main slab, recessed northern bay and raised parapet over the long wall.
    B(-10.53,10.5,-7.96,8.79,-1.2,.49,'brick',BRICK,skip='u')
    B(-10.53,10.5,-7.96,8.79,.49,3.67,'metal_panel',PANEL)
    B(-5.73,10.49,-9.5,-7.95,-1.19,.51,'brick',BRICK,skip='u')
    B(-5.73,10.49,-9.5,-7.95,.51,3.54,'metal_panel',PANEL)
    B(-10.54,10.51,-8.01,8.81,3.65,3.75,'roof_membrane','#474b4c')
    B(-5.76,10.55,-9.57,-7.87,2.94,4.12,'metal_panel',PANEL)
    B(-5.79,10.59,-9.63,-7.84,4.1,4.18,'metal',CAP)
    B(-10.61,-5.75,-8.09,-7.6,2.96,4.42,'metal_panel','#9d998e')
    B(-10.63,-5.73,-8.14,-7.56,4.4,4.49,'metal',CAP)
    for x in [-10.51,10.46]:
        B(x-.064,x+.064,-7.85,8.8,3.73,3.93,'metal',CAP)
    B(-10.53,10.51,8.68,8.87,3.74,3.9,'metal',CAP)
    # The raised enclosure is set behind the clock wall in the returns.
    B(-8.53,-6.6,-7.34,-2.75,3.69,5.24,'metal_panel','#807e77')
    B(-8.64,-6.52,-7.42,-2.69,5.23,5.34,'metal',CAP)
    B(1.35,2.57,-.58,.44,3.71,4.12,'metal','#827e76')
    B(1.48,2.4,-.49,.35,4.11,4.25,'metal','#666765')
    B(-6.12,-5.68,-9.88,-7.29,-1.21,6.45,'brick','#bd885e')
    B(-6.17,-5.63,-9.94,-7.23,6.43,6.52,'metal',CAP)
    B(-6.04,-4.32,-9.56,-9.26,4.01,6.02,'brick','#ca9165')
    B(-6.07,-4.28,-9.61,-9.22,5.99,6.08,'metal',CAP)
    t.tube((-5.14,-9.54,5.04),(-5.14,-9.68,5.04),.493,n=24,color=CAP)
    t.tube((-5.14,-9.66,5.04),(-5.14,-9.71,5.04),.432,n=24,color='#e6e1cd')
    if not lod:
        for i in range(12):
            a=i*pi/6
            x,z=-5.14+.365*sin(a),5.04+.365*cos(a)
            B(x-.019,x+.019,-9.73,-9.705,z-.028,z+.028,'metal',SASH)
        for x,z in [(-5.28,5.15),(-4.98,5.33)]:
            t.tube((-5.14,-9.75,5.04),(x,-9.75,z),.025,n=6,color=SASH)

    def glass(o,a,c,y,n,entry=-1):
        step=(c-a)/n
        for i in range(n):
            l=a+i*step
            r=l+step
            door=i==entry
            base=.012 if door else .54
            o.box(l+.008,r-.008,y-.065,y+.013,base,2.97,'glass',GLASS if i%3 else '#22262a')
            o.box(l-.039,l+.039,y-.195,y-.04,base,3.01,'metal',SASH)
            if door:
                o.box(l,r,y-.22,y-.01,-.11,.021,'concrete','#aba191')
                o.box(l+.046,r-.046,y-.16,y-.076,.025,.21,'metal',CAP)
                o.box(r-.039,r+.039,y-.214,y-.088,.018,2.28,'metal',SASH)
                if not lod:
                    o.box(l+.08,r-.08,y-.23,y-.119,2.09,2.18,'metal',CAP)
                    for h in (.79,1.27):
                        o.tube((r-.19,y-.07,h),(r-.19,y-.29,h),.022,slot='metal',color=PANEL)
                    o.tube((r-.19,y-.29,.79),(r-.19,y-.29,1.27),.024,slot='metal',color=PANEL)
            elif not lod:
                o.box(l+.044,r-.044,y-.22,y-.041,.49,.575,'metal',CAP)
                o.box(l+.056,r-.056,y-.13,y-.062,2.28,2.31,'metal','#524f46')
        o.box(c-.044,c+.044,y-.2,y-.048,.51,3.0,'metal',SASH)
        for z in (2.21,2.92):
            o.box(a-.056,c+.056,y-.204,y-.07,z,z+.082,'metal',SASH)
    glass(t,-5.62,8.48,-9.5,12)
    glass(t,-10.42,-6.19,-7.96,4,3)
    flank=Mesh()
    glass(flank,2.28,7.84,0,5)
    t.add(flank,(-10.53,0,0),-pi/2)
    # Side return facing the south lot.
    B(10.48,10.58,-9.49,-7.46,.53,4.08,'metal_panel',PANEL)
    if not lod:
        for i in range(1,14):
            x=-5.64+1.159*i
            B(x,x+.023,-9.592,-9.559,3.02,4.085,'metal','#726e65')
        for i in range(11):
            y=-7.35+1.48*i
            B(10.48,10.53,y,y+.023,.54,3.63,'metal','#787268')
    # Teller canopy follows the small eastern rectangle. Keep the lane open.
    B(-8.66,-3.63,8.72,10.66,2.78,3.01,'metal_panel',PANEL)
    B(-8.7,-3.59,8.71,10.7,2.99,3.07,'roof_membrane',CAP)
    B(-7.94,-4.18,8.77,8.88,.87,2.55,'glass',GLASS)
    for x in (-7.92,-6.6,-5.39,-4.21):
        B(x-.045,x+.045,8.83,8.98,.82,2.57,'metal',SASH)
    B(-7.99,-4.12,8.76,9.04,.74,.88,'metal',CAP)
    B(-6.43,-5.57,8.8,9.12,.91,1.11,'metal','#8b8880')
    for x in (-7.44,-5.06):
        B(x-.23,x+.23,9.51,9.83,2.739,2.8,'lit_glass','#ddd6bc')
    rear=Mesh()
    glass(rear,-6.52,-2.8,0,3)
    t.add(rear,(0,8.79,0),pi)
    B(-3.01,-1.91,8.75,8.9,-.145,2.19,'metal',CAP)
    B(-3.09,-1.82,8.79,9.03,2.15,2.28,'metal',SASH)
    B(-2.94,-2.85,8.86,8.99,.78,1.14,'metal',PANEL)
    B(-3.07,-1.85,8.76,9.03,-.39,-.136,"concrete","#aea699")
    if not lod:
        for x in (-7.13,-6.32):
            B(x-.018,x+.018,-8.134,-8.016,.2,2.14,"metal","#65625d")
        B(-7.12,-6.32,-8.157,-8.05,.22,.252,"metal",PANEL)
        B(-7.17,-6.25,-8.38,-7.96,2.84,2.94,"metal",CAP)
        B(-6.94,-6.48,-8.34,-8.22,2.82,2.846,"lit_glass","#f0e5c1")
    m.add(t,yaw=radians(-108.5))
