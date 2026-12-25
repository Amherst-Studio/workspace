# Wall-mounted mailbox, 0.3 m wide and 0.2 m tall, standing 0.1 m off the wall: dark body, raised door frame, horizontal mail slot. Wall at y=0, z=0 at the foot.
NAME='mail_slotbox';SIZE=(.3,.2);KIND='trim'
P=.1;BODY='#3a4347';F=.008
def lod0(m):
    m.box(-.15,.15,-P,0,0,.2,'metal',BODY,skip='b')
    m.box(-.14,.14,-P-F,-P,.17,.18,'metal','trim',skip='b')            # door frame, top
    m.box(-.14,.14,-P-F,-P,.02,.03,'metal','trim',skip='b')            # bottom
    m.box(-.14,-.13,-P-F,-P,.03,.17,'metal','trim',skip='b')           # left
    m.box(.13,.14,-P-F,-P,.03,.17,'metal','trim',skip='b')             # right
    m.box(-.1,.1,-P-.004,-P-.001,.09,.11,'paint','#101415',skip='b')   # mail slot
def lod1(m):
    m.box(-.15,.15,-P,0,0,.2,'metal',BODY,skip='b')
