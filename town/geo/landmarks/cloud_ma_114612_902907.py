"""Stadium's tall eastern range against the trees."""
import math
from mesh import Mesh
import numpy as np

NAME = 'cloud_ma_114612_902907'
IDS = ['ma-114612_902907']


def build(b, lod, m, pieces):
    R = np.asarray(b['ring'])
    stone = '#c2c1ab'
    dark = '#514841'
    paints = dict(r='#b12e48', b='#3877a0', o='#e96a21', c='#966c52',
                  d='#674637', t='#a58b77')
    # North to south on west. A deep blind section beside the meter end.
    courses = [
        (10.6, 'rrrrrrrbbbboococo', 1.84),
        (.12, 'cccccc', .12),
        (3.25, 'tttttttttttttttttt', 3.25),
        (.09, 'ccdccc', .09)]
    terrain = [[0,0,1,2,2,3,3,3,3,3,3,2,0,-3,-6,-9,-13],
               [-13,-12,-13,-12],[-12,-9,-6,-5,-4,-4,-4,-4,-4,-4,-3,-3,-3,-3,-2,-1,0],
               [0,0,1,0]]
    for i,(lead,order,tail) in enumerate(courses):
        w = Mesh()
        dx,dy = R[(i+1)%4]-R[i]
        L = math.hypot(dx,dy)
        def panel(a,b):
            if b<=a:
                return
            w.box(a,b,0,.14,-.21,2.96,'metal_panel',stone,skip='lrdu')
            if not lod:
                for s in np.arange(a+.09,b-.04,.3):
                    w.box(s,s+.035,-.03,.012,-.04,2.92,'metal','#bcaf9c')
        panel(0,lead)
        panel(L-tail,L)
        pitch = (L-lead-tail)/sum(1 if k in 'ocd' else 2 for k in order)
        x = lead
        for k in order:
            span = pitch*(1 if k in 'ocd' else 2)
            left,right = x+.154,x+span-.154
            z = .042+.01*np.interp((x+span/2)/L,np.linspace(0,1,len(terrain[i])),terrain[i])
            x += span
            h = 2.42 if span>2 else 2.34
            # One continuous tread under both jambs and the recessed leaf.
            # Keep both returns so a step to a lower bay exposes concrete.
            w.box(left-.154,right+.154,-.105,.18,z-.3,z,'concrete','#968777',skip='d')
            w.box(left-.154,left,0,.14,z,2.96,'metal_panel',stone,skip='ldu')
            w.box(right,right+.154,0,.14,z,2.96,'metal_panel',stone,skip='rdu')
            w.poly([(left,.077,z),(right,.077,z),(right,.077,h),(left,.077,h)],'metal',paints[k])
            w.box(left,right,0,.14,h,2.96,'metal_panel',stone,skip='lru')
            if lod:
                continue
            for u in (left,right):
                w.box(u-.028,u+.028,-.026,.085,z-.01,h+.052,'metal',dark)
            w.box(left,right,-.044,.092,h-.038,h+.01,'metal','#686059')
            for t in np.arange(z+.069,h-.05,.077):
                w.poly([(left,.064,t),(right,.064,t),(right,.077,t+.014),(left,.077,t+.019)],'metal',paints[k])
            w.box(right-.185,right+.05,-.049,.079,z+.66,z+.742,'metal','#c1bbb1')
            w.box(right-.093,right-.043,-.07,-.041,z+.61,z+.688,'metal','#443e39')
            mid = (left+right)/2
            w.box(mid-.046,mid+.046,-.026,.01,h+.09,h+.155,'paint','#d8d4c5')
        w.box(-.07,L+.07,-.11,.08,2.944,3.012 if i==2 else 3.065,'metal','#70665f')
        if i%2:
            for a in (-.18,L+.18):
                w.tube((a,-.19,-.3),(a,-.19,1.4),.074,n=6,color='#e13c22')
        if i==3 and not lod:
            # Meter can and bent conduit between the last pair.
            u = lead+5*pitch
            w.box(u-.145,u+.145,-.156,.026,.93,1.36,'metal','#726f68')
            w.tube((u,-.14,1.18),(u,-.235,1.18),.095,slot='metal',color='#bbbcb6')
            w.tube((u,-.12,-.09),(u,-.12,.98),.029,color=dark)
            w.tube((u-.1,-.14,.71),(u+.1,-.14,1.1),.026,color=dark)
            for t in (lead+3*pitch,lead+4*pitch):
                w.box(t-.12,t+.12,-.023,.015,.96,1.48,'paint','#dedbd1')
        m.add(w,(*R[i],0),math.atan2(dy,dx))
    deck = Mesh()
    for x0,x1,z0,z1 in [(-5,-.83,3.065,3.15),(-.83,5,3.15,3.015)]:
        deck.poly([(x0,-30.94,z0),(x1,-30.94,z1),(x1,30.94,z1),(x0,30.94,z0)],'roof_seam','#dad8d2')
        # Fold both end trims and the outside eave down past the fascia top.
        base = 2.987
        x,z = (x0,z0) if x0 < -1 else (x1,z1)
        edge = [(x,-30.94,base),(x,30.94,base),(x,30.94,z),(x,-30.94,z)]
        deck.poly(edge if x>0 else edge[::-1],'metal','#70665f')
        deck.poly([(x0,-30.94,base),(x0,30.94,base),(x1,30.94,base),
                   (x1,-30.94,base)],'metal',dark)
        for y in (-30.94,30.94):
            end = [(x0,y,base),(x1,y,base),(x1,y,z1),(x0,y,z0)]
            deck.poly(end if y<0 else end[::-1],'metal',stone)
            deck.tube((x0,y,z0-.041),(x1,y,z1-.041),.063,n=4,color=dark)
        if not lod:
            for y in np.arange(-30.4,30.85,.76):
                deck.tube((x0,y,z0),(x1,y,z1),.025,n=4,slot='metal',color='#99938b')
    for y in (-25,-8.7,7.4,23.5):
        deck.lathe([(.28,3.06),(.24,3.15),(.115,3.18),(.115,3.28),(.22,3.29),(.17,3.38),(.002,3.4)],8,(1.27,y),'metal','#787771')
    m.add(deck,yaw=-.0963)
