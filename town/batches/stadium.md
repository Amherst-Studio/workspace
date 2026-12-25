# Batch stadium

Follow `town/CLOUD.md`, with this table in place of its trial batch. Ground heights: `town/geo/scan/ground-stadium.txt`. Name your scripts `cloud_stadium_<short name>.py` and put pictures in `town/review/stadium/`.

The two stadium records are the stands of McGuirk Alumni Stadium: model open seating, aisles, rails, press box and the space under the stands, not a closed block, and check public pages for later changes.

| Id | Name in the records | Footprint | Scan height | Match now |
|---|---|---|---|---|
| toa-9849 | McGuirk Alumni Stadium | 3542 m² | 12.1 m | 14% |
| toa-9862 | McGuirk Alumni Stadium | 3510 m² | 20.5 m | 15% |
| toa-9947 | none | 1525 m² | 9.1 m | 27% |
| toa-10051 | none | 2724 m² | 8.3 m | 45% |
| ma-113529_903191 | none | 1561 m² | 21.0 m | 7% |
| ma-112792_905977 | none | 1942 m² | 9.2 m | 33% |
| toa-16244 | none | 2326 m² | 9.9 m | 39% |

## From the trial
The first session got five buildings from 11-43% to 92-96%. Its scripts, `town/geo/landmarks/cloud_*.py`, are good examples.
- `cloud_common.py` is shared with other sessions running now. Import it, but do not edit it. Put your own helpers in one file named after this batch.
- Windows, doors, colours and trim are the weak part. If a public page describes the building, use what it says, and list what you invented. Do not copy pictures.
- Set the building on the ground: compare the ground file with the scan, and note any `seat` value you chose.
- Commit and push after each finished building, so nothing is lost if the session stops. If one will not reach 0.80, skip it and say why.
- At the end open one pull request against `main` with the before and after table. Do not merge it.
