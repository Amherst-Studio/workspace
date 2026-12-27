# Street furniture

All model geometry and texture sources come from [Poly Haven](https://polyhaven.com/) under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The [manifest](manifest.json) lists the source pages, measured bounds in Unity metres, triangle counts in LOD order and square texture resolutions. The [contact sheet](sheet.jpg) shows each prop beside a 1.8 m post, followed by three detail views at a common scale within that row.

## Source choices

- The hydrant and bin use the clean variants. The bin includes its loose lid. The power box retains its open door.
- Both wooden planters contain foliage from potted_plant_02. The clay pot contains the succulent and ground from potted_plant_04. The source pots were removed. Each shrub uses one specimen at source scale, with original colour.
- The bench is widened along X. The café chairs and table share one scale based on the tabletop. Other than the requested size adjustments, planting and axis alignment, dimensions follow the source assets.
- Distant meshes omit small fittings and simplify thin surfaces. The plastic crate uses a distance field of the original mesh to close lattice holes before decimation at LOD1 and LOD2, with UVs transferred from the original. Its distant walls appear solid. The bench starts at 630 triangles, so LOD1 keeps the original mesh.

## Unity 6000.7 and URP Lit

Use scale factor 1 with file units enabled. Each coordinate unit is one metre (FBX stores the unit in centimetres as 100). Meshes share a single material slot. Import normals and tangents. Assign the maps by stem to a URP Lit material with the metallic workflow.

- Base uses sRGB and white tint. For foliage, enable alpha clipping and render both faces. Render both faces on the café set and wooden planters too, since some distant boards and rails use only their broad faces.
- Normal uses the Normal Map texture type with green unflipped.
- Mask uses linear sampling with alpha from input. Assign the same image to Metallic and Occlusion. Red stores metallic, green stores AO, blue is zero and alpha stores smoothness. Set smoothness to 1 with metallic alpha as its source. Missing metallic defaults to zero and missing AO to white. Normal and mask channels are rounded in steps of 4 and 8 respectively to meet the pack budget.
- The manhole includes its frame. Recess the frame by the manifest height for a flush road surface.

## Rebuild

Run in this directory with curl, Python 3, Blender 4.3.2, NumPy and Pillow available to both Python interpreters, and DejaVu Sans for captions. Downloads and intermediate renders go in the disposable `.work` directory. The fetcher checks downloaded files against the Poly Haven API checksums.

```sh
python3 -B fetch.py
python3 -B textures.py
blender -b --factory-startup --python-exit-code 1 -P build.py
blender -b --factory-startup --python-exit-code 1 -P sheet.py
blender -b --factory-startup --python-exit-code 1 -P check.py
```

## Poly Haven asset pages

- Hydrant — [fire_hydrant](https://polyhaven.com/a/fire_hydrant)
- LitterBin — [metal_trash_can](https://polyhaven.com/a/metal_trash_can)
- Bench — [painted_wooden_bench](https://polyhaven.com/a/painted_wooden_bench)
- CafeSet — [outdoor_table_chair_set_01](https://polyhaven.com/a/outdoor_table_chair_set_01)
- PlanterBox01 — [planter_box_01](https://polyhaven.com/a/planter_box_01) and [potted_plant_02](https://polyhaven.com/a/potted_plant_02)
- PlanterBox02 — [planter_box_02](https://polyhaven.com/a/planter_box_02) and [potted_plant_02](https://polyhaven.com/a/potted_plant_02)
- PlanterPotClay — [planter_pot_clay](https://polyhaven.com/a/planter_pot_clay) and [potted_plant_04](https://polyhaven.com/a/potted_plant_04)
- Cabinet01 — [utility_box_01](https://polyhaven.com/a/utility_box_01)
- Cabinet02 — [utility_box_02](https://polyhaven.com/a/utility_box_02)
- PowerBox01 — [power_box_01](https://polyhaven.com/a/power_box_01)
- PlasticCrate — [plastic_crate_01](https://polyhaven.com/a/plastic_crate_01)
- WoodenCrate — [wooden_crate_01](https://polyhaven.com/a/wooden_crate_01)
- LawnChair — [plastic_monobloc_chair_01](https://polyhaven.com/a/plastic_monobloc_chair_01)
- PicnicTable — [wooden_picnic_table](https://polyhaven.com/a/wooden_picnic_table)
- TrashBag — [trashbag](https://polyhaven.com/a/trashbag)
- Manhole — [water_manhole_cover](https://polyhaven.com/a/water_manhole_cover)
- Barrier — [concrete_road_barrier](https://polyhaven.com/a/concrete_road_barrier)
- Shrub01 — [shrub_01](https://polyhaven.com/a/shrub_01)
- Shrub02 — [shrub_02](https://polyhaven.com/a/shrub_02)
- Shrub03 — [shrub_03](https://polyhaven.com/a/shrub_03)
- Shrub04 — [shrub_04](https://polyhaven.com/a/shrub_04)
