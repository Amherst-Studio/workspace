# Bungalow column: a battered (tapered) square shaft standing on a brick pier with a stone cap.
NAME='column_battered';SIZE=(.6,2.6);KIND='column'
BRICK='#8e5243';CAP='#b3aea2'
def rings(m,prof,slot='paint',col='trim',top=True):
    q=lambda r,z:[(-r,-r,z),(r,-r,z),(r,r,z),(-r,r,z)]
    for(r0,z0),(r1,z1) in zip(prof,prof[1:]):
        a,b=q(r0,z0),q(r1,z1)
        for i in range(4):j=(i+1)%4;m.poly([a[i],a[j],b[j],b[i]],slot,col)
    if top:m.poly(q(*prof[-1]),slot,col)
def lod0(m):
    rings(m,[(.26,0),(.26,.86)],'brick',BRICK,top=False)
    rings(m,[(.26,.86),(.3,.86),(.3,.93),(.275,.955)],'stucco',CAP)          # underside, edge, weathered top
    rings(m,[(.2,.955),(.2,1.02),(.175,1.02),(.115,2.42),(.135,2.44),(.135,2.48),(.125,2.48),(.155,2.53),(.155,2.6)])
def lod1(m):
    rings(m,[(.26,0),(.26,.86)],'brick',BRICK,top=False)
    rings(m,[(.3,.86),(.3,.955)],'stucco',CAP)
    rings(m,[(.175,.955),(.115,2.5),(.155,2.6)])
