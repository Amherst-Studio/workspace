"""Between the community centre and the apartments."""
from fill import *
def build(P):
    rest(P, (-331,1456,-200,1583))

def detail(P):
    # Keep the shop's rear walk and the kitchen's service lane clear.
    shop = wall(P, 'toa-9635', 354)
    P.put('meter_rack', *shop.at(8.8, 1.5), shop.o)
    P.put('pedestal', *shop.at(10.3, 1.5), shop.o)

    # Guard the cable pedestal beside the refuse yard.
    kitchen = wall(P, 'toa-9568', 344)
    if P.put('pedestal', *kitchen.at(2.0, 1.45), kitchen.o):
        P.put('bollard_pipe', *kitchen.at(1.35, 2.05), kitchen.o)
