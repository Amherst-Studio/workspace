# Better trees for the game

You are on a Linux machine with this repository only. The game and Unity are not here. Another machine puts your trees into the game.

The setting is Amherst, Massachusetts, in October. The owner says the trees do not look very good. `review/compare-before.png` shows why: today's tree (left) and an earlier attempt (middle, right). In both, the leaves sit in flat mats with hard edges on thin bare branches, and the crown has holes where a real one is full.

## Goal
Eight trees that read as real at 5, 15 and 60 m: sugar maple (2), red oak, white pine, hemlock, paper birch, red maple, elm. Fix the leaves first: many small clusters turned in different directions around the twig ends, soft crown edge, darker inside, a full rounded crown for its species, some sky through it.

## Limits (the game has little graphics headroom)
| | near | middle | far |
|---|---|---|---|
| Triangles, at most | 6,000 | 2,000 | 600 |
Leaf card area at most 1.3 times today's tree scaled to the same height (`src/grow2.py` prints it). One leaf texture for broadleaf trees and one for conifers, 2048 px at most. Keep the vertex channels and axes described in `README.md`.

## Tools
Run from `town/geo`: `./run.sh py ../flora/src/<script>` and `./run.sh blender ../flora/src/render2.py`. `src/leaves2.py` draws the leaf textures, `src/grow2.py` grows a tree and `src/check.py` checks it. `src/bark.py` and the bark part of `src/leaves.py` need files that are not here, so use the finished bark in `out/textures/`. Write new code as `src/*3.py` and leave the old files alone. Draw or generate everything: download no models or pictures.

The generator was run from this copy on a Mac and works. The render script has a processor-only mode for Linux (`PREVIEW_CPU`, set for you) that has not been tried yet: fix `render2.py` if it fails, and make output folders before you run a script. `today/` holds today's maple (`today_4`) and pine (`today_3`).

## Done
`check.py` passes for every tree with the limits above. You have looked at each tree at 5, 15 and 60 m, in front light and back light, beside today's tree with the same camera and sun, and yours is clearly better. If one is not, say so.

Commit `src/*3.py`, the trees and textures in `out3/` (60 MB at most) and pictures in `review/`. Push your own branch, open a pull request if you can, and do not merge it.
