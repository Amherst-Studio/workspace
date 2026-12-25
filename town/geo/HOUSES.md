# Ordinary houses

About 7,600 houses and their garages, barns and sheds have no model of their own. `engine/compile.py` builds them from the public record, the measured roof and a style. This file says what was wrong with them, what was changed, which options exist, and what is measured, inferred and invented.

Protected records, `landmarks/`, `out/landmarks/` and `engine/pack.py` were not touched.

## What gave the kit away

Sixty houses were looked at from the street and in three-quarter view (`tune` in `cloud/houses_samples.json`), next to the hand-written houses of `landmarks/cloud_downtown_4_*.py`. "Homes" counts houses in the old compile (7,592 unprotected houses).

| | Fault | Homes | Seen from | Now |
|---|---|---|---|---|
| F6 | Strong blues, greens and reds on every age of house | all | car | colours by period, white leading |
| F9 | One chimney for all, with bright orange pots | 6,166 | car | broad, slim, capped or boxed-in stacks by year; some outside the end wall |
| F2 | White lines across roofs and walls where one house was measured as several roof parts | up to 4,304 | car | parts joined |
| F12 | No difference between a 1790, an 1850 and a 1998 house | all | car | sash, boards, base, trim and entrance by period; four new styles; brick fronts |
| F1 | Garage doors flat and in the colour of the front door | 2,262 | car | sections, panels and lites in steel, almond or wood colours |
| F7 | Bare front doors, and a civic four-column portico on small houses | 7,392 without a mapped porch, 139 porticoes | pavement | pilasters and entablature, pediment, hood or a small two-post portico |
| F8 | Two or more picture windows in a row | 611 | car | one living-room window, ordinary sash beside it |
| F3 | Thin eaves without gutters | all | pavement | gutters on most houses |
| F5 | One dark concrete foundation, nothing in it | all | pavement | fieldstone, brick, block or poured concrete by year; cellar windows |
| F10 | Blank gables, no vents | all | pavement | plumbing and roof vents, louvres |
| F4 | Shutters as flat paint | front shutters | pavement | boards with depth, own colours |
| F11 | Contemporaries nearly always with an orange door | 419 | car | rarer |
| F13 | The same corner boards everywhere | all | pavement | width by period |
| F14 | A condenser and a hatch behind every house | 7,511 and 5,460 | back garden | by year and seed |
| | Dormers guessed on roofs that were measured without any | 186 | car | dropped |
| | Windows half hidden behind the roof of a wing | not counted | pavement | left out |

## What changed

- `engine/period.py` (new): everything that depends on the year. `Look(b)` holds the year, the era and a random generator per purpose, seeded by id and purpose. The same house always comes out the same, and changing one choice does not shift another.
- `engine/detail.py` (new): the drawn parts, as plain triangles in the shell: garage doors, gutters, vents, louvres, chimneys, cellar windows, shutters, entrances, cornice returns. No new textures.
- `engine/compile.py`: joins roof parts, places chimneys, entrances, vents and cellar windows where nothing is in the way, gives a ranch front one large window, keeps windows out of a wing's roof, and colours a garage or shed like its house in three cases of four.
- `engine/walls.py`, `engine/roofs.py`: only new options. Their defaults are as before, because landmark scripts use them.
- `styles/`: new `georgian`, `antique`, `dutch_colonial` and `saltbox`, which are variants of `colonial.py` (`KINDS`). The other house styles take colours, roof, foundation, sash and trim from `period`.
- A house without a style in the record (1,380) got a colonial or a ranch by height alone. With a measured roof it now gets the style that fits its eaves, pitch and the age of its neighbours (`looks_like`).

## New options

| Where | Option | Meaning |
|---|---|---|
| style | `feature={'window': kit, 'mass': i}` | the one large window of the street front |
| style, mass | `returns=True` | the eave cornice turns a little way across the gable ends |
| style, mass | `frieze='all'` | the flat board under the eave runs across gable ends too |
| walls | `keep_clear=[(u0, u1[, z0, z1])]` | nothing is placed there |
| walls | `far_merge=True` | a group of windows is one pane in the far shell |
| roofs | `high_over` | overhang at the high edge of a shed; `roof()` also returns `boards` |

To change how common something is, edit the weights in `engine/period.py`.

## Measured, inferred, invented

- **Measured or recorded:** outline, roof shape and heights where the laser scan gave a confident fit (6,210 houses), mapped porches, decks and stairs, year, style, storeys and floor area.
- **Inferred:** the year of an undated house (middle of its five nearest dated neighbours within 400 m), the style of a house without one, garage and wing from the outline, sash, foundation, chimney form and trim from the year. The weights are a judgement from the texts below, not a count of these two towns.
- **Invented:** wall and roof colour, shutters, the kind of entrance, where chimneys stand when the scan shows none, which window is the living room, vents, cellar windows, gutters, condensers, hatches and meters. None of it says anything about a real household.

## Limits and results

Pending: the compile of all houses is still running, and the figures come from it.

## Tools

```
cloud/houses_setup.sh                                 inputs for a cloud machine: assets and scans of the 200 houses
cloud/houses_gate.sh <shells before> <shells after>   compiles tune and scan samples, both tests, checks, triangles, scan match
cloud/houses_sheets.sh <shells> <pictures> tune       pictures; then: ./run.sh py cloud/houses.py sheet ...
```

`cloud/houses_samples.json` holds three samples: `tune` (60, looked at while working), `check` (60 others, first looked at when everything was finished) and `scan` (200 for the match with the scan). `cloud/houses_render.py` reads the grey detail textures as plain values, as the game does. `lib/preview.py` reads them as colours, which makes walls darker and stronger than in the game.

## Sources

Text only; no pictures were copied.

- National Register of Historic Places nominations for the Hadley Center, North Hadley, Hatfield Center and West Hatfield historic districts (National Park Service, npgallery.nps.gov): centre-chimney houses, five-bay fronts, Greek Revival gable fronts with wide friezes and returns, foundations, roofing, replacement sash and siding, 1920s bungalows, gambrel revival houses.
- New England.com, "New England Architecture": guide to house styles.
- Pennsylvania Historical and Museum Commission, field guide to postwar suburbs: "Ranch".
- Washington State Department of Archaeology and Historic Preservation, "Cape Cod Revival"; This Old House and Wikipedia on the Cape Cod house.

## Open

Pending: written after the hold-out sample has been looked at.
