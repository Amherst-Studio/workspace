# Victorian turned porch post: square blocks where the rail and the brackets meet it, lathe-turned between.
NAME='post_turned';SIZE=(.17,2.4);KIND='column'
def rings(m,prof,slot='paint',col='trim',top=True):
    q=lambda r,z:[(-r,-r,z),(r,-r,z),(r,r,z),(-r,r,z)]
    for(r0,z0),(r1,z1) in zip(prof,prof[1:]):
        a,b=q(r0,z0),q(r1,z1)
        for i in range(4):j=(i+1)%4;m.poly([a[i],a[j],b[j],b[i]],slot,col)
    if top:m.poly(q(*prof[-1]),slot,col)
def lod0(m):
    rings(m,[(.085,0),(.085,.08),(.068,.1),(.068,.92),(.05,.945)])            # lower block, rail height
    m.lathe([(.052,.945),(.068,.975),(.048,1.005),(.038,1.045),(.066,1.16),(.062,1.27),(.042,1.55),(.036,1.8),(.062,1.835),(.042,1.87),(.064,1.9),(.052,1.925)],n=12)
    rings(m,[(.05,1.925),(.068,1.95),(.068,2.31),(.085,2.34),(.085,2.4)])     # upper block under the beam
def lod1(m):
    rings(m,[(.068,0),(.068,.93),(.042,1.02),(.042,1.88),(.075,1.95),(.075,2.4)],top=False)   # top is under the beam
