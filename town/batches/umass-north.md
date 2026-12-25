# Batch umass-north

Follow `town/CLOUD.md`, with this table in place of its trial batch. Ground heights: `town/geo/scan/ground-umass-north.txt`. Name your scripts `cloud_umass_north_<short name>.py` and put pictures in `town/review/umass-north/`.

| Id | Name in the records | Footprint | Scan height | Match now |
|---|---|---|---|---|
| toa-10656 | none | 1847 m² | 16.8 m | 46% |
| toa-10755 | Thompson Hall | 1856 m² | 5.9 m | 51% |
| toa-10738 | Shade Trees Laboratory | 655 m² | 16.3 m | 22% |
| toa-10771 | none | 2966 m² | 16.2 m | 64% |
| ma-115122_904570 | none | 1585 m² | 16.7 m | 53% |
| toa-10618 | Isenberg School of Management | 2048 m² | 16.1 m | 60% |
| toa-3610 | none | 1583 m² | 19.3 m | 60% |
| toa-10818 | Bowditch Greenhouse | 873 m² | 8.8 m | 47% |

## From the trial
The first session got five buildings from 11-43% to 92-96%. Its scripts, `town/geo/landmarks/cloud_*.py`, are good examples.
- `cloud_common.py` is shared with other sessions running now. Import it, but do not edit it. Put your own helpers in one file named after this batch.
- Windows, doors, colours and trim are the weak part. If a public page describes the building, use what it says, and list what you invented. Do not copy pictures.
- Set the building on the ground: compare the ground file with the scan, and note any `seat` value you chose.
- Commit and push after each finished building, so nothing is lost if the session stops. If one will not reach 0.80, skip it and say why.
- At the end open one pull request against `main` with the before and after table. Do not merge it.
