# car/gt-race-car

How this asset came to be, newest version last. Each version's folder holds the asset (`files/`),
the scripts that made it as they were (`scripts/`), what was asked for (`brief.md`) and pictures.

## v1  (2026-11-19, for racing)

First pass: a GT race car modelled by script in Blender (body lofted from sections, arches, aero, wheels and slicks, glass, cage, seat, two liveries); 76,807 triangles. Its first judge told it apart from GT7 and Forza and listed twelve things (games/racing/SCORE.md, 'The car again'). The working folder target/gtcar holds every try (a to h).

- Made by: `<repo>/games/racing/tools/gtcar.py`, `<repo>/games/racing/target/gtcar/block_body.py`, `<repo>/games/racing/target/gtcar/block_details.py`, `<repo>/games/racing/target/gtcar/block_livery.py` (repository at 5e730ea 2026-11-19T13:51:42+05:30 (with uncommitted changes))
- What was asked for: `v1/brief.md`
- Files: 4, 3,643,519 bytes
  - `gt/gtcar.glb` (2,786,468)
  - `gt/gtcar_shadow.glb` (70,920)
  - `gt/livery_blue.jpg` (400,032)
  - `gt/livery_red.jpg` (386,099)

## v2  (2026-11-19, for racing)

Second pass, after the first judge said no to the shell (told apart; first: the tail a flat slab with pictogram lamps, a comb for a diffuser and no tyre showing; then spinning wheels smeared by the blur of motion, matt paint, clear glass, painted-on vents, a vague nose, giant weave, a sparse livery, no cockpit from the driver's eye). This version: a curved tail with the tyres showing, lamp units under lenses, pipes in an opening, a diffuser of strakes; small grey sidewall lettering and Blur stand-ins for the wheels at speed; dark glass and a fuller cabin; vanes in the vents; a denser livery at 4096; 83,089 triangles. sheet.jpg is version 1 in the game, sheet-c.jpg this one. Its own judge is still to come.

- Made by: `games/racing/tools/gtcar.py` (repository at a1b5478 2026-11-19T18:19:36+05:30)
- Run as: `/Applications/Blender.app/Contents/MacOS/Blender --background --python games/racing/tools/gtcar.py -- games/racing/app/assets/gt`
- What was asked for: `v2/brief.md`
- Files: 4, 5,870,855 bytes
  - `gt/gtcar.glb` (3,473,664)
  - `gt/gtcar_shadow.glb` (69,804)
  - `gt/livery_blue.jpg` (1,223,866)
  - `gt/livery_red.jpg` (1,103,521)

## v3  (2026-11-19, for racing)

As version 2 but the sun strip dark from inside. The picture is this version in the game after its second judge (told apart; first: paint, carbon and glass flat, mirroring nothing; then opaque glass, dull lamps, a blocky cockpit, a soft livery at distance; SCORE.md has its answer whole), with the game's answers in: a ground in the light's cube, glass that shows the cabin, lenses lit with the brakes.

- Made by: `games/racing/tools/gtcar.py` (repository at 2da9446 2026-11-19T18:55:58+05:30)
- Run as: `/Applications/Blender.app/Contents/MacOS/Blender --background --python games/racing/tools/gtcar.py -- games/racing/app/assets/gt`
- What was asked for: `v3/brief.md`
- Files: 4, 5,871,575 bytes
  - `gt/gtcar.glb` (3,474,384)
  - `gt/gtcar_shadow.glb` (69,804)
  - `gt/livery_blue.jpg` (1,223,866)
  - `gt/livery_red.jpg` (1,103,521)

## v4  (2026-11-20, for racing)

the field of eight: six more liveries (2048 square) and their drivers; red, blue and the model unchanged

- Made by: `games/racing/tools/gtcar.py`, `games/racing/tools/props.py` (repository at c7a0dc2 2026-11-20T03:46:57+05:30 (with uncommitted changes))
- Run as: `Blender --background --python games/racing/tools/gtcar.py -- <out>; Blender --background --disable-autoexec --python games/racing/tools/props.py -- <props> <human_base_meshes_bundle.blend> driver_23 driver_31 driver_4 driver_55 driver_90 driver_61`
- What was asked for: `v4/brief.md`
- Files: 16, 9,084,767 bytes
  - `livery_yellow.jpg` (428,659)
  - `livery_green.jpg` (460,304)
  - `livery_white.jpg` (361,215)
  - `livery_black.jpg` (427,907)
  - `livery_pink.jpg` (418,291)
  - `livery_teal.jpg` (440,348)
  - `livery_red.jpg` (1,103,521)
  - `livery_blue.jpg` (1,223,866)
  - `gtcar.glb` (3,474,384)
  - `gtcar_shadow.glb` (69,804)
  - `driver_23.glb` (112,724)
  - `driver_31.glb` (112,756)
  - `driver_4.glb` (112,744)
  - `driver_55.glb` (112,756)
  - `driver_90.glb` (112,752)
  - `driver_61.glb` (112,736)

## v5  (2026-11-20, for racing)

V12, the rear remade as the games make one: a band cut across the tail with a carbon frame and wire mesh, lamp units built from the inside (housing, chrome walls, a light-guide blade, five brake blocks, an amber block, a glass cover), the maker's plate, a rain lamp of dots, shut-lines cut as real grooves (engine cover's edges, bumper joint), fasteners, wing brackets, a rear screen with the cage's stays and an airbox under it. 88,884 triangles (was 83,089), 3.78 MB (was 3.47). Not judged yet. Own reading: the mesh still reads as a flat dark panel, the lens shows no highlight, the rear screen is hidden under the wing from the near chase view.

- Made by: `<repo>/games/racing/tools/gtcar.py` (repository at cc3bc37 2026-11-20T11:23:13+05:30 (with uncommitted changes))
- Run as: `Blender -b -t 4 --python games/racing/tools/gtcar.py -- games/racing/app/assets/gt`
- What was asked for: `v5/brief.md`
- Files: 10, 8,714,450 bytes
  - `gtcar.glb` (3,776,408)
  - `gtcar_shadow.glb` (77,584)
  - `livery_red.jpg` (1,103,942)
  - `livery_blue.jpg` (1,223,611)
  - `livery_yellow.jpg` (428,161)
  - `livery_green.jpg` (459,477)
  - `livery_white.jpg` (360,752)
  - `livery_black.jpg` (427,266)
  - `livery_pink.jpg` (417,807)
  - `livery_teal.jpg` (439,442)

## v6  (2026-11-20, for racing)

V12 third try, one piece: the tail panel and lamp units with depth (modelled mesh bars, a bay with silencer and cross-member, pipes through a heat shield, lamp units with bezel, bowl, blocks, domed lens LampLens). Needs the page's effects.rs lamps of the same commit.

- Made by: `<repo>/games/racing/tools/gtcar.py` (repository at 228f11a 2026-11-20T13:19:37+05:30 (with uncommitted changes))
- Run as: `sh games/racing/target/eye5/car/run.sh v3 (Blender -b -t 4 --python games/racing/tools/gtcar.py -- <out-dir>)`
- What was asked for: `v6/brief.md`
- Files: 10, 8,888,809 bytes
  - `gtcar.glb` (3,951,312)
  - `gtcar_shadow.glb` (77,812)
  - `livery_black.jpg` (427,224)
  - `livery_blue.jpg` (1,222,894)
  - `livery_green.jpg` (459,544)
  - `livery_pink.jpg` (417,807)
  - `livery_red.jpg` (1,103,942)
  - `livery_teal.jpg` (439,361)
  - `livery_white.jpg` (360,752)
  - `livery_yellow.jpg` (428,161)

## v7  (2026-11-20, for racing)

Three shapes from one body (kits under ShapeA, ShapeB, ShapeC), eight liveries in four layouts with a title sponsor each, no livery inside the glb, the tail tucked under with a straight-bladed diffuser; branch eye10-body at f61ac4f, before it is merged with the wheels' and the paint's helpers

- From: made here by script in Blender 5.1; nothing fetched
- Licence: the project's own
- Made by: `games/racing/tools/gtcar.py` (repository at f61ac4f 2026-11-20T20:36:26+05:30)
- Run as: `tools/blender1.sh --background --python games/racing/tools/gtcar.py -- <out dir>`
- What was asked for: `v7/brief.md`
- Files: 10, 7,536,966 bytes
  - `gtcar.glb` (2,961,528)
  - `gtcar_shadow.glb` (75,224)
  - `livery_black.jpg` (397,350)
  - `livery_blue.jpg` (1,236,179)
  - `livery_green.jpg` (332,157)
  - `livery_pink.jpg` (417,632)
  - `livery_red.jpg` (1,103,786)
  - `livery_teal.jpg` (353,994)
  - `livery_white.jpg` (316,094)
  - `livery_yellow.jpg` (343,022)

## v8  (2026-11-20, for racing)

v7: the wheels remade (barrel, lip and hub never turned; ten ridged spokes; three stand-ins for speed as a shutter leaves them, blended; a dark well; a slick with a squared shoulder and a scrubbed band). 85,677 triangles (v6 91,773). Branch eye10-model 5b5669d.

- Made by: `games/racing/tools/gtcar.py` (repository at 7b11a2a 2026-11-20T21:28:48+05:30)
- Run as: `tools/blender1.sh --python games/racing/tools/gtcar.py -- games/racing/app/assets/gt --only red`
- Files: 1, 3,842,180 bytes
  - `gtcar.glb` (3,842,180)

## v9  (2026-11-20, for racing)

The tail's face made from tail_y (rows of its own in the cage: a crown that wraps, a lean, the deck's edge rolling into it; before, the body was a plane and the lamps stood 5 to 13 cm behind it), and LampSpill/RoadSpill sheets under each shape for what the rear lamps throw (lit by effects.rs lamps of the same commit); branch eye10-body at 996b69a, before it is merged with the wheels' and the paint's helpers

- From: made here by script in Blender 5.1; nothing fetched
- Licence: the project's own
- Made by: `games/racing/tools/gtcar.py`, `games/racing/target/tailcar.sh`, `games/racing/target/eye10t/tail.sh` (repository at 996b69a 2026-11-20T21:35:45+05:30)
- Run as: `bash games/racing/target/tailcar.sh page (tools/blender1.sh --background --python games/racing/tools/gtcar.py -- <out dir>)`
- What was asked for: `v9/brief.md`
- Files: 10, 7,660,972 bytes
  - `gtcar.glb` (3,093,872)
  - `gtcar_shadow.glb` (75,656)
  - `livery_black.jpg` (396,373)
  - `livery_blue.jpg` (1,233,296)
  - `livery_green.jpg` (330,969)
  - `livery_pink.jpg` (416,067)
  - `livery_red.jpg` (1,102,148)
  - `livery_teal.jpg` (353,475)
  - `livery_white.jpg` (316,094)
  - `livery_yellow.jpg` (343,022)

## v10  (2026-11-20, for racing)

As the version before it (the tail's face made from tail_y; LampSpill and RoadSpill sheets under each shape) with the road's sheet 10 cm over the car's ground; needs effects.rs lamps of branch eye10-body at 1d65e4c; before it is merged with the wheels' and the paint's helpers

- From: made here by script in Blender 5.1; nothing fetched
- Licence: the project's own
- Made by: `games/racing/tools/gtcar.py`, `games/racing/target/tailcar.sh`, `games/racing/target/eye10t/tail.sh`, `games/racing/target/eye10t/judge.sh` (repository at 1d65e4c 2026-11-20T22:04:53+05:30)
- Run as: `bash games/racing/target/tailcar.sh page (tools/blender1.sh --background --python games/racing/tools/gtcar.py -- <out dir>)`
- What was asked for: `v10/brief.md`
- Files: 10, 7,660,972 bytes
  - `gtcar.glb` (3,093,872)
  - `gtcar_shadow.glb` (75,656)
  - `livery_black.jpg` (396,373)
  - `livery_blue.jpg` (1,233,296)
  - `livery_green.jpg` (330,969)
  - `livery_pink.jpg` (416,067)
  - `livery_red.jpg` (1,102,148)
  - `livery_teal.jpg` (353,475)
  - `livery_white.jpg` (316,094)
  - `livery_yellow.jpg` (343,022)

## v11  (2026-11-20, for racing)

V12, the eye's tenth builder, helper C (branch eye10-model, on the bodies' and wheels' helpers' merge): front lamps built from the inside (bed, three projectors, light guide, LampLens), wiper, modelled window net, cabin that glows a little, pod mirrors on blades, broad dive planes, carbon roof scoop with a mouth, standing spokes one crowned skin; 91,576 triangles, 3.00 MB

- From: made here by script in Blender 5.1; nothing fetched
- Licence: the project's own
- Made by: `games/racing/tools/gtcar.py` (repository at 6737874 2026-11-20T22:22:32+05:30)
- Run as: `tools/blender1.sh --python games/racing/tools/gtcar.py -- games/racing/app/assets/gt`
- Files: 10, 7,573,272 bytes
  - `gtcar.glb` (2,997,704)
  - `gtcar_shadow.glb` (75,224)
  - `livery_black.jpg` (397,350)
  - `livery_blue.jpg` (1,236,179)
  - `livery_green.jpg` (332,157)
  - `livery_pink.jpg` (417,632)
  - `livery_red.jpg` (1,103,916)
  - `livery_teal.jpg` (353,994)
  - `livery_white.jpg` (316,094)
  - `livery_yellow.jpg` (343,022)

## v12  (2026-11-20, for racing)

the merged car of the tenth builder of the eye's track: three shapes, wheels in parts, the tail's face, front lamps, cabin; the build panel 16 judged (adac44e)

- Made by: `games/racing/tools/gtcar.py`, `games/racing/tools/props.py` (repository at efaa313 2026-11-20T23:26:29+05:30 (with uncommitted changes))
- Run as: `bash games/racing/target/eye10/car.sh page`
- What was asked for: `v12/brief.md`
- Files: 10, 7,699,939 bytes
  - `gt/gtcar.glb` (3,129,848)
  - `gt/gtcar_shadow.glb` (75,656)
  - `gt/livery_black.jpg` (396,457)
  - `gt/livery_blue.jpg` (1,234,508)
  - `gt/livery_green.jpg` (331,656)
  - `gt/livery_pink.jpg` (416,574)
  - `gt/livery_red.jpg` (1,102,107)
  - `gt/livery_teal.jpg` (353,766)
  - `gt/livery_white.jpg` (316,348)
  - `gt/livery_yellow.jpg` (343,019)

## v13  (2026-11-21, for racing)

Mirrors on an upright arm in the pod's paint, planted in the wing top (they floated 5 cm over it on a carbon blade that ended in the air)

- Made by: `games/racing/tools/gtcar.py` (repository at 44a2239 2026-11-21T13:21:33+05:30 (with uncommitted changes))
- Run as: `tools/blender1.sh --python games/racing/tools/gtcar.py -- <out-dir>`
- Files: 1, 3,129,024 bytes
  - `gtcar.glb` (3,129,024)

## v14  (2026-11-21, for racing)

Car 7's livery with the owner's names: SATYAM (driver) on the tail's band and roof rail, MIXAR as title sponsor (wing, flap, bonnet, sills, sun strip); only livery_red changed, the model and the other seven liveries as in v12/v13

- Made by: `games/racing/tools/gtcar.py`, `games/racing/tools/compress.py` (repository at b2af46f 2026-11-21T15:38:00+05:30 (with uncommitted changes))
- Run as: `tools/blender1.sh --python games/racing/tools/gtcar.py -- <out-dir> --only red [--check <dir> --views chasenear,rearclose,top,side --no-blue]; python3 games/racing/tools/compress.py --only gt/livery_red`
- What was asked for: `v14/brief.md`
- Files: 2, 1,599,157 bytes
  - `livery_red.jpg` (1,078,933)
  - `livery_red.ktx2` (520,224)

## v15  (2026-11-21, for racing)

Car 7's livery without a driver's name: the tail's band plain between its two roundels and the roof rail's driver line left out, for the page to draw each player's own name there (name.rs); MIXAR stays. Only livery_red changed; the model and the other seven liveries came out byte for byte as in v12 to v14. The in-game pictures show the name as the page draws it (SATYAM, MAXIMILIAN, JO, and after a blow on the tail).

- Made by: `games/racing/tools/gtcar.py`, `games/racing/tools/compress.py` (repository at b429679 2026-11-21T16:38:03+05:30 (with uncommitted changes))
- Run as: `tools/blender1.sh --python games/racing/tools/gtcar.py -- <out-dir>; python3 games/racing/tools/compress.py --only gt/livery_red.jpg (then bc/list.txt put back as it was)`
- What was asked for: `v15/brief.md`
- Files: 2, 1,582,616 bytes
  - `livery_red.jpg` (1,069,546)
  - `livery_red.ktx2` (513,070)
