"""Species settings: metres, degrees from vertical, linear leaf colours."""
from grow import GREEN, OLIVE, LIME, YELLOW, GOLD, ORANGE, RED, CRIMSON, SCARLET, BROWN, RUSSET, TAN

SPECIES = {}


def add(name, seeds, **kw):
    SPECIES[name] = (kw, seeds)


# 1 sugar maple, open-grown street form: dense upright oval, ascending limbs
add('sugar_maple', [11, 23], species='Acer saccharum', form='open grown street tree', height=14.5, crown_base=.19,
    radius=5.8, profile=[.55, .86, 1.0, .99, .9, .74, .5, .22], leader=.82, limbs=13, limb_top=.7, pitch=(66, 34),
    limb_len=.72, lift=.55, crook=.045, clumps=112, spacing=1.05, clump_r=.95, flat=.7, tropism=.12, dbh=.52,
    cards=1780, card=.85, bark='maple', tiles=['sugar0', 'sugar1', 'sugar2'], wobble=.1,
    palette=[(ORANGE, .4), (GOLD, .25), (SCARLET, .14), (YELLOW, .13), (LIME, .05), (OLIVE, .03)])

# 2 red oak: broad, heavy crooked limbs, russet
add('oak', [5, 8], species='Quercus rubra', form='open grown', height=15.5, crown_base=.2, radius=6.6,
    profile=[.62, .92, 1.0, .97, .9, .76, .55, .28], leader=.72, limbs=10, limb_top=.62, pitch=(84, 42), limb_len=.8,
    lift=.34, crook=.14, clumps=105, spacing=1.3, clump_r=1.05, flat=.6, tropism=.04, jitter=.2, D=.48, smooth=1,
    dbh=.72, pipe=2.05, cards=1760, card=1.02, bark='oak', tiles=['oak0', 'oak1', 'oak2'], wobble=.18,
    palette=[((.34, .10, .018), .32), ((.22, .085, .022), .2), ((.24, .032, .012), .14), (OLIVE, .14), ((.13, .15, .028), .08), ((.44, .22, .04), .12)])

# 3 white pine: tiered horizontal limbs, upswept tips, soft blue green needles
add('white_pine', [7, 19], species='Pinus strobus', form='open grown', conifer=True, height=19.0, crown_base=.24,
    radius=5.8, profile=[.8, 1.0, .97, .88, .78, .64, .46, .2], whorl=1.45, per=(3, 5), pitch=(97, 86, 58), lift=.22,
    droop=.12, bare=.3, side_p=.9, gap=.2, dbh=.6, cards=1800, card=1.18, card_tilt=.2, card_droop=.0,
    cards1=700, cards2=390, bark='pine', tiles=['pine0', 'pine1', 'pine2', 'pine3'], sway_len=7,
    palette=[((.74, .76, .62), .5), ((.56, .62, .50), .3), ((.95, .88, .56), .15), ((1.0, .66, .32), .05)])

# 4 paper birch, clump of three white stems, small yellow leaves
add('paper_birch', [3, 13], species='Betula papyrifera', form='clump', height=12.5, crown_base=.34, radius=3.5,
    profile=[.45, .8, 1.0, .98, .86, .68, .46, .22], stems=3, lean=.15, leader=.86, limbs=18, limb_top=.82,
    pitch=(55, 32), limb_len=.66, lift=.2, crook=.06, droop=.25, clumps=58, spacing=.92, clump_r=.74, flat=.8,
    tropism=-.03, dbh=.23, cards=1650, card=.66, bark='birch', tiles=['birch0', 'birch1'], wobble=.22, D=.4,
    palette=[((.68, .48, .025), .6), (GOLD, .18), (LIME, .2), (YELLOW, .02)])

# 5 red maple from the woods: long clean bole, small high crown
add('red_maple_forest', [2], species='Acer rubrum', form='forest grown', height=18.0, crown_base=.52, radius=3.4,
    profile=[.45, .78, .95, 1.0, .92, .76, .52, .24], leader=.84, limbs=10, limb_top=.78, pitch=(62, 30), limb_len=.7,
    lift=.5, crook=.07, clumps=50, spacing=1.05, clump_r=.85, flat=.7, tropism=.14, dbh=.38, cards=1500, card=.76,
    bark='maple', tiles=['red0', 'red1', 'red2'], wobble=.2,
    palette=[(RED, .4), (SCARLET, .25), (CRIMSON, .16), (ORANGE, .1), (GREEN, .05), (YELLOW, .04)])

# 6 eastern hemlock: dense narrow cone to near the ground, drooping tips
add('hemlock', [17], species='Tsuga canadensis', form='open grown', conifer=True, height=14.0, crown_base=.09,
    radius=3.5, profile=[.86, 1.0, .9, .76, .6, .43, .26, .1], whorl=.62, per=(4, 5), pitch=(98, 82, 55), lift=.16,
    droop=.5, bare=.16, side_p=.85, gap=.08, dbh=.42, cards=1800, card=1.02, card_tilt=.36, card_droop=.22,
    cards1=700, cards2=390, leader_cards=12, bark='hemlock', tiles=['hemlock0', 'hemlock1', 'hemlock2', 'hemlock3'],
    palette=[((.75, .80, .70), .5), ((.58, .66, .56), .35), ((.92, .94, .68), .15)])

# 7 American elm: vase of limbs from a low fork, arching crown with hanging tips
add('elm', [29], species='Ulmus americana', form='street tree, vase', height=16.0, crown_base=.24, radius=6.6,
    profile=[.18, .36, .62, .86, 1.0, 1.02, .88, .48], leader=.36, limbs=9, limb_top=.36, pitch=(40, 16), limb_len=1.55,
    lift=.06, droop=.75, crook=.05, clumps=115, spacing=1.1, clump_r=1.0, flat=.6, tropism=-.07, dbh=.6, cards=1760,
    card=1.04, bark='elm', tiles=['elm0', 'elm1', 'elm2'], wobble=.08,
    palette=[(YELLOW, .42), (GOLD, .22), (LIME, .16), (OLIVE, .12), (TAN, .08)])

# 8 crab apple: low, round, twiggy
add('crabapple', [31], species='Malus', form='ornamental', height=5.6, crown_base=.26, radius=2.9,
    profile=[.55, .92, 1.0, .98, .88, .7, .46, .2], leader=.6, limbs=9, limb_top=.55, pitch=(68, 30), limb_len=.55,
    lift=.4, crook=.14, clumps=80, spacing=.52, clump_r=.55, flat=.75, tropism=.05, D=.27, jitter=.2, dbh=.24,
    cards=1850, card=.56, cards1=700, cards2=360, bark='crab', tiles=['crab0', 'crab1'], wobble=.08, sway_len=3,
    palette=[(OLIVE, .34), (GOLD, .22), (RUSSET, .16), (CRIMSON, .12), (LIME, .1), (SCARLET, .06)])
