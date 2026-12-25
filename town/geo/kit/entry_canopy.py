# Flat steel entrance canopy, 5.0 x 2.4, on two round columns, 3.0 m clear underneath. Wall at y=0, z=0 ground.
NAME='entry_canopy';SIZE=(5.0,3.34);KIND='porch'
STEEL='#3f4347';SOF='#c9cac6';ROOF='#55575a';COL='#8f9498';CON='#a5a198';LIT='#f1e8c8'
Z0,Z1=3.0,3.3;D=2.4;CX,CY=2.15,-2.12
def shell(m):
    m.box(-2.5,2.5,-D,-D+.08,Z0,Z1,'metal',STEEL)                                             # front channel
    for s in(-1,1):m.box(s*2.42,s*2.5,-D+.08,0,Z0,Z1,'metal',STEEL,skip='fb')
    m.poly([(-2.42,0,Z0+.06),(2.42,0,Z0+.06),(2.42,-D+.08,Z0+.06),(-2.42,-D+.08,Z0+.06)],'metal_panel',SOF)
    m.poly([(-2.42,-D+.08,Z1-.05),(2.42,-D+.08,Z1-.05),(2.42,0,Z1-.05),(-2.42,0,Z1-.05)],'roof_membrane',ROOF)
def lod0(m):
    shell(m)
    m.box(-2.52,2.52,-D-.02,-D,Z1-.05,Z1+.04,'metal',COL,skip='b')                            # drip flashing
    for x in(-CX,CX):
        m.tube((x,CY,.02),(x,CY,Z0+.06),.085,n=14,slot='metal',color=COL,caps=False)
        m.box(x-.16,x+.16,CY-.16,CY+.16,0,.03,'metal',STEEL,skip='d')
        m.lathe([(.12,.03),(.095,.11),(.085,.11)],n=14,center=(x,CY),slot='metal',color=STEEL,smooth=False)
        m.box(x-.14,x+.14,CY-.14,CY+.14,Z0+.02,Z0+.06,'metal',STEEL,skip='u')
    for x in(-1.6,0,1.6):
        m.box(x-.12,x+.12,-1.3,-1.06,Z0+.045,Z0+.06,'lit_glass',LIT,skip='u')
    for x in(-.83,.83):m.box(x-.008,x+.008,-D+.08,0,Z0+.052,Z0+.06,'metal',COL,skip='ufb')       # soffit joints
def lod1(m):
    m.box(-2.5,2.5,-D,0,Z0,Z1,'metal',STEEL,skip='bdu')
    m.poly([(-2.5,0,Z0),(2.5,0,Z0),(2.5,-D,Z0),(-2.5,-D,Z0)],'metal_panel',SOF)
    m.poly([(-2.5,-D,Z1),(2.5,-D,Z1),(2.5,0,Z1),(-2.5,0,Z1)],'roof_membrane',ROOF)
    for x in(-CX,CX):m.tube((x,CY,0),(x,CY,Z0),.085,n=6,slot='metal',color=COL,caps=False)
