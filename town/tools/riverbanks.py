"""Connecticut River surface and bank pages from mapped reaches and the MassGIS DEM."""
import argparse
import gzip
import json
from pathlib import Path
import struct

import numpy as np
import shapely as sh

from check_terrain import WEST, NORTH, lattice, bridges
from terrain_review import NEIGHBOURS
from rural import ROOT, HALF

# One interior point and the rounded area for each connected OSM reach.
REACHES = [(-6111,-7334,453838),(-5665,-4404,829489),(-5902,45,1612112),
           (-6037,3626,454502),(-8314,6127,3612356),(-7069,9309,875754),
           (-6718,8126,19738),(-7720,11680,898715),(-10178,11018,849269)]


def reaches(world):
    lakes = [sh.Polygon(np.reshape(r,(-1,2))) for k,r in world['areas'] if k=='lake']
    parts = []
    for x,z,area in REACHES:
        body, = [p for p in lakes if sh.contains_xy(p,x,z)]
        if round(body.area)!=area or not body.is_valid:
            raise ValueError(f'Review changed water outline at {x},{z}')
        parts.append(body)
    return sh.union_all(parts)


def outline(world):
    channel = reaches(world)
    # The source map has separate overlay polygons for the island and farms.
    for kind,ring in world['areas']:
        if kind in ('park','farm'):
            feature = sh.make_valid(sh.Polygon(np.reshape(ring,(-1,2))))
            if feature.intersects(channel):
                channel = channel.difference(feature)
    # Keep the existing estuary and its bank treatment.
    for water in json.loads((ROOT/'src/reservoirs.json').read_text())['waters']:
        loops = water['loops']
        channel = channel.difference(sh.Polygon(loops[0],loops[1:]).buffer(15))
    return sh.set_precision(channel,.002)


def profile(channel,dem):
    # Fit a shallow plane to median interior observations in 500 m strips.
    # The same plane supplies every vertex, bed query and swim test.
    inside = channel.buffer(-15)
    sh.prepare(inside)
    stations = []
    for z in range(-8400,13100,500):
        xs,zs = np.meshgrid(np.arange(-10200,-4700,12),np.arange(z,z+500,12))
        keep = sh.contains_xy(inside,xs,zs)
        if keep.sum()<40:
            continue
        i,j = (xs[keep]-WEST)//6,(zs[keep]-NORTH)//6
        h = dem[j,i]
        stations.append((np.mean(NORTH+j*6),np.median(h)))
    z,y = np.array(stations).T
    slope,level = np.polyfit(z,y,1)
    residual = abs(y-(level+slope*z))
    if len(z)<38 or not -.00012<slope<0 or np.percentile(residual,95)>.4:
        raise ValueError('Review river elevation fit')
    print('MassGIS strips',len(z),'level at z=0',level,'slope',slope,'p95 error',np.percentile(residual,95))
    return level-95,slope


def buffers(root,area):
    roads = json.loads((root/'routes.bin').read_text())['roads']
    profiles = json.loads((root.parents[1]/'Resources/RoadRules.json').read_text())['profile']
    keep = []
    for (_,kind,line),profile in zip(roads,profiles,strict=True):
        road = sh.LineString(np.reshape(line,(-1,2)))
        if road.distance(area)>40:
            continue
        width = max(profile[3])/2 if len(profile)>3 and profile[3] else HALF[kind]
        keep.append(road.buffer(width+4.5))
    for item in json.loads((ROOT/'town/geo/records/buildings.json').read_text()):
        centre = sh.Point(item['origin'])
        radius = max(np.hypot(*p) for p in item['ring'])+6
        if centre.distance(area)<radius+24:
            keep.append(centre.buffer(radius))
    return sh.STRtree(keep)


def chunks(poly,size,margin):
    x,z,X,Z = poly.bounds
    for i in range(int((x-margin)//size),int((X+margin)//size)+1):
        for j in range(int((z-margin)//size),int((Z+margin)//size)+1):
            box = sh.box(i*size,j*size,(i+1)*size,(j+1)*size)
            if poly.distance(box)<=margin:
                yield i,j,box


def constrain(height,move):
    # Height is in half millimetres, movement in whole millimetres.
    # Relax only towards zero. Starting terrain is always feasible.
    for _ in range(64):
        j,i = np.nonzero(move)
        delta = move[j,i]
        centre = height[j,i]
        lo,hi = np.minimum(0,delta),np.maximum(0,delta)
        for u,v in NEIGHBOURS:
            gap = height[j+u,i+v]-centre
            limit = np.maximum(2940,abs(gap))
            other = move[j+u,i+v]
            hi = np.minimum(hi,other+(gap+limit)//2)
            lo = np.maximum(lo,other+(gap-limit+1)//2)
        bounded = np.where(delta>0,np.maximum(0,hi),np.minimum(0,lo))
        if np.array_equal(bounded,delta):
            return
        move[j,i] = bounded
    raise ValueError('Riverbank slope bounds did not converge')


def pages(poly,original,avoid,root,level,slope,dem):
    # Keep a halo of original heights on the dry side of every page.
    base,grade = lattice(root)
    fixed = bridges(root,base,grade)
    for x,z,mm in json.loads((root/'rural.json').read_text())['adjustments']:
        grade[(z-NORTH)//3,(x-WEST)//3] += mm
    cols = (int(poly.bounds[2]-WEST)+432)//3
    height = np.rint(base[:,:cols]*80).astype('i4')*25+grade[:,:cols].astype('i4')*2
    del base,grade
    move = np.zeros_like(height)
    coast = {}
    dz,dx = np.mgrid[0:144:3,0:144:3]
    for i,j,box in chunks(original,144,15):
        if not (-72<=i<146 and -59<=j<91):
            continue
        x,z = 144*i+dx,144*j+dz
        points = sh.points(x,z)
        section = poly.intersection(box.buffer(20))
        distance = (np.full(dx.shape,12.7) if section.is_empty else
                    np.minimum(12.7,sh.distance(points,section.boundary)))
        signed = np.where(sh.contains_xy(section,x,z),distance,-distance)
        keep = avoid.geometries[avoid.query(box.buffer(6))]
        blend = np.ones_like(signed)
        if len(keep):
            blend = np.clip(sh.distance(points,sh.union_all(keep))/5,0,1)
            blend *= blend*(3-2*blend)
        a,b = (j+59)*48,(i+72)*48
        old = height[a:a+48,b:b+48]*.0005
        water = level+95+slope*z
        # Leave high islands and solid approaches alone. Grade the shallow
        # bank to meet the plane and deepen open water over the first 12 m.
        wet = water-np.minimum(2.15,.06+signed*.17)
        bank = water-.18*signed
        target = np.where(signed>0,wet,np.maximum(old,bank))
        # The northern USGS water surface is about 2 m higher than the
        # MassGIS acquisition. Allow that extra cut only inside the channel
        # where the independent survey places the surface on the river plane.
        observed = dem[(z-NORTH)//6,(x-WEST)//6]
        confirmed = np.clip((.5-abs(observed-water))/.3,0,1)*np.clip(signed/3,0,1)
        blend *= np.clip((signed+9)/6,0,1)*np.clip((water+1.45+confirmed*2.2-old)/.9,0,1)
        move[a:a+48,b:b+48] = np.rint(1000*blend*np.clip(target-old,-2.2-2.2*confirmed,.75))
        coast[i,j] = signed
    y,x = fixed
    keep = x<cols
    move[y[keep],x[keep]] = 0
    move[[0,-1],:] = 0
    move[:,[0,-1]] = 0
    constrain(height,move)
    for (i,j),signed in coast.items():
        a,b = (j+59)*48,(i+72)*48
        delta = move[a:a+48,b:b+48]
        above = height[a:a+48,b:b+48]*.0005+delta*.001-(level+95+slope*(144*j+dz))
        # A high bank or causeway above the water plane is dry. Keep this
        # transition inside the distance range of the surveyed shoreline.
        shore = np.minimum(signed,np.maximum(-12,-above*5))
        # -12.7 m is the legacy blue-pixel fallback sentinel. In mapped
        # island or field interiors above the river, mark known dry land
        # instead. Leave other water bodies and unknown pixels untouched.
        dry = (signed<=-12.7)&(above>.25)&sh.contains_xy(original,144*i+dx,144*j+dz)
        shore[dry] = -12
        # Use a consistent dry tie-break so no triangle edge is exactly zero.
        coast_dm = np.floor(shore*10).astype('i1')
        coast_dm[coast_dm==0] = -1
        yield struct.pack('<hh',i,j)+coast_dm.tobytes()+delta.astype('<i2').tobytes()


def waterline(packets):
    # Trace the zero contour on the same two triangles as Reservoirs.Distance.
    # Round shared intersections once so segments meet even across page seams.
    grid = {}
    for packet in packets:
        key = struct.unpack_from('<hh',packet)
        grid[key] = np.frombuffer(packet,'i1',2304,4).reshape(48,48)
    empty = np.full((48,48),-127,dtype='i1')
    segments = []
    for x,z in grid:
        a = np.block([[grid.get((x+i,z+j),empty) for i in (0,1)] for j in (0,1)])[:49,:49]
        for dz,dx in [(0,0),(1,1)]:
            apex = a[dz:48+dz,dx:48+dx]
            east,south = a[:48,1:],a[1:,:48]
            mixed = ((apex>0)!=(east>0))|((apex>0)!=(south>0))
            j,i = np.nonzero(mixed)
            if not len(j):
                continue
            vals = np.column_stack([apex[mixed],east[mixed],south[mixed]]).astype(float)
            origins = np.column_stack([48*x+i,48*z+j])
            pts = origins[:,None,:]+np.array([[dx,dz],[1,0],[0,1]])
            # Two of the triangle's three edges have opposite signs.
            u,v = np.nonzero((vals>0)!=(np.roll(vals,-1,axis=1)>0))
            w = (v+1)%3
            t = vals[u,v]/(vals[u,v]-vals[u,w])
            pairs = pts[u,v]+t[:,None]*(pts[u,w]-pts[u,v])
            segments.append(np.round(3*pairs.reshape(-1,2,2),3))
    contours = sh.linestrings(np.concatenate(segments))
    faces,cuts,dangles,invalid = sh.polygonize_full(contours)
    if any(g.length for g in (cuts,dangles,invalid)):
        raise ValueError('Open river contour')
    wet = []
    for face in faces.geoms:
        x,z = face.representative_point().coords[0]
        i,j = int(x//3),int(z//3)
        u,v = x/3-i,z/3-j
        def value(i,j):
            return float(grid.get((i//48,j//48),empty)[j%48,i%48])
        e,b = value(i+1,j),value(i,j+1)
        d = (value(i,j)*(1-u-v)+e*u+b*v if u+v<=1 else
             value(i+1,j+1)*(u+v-1)+e*(1-v)+b*(1-u))
        if d>0:
            wet.append(face)
    return sh.MultiPolygon(wet)


def surfaces(poly):
    total = 0
    for i,j,box in chunks(poly,432,0):
        clipped = poly.intersection(box)
        if not clipped.area:
            continue
        faces = sh.get_parts(sh.constrained_delaunay_triangles(clipped))
        xy = sh.get_coordinates(faces).reshape(-1,4,2)[:,:3,:]
        a,b = xy[:,1]-xy[:,0],xy[:,2]-xy[:,0]
        cross = a[:,0]*b[:,1]-a[:,1]*b[:,0]
        xy[cross<0] = xy[cross<0,::-1]
        total += abs(cross).sum()*.5
        verts,ix = np.unique(xy.reshape(-1,2),axis=0,return_inverse=True)
        if len(verts)>65535:
            raise ValueError('River patch exceeds 16-bit indices')
        yield struct.pack('<ii',len(verts),ix.size)+verts.astype('<f4').tobytes()+ix.astype('<u2').tobytes()
    if abs(total-poly.area)>poly.area*.0001:
        raise ValueError('River triangulation area mismatch')


def bake(root,dem,out):
    world = json.loads((ROOT/'src/map.json').read_text())
    channel,original = outline(world),reaches(world)
    sh.prepare(original)
    elevations = np.load(dem, mmap_mode="r")
    level,slope = profile(channel,elevations)
    sh.prepare(channel)
    coast = list(pages(channel,original,buffers(root,channel),root,level,slope,elevations))
    surface = waterline(coast)
    mesh = list(surfaces(surface))
    print('River area',round(surface.area),'pages',len(coast),'sectors',len(mesh))
    with out.open('wb') as dest,gzip.GzipFile(fileobj=dest,filename='',mode='wb',mtime=0) as f:
        f.write(struct.pack('<4sffii',b'RIV1',level,slope,len(coast),len(mesh)))
        f.writelines(coast)
        f.writelines(mesh)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root','dem','out'):
        parser.add_argument(key,type=Path)
    bake(**vars(parser.parse_args()))
