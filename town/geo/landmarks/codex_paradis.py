"""Paradis Boiler Plant.
MEASURED two decks and roof vent locations, USGS 2015.
FOUND https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer
six circular cowls, separate stack, low south wing.
INFERRED industrial glazing from gaps in wall returns.
MADE UP materials, frames, entry, loading doors and service equipment.
"""
from mesh import Mesh
import math

steel = '#42464a'
silver = '#bcbcb3'
glass = '#3d5460'
detail = True


def elevation(m, a, b, height, openings, slot, colour, lod):
    """Local x runs along the wall, positive y into the building."""
    w = Mesh()
    length = math.dist(a, b)
    box = w.box

    def panel(x, r, z, top, depth, material='metal', tint=steel):
        box(x-r, x+r, -depth, .035, z, top, material, tint, skip='b')

    def fill(l, r, z, h):
        if r > l and h > z:
            w.poly([(l,0,z),(r,0,z),(r,0,h),(l,0,h)], slot, colour)

    last = 0
    for x, width, z, h, kind in sorted(openings):
        l, r = x-width/2, x+width/2
        assert last <= l and r <= length, (a, last, l, r, length)
        fill(last, l, -1.18, height)
        fill(l, r, -1.18, z)
        fill(l, r, h, height)
        last = r
        door = kind == 'door'
        dock = kind == 'dock'
        vent = kind == 'vent'
        tint = silver if dock else steel if vent or door else glass
        mat = 'metal_panel' if dock or door else 'metal' if vent else 'glass'
        if lod:
            w.poly([(l,0,z),(r,0,z),(r,0,h),(l,0,h)], mat, tint)
            continue
        box(l,r,.16,.19,z+.04,h-.05,mat,tint,skip='lrdu')
        for j in (l,r):
            box(j-.045,j+.045,-.045,.175,z,h,'metal',steel,skip='du')
        box(l-.05,r+.05,-.065,.18,h-.06,h+.04,'metal',steel)
        box(l-.06,r+.06,-.13,.19,z-.07,z+.045,'concrete',silver)
        if not detail and z < 4:
            continue
        if dock or vent:
            count = round((h-z)/(.43 if dock else .115))
            for j in range(1,count):
                u = z+j*(h-z)/count
                box(l+.04,r-.04,.09,.155,u,u+(.022 if dock else .06),'metal','#858780')
            if dock:
                for j in (l-.21,r+.21):
                    panel(j,.12,z+.04,z+.48,.17)
                    w.tube((j,-.54,z-.45),(j,-.54,z+1),.082,slot='metal',color='#cf9829')
        elif door:
            box(l+.12,r-.12,.132,.153,z+1.12,h-.21,'glass',glass)
            box(l+.07,r-.07,.126,.154,z+.07,z+.28,'metal',silver)
            box(l+.09,l+.35,.07,.15,h-.16,h-.08,'metal',silver)
            for u in (.87,1.08):
                w.tube((r-.14,.02,z+u),(r-.14,.16,z+u),.019,slot='metal',color=silver)
            w.tube((r-.14,.02,z+.87),(r-.14,.02,z+1.08),.022,slot='metal',color=silver)
            panel(x,.21,h+.28,h+.46,.25)
            panel(x,.18,h+.29,h+.38,.26,'lit_glass','#f6ebcb')
            panel(r+.21,.06,z+1,z+1.19,.055)
            box(l-.32,r+.32,-.85,.04,h+.65,h+.75,'metal',steel)
            for j in (l,r):
                w.tube((j,-.72,h+.74),(j,0,h+1.12),.02,slot='metal',color=steel)
        else:
            for j in range(1,max(1,round(width/1.1))):
                u = l+j*width/round(width/1.1)
                box(u-.026,u+.026,.035,.163,z,h,'metal',steel)
            for j in range(1,round((h-z)/(1.4 if h>5 else .75))):
                v = z+j*(h-z)/round((h-z)/(1.4 if h>5 else .75))
                box(l+.04,r-.04,.012,.07,v,v+.055,'metal',steel)
    fill(last,length,-1.18,height)
    m.add(w, (*a,0), math.atan2(b[1]-a[1],b[0]-a[0]))


NAME = 'codex_paradis'
IDS = ['toa-4560']


def build(b, lod, m, pieces):
    plant = Mesh()
    high = [(-22,-8.6),(21,-8.6),(21,19.47),(-22,19.47)]
    low = [(-20.57,-20.64),(-18.14,-20.64),(-18.14,-26.11),(-6.79,-26.11),
           (-6.79,-18),(21,-18),(21,-8.6),(-20.57,-8.6)]
    for ring, h, roof in [(high,16.03,'#d8d8cb'),(low,4.17,'#cac7ac')]:
        plant.poly([(x,y,h) for x,y in ring],'roof_membrane',roof)
        for i,a in enumerate(ring):
            c = ring[(i+1)%len(ring)]
            length = math.dist(a,c)
            bays = []
            if ring is high:
                if i in (0,2):
                    n = 5
                    for j in range(n):
                        x = (j+.5)*length/n
                        bays.append((x,length/n-1.42,5.04 if i==0 else 1.48,14.78,'light'))
                if i == 3:
                    bays = [(4,1.1,.12,2.22,'door'),(9,3,1.65,3.75,'vent'),(21,3,1.65,3.75,'vent')]
                if i == 1:
                    bays = [(4.7,4.8,6.3,10,'vent'),(15,6,6,13,'light')]
            else:
                if i == 6:
                    continue
                if i == 2:
                    bays = [(2,2.4,1.1,3.12,'light'),(5.2,1.16,.16,2.26,'door'),(8.8,3,1.1,3.12,'light')]
                if i == 4:
                    bays = [(3,2.4,1.35,3,'vent'),(9,3.6,.12,3.58,'dock'),(13,1.1,.14,2.24,'door'),
                            (18,3.6,.12,3.58,'dock'),(24,3.3,1,3,'light')]
                if i == 7:
                    bays = [(3,2.8,1.4,3.2,'vent'),(8,1.15,.13,2.23,'door')]
                if i == 3:
                    bays = [(4,2.8,1.4,3.2,'vent')]
            elevation(plant,a,c,h,bays,'brick',('#864f3e','#865445')[i%2],lod)
            edge = Mesh()
            edge.box(0,length,-.08,.14,h-.08,h+.09,'metal','#dad9cb',skip='lr')
            if not lod:
                edge.box(0,length,-.055,.025,-.93,.09,'concrete','#878476',skip='lrdu')
                if length>8:
                    edge.box(.28,.45,-.19,-.04,-.28,h-.05,'metal','#686863')
                if ring is high and i in (0,2):
                    for j in range(1,5):
                        x = j*length/5
                        edge.box(x-.44,x+.44,-.27,.07,4.16 if i==0 else -.5,15.83,'brick','#754233')
                if ring is low and i==2 and detail:
                    edge.box(4,6.4,-1.52,-.02,-.28,.145,'concrete','#a59e8d')
                    edge.box(6.23,6.63,-.14,-.01,1.68,2.13,'metal_panel','#944738')
                    for x in (4.42,5.98):
                        edge.box(x-.05,x+.05,-.82,-.72,.12,2.88,'metal',steel)
                        edge.box(x-.12,x+.12,-.87,-.66,.14,.34,'concrete',silver)
                if ring is low and i==4 and detail:
                    for x in (5.7,21):
                        edge.box(x-.31,x+.31,-.25,.015,.94,1.78,'metal_panel','#7d8281')
                        for dx in (-.16,.16):
                            edge.tube((x+dx,-.12,-.35),(x+dx,-.12,.96),.037,slot='metal',color=silver)
                        edge.tube((x,-.31,1.45),(x,-.2,1.45),.13,slot='metal',color=steel)
            plant.add(edge,(*a,0),math.atan2(c[1]-a[1],c[0]-a[0]))
    # Sloping east lean-to, below the main deck in the point cloud.
    plant.poly([(21,.92,4.65),(25,.92,3.94),(25,19.47,3.94),(21,19.47,4.65)],
               'roof_membrane','#cac7ac')
    for y in (.92,19.47):
        end = [(21,y,-1),(25,y,-1),(25,y,3.94),(21,y,4.65)]
        plant.poly(end if y<1 else end[::-1],'block','#988f80')
    elevation(plant,(25,.92),(25,19.47),3.94,
              [(5,3.6,.14,3.45,'dock'),(9.2,1.14,.16,2.26,'door'),(14.5,4,1.6,3.4,'vent')],
              'block','#988f80',lod)
    for x in (-14.6,-9,-3.4,2.25,7.9,13.6):
        y = 5.5
        for bottom,top,r,s,col in [(15.98,16.53,1.25,1.2,steel),(16.53,16.93,.86,.86,'#806450'),
                                   (16.93,17.35,1.39,.74,'#aa7750')]:
            plant.tube((x,y,bottom),(x,y,top),r,s,n=8 if lod else 20,slot='metal',color=col)
        if not lod:
            plant.tube((x,y,17.35),(x,y,17.42),.64,n=16,slot='metal',color=steel)
    for x,y in [(-18,14),(-6,1),(6,1),(10,1),(16,7),(-14,0)]:
        plant.tube((x,y,16),(x,y,18.47),.24,n=8,slot='metal',color='#797569')
    for x in (-16,-8,2,5,8,15):
        plant.tube((x,-11,4.1),(x,-11,4.78),.53,n=8,slot='metal',color=silver)
    plant.box(-4,-2.8,-5,-2.4,16,16.29,'metal_panel','#fafafa')
    m.add(plant,yaw=-.1608)
