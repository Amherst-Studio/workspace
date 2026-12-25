# Batch downtown-route9

Follow `town/CLOUD.md`, with this table in place of its trial batch. Ground heights: `town/geo/scan/ground-downtown-route9.txt`. Name your scripts `cloud_downtown_route9_<short name>.py` and put pictures in `town/review/downtown-route9/`.

| Id | Name in the records | Footprint | Scan height | Match now |
|---|---|---|---|---|
| toa-9099 | none | 2314 m² | 11.6 m | 25% |
| toa-9091 | none | 511 m² | 15.4 m | 23% |
| toa-9248 | none | 429 m² | 16.0 m | 19% |
| toa-9209 | none | 300 m² | 11.3 m | 13% |
| toa-9923 | none | 280 m² | 11.4 m | 21% |
| ma-112817_900802 | none | 3539 m² | 18.0 m | 30% |
| ma-113990_901591 | none | 2726 m² | 13.5 m | 51% |
| ma-112826_901022 | none | 792 m² | 12.7 m | 30% |

## From the trial
The first session got five buildings from 11-43% to 92-96%. Its scripts, `town/geo/landmarks/cloud_*.py`, are good examples.
- `cloud_common.py` is shared with other sessions running now. Import it, but do not edit it. Put your own helpers in one file named after this batch.
- Windows, doors, colours and trim are the weak part. If a public page describes the building, use what it says, and list what you invented. Do not copy pictures.
- Set the building on the ground: compare the ground file with the scan, and note any `seat` value you chose.
- Commit and push after each finished building, so nothing is lost if the session stops. If one will not reach 0.80, skip it and say why.
- At the end open one pull request against `main` with the before and after table. Do not merge it.
