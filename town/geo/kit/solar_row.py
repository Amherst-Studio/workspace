# Four black panels side by side on two rails. Built FLAT: z=0 is the roof plane, the engine tilts it to the roof pitch.
NAME='solar_row';SIZE=(4.18,1.7);KIND='roof'
FRAME='#2b2e33';CELL='#0d1422';LINE='#2a3346';RAIL='#7d8287'
W,D,G=1.03,1.70,.02
def xs():return[(-2*W-1.5*G+i*(W+G),-2*W-1.5*G+i*(W+G)+W) for i in range(4)]
def lod0(m):
    for x0,x1 in xs():
        y0,y1=-D/2,D/2;z=.12
        m.box(x0,x1,y0,y1,.075,z,'metal',FRAME,skip='u')
        O=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];e=.03;I=[(x0+e,y0+e),(x1-e,y0+e),(x1-e,y1-e),(x0+e,y1-e)]
        for k in range(4):
            j=(k+1)%4;m.poly([(*O[k],z),(*O[j],z),(*I[j],z),(*I[k],z)],'metal',FRAME)
        m.poly([(*p,z) for p in I],'glass',CELL)
        for k in(1,2):
            x=x0+(x1-x0)*k/3;m.poly([(x-.004,y0+e,z+.005),(x+.004,y0+e,z+.005),(x+.004,y1-e,z+.005),(x-.004,y1-e,z+.005)],'paint',LINE)
    for y in(-.5,.5):m.box(-2.11,2.11,y-.025,y+.025,.03,.075,'metal',RAIL,skip='d')
    for x in(-1.95,-.65,.65,1.95):
        for y in(-.5,.5):m.box(x-.03,x+.03,y-.02,y+.02,-.03,.03,'metal',RAIL,skip='du')
def lod1(m):
    for x0,x1 in xs():
        m.poly([(x0,-D/2,.12),(x1,-D/2,.12),(x1,D/2,.12),(x0,D/2,.12)],'glass',CELL)
    m.box(-2.09,2.09,-D/2,D/2,-.03,.11,'metal',FRAME,skip='du')
