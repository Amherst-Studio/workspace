# Batch downtown-4

Follow `town/CLOUD.md`, with this table in place of its trial batch. Ground heights: `town/geo/scan/ground-downtown-4.txt`. Name your scripts `cloud_downtown_4_<short name>.py` and put pictures in `town/review/downtown-4/`.

What to know about these places:

- All but the last are houses of 250 to 350 m2 within a short walk of the common: large old homes, many of them now offices, inns, student houses or flats. The game shows them with simple roofs that miss wings, porches, dormers, turrets and barns. Their scan heights of 9 to 19 m show tall gables, towers or trees over the roof: check in the scan which it is before you build to that height.
- For houses, read what the town's historical survey and other public pages say about style, storeys and materials (text only). Never copy owner names, sale data or house numbers.
- Make each one its own house: different style by year, porch, trim, colour, window rhythm, chimney, back wing. Two houses must not look like the same kit.
- Give the back and the sides the same care as the front, because players walk behind them: back steps, bulkhead doors, meters, vents, a fire stair where a house was split into flats.
- `toa-10605` is a larger building at the western edge of the UMass campus. Find out what it is first.
- Use `town/geo/cloud/neighbours.py` before each push: no model may reach into a neighbour.

| Id | Name in the records | Footprint | Scan height | Match now |
|---|---|---|---|---|
| toa-9608 | none | 321 m² | 17.6 m | 27% |
| toa-9711 | none | 269 m² | 14.9 m | 31% |
| toa-9415 | none | 270 m² | 19.1 m | 33% |
| toa-9339 | none | 272 m² | 11.4 m | 25% |
| toa-9492 | none | 300 m² | 14.3 m | 29% |
| toa-9419 | none | 274 m² | 10.7 m | 30% |
| toa-9239 | none | 326 m² | 9.3 m | 40% |
| toa-9207 | none | 256 m² | 11.2 m | 43% |
| toa-9495 | none | 342 m² | 9.6 m | 53% |
| toa-9514 | none | 267 m² | 12.8 m | 47% |
| toa-9095 | none | 267 m² | 10.2 m | 56% |
| toa-9433 | none | 285 m² | 14.6 m | 64% |
| toa-9782 | none | 285 m² | 9.4 m | 70% |
| toa-9431 | none | 251 m² | 9.0 m | 69% |
| toa-10605 | none | 1400 m² | 10.0 m | 71% |

## From the trial
The first session got five buildings from 11-43% to 92-96%. Its scripts, `town/geo/landmarks/cloud_*.py`, are good examples.
- `cloud_common.py` is shared with other sessions running now. Import it, but do not edit it. Put your own helpers in one file named after this batch.
- Windows, doors, colours and trim are the weak part. If a public page describes the building, use what it says, and list what you invented. Do not copy pictures.
- Set the building on the ground: compare the ground file with the scan, and note any `seat` value you chose.
- Commit and push after each finished building, so nothing is lost if the session stops. If one will not reach 0.80, skip it and say why.
- At the end open one pull request against `main` with the before and after table. Do not merge it.
