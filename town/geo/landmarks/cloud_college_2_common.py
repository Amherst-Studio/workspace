"""Shared by the cloud_college_2_*.py buildings and cloud_extra_student_center.py (not a landmark itself). The roof and wall
tools are the ones of the batches before this one; here are only additions: curved roofs, shop fronts and doors in rows."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_amherst_college_common import *

NAME,IDS='cloud_college_2_common',[]

def vault(u0,u1,P,**k):
    """Roof that is curved across v: P is the list of (v, z) points of a curve that only bends downward."""
    return Body((u0,u1,P[0][0],P[-1][0]),[slope_('v',a,z,(y-z)/(b-a)) for (a,z),(b,y) in zip(P,P[1:])],**k)

def fence(f,L,X,d,z0,z1,w,color,slot='brick',base=None):
    """Upright piers of width w that stand d metres out from a wall, at every x."""
    for x in X:
        if x-w/2>=-.01 and x+w/2<=L+.01:bx(f,x-w/2,x+w/2,0,d,z0,z1(x) if callable(z1) else z1,color,slot,'bd')

def shopfront(x0,x1,z0,z1,n,frame,door=None,leaf='#3d4648',glass=GLASS,depth=.22):
    """Openings of a shop: n panes between x0 and x1, the panes named in door are glass doors."""
    w=(x1-x0)/n;o=[];i=0;D=set(door or ())
    while i<n:
        if i in D:o.append(W(x0+w*(i+.5),w-.02,z0,z1,door=True,frame=frame,leaf=leaf,glass=glass,depth=depth));i+=1;continue
        j=i
        while j<n and j not in D:j+=1
        o.append(W(x0+w*(i+j)/2,w*(j-i)-.02,z0+.35,z1,bars=(j-i-1,1),frame=frame,glass=glass,depth=depth,sill=False));i=j
    return o
