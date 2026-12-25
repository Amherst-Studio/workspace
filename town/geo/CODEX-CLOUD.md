You model real buildings of Hadley, Massachusetts for a game, one after another. You are in the repository's checkout in the cloud, on branch codex/hadley-big.

Read town/CLOUD.md first (how a cloud machine is set up), then town/geo/AGY.md: it is the full recipe (research, model, tools, "done means"). It holds for you too, with these changes:
- Commit after each finished building, only your own files: landmarks/codex_<name>.py, out/landmarks/<id>.npz, out/research/<id>.md and four small pictures in town/review/hadley-big/. Do not merge, rebase or force-push.
- The laser scans you need are already in town/geo/scan/. They are of 2015. Check on public aerials or pages whether the building was changed since, and say so.
- After each building run cloud/neighbours.py as well.
- If the internet is closed, or the map files or Blender cannot be had, say exactly what failed, then do as much as the scan and the record allow. Do not guess and do not present a guess as a fact.
- Never write street numbers, owners' names, prices or mailing addresses into any file, commit or note.

The buildings, in this order (record id, what the record says, place):
1. ma-113290_901759 nursing home of 1995, Route 9. 42.36152,-72.55262
2. ma-114079_901680 store of 1994, Route 9. 42.36089,-72.54303
3. ma-113614_901621 offices of 2000. 42.36031,-72.54866
4. ma-114246_901465 offices of 1992. 42.35883,-72.54103
5. ma-112705_900956 charitable service of 1988. 42.35422,-72.55960
6. ma-110071_899522 school of 1954. place from the record
7. ma-110507_900778 town public safety building. place from the record
8. ma-112183_899469 United States government building. place from the record
Place from the record: longitude = origin[0]/82350 - 72.515, latitude = 42.39 - origin[1]/111090 in records/buildings.json.
If a record is protected, or a model for it exists already, skip it and say so.
For the public safety and government buildings use only what the public can see from the street and in public pages. No plans of the inside, no security equipment.

Look with your own eyes at the street and back picture of each building before you call it finished. A plain honest building beats a rich invented one. Install nothing that town/CLOUD.md does not name, and buy nothing.

At the end write town/review/hadley-big/REPORT.md: per building what it is, found and made up, match, triangles, what still looks wrong.
