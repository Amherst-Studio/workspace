"""Helpers of the umass-south batch (not a landmark itself): the parts of the center, outer and north batches it uses, and a few more."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import *
from cloud_umass_north import spout,rollup,hood,prism,ribs,fascia,frame_panel,rot,into
from cloud_umass_north_shade import stuck

NAME,IDS='cloud_umass_south',[]      # so that building every file in this folder stays harmless

def doors_on(DOORS,p0,p1,L,tol=.4):
    """Doors [((u,v),width,kind)] that stand on the wall p0-p1: [(x,width,kind)]."""
    ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;o=[]
    for c,w,k in DOORS:
        x=(c[0]-p0[0])*ux+(c[1]-p0[1])*uy
        if abs((c[0]-p0[0])*uy-(c[1]-p0[1])*ux)<tol and w/2+.12<x<L-w/2-.12:o.append((x,w,k))
    return o

def laps(f,o,a,e,z0,z1,step,color,slot,d=.008,t=.028):
    """Fine horizontal lines (boards, metal laps, brick courses) that stop at the openings."""
    z=math.ceil(z0/step)*step
    while z<z1:
        x=a
        for x0,x1 in sorted((k['x0']-.12,k['x1']+.12) for k in o if k['z0']-.1<z+.02 and k['z1']+.14>z)+[(e,e)]:
            if x0-x>.05:q(f,x,x0,z,z+t,d,color,slot)
            x=max(x,x1)
        z+=step

def casing(f,k,color,w=.1,d=.055,slot='paint',sill=True):
    """Flat frame round one opening."""
    x0,x1,z0,z1=k['x0'],k['x1'],k['z0'],k['z1']
    for a,c,p,r in ((x0-w,x1+w,z1,z1+w*1.2),(x0-w,x0,z0,z1),(x1,x1+w,z0,z1))+(((x0-w-.04,x1+w+.04,z0-.09,z0),) if sill and not k.get('door') else ()):bx(f,a,c,0,d,p,r,color,slot,'')
