"""The white Italianate house on Lessey Street, Amherst (toa-9782); 1878 in a public listing, 1900 in the town's record.

READ (public listing, text only): Italianate, white, low hipped roof with rubber roofing and solar panels, foundation of stone and brick, screened front
 porch, covered side porch, a bay window. READ (record): Italianate, two storeys, one family, front to the south.
MEASURED (2015 public laser scan): low hipped roofs of 11 degrees (peak 9.5 m, eaves 8.3 m) with an arm to the east; a two-storey back wing, 7.5 m; the
 one-storey part behind it, 4.25 m; the front porch, 4.4 to 4.6 m; the side porch on the west, 4.1 to 4.4 m; two chimneys of 11.1 and 11.5 m.
MEASURED (record): the outline, the front stair, the deck on the west.
INFERRED: walls half a metre inside the eaves; two storeys of 3.4 m.
INVENTED: the place of the solar panels and of the bay window, dark green sash, paired brackets, window sizes and crowns, teal doors, posts, cellar door,
 meters, vents, spouts, lamps.
SEAT: the model keeps the heights of the scan; the game ground is .20 m lower than that.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_4_common import *

NAME='cloud_downtown_4_lessey';IDS=['toa-9782'];A=16.7;SEAT={'toa-9782':-.20}
WL='#eeeee8';TR='#fbfaf5';SA='#33493e';RF='#4b4d4e';DR='#20595c';BS='#9f978a';BRK='#9a5946';FL='#6f7b78';F=.95;U=4.55

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.20)
    H=dict(slot='roof_membrane',color=RF,trim=TR,thick=.22);L_=dict(H,thick=.15)
    ma=Body([(-5.65,-11.35),(5.65,-11.35),(5.65,6.42),(-3.9,6.42),(-3.9,4.35),(-5.65,4.35)],[(.194,0,9.44),(-.205,0,9.41),(0,.206,10.64),(0,-.199,9.6)],**H)
    ea=Body((1.0,7.5,-2.6,6.42),[(-.195,0,9.75),(0,.2,8.82),(0,-.199,9.6),(.194,0,9.44)],**H)
    wi=Body((-3.85,2.95,5.6,10.7),[(.185,0,7.56),(-.165,0,7.37),(0,-.205,9.05)],**H);lo=Body((-5.45,1.5,10.0,14.68),[(0,-.014,4.44)],**L_)
    sp=Body((-4.62,5.0,-13.05,-10.6),[(0,.102,5.73)],**L_);wp=Body((-5.6,-3.2,3.7,10.75),[(.18,0,5.08)],**L_);by=Body([(5.0,-8.5),(5.55,-8.0),(5.55,-5.8),(5.0,-5.3)],[(-.2,0,5.4)],**L_)
    for q_ in (ma,ea,wi,lo):q_.cheek=('clapboard',WL)
    Z=tile(R,[('main',[(-5.12,-10.88),(5.15,-10.88),(5.15,-2.02),(6.95,-2.02),(6.95,5.85),(-3.4,5.85),(-3.4,3.9),(-5.12,3.9)],0,dict(bodies=[ma,ea])),
              ('bay',[(5.15,-8.35),(5.48,-7.9),(5.48,-5.9),(5.15,-5.45)],0,dict(bodies=[by])),('wing',(-3.4,2.46,5.85,10.22),0,dict(bodies=[wi])),('low',(-5.1,1.12,10.22,14.28),0,dict(bodies=[lo]))],
           ('porch',0,dict(open=True,bodies=[sp,wp,ma,ea,wi,lo])))
    one=lambda x,a,c,w=.98,br=(1,1),**k:W(x,w,a,c,bars=br,frame=SA,depth=.13,sill=False,head=None,**k)
    dr=lambda x,z0,w=1.0,h=2.25,leaf=DR,glass=True,**k:door(x,z0,w,h,leaf,TR,glass,**dict(dict(sill=False,head=None,depth=.15),**k))
    LO=(F+.45,F+2.65);UP=(U+.6,U+2.5)
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];ok=lambda t,q_=.7:q_<X(t)<L-q_
        pl=lambda t,a,c,w=.98,**k:[one(X(t),a,c,w,**k)] if ok(t,w/2+.2) else []
        if n=='main':
            if s=='S':
                o=[w for t in (-3.5,3.5) for w in pl(t,*UP)]+[w for t in (-.44,.44) for w in pl(t,U+.6,U+2.6,.72,br=(0,1),rnd=1)]+[w for t in (-3.4,1.4,3.5) for w in pl(t,*LO)]+pl(6.05,*UP,.8)+pl(6.05,*LO,.8)
                if ok(-1.75):o+=[W(X(-1.75),1.5,F,F+2.7,door=True,frame=TR,leaf=DR,bars=(1,0),depth=.18,sill=False,head=None,main=1)]
            if s=='W':o=[w for t in (-9.2,-6.2,-3.2,-.4,2.4) for w in pl(t,*UP)]+[w for t in (-9.2,-6.2,-.4,2.4) for w in pl(t,*LO)]+pl(-3.2,F+1.1,F+2.4,.75)+([dr(X(4.9),F,.95,2.2)] if ok(4.9,.65) else [])+[one(X(t),.28,.68,.8,(1,0),low=1) for t in (-7.7,1.0) if ok(t)]
            if s=='E':o=[w for t in (-9.6,-4.0,0,3.9) for w in pl(t,*UP)]+[w for t in (-7.4,-6.4) for w in pl(t,U+.6,U+2.6,.72,br=(0,1),rnd=1)]+[w for t in (-9.7,-3.9,0,3.9) for w in pl(t,*LO)]
            if s=='N':o=pl(4.7,*UP)+pl(4.7,*LO)
        elif n=='bay':o=[one(L/2,F+.5,F+2.5,.75,(0,1),row=1)] if L<1 and False else [one(L/2+e,F+.5,F+2.5,.72,(0,1),row=1) for e in (-.46,.46)] if L>1.5 else []
        elif n=='wing':
            if s=='E':o=[w for t in (7.2,9.0) for w in pl(t,U+.1,U+1.6,.9)]+pl(9.0,*LO,.9)+([dr(X(7.2),F,.95,2.2)] if ok(7.2) else [])
            if s=='W':o=[w for t in (7.0,9.1) for w in pl(t,U+.35,U+1.6,.9)]+pl(9.1,*LO,.9)+pl(7.0,*LO,.9)
            if s=='N':o=[w for t in (-1.9,1.0) for w in pl(t,U+.3,U+1.6,.9)]
        elif n=='low':
            if s=='W':o=[w for t in (11.4,13.1) for w in pl(t,F+.7,F+2.3,.9)]
            if s=='N':o=[w for t in (-3.9,-.2) for w in pl(t,F+.7,F+2.3,.9)]+([dr(X(-2.1),F-.1,.95,2.2)] if ok(-2.1) else [])
            if s=='E':o=[w for t in (11.6,13.1) for w in pl(t,F+.7,F+2.3,.9)]
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;a+=.012;c-=.012;K=[w for w in o if not w.get('door')];big=n in('main','wing')
            crowned(f,[w for w in K if not(w.get('rnd') or w.get('low') or w.get('row'))],TR,'shelf' if n=='main' else 'cap',.11,.05,.15);crowned(f,[w for w in K if w.get('low') or w.get('row')],TR,'plain',.08,.03)
            for w in K:
                if w.get('rnd'):topped(f,w,'round',WL,'clapboard',TR,.075,.05)
            for w in o:
                if w.get('main'):
                    x0,x1=w['x0'],w['x1'];z1=F+2.2;bx(f,x0,x1,-.18,-.08,z1,z1+.08,TR,'wood','b');q(f,x0,x1,z1+.08,w['z1'],-.17,'#26313a','glass')
                    for i in (0,1):
                        a0=x0+.03+i*(x1-x0)/2;a1=a0+(x1-x0)/2-.06;bx(f,a0,a1,-.18,-.14,F+.02,z1,DR,'wood','b');q(f,a0+.13,a1-.13,F+.95,z1-.18,-.135,'#26313a','glass');bx(f,a0+.13,a1-.13,-.14,-.12,F+.18,F+.78,shade(DR,1.25),'wood','b')
                    crowned(f,[w],TR,'shelf',.14,.06,.16);lamp(f,x1+.45,F+1.9)
                elif w.get('door'):crowned(f,[w],TR,'cap',.11,.05,.13);lamp(f,w['x1']+.4,F+1.85)
            if n=='main' and at(f.low,L/2)<7 and L>.6:
                e0,e1=(a if a<.05 else a),(c);bx(f,e0,e1,0,.05,7.42,7.98,TR,'wood','bu');bx(f,e0,e1,0,.09,7.36,7.42,TR,'wood','b')
                i,j=a+.34,c-.34;k_=max(1,round((j-i)/1.75))
                for d_ in range(k_+1):
                    for t in (-.13,.13):scroll(f,i+(j-i)*d_/k_+t,7.98,.4,.5,TR,.1)
            if n=='wing' and s!='S':eaves(f,TR,.32,.05,'block',.55,.26,z=6.62)
            if n=='low':eaves(f,TR,.24,.04,z=4.02)
            trimmed(f,L,o,TR,F-.26,n!='bay')
            if n=='main' and s=='E' and ok(-2.9,.5):meter(f,X(-2.75),n=1);spout(f,L-.3,None,TR)
            if n=='main' and s=='W':spout(f,L-.3,None,TR);bulkhead(f,X(-1.8),1.4,1.5)
            if n=='main' and s=='E' and ok(5.2,.3):spout(f,L-.3,None,TR)
            if n=='wing' and s=='E':gas(f,X(8.1))
            if n=='low' and s=='E':condenser(f,X(12.4))
            if n=='low' and s=='W':spout(f,.3,None,TR)
        return dict(color=WL,slot='clapboard',ops=o,base=(F-.28,'stone' if n in('main','bay') else 'brick',BS if n in('main','bay') else BRK),extra=dress)
    B=stand(m,Z,lod,-1.0,look,cope=TR,g=g);fz=F-.09;ed=None if lod else TR;rl=None if lod else IRON
    # ---- the screened front porch and the open side porch
    deckfloor(m,[(-4.35,-10.9),(-4.35,-12.78),(4.78,-12.78),(4.78,-11.2),(4.78,-10.9)],fz,-.9,FL,BS,'stone',edge=ed)
    P=[(-4.22,-11.0),(-4.22,-12.65),(4.65,-12.65),(4.65,-11.0)];gallery(m,P,fz,4.3,lod,kind='square',r=.09,step=2.22,color=TR,gaps=((2.45,4.05),),rail='solid',rc=WL,frieze=None,brk=None,beam_=.34,h=.8)
    if not lod:
        for a,c in zip(P,P[1:]):
            def scr(f,L):
                for x0,x1 in ([(.06,L-.06)] if L<3 else [(.06,.85),(2.35,L-.06)]):
                    for s_ in (0,1):T=[(x0,-.012*(1-2*s_),fz+.84),(x1,-.012*(1-2*s_),fz+.84),(x1,-.012*(1-2*s_),3.97),(x0,-.012*(1-2*s_),3.97)];f.poly(T if s_==0 else T[::-1],'metal','#59605f')
                if L>3:
                    bx(f,.95,2.25,-.03,.03,3.1,3.97,SA,'wood','');x0,x1=1.13,2.07                      # screen door between two posts
                    for y0,y1,z0,z1 in ((x0,x0+.1,fz+.03,3.1),(x1-.1,x1,fz+.03,3.1),(x0+.1,x1-.1,fz+.03,fz+.3),(x0+.1,x1-.1,fz+1.0,fz+1.12)):bx(f,y0,y1,-.025 if y1-y0<.2 else -.02,.025 if y1-y0<.2 else .02,z0,z1,SA,'wood','')
                    bx(f,.85,x0,-.028,.028,fz,3.1,TR,'wood','');bx(f,x1,2.35,-.028,.028,fz,3.1,TR,'wood','')
            face(m,a,c,scr)
    flight(m,(-3.3,-12.78),(-1.75,-12.78),fz,g(-2.5,-13.7),color='#a39c91',slot='stone',rail=rl)
    deckfloor(m,(-5.35,-3.41,3.91,10.2),fz,-.4,FL,BRK,'brick',edge=ed)
    gallery(m,[(-5.2,10.1),(-5.2,4.05)],fz,4.08,lod,kind='chamfer',r=.08,step=2.0,color=TR,gaps=((.1,1.75),),rail='square',frieze=None,brk='curve',beam_=.26,h=.8,bs=.5)
    flight(m,(-5.36,10.0),(-5.36,8.6),fz,g(-6.2,9.3),color='#8f887b',slot='wood',rail=rl)
    chim(m,1.55,.1,8.8,11.1,.72,.72,lod,BRK,'corbel');chim(m,1.55,-5.4,8.7,11.5,.72,.72,lod,BRK,'corbel')
    if not lod:
        solar(m,lambda u,v:.194*u+9.44,-4.9,-1.6,-6.6,1.9,2,8);solar(m,lambda u,v:.206*v+10.64,-1.8,1.5,-10.6,-8.0,3,2)
        vents(m,B,((3.4,3.1),(-.8,8.1),(-.9,12.6)),.4)
draw.angle=A
build=turned(draw)
