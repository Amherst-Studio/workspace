"""Snell ranch. USGS 2024 parallel ridges. Amherst card 7478 and MLS
30518465 show a pale recessed porch and four garage lights. Rear fenestration,
deck balusters and utility details inferred. See research for sources."""
import math
from mesh import Mesh

NAME = 'cloud_toa_16751'
IDS = ['toa-16751']


def build(b, lod, m, pieces):
    home = Mesh()
    box = home.box
    trim, siding, glass = '#f3f1e9', '#b2b5af', '#35434a'
    # Main roof and the shorter projecting garage. Section through the ridge.
    for a, end, mid, half, top in [(-9.18,6.06,.57,5.37,5.36),(5.05,10.06,-3,3.99,4.69)]:
        edge = top - half*.47
        for dy in [-half,half]:
            y = mid+dy
            home.extrude([(mid,top),(y,edge),(y,edge-.13),(mid,top-.13)],
                         a,end,'roof_asphalt','#b4b3a1')
            box(a+.023,end-.023,y-.055,y+.055,edge-.18,edge-.035,'paint',trim)
        home.extrude([(mid-half+.4,edge+.02),(mid+half-.4,edge+.02),
                      (mid,top-.08)],a+.125,end-.12,'clapboard',siding)
    # Return into the sheltered stoop and east deck.
    def wall(x,y,angle,length,openings,base=-1.43):
        w=Mesh()
        finish='#ebe7d9' if y==-3.15 and angle==0 else siding
        def part(a,c,z,h,d=0,e=.18,slot='clapboard',colour=finish):
            if c>a and h>z:
                w.box(a,c,d,e,z,h,slot,colour,skip=('ud' if slot=='concrete' else '')+('l' if a==0 else '')+('r' if c==length else ''))
        # Leave the drive clear between jambs, including in the far mesh.
        cursor=0
        for u,width,sill,head,kind in openings:
            if kind=='garage':
                part(cursor,u-width/2,base,.25,.01,.21,'concrete','#99978d')
                part(u-width/2,u+width/2,base,sill-.05,.01,.21,'concrete','#99978d')
                cursor=u+width/2
        part(cursor,length,base,.25,.01,.21,'concrete','#99978d')
        start=0
        for u,width,sill,head,kind in openings:
            l,r=u-width/2,u+width/2
            part(start,l,.25,2.97)
            part(l,r,.25,sill)
            part(l,r,head,2.97)
            start=r
            part(l,r,sill,head,.126,.169,'glass' if kind in ('sash','slider') else 'paint',
                 glass if kind in ('sash','slider') else '#e6e4d8')
            for a in (l,r):
                part(a-.05,a+.05,sill,head,-.045,.13,'paint',trim)
            for z in (sill,head):
                if kind=='garage' and z==sill:
                    part(l-.08,r+.08,z-.05,z,-.075,.14,'metal','#737471')
                else:
                    part(l-.08,r+.08,z-.045,z+.045,-.075,.14,'paint',trim)
            if kind=='slider':
                for a in (l+.23,r-.23):
                    part(a-.027,a+.027,sill+.025,head-.025,.019,.13,'paint',trim)
                for a in (l+.05,r-.23):
                    part(a,a+.18,sill+.04,head-.04,.096,.121,'glass','#817d6e')
            if lod:
                continue
            if kind=='garage':
                for j in range(4):
                    a=l+.08+j*width/4
                    part(a,a+width/4-.16,1.56,1.84,.09,.127,'glass','#263339')
                    for z in (.32,.86,1.92):
                        part(a,a+width/4-.16,z,z+.36,.101,.13,'paint',trim)
                for z in (.76,1.34,1.91):
                    part(l,r,z,z+.016,.094,.12,'metal_panel','#aaa99e')
            elif kind=='sash':
                part(l,r,(head+sill)/2,(head+sill)/2+.045,.035,.13,'paint',trim)
                if width>1.2:
                    part(u-.034,u+.034,sill,head,.015,.13,'paint',trim)
            elif kind=='door':
                part(l+.14,r-.14,1.3,2.22,.095,.13,'glass',glass)
                part(r-.18,r-.12,1.18,1.34,.02,.13,'metal','#735635')
                part(r+.09,r+.26,1.93,2.16,-.14,.01,'metal','#464d49')
                part(r+.108,r+.242,1.96,2.13,-.16,-.135,'lit_glass','#d7caa6')
                for z in (.58,.92):
                    part(l+.14,r-.14,z,z+.26,.094,.13,'paint',trim)
        part(start,length,.25,2.97)
        for a in (.065,length-.065):
            part(a-.05,a+.05,.24,2.87,-.028,.03,'paint',trim)
        home.add(w,(x,y,0),angle*math.pi/2)
    wall(-9.11,-4.34,0,10.55,[(3.55,2.38,.94,2.37,'sash'),(7.25,1.03,.86,2.38,'sash')])
    wall(1.44,-4.34,1,1.19,[])
    wall(1.44,-3.15,0,3.66,[(.91,1,.39,2.51,'door'),(2.56,1.13,1.61,2.39,'slider')])
    wall(5.1,-6.58,0,4.83,[(2.47,3.48,.14,2.39,'garage')])
    wall(5.1,-3.15,3,3.43,[])
    wall(9.93,-6.58,1,7.13,[(4.91,.96,1.38,2.29,'sash')])
    wall(9.93,.55,2,4,[])
    wall(5.93,.55,1,5.09,[(1.45,1,.39,2.5,'door'),(3.7,1.42,.96,2.35,'sash')])
    wall(5.93,5.64,2,15.04,[(2,1.66,.95,2.36,'sash'),(5.5,1.12,1.22,2.36,'sash'),
                            (9.14,2.25,.91,2.36,'sash'),(13,1.23,.94,2.35,'sash')])
    wall(-9.11,5.64,3,9.98,[(2.4,1.29,.95,2.36,'sash'),(6.6,1.58,.94,2.34,'sash')])
    box(1.44,5.1,-4.37,-3.14,-.42,.36,'concrete','#aeaca4')
    box(1.56,3.23,-4.68,-4.37,-.3,.195,'concrete','#aaa79d')
    box(1.43,5.11,-4.37,-3.14,2.69,2.92,'paint',trim)
    box(4.68,4.82,-4.3,-4.16,.36,2.7,'wood',trim)
    # Garage apron follows edge 2 southward to 0.75 m.
    for a,z,q in [(5.7,.045,.07),(7.57,.07,.072)]:
        home.poly([(a,-7.33,z),(a+1.87,-7.33,q),(a+1.87,-6.44,.14),(a,-6.44,.14)],
                  'concrete','#a09c92')
    box(5.88,9.9,.55,9.15,.17,.36,'wood','#9c876d')
    for x in (6.05,9.76):
        for y in (.72,4.8,9.01):
            box(x-.08,x+.08,y-.08,y+.08,-1.49,1.32,'wood','#937b60')
        box(x-.06,x+.06,5.64 if x<8 else .55,9.13,1.28,1.37,'wood','#c2ae91')
    box(5.96,9.86,8.97,9.09,1.28,1.37,'wood','#c2ae91')
    if not lod:
        for j in range(51):
            y=.74+j*.163
            for x in ([6.05,9.76] if y>5.65 else [9.76]):
                box(x-.025,x+.025,y,y+.05,.36,1.29,'wood','#b19b7d')
        for j in range(22):
            x=6.13+.16*j
            box(x,x+.05,9,9.05,.36,1.3,'wood','#b19b7d')
        for x,y in [(-9,-4.42),(-9,5.73),(9.81,-6.66)]:
            box(x,x+.09,y-.05,y+.05,.05,2.78,'paint',trim)
        box(-9.29,-9.11,-2.4,-2.02,1.1,1.62,'metal_panel','#777873')
    box(2.24,2.84,3.25,3.93,3.48,5.42,'brick','#876653')
    box(2.17,2.91,3.18,4,5.42,5.55,'concrete','#aaa499')
    m.add(home,yaw=math.radians(2.17))
