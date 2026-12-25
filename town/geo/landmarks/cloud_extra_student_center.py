"""Student Center and Dining Commons of Amherst College, opened 2026 in place of the Merrill Science Center (toa-16988). It is newer
than the 2015 scan and has no record, so nothing here was measured on the building itself. Place the model at the origin of toa-16988;
its axes are the same (x east, y north). SEAT 2.5 m, as for toa-16988: all heights below fit the ground table of that record.

READ (architecture press, text only): Herzog & de Meuron, about 11,000 m2 on four storeys; the concrete frame of the two lower storeys of
 the old laboratory was kept and holds the dining commons; two new timber storeys on top step back into smaller volumes like pavilions, with
 terraces between them; deep roof overhangs shade the terraces; near-black stained cedar below, oiled red cedar above; the main entrance
 is on the third storey, level with the upper quad, and a second one is at ground level by the lower green; a round cut and a glazed
 winter garden bring daylight into the middle; large windows; solar panels on the roofs.
OUTLINE: src/map.json, building "Student Center and Dining Commons" (OpenStreetMap way 1416542687).
INFERRED: the terrace level at 2.9 m, level with the quad; storeys of 3.05 m below it, fitted between the quad and the lower green of the
 game's ground (the real ones are probably higher); eaves at 6.9 and 10.6 m; which part of the outline carries which pavilion.
INVENTED: the size and place of every pavilion, roof slopes, window rhythm, doors, steps, posts, railings, benches, panels, exact colours.

Record whose building it replaced: toa-16988. ./run.sh py landmarks/cloud_extra_student_center.py builds, checks and saves the model.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_college_2_common import *

NAME='cloud_extra_student_center';IDS=[];AT='toa-16988';A=.7;UP=2.5
REPLACES=['toa-16988']
RING=[(-13.0,48.4),(6.0,48.7),(6.0,44.7),(31.0,45.0),(31.1,31.8),(39.5,31.9),(39.7,22.3),(44.4,22.4),(44.9,-17.6),(38.0,-17.7),(38.0,-19.3),(44.4,-19.2),(44.5,-27.2),
 (-18.1,-27.9),(-18.1,-29.6),(-22.9,-29.7),(-22.9,-31.9),(-28.8,-32.0),(-28.8,-33.4),(-59.8,-33.8),(-59.9,-29.4),(-63.6,-29.4),(-63.7,-19.8),(-59.7,-19.7),(-59.8,-10.8),
 (-26.5,-10.4),(-26.8,9.5),(-31.4,9.4),(-31.7,28.0),(-19.4,28.2),(-19.5,35.2),(-12.8,35.3)][::-1]
# ground of the game along RING, from the table of toa-16988 (scan/ground-amherst-college.txt)
G0={0:[1.35,2.0],1:[2.0,1.89],2:[1.89,1.79,2.5],3:[2.5,2.31,2.28,2.51],4:[2.51,1.78],5:[1.78,2.39,2.63,.23],6:[.23,1.1,.6,1.03,.91,.75],7:[.75,-1.9],8:[-1.9,-1.81],
 9:[-1.81,-2.13],10:[-2.13,-2.13],11:[-2.13,-2.27],12:[-2.27,-2.32,-2.9,-3.05,-3.15],13:[-3.15,-3.15],14:[-3.15,-3.22],15:[-3.22,-3.41],16:[-3.41,-3.46],17:[-3.46,-3.85],
 18:[-3.85,-4.1,-3.59,-3.18,-3.13,-3.13,-3.12,-2.77,-2.62,-2.96],19:[-2.96,-2.62],20:[-2.62,-2.56],21:[-2.56,-2.56],22:[-2.56,-2.83],23:[-2.83,-3.02,-3.04,-2.85,-2.72,-2.72,-2.52],
 24:[-2.52,-2.21],25:[-2.21,-1.83],26:[-1.83,-.63],27:[-.63,-.21,.11],28:[.11,.4,.77,1.33,1.51],29:[1.51,2.08],30:[2.08,2.53,3.77,4.85],31:[4.85,1.99,1.35]}
BLK='#41383d';BLK2='#342d31';CED='#b0805a';CED2='#9a6d4b';FRM='#3b3634';CON='#a7a49d';RF='#6d6b67';DEK='#a9998a';LEAF='#3a3432';SOF='#c09570'
F1,F2,F3,E3,F4,E4=-3.2,-.15,2.9,6.9,7.35,10.6
OV=1.9

def draw(m,b,lod,pieces):
    R=square(uv(RING,A));g=slope(R,G0)
    def hip(u0,u1,v0,v1,e,over=OV,rise=.2,sides='WESN'):return hipped(u0,u1,v0,v1,e,rise,over=over,sides=sides,slot='roof_seam',color=RF,trim=CED2,thick=.42)
    P=dict(north=(-12.45,6.6,31.4,48.7,E3),north2=(6.6,31.5,31.4,44.7,E3-.25),west=(-31.5,-14,9.8,28.4,E3+.1),east=(23,41,-13,17,E3),south=(-17,14,-24.3,-10.6,E3-.1),wing=(-57,-31.5,-30,-13.6,E3))
    T=dict(northT=(-9.4,3.6,34.4,45.6,E4),eastT=(26.6,37.8,-9.2,13.2,E4+.1),wingT=(-53,-35.6,-26.6,-17,E4-.1))
    B0={k:hip(*q) for k,q in (*P.items(),*T.items())}
    drum=[(4+6.4*math.cos(math.radians(a)),17.6+6.4*math.sin(math.radians(a))) for a in range(0,360,20 if not lod else 45)]
    flat_=lambda par,**k:dict(par=par,copeslot='metal',**k)
    Z=tile(R,[(k,q[:4],0,dict(bodies=[B0[k],B0[k[:-1]]])) for k,q in T.items()]+[('drum',drum,9.0,flat_(.3))]
      +[(k,(q[0],q[1]+(.6 if k=='north2' else 0),q[2],q[3]),0,dict(bodies=[B0[k]])) for k,q in P.items()]+[('hub',(-14,23,4,31.4),7.25,flat_(.3))],('base',F3,flat_(.2,decks=('wood',DEK),inner=BLK)))
    w=dict(frame=FRM,depth=.16,sill=False);dr=dict(door=True,frame=FRM,leaf=LEAF,depth=.18,glass=GLASS2)
    step=4 if lod else 1
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];out=nb is None;gx=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L);hi=max(gx(L*i/8) for i in range(9)) if out else F3
        def glaz(z0,z1,bay,gap,margin,**k):
            if L<margin*2+1.2:return []
            N=max(1,round((L-2*margin)/bay/step));return [W(x,(L-2*margin)/N-gap,z0,z1,**dict(w,**k)) for x in bays(L,N,margin)]
        def door(x,w_,z0,h=2.4):return [q_ for q_ in free(o,(x-w_/2-.25,x+w_/2+.25,z0-1,z0+h+.1))]+[W(x,w_,z0,z0+h,**dr)]
        b_=(1,0) if not lod else (0,0)
        if out:                                                                 # the two lower storeys; the ground hides a part of them
            for z0,z1 in ((F1+.75,F2-.45),(F2+.55,F3-.45)):
                q_=glaz(z0,z1,3.7,.95,.5,bars=b_,glass=GLASS)
                for d in q_:
                    e=max(gx(d['x0']),gx(d['x1']))+.25
                    if d['z0']<e<d['z1']-.9:d=dict(d,z0=round(e,2))
                    if d['z0']>=e-.01:o.append(d)
        two=n in T;up=n in P or n=='hub'
        for d in glaz(F3+.3,(E3-.75) if n!='hub' else 6.6,3.0,.55,.5,bars=(1,1) if not lod else (0,0),glass=GLASS2) if up else ():
            e=max(gx(d['x0']),gx(d['x1']))+.25 if out else 0
            o.append(d if d['z0']>=e else dict(d,z0=round(e,2),bars=(1,0) if not lod else (0,0)))
        if two:o+=glaz(F4+.55 if n!='northT' else F4+.75,E4-.65,2.9,.6,.45,bars=b_,glass=GLASS2)
        if n=='drum':o=[W(L/2,L-.14,7.62,8.95,**w)] if not lod else [W(L/2,L-.3,7.62,8.95,**w)]
        if n=='west' and s=='W':c=L/2;t=max(F3,round(hi+.06,2));o=door(c-1.1,2.0,F3+.04);o=o+[W(c+1.1,2.0,F3+.04,F3+2.44,**dr)] if not lod else o;o=[d for d in o if d.get('door') or not(c-2.3<(d['x0']+d['x1'])/2<c+2.3 and d['z0']>F3-.2)]
        elif n in('east','south','wing') and L>12 or n=='hub' and L>6:x=bays(L,max(1,round((L-1)/3.0/step)),.5)[0];o=[d for d in o if not(d['x0']<x<d['x1'] and d['z0']>F3)]+[W(x,1.9,F3+.05,F3+2.5,**dr)]
        elif n=='base' and out and (s=='E' and L>30 or s=='S' and L>50):         # entrances from the lower green
            for x in ((L*.42,) if s=='E' else (L*.3,L*.72)):t=round(max(gx(x-1.6),gx(x+1.6))+.1,2);o=free(o,(x-2.3,x+2.3,-9,F2+.05))+[W(x-1.0,1.9,t,t+2.45,**dr),W(x+1.0,1.9,t,t+2.45,**dr)]
        elif n=='base' and out and s=='N' and L>30:x=L*.5;t=round(max(gx(x-1),gx(x+1))+.1,2);o=free(o,(x-1.3,x+1.3,-9,F3))+[W(x,1.6,t,t+2.2,**dict(dr,solid=True))]
        top=[(0,99)]
        def dress(f,L,o):
            a,e=f.ends
            if lod:return
            low=lambda x:max(at(f.low,x),gx(x) if out else -9)
            if out and L>1:                                                     # edge of the concrete floors, thin boards on the black wall
                for z0 in (F2,F3 if n!='base' else 99):
                    if z0<9 and z0-.2>hi+.05:belt(f,o,a+.004,e-.004,z0-.2,z0+.06,.09,CON,'concrete')
                k_=max(2,round((e-a)/.92))
                for i in range(k_+1):
                    x=a+.05+(e-a-.1)*i/k_;t0,t1=low(x)-.15,min(F3-.24,at(f.top,x)-.3);S_=[(t0,F2-.21),(F2+.07,t1)]
                    for q_ in o:
                        if q_['x0']-.06<x<q_['x1']+.06:S_=[t for p,r in S_ for t in ((p,min(r,q_['z0']-.1)),(max(p,q_['z1']+.06),r))]
                    for p,r in S_:
                        if r-p>.3:bx(f,x-.03,x+.03,0,.05,p,r,BLK2,'wood','bud')
            if up and L>2 or two:                                              # upright cedar fins between the panes, a beam under the eave
                Q=sorted((d['x0'],d['x1']) for d in o if d['z0']>F3 and not d.get('door'));X=[(p[1]+q_[0])/2 for p,q_ in zip(Q,Q[1:]) if 0<q_[0]-p[1]<1.2]
                z0,z1=(F4+.35,E4-.55) if two else (F3+.02,(E3-.62) if n!='hub' else 6.75)
                for x in X:
                    if out and gx(x)>z0:continue
                    bx(f,x-.09,x+.09,0,.24,z0,z1,CED2,'wood','bud')
            if n=='base' and out and L>1.2 or n=='base' and out:                # railing of the terrace
                zt=F3+.2
                if hi<zt-.4 and e-a>.5:
                    k_=max(1,round((e-a)/2.4))
                    for i in range(k_+1):x=a+.06+(e-a-.12)*i/k_;bx(f,x-.03,x+.03,-.14,-.08,zt,zt+.92,FRM,'metal','ud')
                    bx(f,a+.03,e-.03,-.15,-.07,zt+.92,zt+.98,FRM,'metal','')
                    bx(f,a+.17,e-.17,-.118,-.102,zt+.08,zt+.86,'#9fb0b2','glass','')
            for d in o:
                if d.get('door') and out and n=='base':bx(f,d['x0']-.4,d['x1']+.4,.0,1.5,d['z1']+.1,d['z1']+.26,BLK2,'wood','b') if L<30 or s=='N' else None
            if n=='base' and out and (s=='E' and L>30 or s=='S' and L>50):
                for x in ((L*.42,) if s=='E' else (L*.3,L*.72)):t=max(gx(x-1.6),gx(x+1.6))+2.6;bx(f,x-2.7,x+2.7,.0,2.0,t,t+.2,CED2,'wood','b')
            if n=='west' and s=='W':lamp(f,L/2-2.5,F3+1.9);lamp(f,L/2+2.5,F3+1.9)
        if n=='drum':return dict(color=FRM,slot='metal',ops=o)
        if n=='base':return dict(color=BLK,slot='board_batten',ops=o,base=None,extra=dress)
        return dict(color=CED,slot='board_batten',ops=o,base=(F3-.02,'board_batten',BLK) if out else None,extra=dress)
    B=stand(m,Z,lod,-6.6,look,cope=FRM,g=g)
    # round glass roof of the winter garden
    C=(4,17.6);n_=18 if not lod else 8;pt=lambda r,z,i:(C[0]+r*math.cos(2*math.pi*i/n_),C[1]+r*math.sin(2*math.pi*i/n_),z)
    for i in range(n_):m.poly([pt(6.2,9.32,i),pt(6.2,9.32,i+1),pt(0,10.7,0)],'glass','#8fa6a9')
    # solar panels lie on the roofs that slope to the south and west
    for k,sd,rows_ in (('eastT','W',2),('eastT','E',2),('wingT','S',1),('wingT','N',1),('northT','E',1),('north2','S',1),('south','S',1),('wing','S',1)) if not lod else ():
        q_=(T.get(k) or P.get(k));u0,u1,v0,v1=q_[:4];body=B0[k];d=1.45
        for r in range(rows_):
            if sd in'EW':
                s_=1 if sd=='W' else -1;a=(u0 if sd=='W' else u1)+s_*(-.9+r*2.2);n1=int((v1-v0-6)/1.75)
                for j in range(n1):y=v0+3+j*1.75;q=[(min(a,a+s_*2),y),(max(a,a+s_*2),y),(max(a,a+s_*2),y+1.65),(min(a,a+s_*2),y+1.65)];m.poly([(*p,body.z(*p)+.08) for p in q],'glass','#27324a')
            else:
                s_=1 if sd=='S' else -1;a=(v0 if sd=='S' else v1)+s_*(-1.45+r*2.2);n1=int((u1-u0-3)/1.75)
                for j in range(n1):x=u0+1.5+j*1.75;q=[(x,min(a,a+s_*d)),(x+1.65,min(a,a+s_*d)),(x+1.65,max(a,a+s_*d)),(x,max(a,a+s_*d))];m.poly([(*p,body.z(*p)+.08) for p in q],'glass','#27324a')
    # posts under the eaves on the terraces
    area=Polygon(R).buffer(-.45);solid=shp.union_all([z['poly'] for z in Z if z['name']!='base']).buffer(.5)
    for k,q_ in P.items():
        u0,u1,v0,v1,e=q_;t=OV-.35;z1=B0[k].z(u0-t,(v0+v1)/2)-.38
        L_=[(u,v) for v in (v0-t,v1+t) for u in every(u0-t,u1+t,4.4)]+[(u,v) for u in (u0-t,u1+t) for v in every(v0-t,v1+t,4.4)[1:-1]]
        for u,v in L_:
            if area.contains(Point(u,v)) and not solid.contains(Point(u,v)):m.box(u-.09,u+.09,v-.09,v+.09,F3,z1,'wood',CED2,'ud') if not lod else None
    if lod:return
    for u,v,a,c in ((17,-15,.35,2),(17,-20,.35,2),(-24,-20,2,.35),(-24,-4,2,.35),(-18,2,2,.35),(42.9,14.6,.3,1.1),(-21,6,2,.35),(32,24,2,.35),(36,24,.35,1.6)):
        m.box(u-a,u+a,v-c,v+c,F3+.38,F3+.48,'wood',CED2,'');m.box(u-a*.8,u+a*.8,v-c*.8,v+c*.8,F3,F3+.38,'concrete',CON,'ud')
    for u,v,a,c in ((18.6,-6,.7,2.4),(-22,-15,.7,2.2),(-20,-1,2.4,.7),(28,25.5,2.4,.7),(36.8,27,.8,2.4)):
        m.box(u-a,u+a,v-c,v+c,F3,F3+.55,'concrete',CON,'d');m.box(u-a+.12,u+a-.12,v-c+.12,v+c-.12,F3+.5,F3+.85,'wood','#61743f','d')
def every(a,b,s):n=max(1,round((b-a)/s));return [a+(b-a)*i/n for i in range(n+1)]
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
    f=f'{G}/out/landmarks/{NAME}.npz';save(f,out,dict(name=NAME,kind='landmark',style=NAME,ground=F1,id=NAME,origin=O,scheme=0,pieces=[],seat=round(UP+.23,2),ring=RING))
    _,bad,note,T=check.check(f);P=load(f)[1][0]['pos'];lo,hi=P.min(0),P.max(0)
    if T[0]>24000 or T[1]>2000:bad.append('too many triangles')
    print('FAIL' if bad else 'ok  ',NAME,'triangles',T,'size',*(f'{a:.1f}..{c:.1f}' for a,c in zip(lo,hi)),*['| '+s for s in bad],*['| note: '+s for s in note])
    own=Polygon(RING);print('area',round(own.area,1))
    for r in B:
        d=(r['origin'][0]-O[0],O[1]-r['origin'][1])
        if abs(d[0])>200 or abs(d[1])>200:continue
        q_=Polygon([(x+d[0],y+d[1]) for x,y in r['ring']]).buffer(0);a=q_.intersection(own).area
        if a>.5 or q_.distance(own)<12:print('  ',r['id'],f'overlap {a:.0f} of {q_.area:.0f} m2, distance {q_.distance(own):.1f} m',('REPLACED' if r['id'] in REPLACES else ''),('PROTECTED' if r.get('protected') else ''))
    return bool(bad)
if __name__=='__main__':sys.exit(main())
