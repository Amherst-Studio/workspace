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

## Hadley first

Hadley was treated worse than Amherst so far. Heights are known for 8,804 of 9,503 Amherst records but only **133 of 3,692 in Hadley**; own models stand for 36 Hadley buildings, and 70 of its 99 buildings over 1,000 m2 have none. Most of the big shops are in Hadley. So do Hadley before Amherst, in all steps.

Where to look (found by search, contents not yet read; begin by finding out what each really gives):
- Town of Hadley, assessors: the page "Assessors Online Database" at `hadleyma.org/board-assessors/pages/assessors-online-database`, which leads to an online map viewer (probably `axisgis.com/HadleyMA`). Use address, parcel, building type, storeys, materials, sketch and building photo; **never copy owner, price or mailing address**. If it shows a login or a bot check, stop there and note it.
- Planning board minutes at `hadleyma.org/sites/g/files/vyhlif651/f/minutes/` (they name plans, dates, architects and engineers); town documents at `go.boarddocs.com/ma/hadleyma`; the master plan and the open space plan under `.../f/uploads/`.
- Zoning bylaw at `ecode360.com` (Hadley: commercial site plan approval, section 8; village centre overlay): new shops must fit the historic, rural character of the town. That may be why some chain stores here do not look like the chain, the Home Depot among them. It is a hint to check a building, not a source for its look.
- State environmental filings (MEPA, `eeaonline.eea.state.ma.us`) for the large projects on Route 9: Home Depot (about 2008), the malls, the Route 9 reconstruction, whose plans show kerbs, lanes, signals and driveways.
- Local newspapers for openings, conversions and closures: which shop is in which building today.
- Mind the name: **South Hadley is another town** with its own records. Check every hit.

Extra step, before the rebuilding: **heights for all Hadley buildings** from the state's laser scan (ground against roof inside each outline: eaves and ridge), written as `town/geo/records/hadley-heights.json` by record id with the scan's year and a quality mark. Test the method on 100 Amherst buildings with a known height and give the error. This is public state data; fetch only the tiles that hold Hadley buildings and keep them out of git. A pull request of its own.
