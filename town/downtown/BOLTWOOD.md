# Boltwood Walk geometry review

Provisional design reconstruction for Amherst-Studio/game#125. No runtime integration.
All pairs are map x east and south in metres. Rectangles concatenate northwest
and southeast corners. Convert to Unity (x, height, -south). Ramp triples append
height. Stall headings are compass degrees. Aisles are centre lines.

[30237](https://www.amherstma.gov/DocumentCenter/View/30237) A-01a page 5
controls the 227 by 122 ft envelope. Start at the northwest outside corner,
advance east 110 ft plus a foot of wall to the 27 ft opening. The ramp descends
south. L-02 page 3 has north right, so sheet right decreases map south and
sheet down increases east. Page 4 is L-01 removals. L-03 page 10 gives edge
high points and BR 294.5. Average the former and tie to dt.ground at the
mouth. The 75 ft run is scaled. The resulting linear profile omits transitions.
The lower floor uses the bottom height provisionally. Clear height is unknown.

Exclude pages 7–9 and the extra northwest bay in
[30236](https://www.amherstma.gov/DocumentCenter/View/30236) A-01.
Room boxes, two-foot support envelopes, stripes and wall thickness are
interpretations. Candidate bays reserve space at supports and separate the accessible
bays near the lift. Do not use this count as capacity.

## Registration and limits

I used the [MassGIS 2025 RGB tiles](https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer)
at zoom 19, projected through the inverse of town/geo/engine/records.py
(longitude = x/82350 − 72.515, latitude = 42.39 − south/111090).
The [town map](https://www.amherstma.gov/3363/Parking-Maps) locates Boltwood
Walk and the lot. Its visitor map cannot resolve individual stripes.
The aerial shows a covered north approach, paired perpendicular rows west
of it and a roof opening onto the southern plaza. Roof edges can overhang walls.

This is a scale-and-translation registration. On L-02 rendered landscape
1450 px wide with title at right, use the 50 ft bar (~100 px) and mouth
(811,555). For pixel (u,v) use (-309.4 + .1524(v−555), 1471.14 − .1524(u−811)).
The wall end near (660,555) gives 1494.15 south. For A-01a rotate the
portrait scan counterclockwise, deskew along grid A–K, use printed feet
from the outside corner and add 0.3048 times each ordinate to registration.origin.
No surveyed azimuth is available. Aerial checks in metres follow.

| Feature | Plan east, south | Aerial east, south | Distance |
|---|---|---|---|
| North mouth (tie) | −309.40, 1471.14 | −309.4, 1471.0 | 0.14 |
| West ramp wall at bottom | −313.51, 1494 | −312.6, 1493.6 | 1.00 |
| East ramp wall at bottom | −305.29, 1494 | −305.6, 1493.6 | 0.51 |
| Central core vicinity | −311.53, 1509.54 | −311.3, 1508.6 | 0.97 |

Three check distances give about 0.86 m RMS, excluding the tie. These
estimate alignment at the ramp, not underground construction tolerances.
The terrain and provisional floor give only a vertical budget. Do not cut
terrain or enable traffic from these data.

## Pedestrian connection

Use the existing protected toa-12283 for Stair 1 and the elevator. L-05
(page 2) shows a stair west of the lift. A0-2 in 30236 page 5 corroborates
that organization and the through passage. Its lower floor is a different
scheme. Stair 2 is by the southwest wall, over 30 m from the main core.
The 2025 roof centre is roughly 0.97 m from the checked plan point if read
to a metre or two. Treat the roof as approximate evidence only.

The 58.6 m² ring in town/geo/records/buildings.json spans 9.05 × 6.85 m
axis-aligned. Its origin is (−311.93,1510.60). The game point (−313.1,1510.5)
is 1.17 m west and 0.10 m north. The checker converts local north to map south by negating the second
ring coordinate before translation. It checks the survey polygon against
`dt.BUILD` and both west bollard gaps to the nearest centimetre.
Translating the same ring to the game point
is a sensitivity test. A registry anchor need not be the mesh centroid.
The passage axis estimated 1.8 m west of centre gives these clear 1.5 × 3 m
approach strips against downtown solid outlines.

| Assumption | North landing | South landing | West bollard gap |
|---|---|---|---|
| Survey | −313.73,1507.10 | −313.73,1514.10 | 1.47 m |
| Game | −314.90,1507.00 | −314.90,1514.00 | 0.30 m |

Keep north and south access. The west side cannot be relied upon. Neither
test requires moving the shell. They cannot establish that the doors open
or that the stairs join. Before game#125 connects the levels, check
Unity/Assets/Resources/ShopRoof.bytes (registry read by
town/geo/engine/records.py), the actual mesh and colliders against these
landings. If sealed, the existing model needs openings and internal landings
aligned with the shaft. The source mesh path is unconfirmed. Keep one headhouse.

Run python check_boltwood.py with the downtown dependencies. The loop sweeps
a 4.8 × 1.9 m body around a 5.2 m rear-axle radius, sampling each degree
and at most 0.1 m on straights against full stall envelopes. It tests one
circulation route, not every parking manoeuvre, pitch or simultaneous traffic.

### Height risk

[30237 page 5, A-01a General Note 19](https://www.amherstma.gov/DocumentCenter/View/30237#page=5)
requires the contractor to verify **7 ft 0 in (2.1336 m)** to any obstruction
throughout the garage and notify the architect of encroachment. This design
target exceeds the 2.1 m vehicle trial by 33.6 mm. Actual `clear_height`
remains null. Note 17 directs slab elevations to the structural drawings.
The 0 ft slab datum and 8 ft elevation on the headhouse elevation in
[30236 page 5](https://www.amherstma.gov/DocumentCenter/View/30236#page=5)
are local to that separate design and do not establish garage headroom.

| Height reserved | Allowance at BR | Minimum terrain allowance |
|---|---:|---:|
| Vehicle trial, 2.1 m | 0.682 m | 0.292 m |
| Design target, 2.1336 m | 0.648 m | 0.258 m |

Subtract the provisional floor (−5.292 m) and reserved height from terrain.
BR retains the original centimetre-rounded terrain tie (−2.51 m). Using
the interpolated −2.51227 m directly would give 0.646 m for the design case.
The inclusive 693 × 373 grid spans the lower bounds at about 0.10 m spacing.
The minimum terrain elevation of −2.90 m occurs along the north edge at
south 1494, including x −291.94. The first minimum sampled is x −291.96.
These allowances cover everything between the clearance envelope and
terrain. Slab thickness, soffits, utilities and transitions remain unverified.

## Surface comparison

Three parallel bays crossed the ramp and four more ran along the west
face of the central island. Replace those seven with an east-facing row
at x = −327.3, south 1483.0 to 1501.2, with 2.6 m pitch and 5.1 m depth.
Remove the gate arm. The 2025 imagery supports the orientation, not an
exact census. Other surface rows remain approximate. The diagrams show
the ramp reservation only. No surface cut or lower-level traffic is active.

The unchanged place.py rebuild before editing matched the tracked JSON.
Both runs of check.py, including car.lot, passed with 910 bays and 92 doors.
The surface dropped from 5247 to 5246 placements. All changed bays and
placements belong to b01_boltwood. Seed changes affect wheel stops, bins,
occupancy and paint within this block. The ten changed wear shapes are
local oil stains. Walks, doors and drive mouths are unchanged. The custom
apron test detects the three conflicts before and zero after. Both versions
were plotted with plot.py. The review PNGs are independent plan diagrams
of the generated data and contain no aerial or municipal image pixels.
