# Residential electric meter on a wall: 0.3 m wide, 0.6 m tall meter can with a glass window, galvanized conduit rising to a weatherhead at 3 m. The wall is at y=0; z=0 is the ground.
NAME='electric_meter';SIZE=(.3,3.0);KIND='unit'
CAN='#8f989c';CON='#7b8387';DARK='#25303a'
def conduit(m,n):
    m.tube((0,-.06,1.97),(0,-.06,3.0),.0167,n=n,slot='metal',color=CON)
def lod0(m):
    m.box(-.15,.15,-.12,0,1.40,2.00,'metal',CAN,skip='b')                    # meter can
    m.box(-.105,.105,-.126,-.12,1.56,1.84,'glass',DARK,skip='b')            # window
    conduit(m,10)
    m.tube((0,-.06,2.9),(0,-.06,2.96),.0167,.0245,n=10,slot='metal',color=CON)  # weatherhead
    for z in(2.3,2.65):m.box(-.03,.03,-.1,0,z,z+.02,'metal',CON,skip='b')  # straps
def lod1(m):
    m.box(-.15,.15,-.12,0,1.40,2.00,'metal',CAN,skip='b')
    conduit(m,6)
