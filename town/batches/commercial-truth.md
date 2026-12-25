# Commercial buildings: from guesses to sources

The owner found the Home Depot in Hadley built as the chain's usual box while the real one looks quite different, and rightly asks why public records were not used. They gave us outline, position, area and year; the *look* was guessed, and the notes said so: in `town/geo/records/facts/` 28 of 58 files with confidence notes are mostly "guessed" or "unknown", and `route-9-retail-boxes.json` is guessed in every field. The owner should not have to supply pictures for buildings that are public.

## Sources, in this order
1. Measured: record outline; heights and roof shape from the state's laser scan (MassGIS lidar); state aerial pictures, newest year.
2. Approval files: Hadley and Amherst planning and zoning boards (site plans, **elevation drawings**, decisions, agenda packets, minutes that describe materials), state environmental filings (MEPA) for large projects, conservation commission.
3. Assessor's cards: storeys, wall and roof material, year, and the building's photo where the town shows it. **No owner names, sale data or mailing addresses in any file.**
4. For old buildings the state's historical inventory (MACRIS).
5. Pictures under open licences (Wikimedia Commons, Mapillary, KartaView and the like), and public pages one may look at: the store's own page, leasing brochures, architects' and builders' pages, local newspapers. Look and describe; copy no picture into the repository, trace nothing.

Respect each site's terms, get round no block or login, and use no personal data in requests. A chain's usual design is **not** a source: many stores here follow local design rules.

## The work
1. Audit: a table `town/batches/commercial-truth.csv` of all commercial buildings that have a model of their own, Route 9 and downtown first: per building the source of height, roof, wall material, front, entrances, sign; and a verdict: right, partly guessed, wrong, no source found.
2. Order by how visible the building is (size, street, traffic) times how wrong it is. Route 9 in Hadley first: the shops in `route9_boxes.py`, Hampshire Mall, Mountain Farms.
3. Rebuild the wrong ones in that order, eight per pull request, with the source of every main feature in the facts file and a side-by-side description of old and new.
4. What has no source stays marked "guessed" and goes on a short list for the owner, never silently.

Hand-made (protected) buildings are never replaced or covered. If one of them contradicts a source, write it down only.
