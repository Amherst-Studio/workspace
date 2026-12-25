"""Science Center of Amherst College, opened 2018. It is newer than the 2015 scan and has no record, so nothing here was measured
on the building itself. Place the model at the origin of toa-8981; its axes are the same (x east, y north, z 0 = that model's floor).

READ (pages of the architects, engineers, contractor and architecture press, text only): Payette, 2018, about 23,000 m2; an "E"
 of five parts: two laboratory bars set into the hillside on the east and three lower pavilions that reach west to the campus,
 with rain gardens between them; a glass commons links them and also looks out between the two bars; three storeys above ground,
 a plant storey on top and two below; the west wall, about 120 m long, is almost all glass; one roof canopy with skylights, solar
 panels and deep overhangs; terraced green roofs; screens of weathering steel on the pavilions, grey handmade brick on the east,
 dark concrete panels and metal.
OUTLINE: OpenStreetMap way 714020161 (state of July 2025), moved into the frame of toa-8981; that fit was good to 0.4 m on
 buildings that exist in both.
INFERRED: which part of the outline is which; storeys of 4.4 m and so all heights (give or take 2 m); four storeys open to the
 east, because the ground falls about 4 m from the west side to the east side (coarse height grid of this repository).
INVENTED: window rhythm, spacing of the steel fins, doors, steps, roof plant, skylight shapes, exact colours.

Records whose buildings it replaced: toa-8979, toa-17042, toa-17046, toa-19464 (inside the outline) and toa-8981 (its north-east
corner is inside). ./run.sh py landmarks/cloud_extra_science_center.py builds, checks and saves the model.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_amherst_college_common import *
import numpy as np

NAME='cloud_extra_science_center';IDS=[];AT='toa-8981';A=.75
REPLACES=['toa-8979','toa-8981','toa-17042','toa-17046','toa-19464']
RING=[(64.7,-93.2),(59.5,-93.3),(59.6,-96.4),(43.6,-96.7),(41.7,-96.7),(33.5,-96.8),(33.4,-90.1),(12.8,-90.4),(12.6,-73.7),(33.2,-73.4),(32.9,-50.1),
 (32.6,-28.9),(8.3,-29.3),(8.1,-12.3),(32.5,-12.0),(32.2,10.2),(11.5,9.9),(11.3,23.7),(11.3,25.2),(32.0,25.5),(31.8,36.4),(41.5,36.6),(57.4,36.8),(57.5,29.9),
 (62.4,30.0),(63.2,-25.0),(58.3,-25.1),(58.4,-34.7),(72.0,-34.5),(72.7,-88.5),(64.7,-88.6)][::-1]
BRK='#9a9489';RUST='#7a5040';RUST2='#694437';GRA='#4d5154';MUL='#565d60';FRM='#474d50';LEAF='#3b4244';CAN='#c9c8c0';WOOD='#a9835a';GRN='#6f7f4a';BASE='#8d8a83'
F0,F1,F2,F3=-4.45,-.05,4.35,8.75
CU=42.2                                                        # line between the commons and the laboratory bars

def ground(u,v):
    """2015 scan west of u 23, coarse height grid east of it. Give or take 1 m on the east side."""
    return float(np.interp(u,(8,12,16,20,23,63,72),(-.1,-.15,-.3,-.55,-.7,-3.7,-4.35)))

def draw(m,b,lod,pieces):
    R=square(uv(RING,A));g=ground
    F=lambda par,**k:dict(par=par,copeslot='metal',**k)
    Z=tile(R,[(n,(0,32.24,v0,v1),12.75,F(.4)) for n,v0,v1 in (('pavS',-92,-72),('pavM',-31,-11),('pavN',8,27))]
      +[('gap',(CU,58.1,-35.55,-25.72),13.75,F(.15)),('labN',(CU,64,-25.72,40),13.2,F(.45)),('terr',(63.6,74,-91,-34),4.35,F(.5,decks=('concrete',GRN))),('labS',(CU,63.6,-99,-35.55),13.2,F(.45))],('com',13.75,F(.15)))
    w=dict(frame=FRM,depth=.1);dr=dict(door=True,frame=FRM,leaf=LEAF,depth=.14)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);P=[];out=nb is None
        gx=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L);lo=min(gx(0),gx(L));hi=max(gx(0),gx(L))
        step=3 if lod else 1                                   # far away three bays become one
        glass=n in('com','gap');pav=n[:3]=='pav';lab=n[:3]=='lab';top=z['deck']+z['o']['par']
        def strip(floors,bay,gap,margin,**k):
            N=max(1,round((L-2*margin)/bay));k_=max(1,round(N/step));Q=bays(L,k_,margin);return Q,rows(Q,floors,(L-2*margin)/k_-gap,**dict(w,**k))
        if L>1.2 and glass:
            P,o=strip(((F0,3.8,.35),(F1,3.9,.25),(F2,3.9,.25),(F3,4.55,.25)),2.75,.16,.25,bars=(1,1) if not lod else (0,0),glass=GLASS2)
            o=[dict(d,z0=max(d['z0'],hi+.25)) if d['z0']<hi+.25<d['z1']-.7 else d for d in o]
            if s=='W' and L>20:
                for x in ([P[len(P)//2-1],P[len(P)//2]] if L>30 else [P[len(P)//2]]) if not lod else [L/2]:o=free(o,(x-1.3,x+1.3,-3,F2-.1))+[W(x,2.0,F1,F1+2.6,**dr),W(x,2.3,F1+2.9,F1+4.1,bars=(1,0),glass=GLASS2,**w)]
        elif L>1.2 and pav:
            P,o=strip(((F1,3.7,.25),),2.7,.2,.35,bars=(1,1) if not lod else (0,0),glass=GLASS2)
            if out:o+=strip(((F2,3.0,.7),(F3,2.9,.7)),4.05,1.2,.6,bars=(1,0) if not lod else (0,0),glass=GLASS2)[1]
            if s=='W' and n=='pavM' or s=='S' and n!='pavM':x=P[-1] if s=='S' else P[len(P)//2];o=free(o,(x-1.2,x+1.2,-2,F2-.1))+[W(x,1.9,max(gx(x-1.3),gx(x+1.3))+.05,F1+2.6,**dr)]
        elif L>1.2 and lab:
            P,o=strip(((F0,2.5,1.2),(F1,2.6,1.0),(F2,2.6,1.0),(F3,2.6,1.0)),3.4,1.05,.6,bars=(1,1) if not lod else (0,0))
            if s=='E' and L>40 and out:x=P[2 if not lod else 0];zz=max(gx(x-1),gx(x+1))+.05;o=free(o,(x-1.2,x+1.2,-9,F1))+[W(x,1.8,zz,zz+2.5,**dr)]
        elif L>1.2 and n=='terr' and out:
            P,o=strip(((F0,2.4,1.25),(F1,2.6,1.0)),3.4,1.05,.6,bars=(1,1) if not lod else (0,0))
            if s=='E':
                zz=g(*p0)+.06;c=bays(L,16,.6)
                o=free(o,(c[2]-1.6,c[3]+1.6,-9,F1+.6),(c[9]-1.6,c[9]+1.6,-9,F1))+[roll(c[2],2.9,zz,zz+3.3,leaf='#7b8082'),roll(c[3],2.9,zz,zz+3.3,leaf='#7b8082'),W(c[9],1.8,zz,zz+2.4,**dr)]
        o=fit(o,top,.42)
        def dress(f,L,o):
            a,e=f.ends;low=max(at(f.low,.02),at(f.low,L-.02))
            if lod:return
            if glass and L>3:                                  # floor edges of the glass wall
                for z0 in (F1,F2,F3):
                    if z0-.12>max(low,hi)+.05:belt(f,o,a+.004,e-.004,z0-.12,z0+.12,.1,CAN,'metal')
            if pav:
                for z0,z1,d in ((F2-.18,F2+.12,.34),(12.55,12.8,.34)):
                    if z0>low+.05:bx(f,a+.004,e-.004,0,d,z0,z1,RUST2,'metal','')
                z0=max(F2+.12,low+.1)
                if z0<12:                                      # upright steel fins stand in front of the two upper storeys
                    k_=max(2,round((e-a)/.62))
                    for i in range(k_+1):x=a+.08+(e-a-.16)*i/k_;bx(f,x-.035,x+.035,.12,.3,z0,12.55,shade(RUST,(1.,.9,1.08)[i%3]),'metal','bud')
            if lab or n=='terr' and out:
                for z0 in (F1,F2,F3):                          # dark concrete panels between the windows of one bay
                    if z0+.95<top-.5:
                        for x in P:
                            z1=z0-.74 if z0>F1 else z0-.7
                            if z1>max(low,gx(x-1.2),gx(x+1.2))+.15 and any(abs((d['x0']+d['x1'])/2-x)<.1 and abs(d['z0']-z0-1.0)<.1 for d in o) and not any(d['x0']<x+1 and d['x1']>x-1 and d['z0']<z0+.9 and d['z1']>z1+.05 for d in o):bx(f,x-1.1,x+1.1,0,.03,z1,z0+.86,GRA,'concrete')
                if top-.62>low:bx(f,a+.004,e-.004,0,.05,top-.42,top-.24,GRA,'metal','b')
            for d in o:
                if d.get('roll'):bx(f,d['x0']-.3,d['x1']+.3,0,1.2,d['z1']+.18,d['z1']+.34,GRA,'metal','b')
                elif d.get('door'):
                    if s=='W' or pav:bx(f,d['x0']-.7,d['x1']+.7,.0,1.7,d['z1']+.08,d['z1']+.24,GRA,'metal','b')
                    else:bx(f,d['x0']-.3,d['x1']+.3,0,1.1,d['z1']+.12,d['z1']+.24,GRA,'metal','b');lamp(f,d['x1']+.5,d['z0']+1.9)
        col,slot=(MUL,'metal') if glass else (RUST,'metal_panel') if pav else (BRK,'brick')
        return dict(color=col,slot=slot,ops=o,base=(hi+.2 if hi-lo<1 else lo+.4,'concrete',BASE) if out else None,extra=dress)
    B=stand(m,Z,lod,-8.0,look,cope=GRA,g=g)
    # one canopy over the commons and the opening between the two bars, with a deep edge to the west
    for u0,u1,v0,v1,sk in ((29.7,42.95,-99.4,38.2,''),(42.95,60.6,-34.95,-26.3,'l')):
        m.box(u0,u1,v0,v1,14.05,14.5,'metal',CAN,'d'+sk);m.poly([(u0,v1,14.05),(u1,v1,14.05),(u1,v0,14.05),(u0,v0,14.05)],'wood',WOOD)
    for i in range(14):                                        # skylights: glass to the north, solar panels to the south
        v=-95.6+i*9.55;a,e=33.3,40.9;y0,y1,z0,z1=v,v+6.6,14.5,16.4
        m.poly([(e,y1,z0),(a,y1,z0),(a,y1,z1),(e,y1,z1)],'glass','#8fa3a8');m.poly([(a,y0,z0),(e,y0,z0),(e,y1,z1),(a,y1,z1)],'metal',CAN)
        m.poly([(a,y1,z0),(a,y0,z0),(a,y1,z1)],'metal',CAN);m.poly([(e,y0,z0),(e,y1,z0),(e,y1,z1)],'metal',CAN)
        if not lod:
            s_=(z1-z0)/(y1-y0);h=lambda y:z0+s_*(y-y0)+.07
            for j in range(3):
                x0=a+.35+j*2.35;m.poly([(x0,y0+.6,h(y0+.6)),(x0+2.2,y0+.6,h(y0+.6)),(x0+2.2,y1-.5,h(y1-.5)),(x0,y1-.5,h(y1-.5))],'glass','#26364a')
    # plant storey on each bar
    for u0,u1,v0,v1 in ((45.6,59.2,-22.4,27.0),(45.8,60.2,-90.2,-39.0)):
        m.box(u0,u1,v0,v1,13.0,17.4,'metal_panel','#6f7678','d');m.box(u0+1.2,u1-1.2,v0+1.2,v1-1.2,17.3,17.46,'roof_membrane','#8b8c88','d')
        for i in range(4 if not lod else 0):
            v=v0+(v1-v0)*(i+.5)/4
            for d_ in (-1.3,1.3):m.tube(((u0+u1)/2+d_,v,17.4),((u0+u1)/2+d_,v,20.2),.42,n=10,slot='metal',color='#a9adac')
            for s_,u in ((-1,u0),(1,u1)):
                for j in range(5):m.box(*sorted((u,u+s_*.07)),v-3.2,v+3.2,14.4+j*.42,14.62+j*.42,'metal','#5b6163','r' if s_<0 else 'l')
    for u,v,w_,d,h in ((20,-82,3.2,2.2,1.2),(18,-20.5,3.0,2.2,1.2),(20,17,3.0,2.2,1.2)):
        if not lod:plant(m,u,v,12.75,w_,d,h)
draw.angle=A
build=turned(draw)

def main():
    """What lib/landmark.py does for a building with a record: build, check, save. Also compares with the neighbours' outlines."""
    import json
    from kit import G
    from mesh import Mesh,save,load
    import check
    B=json.load(open(G+'/records/buildings.json'));O=next(r for r in B if r['id']==AT)['origin'];out=[]
    for lod in (0,1):m=Mesh(NAME);build(dict(ring=RING),lod,m,[]);out.append(m)
    f=f'{G}/out/landmarks/{NAME}.npz';save(f,out,dict(name=NAME,kind='landmark',style=NAME,ground=0,id=NAME,origin=O,scheme=0,pieces=[],seat=None,ring=RING))
    _,bad,note,T=check.check(f);P=load(f)[1][0]['pos'];lo,hi=P.min(0),P.max(0)
    if T[0]>24000 or T[1]>2000:bad.append('too many triangles')
    print('FAIL' if bad else 'ok  ',NAME,'triangles',T,'size',*(f'{a:.1f}..{c:.1f}' for a,c in zip(lo,hi)),*['| '+s for s in bad],*['| note: '+s for s in note])
    own=Polygon(RING)
    for r in B:
        d=(r['origin'][0]-O[0],O[1]-r['origin'][1])
        if abs(d[0])>200 or abs(d[1])>200:continue
        q_=Polygon([(x+d[0],y+d[1]) for x,y in r['ring']]).buffer(0);a=q_.intersection(own).area
        if a>.5 or q_.distance(own)<12:print('  ',r['id'],f'overlap {a:.0f} of {q_.area:.0f} m2, distance {q_.distance(own):.1f} m',('REPLACED' if r['id'] in REPLACES else ''),('PROTECTED' if r.get('protected') else ''))
    return bool(bad)
if __name__=='__main__':sys.exit(main())
