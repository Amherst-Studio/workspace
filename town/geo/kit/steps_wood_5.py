# Wood porch steps, 5 risers of 0.18, 1.3 wide: cut stringers, riser boards, nosed plank treads.
# z=0 is the foot of the flight, it rises toward +Y; the top tread is 5*0.18 up and meets the porch at y=+D/2.
NAME='steps_wood_5';N=5
R,T,W,TH,NOSE=.18,.28,.65,.04,.03
D=N*T;SIZE=(2*W,N*R);KIND='stair'
TREAD='#8d877c';XS=W-.025                                   # XS: outer face of the stringers
def lod0(m):
    y=[-D/2+i*T for i in range(N+1)];yb=y[N]
    prof=[(y[0],0)]
    for i in range(N):z=(i+1)*R-TH;prof+=[(y[i],z),(y[i+1],z)]
    prof.append((yb,0))
    for s in(-1,1):                                          # the outer face of each sawtooth stringer
        P=[(s*XS,a,b) for a,b in prof];m.poly(P[::-1] if s>0 else P,'paint','trim')
    for i in range(N):
        z0,z1=i*R,(i+1)*R;e=XS-.045
        m.poly([(-e,y[i],z0),(e,y[i],z0),(e,y[i],z1-TH),(-e,y[i],z1-TH)],'paint','trim')          # riser board
        for s in(-1,1):                                                                             # stringer edge
            a,b=sorted((s*e,s*XS));m.poly([(a,y[i]-.008,z0),(b,y[i]-.008,z0),(b,y[i]-.008,z1-TH),(a,y[i]-.008,z1-TH)],'paint','trim')
        m.box(-W,W,y[i]-NOSE,y[i+1]-(NOSE if i<N-1 else 0),z1-TH,z1,'wood',TREAD,skip='' if i==N-1 else 'b')
        if i<N-1:m.box(-W,W,y[i+1]-NOSE,y[i+1],z1-TH,z1,'wood',TREAD,skip='fbd')
    m.poly([(XS,yb,0),(-XS,yb,0),(-XS,yb,N*R-TH),(XS,yb,N*R-TH)],'paint','trim')                  # back board
def lod1(m):
    y=[-D/2+i*T for i in range(N+1)];yb=y[N]
    for i in range(N):
        z0,z1=i*R,(i+1)*R
        m.poly([(-W,y[i],z0),(W,y[i],z0),(W,y[i],z1-TH),(-W,y[i],z1-TH)],'paint','trim')
        m.poly([(-W,y[i],z1-TH),(W,y[i],z1-TH),(W,y[i],z1),(-W,y[i],z1)],'wood',TREAD)     # nosing edge keeps the dark lines
        m.poly([(-W,y[i],z1),(W,y[i],z1),(W,y[i+1],z1),(-W,y[i+1],z1)],'wood',TREAD)
    P=[(y[0],0),(yb,0),(yb,N*R),(y[N-1],N*R),(y[0],R)]
    m.poly([(W,a,b) for a,b in P],'paint','trim');m.poly([(-W,a,b) for a,b in P[::-1]],'paint','trim')
