"""Helpers of the gateways batch (not a landmark itself). Pitched roofs that meet, shop walls and roof units come from the Route 9
and downtown batches (imported, not changed); this file adds the ground of this batch and small things for brick and plaster walls.
Wall frame: x along the wall, d metres out from it, z up; f.g(x) is the ground beside the wall."""
import os,sys,re,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *
from cloud_apartments import crown

NAME,IDS='cloud_gateways',[]      # so that building every file in this folder stays harmless

def ground(id_,ring,seat):
    """Ground beside the walls, straight from scan/ground-gateways.txt. seat: how far the model is raised, as in SEAT."""
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-gateways.txt');s=open(p).read().split(f'## {id_}\n')[1].split('## ')[0]
    up=float(re.search(r'raised (-?[\d.]+)',s).group(1))
    return slope(ring,{int(k):[float(x)+up for x in r.split()] for k,r in re.findall(r'edge (\d+) .*?: (.*)',s)},seat)

def piersto(f,ops,X,w,z0,color,d=.1,slot='brick',cap=None,drop=.02):
    """Flat piers from z0 up to the roof over them, left out where an opening is in the way."""
    a,b=f.ends
    for x in X:
        p,r=max(x-w/2,a+.009),min(x+w/2,b-.009)
        if r-p<.1 or any(o['x0']<r+.03 and o['x1']>p-.03 for o in ops):continue
        z1=min(at(f.top,p),at(f.top,r))-drop;lo=max(z0,at(f.low,p),at(f.low,r))
        if z1-lo<.4:continue
        bx(f,p,r,0,d,lo,z1,color,slot,'bdu')
        if cap:bx(f,p-.04,r+.04,0,d+.04,z1-.36,z1-.24,cap,slot,'b')

def dentils(f,z1,color,step=.42,w=.2,h=.1,d=.07,slot='brick',x0=None,x1=None):
    """Row of brick blocks with a thin course over them, under the eaves."""
    a,b=f.ends;a=a+.02 if x0 is None else x0;b=b-.02 if x1 is None else x1
    bx(f,a,b,0,d+.02,z1-.07,z1,color,slot,'bu')
    for x in bays(b-a,max(1,round((b-a)/step))):bx(f,a+x-w/2,a+x+w/2,0,d,z1-.07-h,z1-.07,color,slot,'bu')

def grille(f,x,z,w=.5,h=.34,color='#55504a'):
    """Cast iron air brick."""
    bx(f,x-w/2,x+w/2,0,.03,z,z+h,color,'metal','b')
    for i in range(1,4):q(f,x-w/2+.05,x+w/2-.05,z+h*i/4-.018,z+h*i/4+.018,.036,shade(color,.6),'metal')

def niche(f,x,w,z0,z1,color,d=.06,t=.12,slot='brick'):
    """Raised brick frame that reads as a window bricked up long ago."""
    for a,b,p,r in ((x-w/2-t,x+w/2+t,z1,z1+t*1.5),(x-w/2-t,x+w/2+t,z0-t,z0),(x-w/2-t,x-w/2,z0,z1),(x+w/2,x+w/2+t,z0,z1)):bx(f,a,b,0,d,p,r,color,slot,'b')

def gutter(m,u0,u1,v,z,out,color,d=.12,h=.13):
    """Gutter along an eave at v; out is +1 or -1."""
    a,b=(v+.004,v+d) if out>0 else (v-d,v-.004);m.box(u0,u1,a,b,z-h,z,'metal',color,'')

def ridgecap(m,u0,u1,v,z,k,color,w=.24,slot='roof_asphalt'):
    """Raised cap shingles on a ridge along u; k is the slope on both sides."""
    e=.03
    for s in (1,-1):
        P=[(u0,v+s*w,z-k*w+e),(u1,v+s*w,z-k*w+e),(u1,v,z+e),(u0,v,z+e)];m.poly(P if s<0 else P[::-1],slot,color)
        P=[(u0,v+s*w,z-k*w-.02),(u1,v+s*w,z-k*w-.02),(u1,v+s*w,z-k*w+e),(u0,v+s*w,z-k*w+e)];m.poly(P if s<0 else P[::-1],slot,color)
    for u,s in ((u0,-1),(u1,1)):
        P=[(u,v-w,z-k*w-.02),(u,v+w,z-k*w-.02),(u,v+w,z-k*w+e),(u,v,z+e),(u,v-w,z-k*w+e)];m.poly(P if s>0 else P[::-1],slot,color)

def skylight(m,u,v,w,l,zf,color='#6d7072'):
    """Roof window lying on the plane zf(u,v); l is its length up the slope (along v)."""
    a,b,c,d=u-w/2,u+w/2,v-l/2,v+l/2;up=lambda x,y,e:(x,y,zf(x,y)+e)
    for x0,x1,y0,y1 in ((a,b,c,c+.07),(a,b,d-.07,d),(a,a+.07,c+.07,d-.07),(b-.07,b,c+.07,d-.07)):m.poly([up(x0,y0,.1),up(x1,y0,.1),up(x1,y1,.1),up(x0,y1,.1)],'metal',color)
    m.poly([up(a+.07,c+.07,.085),up(b-.07,c+.07,.085),up(b-.07,d-.07,.085),up(a+.07,d-.07,.085)],'glass','#53656d')
    for p,r in (((a,c),(b,c)),((b,c),(b,d)),((b,d),(a,d)),((a,d),(a,c))):m.poly([up(*p,-.02),up(*r,-.02),up(*r,.1),up(*p,.1)],'metal',shade(color,.85))

def cupola(m,u,v,z0,z1,w=1.15,color='#e6e2d6',roof='#5b5f61',lod=0,rise=.55):
    """Louvred ventilator on a ridge: a square box with a small hipped roof."""
    h=w/2;m.box(u-h,u+h,v-h,v+h,z0,z1,'wood',color,'du');e=h+.16;P=[(u-e,v-e,z1),(u+e,v-e,z1),(u+e,v+e,z1),(u-e,v+e,z1)];a=(u,v,z1+rise)
    for i in range(4):m.poly([P[i],P[(i+1)%4],a],'roof_seam',roof)
    m.poly(P[::-1],'wood',shade(color,.92))
    if lod:return
    for a_,b_ in (((u-h,v-h),(u+h,v-h)),((u+h,v-h),(u+h,v+h)),((u+h,v+h),(u-h,v+h)),((u-h,v+h),(u-h,v-h))):face(m,a_,b_,lambda f,L:louvre(f,L/2,L*.62,z1-.78,z1-.14))

def ventboards(f,ops,x0,x1,z0,z1,color,step=1.5,w=.2):
    """Tall narrow boards on hinges, a little open, as on the tobacco barns of the valley."""
    x=x0+step/2
    while x<x1:
        if all(o['x1']<x-w or o['x0']>x+w or o['z0']>z1 or o['z1']<z0 for o in ops):
            bx(f,x-w/2,x+w/2,0,.05,z0,z1,shade(color,.82),'wood','b')
            for z in (z0+.25,z1-.35):bx(f,x-w/2-.02,x+w/2+.02,.05,.075,z,z+.08,'#4c4a45','metal','b')
        x+=step
