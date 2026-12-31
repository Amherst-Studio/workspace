# Street evidence

These checks use the project's east/south metre frame. The topology is inferred from shared vertices, so a divided intersection can have multiple entries. A state signal point represents a site. The 2009 municipal sign points carry no labels. A close match in either dataset is a reason to inspect a location.

Use Python 3.11 or newer from the workspace root. The pole reader additionally needs Python GDAL bindings. Use an external work folder for the output and an existing Overpass JSON extract following the query in furniture.py. On the Amherst Mac run under the amherst-ssd launcher.

```sh
tools_dir=town/tools/streetsurvey
rules=Unity/Assets/Resources/RoadRules.json
python3 -B -m unittest discover -s "$tools_dir"
python3 "$tools_dir/junctions.py" --root . --out "$out"
python3 "$tools_dir/controls.py" --rules "$rules" --massdot "$massdot_geojson" > "$out/controls.json"
python3 "$tools_dir/poles.py" --rules "$rules" --lpk "$municipal_basemap" --out "$out/poles.json"
python3 "$tools_dir/signs.py" --rules "$rules" > "$out/signs.json"
python3 "$tools_dir/furniture.py" --osm "$osm_json" --out "$out/StreetFixtures.json" > "$out/review.json"
```

Compare the proposed fixtures with Unity/Assets/Resources/StreetFixtures.json and check the source timestamp, withheld IDs and coverage before replacing the resource. Keep OpenStreetMap IDs and attribution. Do not replace a complete set with a partial area or treat absent tags as proof of removal. The game rejects a placement that fails the local clearance checks. It never searches for a nearby substitute point.

Street and pole suggestions are review data only. Do not feed them directly to RoadRules. Check the identity, sign message, approach side and current location against independent evidence. A reviewed surveyFits entry needs kind (signs, oneWay, marker or bars), zero-based index, original physical base old, corrected pos, unique source fid and approved set to true. Both coordinate pairs are in map metres. The loader rejects changes over two metres, stale rows and protected assemblies. Retain the original stop lines and phases. Run AmherstEditor.StreetEvidenceCheck.Run in a dedicated batch Unity project with restored assets after changes.

## Sources

- [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. StreetFixtures.json is a transformed, filtered database of bench and fire hydrant nodes. It is available under the same license.
- [Town of Amherst 2009 landbase](https://www.arcgis.com/home/item.html?id=8ac63f8b93674729b2c7c0a3bb53ac39), Town of Amherst, UMass Amherst and Infotech Enterprises Ltd., CC BY 4.0. Coordinates reprojected from TOA09_INFRA.
- [MassDOT public signal inventory](https://gis.massdot.state.ma.us/arcgis/rest/services/Assets/SignsSignals/MapServer/0). The service covers state facilities.
