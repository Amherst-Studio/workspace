"""South side of Main Street: the kitchens' yard behind the old wooden shops, the town hall lot, the lane by the church and the police station."""
from fill import *
def build(P):
    P.keep([(-241.9, 1610), (-238.6, 1610), (-238.2, 1628), (-238.8, 1640), (-243.6, 1640), (-241.9, 1630)], 'the drive beside the three-family house')
    p = P.put; B = BUILD; P.area('Kitchen yard', 'service yard')
    P.block = 'b08_main_street'; back(P, B['toa-9489'], use='kitchen', walls=[face(B['toa-9489'], 180)]); back(P, B['toa-9497'], use='kitchen', walls=[face(B['toa-9497'], 90, 1) if len([w for w in side_walls(B['toa-9497']) if abs(w[4] - 90) < 45]) > 1 else face(B['toa-9497'], 90), face(B['toa-9497'], 180), face(B['toa-9497'], 180, 1)]); E = wall(P, 'toa-9497', 180); E.wall('fire_escape', E.L / 2)
    S = wall(P, 'toa-9488', 180); S.put('grease_bin', 2.6); S.put('milk_crates', 5); S.put('kegs', 9); P.door(*S.at(6.8, 0), S.o, 'kitchen', b='toa-9488'); P.blot('stain_grease', *S.at(4, 2.6), .9, .6)
    p('dumpster_small', -268.7, 1614.7, 180, accent='#35507a') ; p('dumpster_small', -266.0, 1614.9, 180, accent='#6a3b2f'); P.line('fence_slat', -271.4, 1612.6, -264.9, 1612.4, side=180); P.rect('gravel', -268, 1614.8, 90, 3.6, 8, .001)
    P.line('fence_board', -262.8, 1621.0, -262.4, 1637.4, side=180, swap={3: 'fence_board_worn', 6: 'fence_board_worn'}); a = P.pole(-261.4, 1618.8, 0); b = P.pole(-243.8, 1643.2, 0, 'pole_plain'); P.span(a, b)
    lot(P, -282, 1628, 'Town hall lot', 'staff', clip=(-300, 1614, -262, 1643), blue=(-292, 1628), bins=1, fence='none')
    rest(P, (-330, 1583, -156, 1653))

def detail(P):
    S = wall(P, 'toa-9488', 180)
    # Inferred flush cellar covers on the kitchen apron, offsets along S.
    def plate(mat, t, d, w, l, z):
        P.rect(mat, *S.at(t, d), S.o, w, l, z)

    for t, w, l in ((1.25, 1.4, 1.25), (3.55, 1.1, .6)):
        d = .14 + l / 2
        pad = Polygon([S.at(t + u, v) for u, v in
                       ((-w/2, .14), (w/2, .14),
                        (w/2, .14+l), (-w/2, .14+l))])
        if not SURF['paved'].covers(pad) or any(
                g.hit(pad, .15) for g in (P.zone, P.solid, P.bayg)):
            continue
        plate('granite', t, d, w, l, .005)
        plate('tar_seal', t, d, w-.1, l-.1, .007)
        if l < 1:  # barred light well
            for i in range(-4, 5):
                plate('joint', t+i*.11, d, .035, l-.09, .009)
        else:  # paired leaves, recessed pulls and strap hinges
            for s in (-1, 1):
                plate('asphalt_old', t+s*.32, d, .60, l-.16, .009)
                plate('tar_seal', t+s*.11, d+.32, .08, .16, .011)
                # Pull with a bright grip and two lugs in the recessed pocket.
                plate('granite', t+s*.11, d+.32, .022, .116, .0134)
                for y in (.26, .38):
                    plate('granite', t+s*.11, d+y, .048, .014, .0125)
                # Keep each strap above the leaf after ground13 material offsets.
                for y in (-.38, .38):
                    plate('asphalt_new', t+s*.53, d+y, .24, .055, .0132)
                    plate('granite', t+s*.63, d+y, .034, .096, .0134)
                    for u in (.445, .565):
                        plate('granite', t+s*u, d+y, .023, .023, .0134)
