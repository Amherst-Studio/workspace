# Street maps cut from the game

`<area>.npz` (areas: `downtown`, `umass-core`, `malls`), with a picture beside it. Made by `town/geo/cloud/export_map.py` on the build Mac; do not run that here.

- Coordinates are game map metres: x grows east, **y grows south**. `x0, y0` is the north-west corner.
- `kind`, 0.5 m cells, `[row, column]`, row 0 at the north edge: 0 open ground, 1 building, 2 street, 3 other asphalt (parking, drives, alleys), 4 sidewalk or walk.
- `bld`: 0, or index + 1 into `ids`. Look the id up in `town/geo/records/buildings.json` for name, use, floors and `protected`.
- `height`: terrain in metres on a 4 m grid from `x0, y0`.
- `roads`: JSON list of `[name, type, null, [x, y, x, y, ...]]`, half widths by type 2.85, 4.3, 5, 5.9, 7 m.

What each cell is comes from public surveys. Doors, crossings and what a paved area is used for are not in the map; infer them.
