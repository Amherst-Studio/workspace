# Residence hall window: a pair of horizontal sliders over a dark infill panel, one metal frame around both.
NAME='dorm_window';SIZE=(1.8,1.5);KIND='window'
W,H=SIZE;PZ=.45;G='#26313a';D='#33373b';S='#c4bfb3'
def q(m,x0,x1,y,z0,z1,slot,col):m.poly([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],slot,col)
def sash(m,x0,x1,y):
    s=.045;z0,z1=PZ+.03,H
    for a,b in((x0,x0+s),(x1-s,x1)):m.box(a,b,y-.012,y+.006,z0,z1,'metal','sash',skip='bdu')
    for a,b in((z0,z0+s*1.2),(z1-s,z1)):m.box(x0+s,x1-s,y-.012,y+.006,a,b,'metal','sash',skip='blr')
    q(m,x0+s,x1-s,y,z0+s,z1-s,'glass',G)
def lod0(m):
    w=W/2;f=.05
    for t in(-1,1):m.box(t*w,t*(w+f),-.075,0,0,H,'metal','sash',skip='bdu')
    m.box(-w-f,w+f,-.075,0,H,H+f,'metal','sash',skip='b')
    sash(m,-w,.025,-.042);sash(m,-.025,w,-.02)
    q(m,-w,w,-.022,0,PZ,'metal_panel',D)
    for t in(-1,1):m.box(t*.04,t*(w-.05),-.034,-.022,.06,PZ-.06,'metal_panel',D,skip='b')
    m.box(-w,w,-.07,0,PZ-.01,PZ+.03,'metal','sash',skip='blr')                    # track between panel and glass
    m.extrude([(0,-.11),(-.11,-.11),(-.13,-.085),(-.13,-.04),(0,0)],-w-f-.04,w+f+.04,'concrete',S)
def lod1(m):
    w=W/2;f=.05
    q(m,-w,w,-.03,PZ,H,'glass',G);q(m,-w,w,-.035,0,PZ,'metal_panel',D)
    for t in(-1,1):a,b=sorted((t*w,t*(w+f)));q(m,a,b,-.07,0,H,'metal','sash')
    q(m,-w-f,w+f,-.07,H,H+f,'metal','sash');q(m,-.03,.03,-.05,PZ,H,'metal','sash')
    m.box(-w-f-.04,w+f+.04,-.12,0,-.11,0,'concrete',S,skip='blr')
