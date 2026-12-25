# Plain square porch post, 0.14 shaft, chamfered plinth block and cap. Free-standing, z=0 is the porch floor.
NAME='post_square';SIZE=(.19,2.4);KIND='column'
def rings(m,prof,slot='paint',col='trim',top=True):
    """Square turned shape: (half width, z) from bottom to top. No bottom face."""
    q=lambda r,z:[(-r,-r,z),(r,-r,z),(r,r,z),(-r,r,z)]
    for(r0,z0),(r1,z1) in zip(prof,prof[1:]):
        a,b=q(r0,z0),q(r1,z1)
        for i in range(4):j=(i+1)%4;m.poly([a[i],a[j],b[j],b[i]],slot,col)
    if top:m.poly(q(*prof[-1]),slot,col)
def lod0(m):
    rings(m,[(.095,0),(.095,.15),(.07,.18),(.07,2.18),(.082,2.195),(.082,2.225),(.07,2.24),(.07,2.29),(.095,2.33),(.095,2.4)])
def lod1(m):
    rings(m,[(.095,0),(.095,.17),(.07,.17),(.07,2.29),(.095,2.4)])
