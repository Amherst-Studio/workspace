# Kit pieces (93)
Size is the piece's declared SIZE (w x h, metres); trim can extend past it. Triangles are lod0 / lod1.
Wall pieces: wall at y=0, z=0 at the bottom of the opening. Roof pieces: z=0 at the roof. Free-standing: z=0 at the ground.

| name | kind | size | tris | when to use |
|---|---|---|---|---|
| win_dh_1x1 | window | 0.92 x 1.42 | 98 / 12 | plain 1-over-1 sash, no drip cap; 1950s-2000s houses and apartments |
| win_dh_2x2 | window | 0.86 x 1.55 | 126 / 12 | 2-over-2 sash; Victorian and Italianate houses, 1850-1900 |
| win_dh_6x1 | window | 0.9 x 1.45 | 128 / 12 | 6-over-1 sash; Colonial Revival and Craftsman, 1900-1940 |
| win_dh_6x6 | window | 0.92 x 1.5 | 146 / 12 | 6-over-6 sash; the default colonial / cape window |
| win_dh_12x12 | window | 0.95 x 1.6 | 194 / 12 | 12-over-12 sash, heavy crown; Georgian and Federal houses before 1830 |
| win_dh_pair | window | 1.85 x 1.42 | 168 / 14 | two 1-over-1 sashes side by side; living rooms of later houses |
| win_casement_pair | window | 1.3 x 1.2 | 204 / 14 | pair of hinged casements; cottages, kitchens, mid-century |
| win_slider | window | 1.5 x 1.05 | 144 / 16 | horizontal slider, grey frame; 1950s-1980s ranches and apartments |
| win_awning_low | window | 0.9 x 0.45 | 74 / 12 | small high window; basements, bathrooms, garages |
| win_round | window | 0.6 x 0.6 | 350 / 28 | small round window with keystones; gables, stair halls |
| win_picture_flank | window | 2.6 x 1.45 | 220 / 16 | picture window with two narrow sashes; ranch and split-level fronts |
| win_tall_contemp | window | 0.9 x 2.4 | 74 / 14 | tall dark-framed light; contemporary houses and new buildings |
| win_arch | window | 0.9 x 1.7 | 353 / 34 | round-headed wood casing; stair window, civic and Italianate |
| win_arch_brick | window | 1.2 x 2.4 | 369 / 32 | brick-arched window; brick halls, libraries, fire stations |
| win_gothic | window | 1.1 x 3 | 369 / 20 | pointed stone lancet pair; churches and Gothic college buildings |
| win_colleg | window | 1.1 x 2.1 | 288 / 16 | 8-over-12 with flat brick arch and keystone; brick Georgian campus and town halls |
| curtain_panel | window | 1.5 x 3.8 | 66 / 22 | floor-height curtain wall bay, 1.5 wide, repeats sideways; modern campus and offices |
| ribbon_window | window | 3 x 1.5 | 132 / 16 | 3 m strip window, butts end to end; schools and offices 1950-1980 |
| clerestory | window | 3 x 0.8 | 86 / 14 | 3 m high strip of small lights; gyms, halls, garages |
| punched_window | window | 1.4 x 1.7 | 100 / 38 | window in a stone surround; modern institutional brick or stone walls |
| lab_window | window | 1.5 x 2.2 | 176 / 22 | tall dark window with sunshade; science buildings |
| dorm_window | window | 1.8 x 1.5 | 118 / 18 | wide slider with panel below and stone sill; residence halls |
| storefront_bay | window | 3 x 2.9 | 214 / 16 | 3 m aluminium shopfront bay, repeats sideways; ground floor of shops |
| win_bay | bay | 2.3 x 1.45 | 562 / 28 | three-sided bay with panelled base and hip roof; ground floor of houses |
| win_bow | bay | 2.4 x 1.4 | 423 / 47 | five-light bow on brackets; 1960s-1990s colonial fronts |
| storefront_door | door | 1.9 x 2.9 | 194 / 16 | paired aluminium doors with transom; next to storefront_bay |
| entry_glass | door | 3.6 x 2.8 | 260 / 32 | glazed double-door entrance in a stone frame; main door of large modern buildings |
| service_door | door | 1 x 2.1 | 244 / 16 | steel door with hood; backs of large buildings |
| dock_door | door | 3 x 3.2 | 244 / 24 | roll-up loading door with bumpers; loading docks (bumpers reach 0.5 m below z=0) |
| door_panel | door | 0.91 x 2.05 | 170 / 24 | six-panel house door; default front or side door |
| door_half_glass | door | 0.91 x 2.05 | 138 / 28 | nine-light over panels; back and kitchen doors |
| door_fan | door | 1 x 2.1 | 485 / 36 | Georgian door with fanlight, pilasters and pediment (3.3 m tall); Federal / Georgian fronts |
| door_sidelights | door | 1.65 x 2.05 | 332 / 32 | door with two sidelights; Colonial Revival and Greek Revival fronts |
| door_double_vic | door | 1.5 x 2.35 | 262 / 40 | paired glazed doors under a bracketed hood; Victorian houses and old blocks |
| door_patio | door | 1.8 x 2.03 | 106 / 28 | sliding glass door; rear walls onto decks |
| garage_one | door | 2.45 x 2.1 | 326 / 26 | single sectional garage door |
| garage_two | door | 4.9 x 2.1 | 582 / 26 | double sectional garage door |
| barn_slide | door | 3 x 3 | 310 / 42 | sliding barn door on a rail; Hadley barns |
| bulkhead_door | door | 1.5 x 1.7 | 68 / 36 | sloped cellar hatch, stands 1.7 m out from the wall at ground level |
| dormer_gable | dormer | 1.5 x 2.07 | 189 / 25 | gable dormer; capes and colonials |
| dormer_hip | dormer | 1.5 x 2.13 | 191 / 21 | hipped dormer; foursquares, bungalows |
| dormer_shed | dormer | 3.6 x 1.95 | 440 / 26 | wide three-window shed dormer; capes, Dutch colonials |
| cupola | dormer | 1.1 x 3.2 | 470 / 112 | louvred cupola with vane, z=0 on the ridge; barns, garages, civic roofs |
| chimney_brick | roof | 0.6 x 1.6 | 158 / 30 | one-flue brick chimney; older houses |
| chimney_wide | roof | 1.3 x 1.6 | 102 / 40 | two-flue brick chimney; large older houses and halls |
| chimney_metal | roof | 0.44 x 1.35 | 286 / 34 | stainless flue; stoves, later houses |
| vent_stack | roof | 0.26 x 0.42 | 108 / 23 | plumbing vent; any house roof |
| roof_vent | roof | 0.5 x 0.24 | 38 / 20 | square roof vent; any house roof |
| skylight | roof | 0.6 x 1.1 | 50 / 18 | flat skylight, z=0 on the roof plane; pieces cannot be pitched, so flat roofs only |
| solar_row | roof | 4.18 x 1.7 | 180 / 16 | flat row of four panels; pieces cannot be pitched, so flat roofs only unless the engine learns tilt |
| column_tuscan | column | 0.36 x 2.6 | 386 / 34 | round column 2.6 m; porches of colonial and Greek Revival houses |
| column_battered | column | 0.6 x 2.6 | 100 / 36 | tapered post on a brick pier; Craftsman bungalows |
| post_square | column | 0.19 x 2.4 | 74 / 34 | plain square porch post; default porch |
| post_turned | column | 0.17 x 2.4 | 332 / 40 | turned porch post; Victorian porches |
| entry_portico | porch | 4.8 x 5.2 | 977 / 71 | four columns and pediment, 5.2 m tall; civic and campus entrances |
| entry_canopy | porch | 5 x 3.34 | 292 / 34 | flat metal canopy on two posts; modern entrances |
| rail_straight | rail | 1.2 x 0.9 | 114 / 36 | 1.2 m white baluster rail, butts end to end; porches and decks |
| rail_modern | rail | 1.2 x 0.9 | 68 / 24 | 1.2 m dark cable-style rail; modern buildings and ramps |
| frieze_spindle | rail | 1.2 x 0.35 | 464 / 40 | spindle frieze, hangs from z=0 down 0.35; Victorian porch beam |
| lattice_skirt | rail | 1.2 x 0.6 | 72 / 10 | 1.2 m lattice under a porch floor; one-sided |
| steps_wood_3 | stair | 1.3 x 0.54 | 76 / 24 | 3 wooden risers (0.54 up, rises toward +Y) |
| steps_wood_5 | stair | 1.3 x 0.9 | 128 / 36 | 5 wooden risers (0.9 up) |
| steps_stone_3 | stair | 1.3 x 0.54 | 148 / 24 | 3 stone risers; older masonry entries |
| steps_wide_4 | stair | 4 x 0.66 | 298 / 40 | 4 m concrete steps with handrails; institutional entrances |
| bracket_cornice | trim | 0.12 x 0.5 | 66 / 14 | single scrolled bracket, 0.5 tall; Italianate eaves, repeat along them |
| shutter_louver | trim | 0.38 x 1.5 | 140 / 10 | one louvred shutter; place a pair beside a window |
| shutter_panel | trim | 0.38 x 1.5 | 58 / 10 | one panelled shutter; place a pair |
| gable_louver | trim | 0.6 x 0.75 | 158 / 18 | rectangular attic vent high on a gable |
| downspout_1st | trim | 0.08 x 2.6 | 66 / 26 | downpipe for one storey, at a wall corner |
| downspout_2st | trim | 0.08 x 5.2 | 106 / 26 | downpipe for two storeys |
| spandrel_precast | trim | 3 x 1.1 | 114 / 18 | 3 m ribbed precast panel between floors; concrete campus buildings |
| fin_concrete | trim | 0.3 x 3.8 | 42 / 10 | 3.8 m vertical concrete sun fin; repeat across 1960s facades |
| sconce | trim | 0.16 x 0.3 | 94 / 28 | lantern beside a door |
| mail_slotbox | trim | 0.3 x 0.2 | 60 / 10 | wall mailbox beside a door |
| hose_bib | trim | 0.35 x 0.35 | 248 / 22 | tap with coiled hose, low on a house wall |
| ladder_cage | trim | 0.76 x 6 | 284 / 28 | 6 m caged roof ladder on the back of a large building |
| skylight_dome | unit | 1.2 x 1.2 | 188 / 52 | domed skylight on a curb; flat roofs |
| electric_meter | unit | 0.3 x 3 | 112 / 30 | meter and conduit (1.4-3.0 m up) on a side wall |
| gas_meter | unit | 0.62 x 1.22 | 316 / 52 | gas meter and riser on a side wall at the ground |
| oil_fill | unit | 0.22 x 0.6 | 154 / 50 | oil fill and vent pipes; older houses |
| planter_box | unit | 0.9 x 0.45 | 450 / 54 | window box; put just under a window sill |
| ac_condenser | unit | 0.95 x 1 | 218 / 58 | ground condenser beside a house |
| propane_tank | unit | 1.5 x 0.8 | 256 / 56 | horizontal tank near a rural house |
| woodpile | unit | 2.4 x 1.62 | 660 / 52 | stacked firewood under a lean-to, against a wall |
| shed_small | unit | 2.4 x 2.9 | 58 / 30 | garden shed; origin is its back wall, it extends 3 m toward -Y |
| rtu_small | unit | 2.2 x 1.4 | 66 / 30 | small rooftop air unit; flat roofs |
| rtu_large | unit | 5.5 x 2.2 | 90 / 42 | large rooftop unit; flat roofs of large buildings |
| penthouse | unit | 6 x 4 | 96 / 24 | 6 x 4 m mechanical room; large flat roofs |
| cooling_tower | unit | 3.2 x 3.2 | 406 / 50 | 3 m cooling tower; labs and big campus roofs |
| duct_run | unit | 2.8 x 1.8 | 112 / 56 | L-shaped duct on feet; flat roofs |
| exhaust_fan | unit | 0.9 x 0.9 | 368 / 55 | mushroom fan; kitchens, labs |
| vent_row | unit | 2.2 x 0.7 | 292 / 58 | four capped vents on a curb; flat roofs |
| antenna_mast | unit | 1 x 1 | 128 / 26 | 4 m antenna mast; a few tall roofs |
