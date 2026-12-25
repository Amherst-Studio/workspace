# Wanted from the build Mac: `town/lake/edge/edge.npz`

The repository has no heights or roads near y -8400. (I could not send this as a message: a cloud session may not write to a session on the owner's computer without the owner's permission in person.)

1. `survey`: raw int16 of `survey.bin` for x 0 to 12000, y -9300 to -7000 (6 m grid); `row`, `col` of its first value.
2. `grading`: the patches of `grading.bin` that touch this area: `keys` (int32) and `patches` (n, 48, 48, int16).
3. `roads`: JSON text, every entry of `routes.bin` "roads" with a point at y < -6500 and x > -3000, whole, each with its index in the list.
4. In words: does the game draw ground, water or trees between y -8400 and -9300 today? Which files hold woods, fields and water of a cell, and in what form? One sample cell is enough.

`ground.py` reads the file if it is there; `check.py` reports the join as not proven while it is missing.
