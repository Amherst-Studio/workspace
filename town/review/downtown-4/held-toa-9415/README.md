# toa-9415, brick Gothic Revival house on Amity Street: held back, not in the game

The scan match is 0.69, under the limit of 0.80, so this building is skipped in the batch. The script is kept here only as a draft; it is not in
`landmarks/`, and no model file is included.

Why it cannot reach 0.80: 231 of the 823 cells that `lib/scan.py` compares are tree crowns, 10 to 20 m high, over the west wing and the front gable.
Outside the trees the model matches 96 % of the cells. In 149 of the tree cells some laser points came through the leaves, and 145 of those lie within
0.75 m of the model's roof. If the build Mac wants it anyway, move the script to `landmarks/` and run `lib/landmark.py` on it (it prints `ok`).
