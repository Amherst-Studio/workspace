# Batch apartments

Follow `town/CLOUD.md`, with this table in place of its trial batch. Ground heights: `town/geo/scan/ground-apartments.txt`. Name your scripts `cloud_apartments_<short name>.py` and put pictures in `town/review/apartments/`.

These are nine near-twin apartment and condominium blocks in two families. Write one builder per family with measured parameters, then check every building on its own scan.

| Id | Name in the records | Footprint | Scan height | Match now |
|---|---|---|---|---|
| toa-16391 | none | 1433 m² | 12.0 m | 37% |
| toa-16408 | none | 1469 m² | 13.9 m | 39% |
| toa-16370 | none | 1466 m² | 12.1 m | 41% |
| toa-16379 | none | 1424 m² | 11.8 m | 44% |
| toa-16296 | none | 1229 m² | 12.5 m | 37% |
| toa-16355 | none | 1224 m² | 12.5 m | 38% |
| toa-16325 | none | 1229 m² | 12.4 m | 40% |
| toa-16456 | none | 1066 m² | 12.2 m | 39% |
| toa-16426 | none | 1062 m² | 12.1 m | 40% |

## From the trial
The first session got five buildings from 11-43% to 92-96%. Its scripts, `town/geo/landmarks/cloud_*.py`, are good examples.
- `cloud_common.py` is shared with other sessions running now. Import it, but do not edit it. Put your own helpers in one file named after this batch.
- Windows, doors, colours and trim are the weak part. If a public page describes the building, use what it says, and list what you invented. Do not copy pictures.
- Set the building on the ground: compare the ground file with the scan, and note any `seat` value you chose.
- Commit and push after each finished building, so nothing is lost if the session stops. If one will not reach 0.80, skip it and say why.
- At the end open one pull request against `main` with the before and after table. Do not merge it.
