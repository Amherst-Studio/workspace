"""Writes rooms.json: what sounds in the ten rooms of town/interiors, and where. python3 src/make_rooms.py [folder with their json files]

The rooms, their outlines, places and hours are read from town/interiors/out; what sounds there and how often is written below.
Places are in the frame of the room (origin in the door, x to the right of somebody walking in, y into the building); the core turns them into the map.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.join(HERE, '..')
FROM = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, '..', 'interiors', 'out')

# floor: steps. space: reverb.json. wall: dB and Hz left of the street in the middle of the room; front: what more comes in right at the windows.
# bed: LUFS at the ear. people: how the voices sound. wind: dB more for ten times the wind (glass high up).
# loops: sound, x, y, height, gain, [hours], share of the time it runs (1 always). now and then: sound, x, y, height, gain, times a minute, [hours], 1 if it needs guests.
# door: what sounds when the door opens.
R = {
    'antonios': dict(floor='tile', space='room_tiled', wall=(-20, 800), front=6, bed=('bed/restaurant', -40), people='few', door='door/glass',
        loops=[('room/oven', 2.4, 6.3, 1.2, 0), ('room/fridge', 2.8, 8.1, .5, -2), ('room/mixer', 2.6, 12.8, .6, 0, None, .18)],
        single=[('room/oven_door', 2.2, 6.2, 1.1, 0, 1.3), ('room/cutter', 1.6, 5.2, 1, 0, 1.0, None, 1), ('room/till', 1.7, 4.6, 1, 0, .5, None, 1), ('room/tap', -.4, 11.7, 1, -4, .25)]),
    'barber': dict(floor='tile', space='room_tiled', wall=(-20, 800), front=6, bed=('bed/barber', -44), people='few', door='door/glass',
        loops=[('room/clippers', 2.4, 2.7, 1.3, 0, [9, 18], .3), ('room/clock', 3.75, 5.4, 2.1, 0)],
        single=[('room/scissors', 2.4, 1.6, 1.4, 0, 9, [9, 18]), ('room/spray', 2.5, 2.5, 1.3, 0, .8, [9, 18]), ('room/tap', 2.9, 5.1, .9, 0, .5, [9, 18]), ('room/chair_pump', 2.4, 4.2, .4, 0, .4, [9, 18])]),
    'books': dict(floor='wood', space='room_books', wall=(-21, 700), front=5, bed=('bed/books', -46), people=None, door='door/wood',
        loops=[('room/clock', 5.55, 7.3, 2.2, -2)],
        single=[('room/page', -4, 6.5, 1.2, 0, 2.6, None, 1), ('room/page', 3, 9, 1.2, -1, 1.6, None, 1), ('room/bucket_drip', -.5, 9.3, .2, 0, 11), ('room/ladder', -3.3, 7.6, 1, 0, .3), ('room/book', -2, 5, 1, 0, 1.2, None, 1), ('room/creak', -1, 6, .1, -2, 1.1, None, 1)]),
    'diner': dict(floor='tile', space='room_diner', wall=(-19, 900), front=7, bed=('bed/diner', -42), people='few', door='door/glass',
        loops=[('room/griddle', 2.75, 5.52, 1, 0, None, .8), ('room/jukebox', -8.42, 3.25, 1, 0, None, .5), ('machine/cooler', -4.05, 5.6, .8, 0), ('room/fridge', 2.7, 7.3, .8, -3)],
        single=[('room/spatula', 2.75, 5.5, 1, 0, 3.2), ('room/plate', 1.4, 5.7, 1.2, 0, 3.4, None, 1), ('room/plate', -5, 2.4, .8, -4, 2, None, 1), ('room/cutlery', -7.7, .9, .8, 0, 6, None, 1), ('room/cutlery', 1, 3.8, 1, 0, 5, None, 1), ('room/pour', -2.35, 5.4, 1.1, 0, .9), ('room/order_bell', 3, 5.9, 1.2, 0, .7), ('room/till', -4, 4, 1.1, 0, .4, None, 1), ('room/creak', 1.3, 3.4, .7, 0, .6, None, 1)]),
    'franklin': dict(floor='tile', space='hall_dining', wall=(-22, 700), front=5, bed=('bed/dining', -40), people='hall', door='door/glass',
        loops=[('room/dishwasher', -14, 12, 1, 0), ('room/fridge', 3.6, 11.6, 1, 0), ('machine/cooler', 5.4, 8.9, .8, 0)],
        single=[('room/tray', -10.2, 10, 1, 0, 3, None, 1), ('room/tray', -3.4, 9.8, 1, 0, 3, None, 1), ('room/plate', -7.6, 10.1, 1, 0, 4, None, 1), ('room/cutlery', 0, 4, .8, 0, 9, None, 1), ('room/cutlery', -6, 5, .8, 0, 8, None, 1), ('room/pour', 3.6, 11.4, 1.1, 0, 1.6, None, 1), ('cafe/chair', 1, 5, .3, 2, 3, None, 1)]),
    'garage': dict(floor='concrete', space='hall_garage', wall=(-14, 1300), front=4, bed=('bed/garage', -44), people=None, door='door/wood',
        loops=[('room/compressor', -4.7, 9.95, .6, 0, [8, 18], .22), ('room/tube', -6.9, 3.6, 3.1, 0), ('room/tube', -1.9, 6.9, 3.1, 0)],
        single=[('room/impact', -3.6, 5.6, 1.4, 0, 1.6, [8, 18]), ('room/ratchet', -3, 6, 1.3, 0, 2.2, [8, 18]), ('room/clank', -1.75, 9.6, .8, 0, 1.7, [8, 18]), ('room/clank', -4.4, 4.6, .1, -2, .8, [8, 18]), ('room/airline', -4.5, 9.4, .7, 0, .6, [8, 18]), ('room/till', 1, 2.25, 1, 0, .15, [8, 18])]),
    'library': dict(floor='wood', space='hall_library', wall=(-23, 600), front=5, bed=('bed/library', -46), people=None, door='door/wood',
        loops=[('room/fire', -5.7, 5, .4, 0, [9, 20]), ('room/tall_clock', -6, 8.1, 1.5, 0)],
        single=[('room/page', 1.9, 4.1, .9, 0, 3, None, 1), ('room/page', 1.6, 7, .9, 0, 2.2, None, 1), ('room/page', -4.2, 4, .9, -1, 1.5, None, 1), ('room/book', 5.5, 2.4, .9, 0, 1.4), ('room/creak', 2.5, 8, .1, 0, 1.2, None, 1), ('room/cough', 2.2, 6.6, 1.2, 0, .5, None, 1), ('cafe/chair', 1.5, 4.6, .3, -6, .5, None, 1), ('room/keys', 2.3, 7.2, .8, -2, 1.1, None, 1)]),
    'lookout': dict(floor='wood', space='room', wall=(-20, 800), front=6, bed=('bed/cafe', -42), people='few', door='door/glass',
        loops=[('machine/cooler', 5.48, .62, .6, 0)],
        single=[('cafe/grinder', 1.77, 1.42, 1.1, 0, .8, [7, 19]), ('cafe/steam', 1.79, 1.92, 1.1, 0, 1.2, [7, 19]), ('cafe/cup', 1.7, 3.2, 1, 0, 4, [7, 19]), ('cafe/cup', -2, 5, .8, -3, 4, None, 1), ('cafe/chair', -2, 6, .3, 0, .8, None, 1), ('room/till', 1.7, 3.8, 1, 0, .5, None, 1), ('room/page', -2.5, 3, .8, 0, .9, None, 1)]),
    'store': dict(floor='tile', space='room_tiled', wall=(-20, 800), front=6, bed=('bed/shop', -41), people=None, door='room/chime',
        loops=[('machine/cooler', -7.1, 8.97, 1, 2), ('machine/cooler', -4.6, 8.97, 1, 1), ('room/fridge', -5.9, .7, .5, 0), ('room/tube', 0, 5, 2.9, 0)],
        single=[('room/cooler_door', -5.5, 8.8, 1.2, 0, 1.1, None, 1), ('room/till', 1.2, 2.6, 1, 0, .8, None, 1), ('room/pour', 2.35, 9.02, 1.1, 0, .4, None, 1), ('room/page', 3, 4, 1.2, 0, .5)]),
    'tower': dict(floor='carpet', space='room_carpet', wall=(-27, 450), front=5, bed=('bed/tower', -44), people=None, door='room/lift', wind=16,
        loops=[('room/tube', -1.5, 7.3, 2.8, -4)],
        single=[('room/page', 1.4, 5.3, .9, 0, 3, None, 1), ('room/page', -5.5, 1.6, .9, 0, 2, None, 1), ('room/keys', -4.5, 1.6, .8, 0, 3.4, None, 1), ('room/book', -6.5, 5, 1.1, 0, .6, None, 1), ('room/cough', 2, 5.6, 1.2, 0, .35, None, 1), ('room/lift', 2.35, 10.2, 1.2, -6, .25)]),
}
# what stands in the room, square metres of full absorption for each square metre of floor: paper, cushions, coats, people (judged from the pictures)
SOFT = {'antonios': .5, 'barber': .5, 'books': 1.0, 'diner': .35, 'franklin': .3, 'garage': .15, 'library': .45, 'lookout': .6, 'store': .5, 'tower': .7}


def main():
    out = {}
    for name, r in R.items():
        d = json.load(open(os.path.join(FROM, name + '.json')))
        p, o = d['place'], d['outline']
        area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(o, o[1:] + o[:1]))) / 2
        inside = lambda x, y: sum((a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(o, o[1:] + o[:1])) % 2 == 1
        edge = lambda x, y: min(math.hypot(x - a[0] - t * (b[0] - a[0]), y - a[1] - t * (b[1] - a[1])) for a, b in zip(o, o[1:] + o[:1])
                                for t in [min(1, max(0, ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)))])
        far = [f'{q[0]} {q[1]} {q[2]}' for q in r['loops'] + r['single'] if not inside(q[1], q[2]) and edge(q[1], q[2]) > .6]
        dx, dy, *_ = d['door'].get('at', [0, 0, 0])
        roof = {'diner': -30, 'garage': -26, 'store': -34, 'franklin': -36, 'tower': -90}.get(name, -44)      # rain at the ear: on a flat roof, else on the panes
        out[name] = {'title': d['title'], 'x': p['x'], 'y': p['y'], 'heading': p['heading'], 'up': p['floor'] if p['floor'] > 5 else 0, 'height': d['height'], 'outline': [v for q in o for v in q], 'area': round(area, 1),
                     'hours': d['hours'], 'seats': sum(s['kind'] == 'sit' for s in d['spots']), 'floor': r['floor'], 'space': r['space'], 'wall': list(r['wall']), 'front': r['front'], 'bed': r['bed'][0], 'bed_lufs': r['bed'][1], 'wind': r.get('wind', 0), 'roof': roof,
                     'people': r['people'], 'door': r['door'], 'door_at': [dx, dy],
                     'loops': [dict(sound=q[0], x=q[1], y=q[2], h=q[3], gain=q[4], **({'hours': q[5]} if len(q) > 5 and q[5] else {}), **({'share': q[6]} if len(q) > 6 else {})) for q in r['loops']],
                     'single': [dict(sound=q[0], x=q[1], y=q[2], h=q[3], gain=q[4], per_minute=q[5], **({'hours': q[6]} if len(q) > 6 and q[6] else {}), **({'guests': True} if len(q) > 7 else {})) for q in r['single']]}
        # Sabine: 0.161 volume / absorption at 1 kHz; books, guests and furniture take more than the walls
        round_ = sum(math.dist(a, b) for a, b in zip(o, o[1:] + o[:1]))
        soak = area * {'tile': .02, 'concrete': .02, 'wood': .07, 'carpet': .3}[r['floor']] + (round_ * d['height'] + area) * .05 + area * SOFT[name]
        print(f"{name:9} {.161 * area * d['height'] / soak:.2f} s by Sabine, {area:6.1f} m2 x {d['height']} m, {len(r['loops'])} loops, {len({q[0] for q in r['single']})} kinds of single sounds" + (', outside the room: ' + ', '.join(far) if far else ''))
    with open(os.path.join(HOME, 'rooms.json'), 'w') as f:
        f.write('{"about": "Made by src/make_rooms.py from town/interiors/out. Room frame: origin in the door, x right of somebody walking in, y into the building; heading = compass way one walks in. Outlines, places, hours: town/interiors. Sounds, levels, how often: invented here.",\n"rooms": {\n'
                + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in out.items()) + '\n}}\n')


main()
