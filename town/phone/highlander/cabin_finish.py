"""Bake UVs and PBR materials onto the XU20 interior after the mesh simplifier."""
import io, json, struct
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from upholstery import leather

# Physical widths/heights in millimetres. Map shared hides in seat-local space.
OUTBOARD = .475/.798  # 475 mm outer place on the wider half of the 60/40 bench
TILE = 704
PAGES = 4
GUTTER = 10
TILES = [
    ('front_back', 510, 504), ('front_base', 510, 490),
    ('third_back', 500, 465), ('third_base', 500, 420),
    ('middle_back', 800, 460), ('middle_base', 800, 480),
    ('head', 280, 200), ('arm', 270, 340),
    ('burl', 280, 280), ('belt', 48, 625),
    ('dash', 1600, 510), ('lining', 1150, 2300),
    ('carpet', 1480, 2180), ('panel', 900, 470),
    ('vinyl', 915, 465), ('door', 920, 218),
]


def trim(name, u, v, seed):
    rng = np.random.default_rng(seed)
    def noise(nx, ny):
        field = rng.standard_normal((ny, nx)).astype('f')
        return map_coordinates(field, (v*ny, u*nx), order=3, mode='reflect')
    def band(x, width):
        return np.exp(-(x/width)**2)
    def color(rgb, tone):
        return (np.array(rgb) + tone[..., None])/255
    fleck = rng.standard_normal(u.shape).astype('f')
    cloud = noise(7, 8)
    grain = noise(235, 205)
    if name == 'burl':
        # Polished red-brown veneer with bowed growth rings, pin knots and dark pores.
        warp = .055*noise(6,5) + .014*noise(19,14) + .004*noise(50,39)
        y = u*.4+v+warp
        for a,b,r in ((.31,.33,.075),(.68,.72,.055),(.75,.19,.039),(.20,.67,.066)):
            y += .19*np.exp(-((u-a)**2+(v-b)**2)/r**2)
        bands = np.sin(y*157+1.9*noise(22,16))
        tone = 11*cloud+10*noise(12,14)+7*bands-15*band(bands+.83,.2)+3*fleck
        rgb = (np.array([111,50,30])+tone[...,None]*[1.2,.75,.49])/255
        return rgb, tone*.0006, .835+.018*grain, .06
    if name == 'belt':
        rib = np.sin(u*235+np.sin(v*704)*.43)
        edge = band(np.minimum(u,1-u)-.065,.016)
        tone = 6*rib + 6*np.sin(v*1320)*rib + 2*fleck - 21*edge
        return color([86,85,81],tone), .014*rib-.046*edge, .19+.02*grain, 0
    if name in ('carpet','lining'):
        nap = 2.6*cloud+4*grain+5*fleck
        if name == 'carpet':
            return color([70,68,64],nap*1.3), nap*.025, .09+.01*grain, 0
        return color([161,158,147],nap*.72), nap*.009, .145+.01*grain, 0
    if name == 'dash':
        return color([49,51,52], 3*grain+3*fleck+1.6*cloud), grain*.092+fleck*.04, .27+grain*.021, 0
    if name == 'door':
        # Thin piping follows the pad just below the window.
        dist = abs(v-.22+.065*np.cos(np.pi*u))
        welt = band(dist,.012)
        line = band(dist-.022,.005)
        return color([114,116,113], 3*grain+2*fleck-30*welt+14*line), .08*grain-.46*welt, .38-.1*welt, 0
    if name == 'panel':
        return color([145,144,136], 2*grain+3*fleck+2*cloud-16*(1-v)**3), .07*grain+.05*fleck, .26+.012*cloud, 0
    return color([130,129,126], 1.6*grain+1.2*fleck+1.4*cloud), .022*grain+.009*fleck, .44+.023*cloud, 0


def atlas():
    shape = (TILE*PAGES,)*2
    base = np.zeros((*shape,3), 'u1')
    normal = np.empty_like(base)
    mask = np.empty((*shape,4),'u1')
    n = TILE-2*GUTTER
    v,u = (np.indices((n,n), dtype='f')+.5)/n
    split = round(n*OUTBOARD)
    for k,(name,w,h) in enumerate(TILES):
        if k < 8:
            # Wider half of the split bench contains the left and centre places.
            if name.startswith('middle'):
                parts = [leather(u[:,:split]*n/split,v[:,:split],name,17+k),
                         leather((u[:,split:]*n-split)/(n-split),v[:,split:],name,35+k)]
                rgb,z,smooth = [np.concatenate(a,axis=1) for a in zip(*parts)]
            else:
                rgb,z,smooth = leather(u,v,name,17+k)
            metal = 0
        else:
            rgb,z,smooth,metal = trim(name,u,v,17+k)
        dy,dx = np.gradient(z,h/n,w/n)
        norm = np.stack([-dx,-dy,np.ones_like(dx)],axis=-1)
        norm /= np.linalg.norm(norm,axis=-1,keepdims=True)
        orm = np.stack(np.broadcast_arrays(metal,1.,0.,smooth,u)[:4],axis=-1)
        x,y = k%PAGES*TILE,k//PAGES*TILE
        for img,tile in ((base,rgb),(normal,norm*.5+.5),(mask,orm)):
            assert np.isfinite(tile).all()
            value = np.clip(tile*255+.5,0,255).astype('u1')
            img[y:y+TILE,x:x+TILE] = np.pad(value,((GUTTER,GUTTER),(GUTTER,GUTTER),(0,0)),mode='edge')
    def png(arr, half=False):
        image = Image.fromarray(arr[::-1])
        if half:
            # Sample smoothness separately so opacity cannot premultiply the ORM channels.
            image = Image.merge('RGBA',[band.resize((shape[0]//2,)*2,Image.Resampling.BOX) for band in image.split()])
        out=io.BytesIO()
        image.save(out, format='PNG', compress_level=2)
        return out.getvalue()
    return png(base),png(normal),png(mask,True)


def islands(xyz, ids):
    """Group triangles sharing a corner, across normal and material seams."""
    if not len(ids):
        return
    _, idx = np.unique(np.round(xyz[ids].reshape(-1,3),5),axis=0,return_inverse=True)
    edges = idx.reshape(-1,3)
    graph = coo_matrix((np.ones(idx.size),(edges.ravel(),np.roll(edges,1,axis=1).ravel())),
                       shape=(idx.max()+1,)*2)
    count, labels = connected_components(graph,directed=False)
    groups = labels[edges[:,0]]
    for i in range(count):
        yield ids[groups==i]


def unwrap(z):
    xyz = z['pos0'].reshape(-1,3,3)
    color = z['colors0'][z['color0'][::3]]
    part = z['parts'][z['part0'][::3]]
    slot = z['slots'][z['slot0'][::3]]
    normals = np.cross(xyz[:,1]-xyz[:,0], xyz[:,2]-xyz[:,0])
    normals /= np.linalg.norm(normals,axis=1,keepdims=True).clip(1e-12)
    uv = np.zeros((*xyz.shape[:2],2))
    pages = {name:i for i,(name,_,_) in enumerate(TILES)}
    def paint(ids,name,st):
        k = pages[name]
        start = np.array([k%PAGES,k//PAGES])*TILE
        uv[ids] = (start+GUTTER+st.clip(0,1)*(TILE-2*GUTTER))/(TILE*PAGES)
    inside = (part=='interior') | np.char.endswith(part,'_in')
    for s in ('leather','soft','fabric','plastic','wood'):
        for ids in islands(xyz,np.where(inside & (slot==s))[0]):
            p = xyz[ids]
            lo = p.min((0,1))
            hi = p.max((0,1))
            size = (hi-lo).clip(.001)
            x,y,h = (hi+lo)/2
            a,b,c = size
            local = (p-lo)/size
            key = color[ids[0]]
            door = part[ids[0]].startswith('door')
            # Planar projections per major face avoid smearing the grain over the returns.
            nx,ny,nz = normals[ids].T
            faces = abs(normals[ids]).argmax(1)
            def project(tile):
                for axis,ab in enumerate(((1,2),(0,2),(0,1))):
                    m = faces==axis
                    paint(ids[m],tile,local[m][:,:,ab])
            if s=='leather' and key in ('#858783','#797b77') and not door:
                is_head = lo[2]>1.075 and a<.31
                is_arm = a<.28 and abs(x)<.01 and not is_head
                back = c>.35
                base = not (back or is_head or (is_arm and c>.10) or
                            (key=='#797b77' and c>.1))
                row = 'front' if y>-.5 else 'middle' if y>-1.5 else 'third'
                tile = ('head' if is_head else 'arm' if is_arm or key=='#797b77'
                        else row+('_base' if base else '_back'))
                front = nz>.20 if base else ny>.20
                sides = abs(nx)>.94
                project('vinyl')
                visible = front & ~sides
                st = local[:,:,[0,1 if base else 2]]
                if tile.startswith('middle') and a<.6:
                    st[:,:,0] *= OUTBOARD
                if back or is_head:
                    rear = (ny<-.25) & ~sides
                    paint(ids[rear],'head' if is_head else 'arm',local[rear][:,:,[0,2]])
                paint(ids[visible],tile,st[visible])
            elif s=='wood':
                if door:
                    st = (p[:,:,[1,0]]-[.205,0])/.31
                    st[:,:,1] = (abs(p[:,:,0])-.65)/.31
                elif y>.58:
                    st = (p[:,:,[0,2]]-[-.12,.84])/.24
                else:
                    st = (p[:,:,[0,1]]-[-.15,.26])/.31
                paint(ids,'burl',st)
            elif s=='soft':
                project('door' if door else 'lining' if key=='#9d9b95' else 'dash')
            elif s=='fabric':
                if key=='#6e6f6d':
                    # Across the strap, independent of its fore-aft rake.
                    across = 0 if -1.5 < y < -.5 else 1
                    web = local[:,:,[across,2]]
                    if across==0 and abs(x)>.4:
                        # Remove the diagonal run of the outer shoulder strap.
                        lateral = abs(p[:,:,0]) - np.interp(p[:,:,2],[.674,.838,1.052,1.285],
                                                           [.520,.549,.600,.644])
                        web[:,:,0] = .5 + lateral/.049
                    paint(ids,'belt',web)
                elif key in ('#aeaba3','#66635d'):
                    project('lining' if key=='#aeaba3' else 'carpet')
            elif s=='plastic' and key in ('#a29f97','#a39f95','#b0ada5','#989790',
                                            '#94928b','#b3b1aa','#aeaba3','#aca89e','#a7a49c'):
                project('panel')
            elif s=='leather' and door:
                project('dash' if key=='#3b3e42' else 'vinyl')
    return np.rint(uv.reshape(-1,2)*65535).astype('<u2')


def bake(directory):
    path = Path(directory)/'highlander'
    z = dict(np.load(path.with_suffix('.npz')))
    sheet = json.loads(path.with_suffix('.json').read_text())
    data = path.with_suffix('.bin').read_bytes()
    last = sheet['lods'][-1]
    end = last['indexOffset']+4*last['indexCount']
    assert end == sheet.get('trimOffset',len(data))
    coords = unwrap(z)
    assert len(coords)==sheet['lods'][0]['indexCount']
    sheet['trimOffset'] = end
    data = data[:end]+coords.tobytes()
    z['trimUV'] = coords.astype('f4')/65535
    for name,img in zip(('colour','normal','finish'),atlas()):
        (path.parent/f'cabin_{name}.png').write_bytes(img)
        data += struct.pack('<I',len(img))+img
    sheet['bytes'] = len(data)
    path.with_suffix('.bin').write_bytes(data)
    path.with_suffix('.json').write_text(json.dumps(sheet,indent=1))
    np.savez_compressed(path.with_suffix('.npz'),**z)
    print(np.count_nonzero(coords[::3,0]),'textured triangles,',len(data),'bytes')


if __name__=='__main__':
    bake(Path(__file__).parent)
