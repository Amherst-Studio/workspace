"""Fit five smaller streams to the MassGIS DEM, retaining the game's road and bed heights."""
import argparse
import gzip
import json
import struct
from pathlib import Path

import numpy as np
import shapely as sh
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

from check_terrain import WEST, NORTH, lattice, bridges
from rural import ROOT
from riverbanks import chunks


def channels():
    areas = json.loads((ROOT/'src/map.json').read_text())['areas']
    lakes = [sh.Polygon(np.reshape(q,(-1,2))) for k,q in areas if k=='lake']
    for x,z,area in [(-1528,-2598,16445),(-5070,12648,23728),(534,-3040,9926),
                     (-7382,2723,121453),(-9529,-1110,46705)]:
        poly, = [p for p in lakes if sh.contains_xy(p,x,z)]
        if not poly.is_valid or round(poly.area)!=area:
            raise ValueError(f'Check new water geometry at {x},{z}')
        yield poly


def channel_pages(poly,base,grade,dem):
    # Estimate local stage from low interior samples. Smooth the two surveys
    # independently so that the high deck of a crossing cannot set the stage.
    left,top,right,bottom = poly.bounds
    x,z = np.meshgrid(np.arange(int(left//6)*6,right,6,dtype=int),np.arange(int(top//6)*6,bottom,6,dtype=int))
    mask = sh.contains_xy(poly.buffer(-1),x,z)
    x,z = x[mask],z[mask]
    i,j = (x-WEST)//6,(z-NORTH)//6
    measured,source = dem[j,i],base[j*2,i*2]
    samples = cKDTree(np.column_stack((x,z)))
    dz,dx = np.mgrid[0:144:3,0:144:3]
    # Filter a halo around each page to prevent changes in the nearest
    # sample set producing abrupt water steps. Discard it after filtering.
    hz,hx = np.mgrid[-36:180:3,-36:180:3]
    for tx,tz,_ in chunks(poly,144,15):
        if not (-72<=tx<146 and -59<=tz<91):
            continue
        x,z = tx*144+dx,tz*144+dz
        i,j = (x-WEST)//3,(z-NORTH)//3
        height = base[j,i]+grade[j,i]*.001
        _,ids = samples.query(np.stack([tx*144+hx,tz*144+hz],axis=-1),k=12)
        # The 36 cm stage above the local low quartile is estimated, not
        # gauged. It keeps shallow reaches connected across minor ripples.
        # Bound the contribution of the older survey to 65 cm.
        low = np.quantile(measured[ids],.25,axis=2)
        older = np.quantile(source[ids],.25,axis=2)
        water = low+np.clip(older-low,0,.65)+.36
        water = gaussian_filter(water,3.0)[12:-12,12:-12]
        cm = np.rint((water-95)*100)
        if not ((cm>=-32768)&(cm<=32767)).all():
            raise ValueError(f'Invalid stream level at {tx},{tz}')
        level = cm.astype('<i2')
        depth = level*.01+95-height
        distance = sh.distance(sh.points(x,z),poly.boundary)
        inside = sh.contains_xy(poly,x,z)
        signed = np.where(inside,distance,-distance)
        # Preserve the original blue mask outside the surveyed bank band.
        # Where road grading rises above water the same grid turns dry.
        shore = np.clip(np.minimum(signed,np.maximum(-12,depth*6)),-12.7,12.7)
        coast = np.floor(shore*10).astype('i1')
        coast[coast==0] = -1
        yield (tx,tz),(coast,level,depth)


def clip_banks(pages):
    # A steep cut can exceed the range of the signed coastal grid. Limit
    # the adjacent wet weight so the interpolated zero stays above the bed.
    result = {}
    for (x,z),(coast,level,depth) in pages.items():
        empty = np.zeros((48,48))
        around = np.block([[pages.get((x+i,z+j),(None,None,empty))[2]
                            for i in (-1,0,1)] for j in (-1,0,1)])
        drop = -np.minimum.reduce([around[48+j:96+j,48+i:96+i]
                                   for i,j in [(1,0),(0,1),(-1,0),(0,-1),(1,-1),(-1,1)]])
        limit = np.floor(120*depth/np.maximum(drop,2))
        shore = np.minimum(coast,np.maximum(0,limit)).astype('i1')
        shore[shore==0] = -1
        result[x,z] = shore,level
    return result


def patches(pages):
    # Clip every topographic triangle at the zero coast contour. The water
    # height interpolator uses this same diagonal, including across pages.
    empty = np.full((48,48),-127,dtype='i1')
    for tx,tz in pages:
        def coast(i,j):
            return pages.get((tx+i,tz+j),(empty,None))[0]
        grid = np.block([[coast(i,j) for i in (0,1)] for j in (0,1)]).astype(float)
        pts,ids = [],[]
        wet = np.maximum.reduce([grid[:48,:48],grid[:48,1:49],grid[1:49,:48],grid[1:49,1:49]])
        for j,i in zip(*np.nonzero(wet>0)):
            for tri in (((0,0),(1,0),(0,1)),((1,1),(0,1),(1,0))):
                ring = []
                for (a,b),(u,v) in zip(tri,tri[1:]+tri[:1]):
                    d,e = grid[j+b,i+a],grid[j+v,i+u]
                    if d>0:
                        ring.append((a,b))
                    if (d>0)!=(e>0):
                        f = d/(d-e)
                        ring.append((a+f*(u-a),b+f*(v-b)))
                start = len(pts)
                pts.extend((144*tx+3*(i+a),144*tz+3*(j+b)) for a,b in ring)
                for k in range(1,len(ring)-1):
                    ids.extend((start,start+k,start+k+1))
        if ids:
            vertices,index = np.unique(np.array(pts,'<f4'),axis=0,return_inverse=True)
            if len(vertices)>65535:
                raise ValueError(f'Stream sector too large at {tx},{tz}')
            faces = index[ids].astype('<u2')
            yield struct.pack('<ii',len(vertices),len(faces))+vertices.tobytes()+faces.tobytes()


def bake(root,dem,out):
    base,grade = lattice(root)
    bridges(root,base,grade)
    for x,z,mm in json.loads((root/'rural.json').read_text())['adjustments']:
        grade[(z-NORTH)//3,(x-WEST)//3] += mm
    elevations = np.load(dem,mmap_mode='r')
    pages = {}
    for poly in channels():
        for key,page in channel_pages(poly,base,grade,elevations):
            if key in pages:
                raise ValueError(f'Overlapping stream page {key}')
            pages[key] = page
    pages = clip_banks(pages)
    faces = list(patches(pages))
    with out.open('wb') as dest,gzip.GzipFile(fileobj=dest,filename='',mode='wb',mtime=0) as f:
        f.write(struct.pack('<4sii',b'BRK1',len(pages),len(faces)))
        for key,(shore,level) in pages.items():
            f.write(struct.pack('<hh',*key)+shore.tobytes()+level.tobytes())
        f.writelines(faces)
    print('Stream pages',len(pages),'sectors',len(faces))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root','dem','out'):
        parser.add_argument(key,type=Path)
    bake(**vars(parser.parse_args()))
