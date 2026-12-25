"""The small brick Gothic Revival house on Amity Street, Amherst (toa-9415), about 1830.

READ (National Register form of the Prospect-Gaylord district and a public listing, text only): brick, modest in scale, Gothic Revival; the windows
 are crowned by pointed wooden fans with louvres; the middle part stands forward between two wings; a dormer and a shed-roofed bay were added in the
 1920s; bay windows, a two-level terrace and a conservatory.
MEASURED (2015 public laser scan): the long back part with its ridge at 9.1 m, steep to the east, shallow to the west over a lean-to; the cross
 ridge at 9.45 m; the lower front gable, 7.9 m; the wide shed dormer on its east side, 7.2 m; the glazed lean-to on the east, 3.7 to 4.8 m; the shallow bay
 on the west, 4.4 m; the porch at the south-east, 3.4 m; the chimney, 9.9 m; the terrace .8 m above the ground.
MEASURED (record): the outline, the terrace.
TREES: the west wing and half of the front gable stand under tall trees (10 to 20 m); the few laser points that came through the leaves show the
 roofs below them: a flat roof at 4.0 m on the wing, and the front gable as built here. lib/scan.py compares with the tree tops there.
INFERRED: walls .3 m inside the eaves; the east lean-to is the conservatory; the front door in the middle part.
INVENTED: brick colour, cream trim, the fan shape, window sizes, dark green doors, terrace rail and steps, cellar door, meters, vents, spouts, lamps.
SEAT: the model keeps the heights of the scan; the game ground is .42 m lower than that.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_4_common import *

NAME='cloud_downtown_4_brick_gothic';IDS=['toa-9415'];A=8.9;SEAT={'toa-9415':-.42}
WL='#a4624c';TR='#e6dfca';DK='#5e6a58';RF='#58534f';DR='#2f4438';BS='#8a8378';F=.85;U=3.95

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.42)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.2);L_=dict(H,thick=.14)
    so=Body((-2.75,4.4,-13.75,-.7),[(.575,0,8.5),(-.665,0,9.75)],**H);le=Body((-5.6,-2.4,-9.3,-4.05),[(.31,0,7.83)],**L_)
    cr=Body((-3.85,5.35,-3.3,2.0),[(0,1.0,10.15),(0,-.93,8.8)],**H);pa=Body((-3.55,5.0,1.0,12.1),[(.66,0,7.6),(-.64,0,8.24)],**H)
    sh=Body((1.0,4.95,1.7,5.75),[(-.06,0,7.43)],**L_);wg=Body((-8.5,-3.0,3.42,9.33),[(0,0,4.06)],**dict(H,slot='roof_membrane',color='#6e6c68',thick=.22))
    co=Body((4.6,7.62,.65,5.0),[(-.42,0,6.98)],**dict(L_,slot='glass',color='#5b7078'));wb=Body((-4.65,-3.3,-4.15,1.05),[(.12,0,4.92)],**L_);po=Body((2.3,4.45,-15.5,-13.3),[(0,.55,12.0),(0,0,3.75)],**L_)
    for q_ in (so,cr,pa,sh):q_.cheek=('brick',WL) if q_ is not sh else ('wall_shingle','#8c8a78')
    Z=tile(R,[('front',(-3.15,4.65,1.7,11.75),0,dict(bodies=[pa,sh,cr])),('cross',(-3.45,4.95,-2.9,1.7),0,dict(bodies=[cr,so,pa])),('back',(-2.4,4.05,-13.4,-2.9),0,dict(bodies=[so,cr])),
              ('lean',(-5.25,-2.4,-8.95,-4.3),0,dict(bodies=[le])),('wing',(-8.2,-3.15,3.75,9.0),0,dict(bodies=[wg])),('cons',(4.65,7.35,.9,4.75),0,dict(bodies=[co])),('wbay',(-4.35,-3.45,-3.9,.8),0,dict(bodies=[wb]))],
           ('porch',0,dict(open=True,bodies=[po])))
    one=lambda x,a,c,w=.92,br=(2,2),**k:W(x,w,a,c,bars=br,frame=TR,depth=.17,sill=False,head=None,**k)
    dr=lambda x,z0,w=1.0,h=2.15,leaf=DR,glass=True,**k:door(x,z0,w,h,leaf,TR,glass,**dict(dict(sill=False,head=None,depth=.17),**k))
    LO=(F+.6,F+2.2);UP=(U+.45,U+1.75)
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];ok=lambda t,q_=.75:q_<X(t)<L-q_
        lc=lambda t,a,c,w=.92,**k:[one(X(t),a,c,w,lan=1,**k)] if ok(t,w/2+.25) else []
        pl=lambda t,a,c,w=.92,**k:[one(X(t),a,c,w,**k)] if ok(t,w/2+.2) else []
        if n=='front':
            if s=='N':
                o=lc(-1.75,*LO)+lc(3.25,*LO)+lc(.75,U+.35,U+1.85,1.05)
                if ok(.75):o+=[dr(X(.75),F,1.1,2.2,lan=1)]+pl(-1.7,U+.1,U+.75,.7,br=(1,0))+pl(3.2,U+.1,U+.75,.7,br=(1,0))
            if s=='E':
                o=lc(7.2,*LO)+lc(10.0,*LO)+[w for t in (2.75,3.75,4.75) for w in pl(t,5.35,6.7,.78,br=(1,1),shed=1)]
            if s=='W':o=lc(10.3,*LO)
        elif n=='cross':
            if s=='E':o=pl(-.7,7.2,8.2,.7,br=(1,1))+(lc(-1.75,*UP)+lc(-1.75,*LO) if nn!='cons' else [])+(lc(.2,*UP) if nn!='cons' else [])
            if s=='W':o=pl(-.7,7.2,8.2,.7,br=(1,1))+(lc(-1.9,U+1.0,U+2.2,.85)+lc(.0,U+1.0,U+2.2,.85) if nn=='wbay' else [])
        elif n=='back':
            if s=='E':o=[w for t in (-12.0,-9.4,-6.8,-4.2) for w in lc(t,*UP)]+[w for t in (-12.0,-9.4,-6.8) for w in lc(t,*LO)]+pl(-4.2,F+.9,F+2.0,.8,br=(1,1))+[one(X(t),.4,.75,.75,(1,0),low=1) for t in (-10.7,-5.5) if ok(t)]
            if s=='S':o=lc(-.9,*UP)+lc(2.6,*UP)+lc(-.9,*LO)+pl(.85,7.1,8.1,.7,br=(1,1))+([dr(X(3.35),F)] if ok(3.35,.55) else [])
            if s=='W':o=lc(-11.3,*UP)+lc(-11.3,*LO)
        elif n=='lean':
            if s=='W':o=lc(-7.6,U+.2,U+1.25,.85)+lc(-5.6,U+.2,U+1.25,.85)+lc(-5.3,*LO)+([W(X(-7.5),1.7,F,F+2.15,door=True,frame=TR,leaf=TR,depth=.12,sill=False,head=None,nostep=True)] if ok(-7.5) else [])
            else:o=lc((-3.9),*LO,.85)
        elif n=='wbay':
            if s=='W':o=[one(X(t),F+.55,F+2.4,.72,(1,2),bay=1) for t in (-3.3,-2.45,-1.6,-.75,.1)]
            elif L>.6:o=[one(L/2,F+.55,F+2.4,.5,(0,2),bay=1)]
        elif n=='wing':
            if s=='N':o=lc(-6.9,*LO)+lc(-4.7,*LO)
            if s=='W':o=lc(5.1,*LO,.85)+lc(7.7,*LO,.85)
            if s=='S':o=lc(-7.0,*LO)+([dr(X(-5.0),F)] if ok(-5.0) else [])
        elif n=='cons':
            if s=='E':o=[one(X(t),F+.45,F+2.15,.84,(1,1),bay=1) for t in (1.42,2.36,3.3,4.24)]
            if s=='S':o=[dr(X(6.0),F,.95,2.1,leaf=TR)]+[one(X(6.9),F+.45,F+2.1,.6,(0,1),bay=1)]
            if s=='N':o=[one(X(t),F+.45,F+2.1,.84,(1,1),bay=1) for t in (5.5,6.6)]
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;a+=.012;c-=.012;fan=[w for w in o if w.get('lan')];lt=n in('cons','wbay')
            for w in fan:
                if at(f.top,(w['x0']+w['x1'])/2)-w['z1']>1.0:lancet(f,w,TR,DK,min(.95,(w['x1']-w['x0'])*.92))
                else:bx(f,w['x0']-.12,w['x1']+.12,0,.05,w['z1'],w['z1']+.16,TR,'wood','b')
                if not w.get('door'):bx(f,w['x0']-.1,w['x1']+.1,0,.07,w['z0']-.12,w['z0']-.004,'#b9b1a0','stone','b')
            for w in o:
                if not w.get('lan') and not w.get('bay') and not w.get('door') and not w.get('shed'):bx(f,w['x0']-.12,w['x1']+.12,0,.03,w['z1'],w['z1']+.14,'#b9b1a0','stone','b');bx(f,w['x0']-.1,w['x1']+.1,0,.06,w['z0']-.1,w['z0']-.004,'#b9b1a0','stone','b')
            sd=[w for w in o if w.get('shed')]
            if n=='front' and s=='E' and L>3:
                p=[w for w in sd]
                if p:skin(f,o,wallshape(f,z0=5.0,x0=max(a,X(1.75)+0 if X(5.7)>X(1.75) else 0),x1=X(5.68)),'#8c8a78','wall_shingle',.03,.09);crowned(f,sd,TR,'plain',.09,.05)
            if lt:crowned(f,[w for w in o if not w.get('door')],TR,'plain',.05,.03)
            gab=(n=='front' and s=='N')or(n=='cross' and s in 'EW' and len(f.top)>1)or(n=='back' and s=='S')
            if gab:
                pk=peak(f);verge(f,.34 if n!='front' else .33,TR,.0,.24,'scallop' if n=='front' else 'plain',.36,up=.0)
                if n=='front':finial(m,.72,12.1,7.95,.7,TR)
            elif n in('back','front','lean') and s in 'EW' and L>1.5:
                zz=min(at(f.top,a+.02),at(f.top,c-.02,False))
                if zz<7.0:bx(f,a,c,0,.06,zz-.42,zz-.16,TR,'wood','bu')
            if n=='front' and s=='N' and ok(.75):[lamp(f,X(.75)+t,F+1.75) for t in (-1.0,1.0)]
            if n=='back' and s=='E' and L>4:spout(f,L-.3,None,TR);meter(f,X(-8.1),n=1);hood(f,X(-5.4),F+1.7);gas(f,X(-3.4))
            if n=='back' and s=='W' and L>2:bulkhead(f,X(-10.0) if ok(-10.0,.9) else L/2)
            if n=='front' and s=='E' and ok(8.6):spout(f,.3 if X(12)<X(8) else L-.3,None,TR);condenser(f,X(8.6))
            if n=='back' and s=='S' and ok(3.35,.55):lamp(f,X(2.5),F+1.75)
            if n=='wing' and s=='S' and ok(-5.0):lamp(f,X(-5.0)+.8,F+1.75)
            if n=='wing':eaves(f,TR,.3,.06,'block',.55,.24)
            if n in('cons','wbay'):trimmed(f,L,o,TR,F-.05,True)
        wood_=n in('cons','wbay')
        return dict(color=TR if wood_ else WL,slot='paint' if wood_ else 'brick',ops=o,base=(F-.25,'stone',BS),extra=dress)
    B=stand(m,Z,lod,-.7,look,cope=TR,g=g);fz=F-.12;rl=None if lod else IRON
    # ---- front steps with two stone cheeks, the back porch, the terrace on two levels
    flight(m,(-.1,11.78),(1.6,11.78),F-.02,g(.7,13.0),color='#a29b8e',slot='stone',rail=rl)
    deckfloor(m,(2.55,4.25,-15.3,-13.42),fz,-.5,'#8b8578',BS);gallery(m,[(4.12,-13.45),(4.12,-15.17),(2.68,-15.17)],fz,3.3,lod,kind='square',r=.08,step=2.2,color=TR,rail='square',frieze=None,brk='curve',beam_=.24,h=.8,bs=.36,ends=(False,True))
    flight(m,(2.55,-13.6),(2.55,-15.0),fz,g(1.8,-14.4),color='#a29b8e',slot='stone',rail=rl)
    P1=[(-8.1,-8.8),(-5.27,-8.8),(-5.27,-4.45),(-4.4,-4.45),(-4.4,-2.35),(-8.1,-2.35)]
    deckfloor(m,(-6.6,-5.27,-8.8,-6.0),F-.02,-.2,'#9b8c74','#6d5f4c');deckfloor(m,[(-8.1,-8.8),(-6.6,-8.8),(-6.6,-5.99),(-5.27,-5.99),(-5.27,-4.45),(-4.4,-4.45),(-4.4,-2.35),(-8.1,-2.35)],F-.32,-.3,'#9b8c74','#6d5f4c')
    if not lod:
        for p,q_ in (((-8.0,-8.7),(-6.65,-8.7)),((-8.0,-8.7),(-8.0,-5.0)),((-8.0,-3.4),(-8.0,-2.45)),((-8.0,-2.45),(-4.5,-2.45))):railing_(m,p,q_,F-.32,.85,'#7d6d57','square')
        railing_(m,(-6.6,-8.7),(-5.35,-8.7),F-.02,.85,'#7d6d57','square');[post(m,*p,F-.32,F+.62,'square',.05,'#7d6d57',lod) for p in ((-8.0,-8.7),(-8.0,-5.0),(-8.0,-3.4),(-8.0,-2.45),(-4.5,-2.45))]
        vents(m,B,((2.4,-7.0),(-1.0,4.4)),.45)
        for v in (1.65,2.5,3.4,4.25):m.tube((4.98,v,4.94),(7.58,v,3.85),.03,n=4,slot='wood',color=TR)
    flight(m,(-8.1,-3.45),(-8.1,-4.95),F-.32,g(-9.0,-4.2),color='#9b8c74',slot='wood',rail=None)
    chim(m,1.95,1.45,7.0,9.95,.95,.7,lod,WL,'corbel')
draw.angle=A
build=turned(draw)
