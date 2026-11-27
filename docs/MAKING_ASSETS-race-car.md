# The method for a race car (extracted from docs/MAKING_ASSETS.md)

## A race car, from behind (the tail, lamps, rear glass, panel gaps; tyres and wheels as the chase view sees them)

Studied 2026-11-20 for racing's V12 (the critic's first of eighteen:
"the car followed is a blank slab from behind ... a flat red panel with
sticker text, two flat rectangles for lamps, no rear window and no
shut-lines"). The player looks at this from 4 to 8 m all race (the car
300 to 700 pixels wide) and from 2 to 3 m on the grid.

### The method

- **The car is many parts, each ending where the real one ends.** Gran
  Turismo 7's cars are about half a million polygons each by the
  makers' own figure, up to a million at the closest level, 270 days'
  work for one person (gtplanet.net/gran-turismo-7s-car-models-use-500000-polygons-each
  and 80.lv/articles/one-gran-turismo-7-car-takes-270-days-to-make: read
  through a search's summary, both pages refused the fetch). BeamNG's
  vehicle art manual, the one maker's modelling rulebook that could be
  opened (documentation.beamng.com/modding/vehicle/vehicle-art/modeling):
  a part that can come off or move is a separate object.
- **A panel's edge is modelled, and a shut-line is a real gap.** BeamNG's
  manual: body panels get real bevels in the mesh, not normal-mapped
  ones, "because normal maps on body panels cause reflection artifacts";
  normal-mapped bevels only where the bevel is rarely seen (underbody).
  A 3D World tutorial for a console racing game's car
  (creativebloq.com/3d/building-speed-part-two-3079561): the shut lines
  are "cut and bevelled" in the model. Forza's meshes as others have
  taken them apart: the panel's face, a 45 degree chamfer at its edge,
  and normals set by hand across it (a forum's observation, found by
  search, not a maker's statement). In `c01` and `c04` the gap is dark
  to its bottom and a few millimetres wide; at 6 m it is one to two
  pixels of dark, and it is there in every picture.
- **A lamp is built from the inside out.** BeamNG's manual: "Lights must
  be fully 3D, including: a lens; chrome material behind the light
  element." Polycount's vehicle artists (a thread found by search, the
  page refused): for a high-end racing game the inside is modelled (its
  reflector's facets baked to a normal map), lit by an emissive
  picture, with "a transparent cover just for realtime reflections".
  BeamNG's materials page (documentation.beamng.com/modding/vehicle/vehicle-art/materials):
  the lit parts have a material of their own whose glow is switched by
  the car's state (brake, tail, reverse each their own), the same in
  every other respect on and off. Read from `r13`, `r14`, `c01`, `c04`:
  the unit sits in a recess with a dark bezel; inside are several lit
  elements of different shapes (a light-guide strip that is the tail
  lamp, blocks or dots that are the brake lamp), chrome or white
  between them; the lens is clear or smoked and carries its own
  highlight; the lit parts are much brighter than the lens.
- **Glass is a thin tinted reflecting sheet with the thing behind it
  modelled.** In `c02` (Forza, a 911 GT3 R) the rear window shows the
  cage's stays and the seat; in `c04` (Gran Turismo 7, a 296 GT3) the
  opening behind the cabin shows the cage, a bulkhead and the engine's
  cover; in `c01` the cage's diagonal bars. BeamNG's materials page:
  glass is its own material with an alpha channel; its manual: materials
  are one-sided, so what is seen from inside needs its own faces.
- **Openings are open and have depth.** `c04`: the tail panel is a
  honeycomb mesh with dark behind it and the exhaust standing through
  it, its wall thick and its bore black; the diffuser's strakes are
  deep plates with mesh and shadow between; the arch is open behind the
  tyre (`c03`).
- **Fixings say race car.** `c03` and `c04`: quick-release fasteners as
  pale dots every 15 to 25 cm along each panel's edge; swan-neck wing
  mounts that are plates with a bracket at foot and head; a rain lamp
  that is a grid of dots; a tow strap; a carbon tail panel set into the
  painted body.
- **Tyres are black with a rounded shoulder and a worn band; wheels have
  spokes and a brake behind.** `c03`: the slick's tread is a matt band
  between two glossier shoulders, the sidewall's lettering in colour,
  the wheel a spoked face that blurs to a disc at speed. BeamNG's
  manual: a wheel's outer loop about 35 segments for 16 inches, baked
  from a finer model; four are drawn per car, so they are kept light.
- **The body mirrors the place.** Forza Motorsport (forza.net/news/forza-motorsport-the-most-technically-advanced-racing-game-ever-made):
  cars reflect "onto other cars ... in their own mirrors, bodywork,
  wings and brake rotors". This is the page's shading, not the model:
  see the entry on what the cars mirror when it is written.

### What gives each part here

The car is one script, `games/racing/tools/gtcar.py`, run in Blender
5.1 without a window; the page (Bevy 0.20.1, WebGPU) draws its glTF
file. What Bevy's loader reads from a glTF material (bevy_gltf 0.20.1's
source): colour, roughness, metal, normal and emissive pictures, alpha
as blend or cut-out, double-sidedness, `KHR_materials_emissive_strength`,
`_clearcoat`, `_ior`, `_specular`, `_transmission`, `_anisotropy`. The
page then changes some by name (`app/src/game.rs`: `Glass` is made a
dark premultiplied sheet that keeps its whole reflection, `Paint` gets
the car's livery; `effects.rs`: `Brakelight` and `Taillens` glow with
the brake).

- **Parts and gaps**: the body is a subdivided cage; `carve()` cuts
  into it with Blender's exact boolean, so a shut-line is a thin cutter
  (a real groove with dark walls) and a panel is a mesh of its own set
  in a cut recess with a gap round it.
- **Lamps**: a housing cut into the body, then separate meshes for the
  bezel, the reflector, the lit elements and the lens. The lit elements
  take the two names the page lights. The lens must not be `Taillens`:
  the page makes that glow all over, which is what drew the old lamp as
  "a flat glowing rectangle".
- **Glass**: a sheet of material `Glass` with the bay under it modelled.
- **Openings**: the cut-out wire picture (`Mesh`) on a sheet set back
  in the opening, dark walls behind.
- **Fixings**: small discs and plates placed by the same ray casts that
  set the other parts on the body (`Surface`).

How each was checked, and what was made, is under "Tried here".

### Tried here

2026-11-20, racing, `gtcar.py` (kept as `car/gt-race-car` v5; the old
model is v4). Before: 83,089 triangles, 3.47 MB; after: 88,884 and
3.78 MB; the frame at Turn 1 stays at the screen's 16.7 ms with either.

- **The tail's band** (`tail_cutters`, `build_tail`): one exact boolean
  cuts a band right across the tail, 7 to 12 cm deep; a carbon frame
  with a chamfered lip stands 5 mm proud round its edge (laid on the
  body as it was before the cut, by ray casts); a cut-out wire mesh
  stands 6.5 cm in. In the page the band reads at once as a recess with
  parts in it; the mesh itself reads as a flat dark panel (see gaps).
- **Lamp units** (`build_tail`): a five-sided housing standing in the
  band, a bezel, chrome inner walls, a dark floor, a light-guide blade
  round the inside (`Taillens`), five blocks on a chrome bed
  (`Brakelight`), an amber block, a cover of `Glass`. In the page under
  braking the blocks bloom and the blade glows round them: the lamp has
  a shape and parts at grid distance. The cover shows no highlight of
  its own in the page yet.
- **Shut-lines** (`groove_cutter`): thin closed ribbons laid along
  points found on the body by ray casts (the body's normal at each) and
  cut with the same boolean: 7 mm wide, 9 mm deep, dark walls. The
  engine cover's two edges run over the deck and down the tail's lip;
  the bumper's joint runs under the band. They read as lines at grid
  distance (one to two pixels), and split the lip into three panels.
- **The rear screen**: the front two thirds of the louvred cover are
  now `Glass` cells of the cage; the cabin's back wall is open above
  94 cm; under the screen are a tub, the cage's two stays with a cross,
  an airbox and two canisters. From the near chase view the wing and
  the roof's slope hide nearly all of it: what shows under the wing is
  still the louvred outlet. Not yet looked at from the far chase view
  close enough to say.
- **Fixings**: fastener heads (a low eight-sided cone, 24 triangles)
  along the band, round the screen, on the endplates; a plate under each
  wing neck's foot and a saddle on the wing; the maker's plate on
  stand-offs (its face takes its place in the livery by the tail's
  projection, `lay_uv(.., "REAR")`); a rain lamp of ten dots.
- What did not need changing: the way the body is made. The subdivided
  cage carries real gaps and set-in parts once they are cut with the
  boolean after subdivision.

Judge: none yet. The maker's own reading, the page beside `r13`, `r14`,
`c01`, `c04`: told apart still, by the mesh that shows no wires or
depth, lamps without a lens's highlight or any chrome that mirrors, flat
black tyres without a tread's band, and paint that mirrors nothing
(the page's shading, another entry).

### Gaps

- **A mesh that reads as mesh**: the wire picture's cells are 1 cm and
  vanish at 6 m; the references' honeycomb is coarser, lit on its
  edges, with pipes and structure seen dimly through it. Needs a
  coarser cut-out with a normal map, and things modelled behind it.
- **The lens's own highlight, fluting, and a reflector that mirrors**:
  the page draws `Glass` dark and its reflection needs the place's
  mirror (the other helper's piece); no normal map is made for a lens
  or a reflector here.
- **A bevel on a cut edge**: the boolean leaves a square edge; the
  frame hides the band's, the grooves' are bare. At 6 m this is under a
  pixel; at 2 m on the grid it is not.
- **Tyres from behind**: no tread band, no shoulder wear, no marbles;
  `Rubber` is one flat colour.
- **A low picture from behind on the grid, as `r13`**: not taken (the
  place of the car in the world's coordinates was not found in the time);
  Blender's `rearclose` stands in for it.
- **The other seven liveries** were written again by the same run but
  only red was looked at.
### Depth first: the third try at the tail (2026-11-20, afternoon)

The second tail's judge: "a flat upright board with parts laid on it". One
piece was made again a changed way (`gtcar.py`: `tail_mesh`, `tail_lamps`,
`tail_bay`; kept as `car/gt-race-car` v6; 91,773 triangles, 2,889 more than
v5) and judged only in the page, each round beside `c03`, `c04`, `r13`, `r14`
(`games/racing/target/eye5/car/rounds.md`).

- **Each hard part in a space of its own, then set whole by one matrix**
  (`lamp_space`, `emit`): u across, v up, w toward the follower. A lamp unit
  is straight sections in that space, placed on the chord of the tail's
  curve and leaned 5 degrees; nothing is laid on the hull by ray casts.
  Every face has its own corners, so a 4 mm chamfer keeps its own normal.
- **A mesh is modelled bars, not a cut-out picture** (`lattice`): two
  families of straight ridges at 35 degrees, 18 mm apart, 4 mm wide, each
  two faces (one looks up, one down). About 800 triangles for the whole
  band. It reads as wire at 2 m and at 8 m, in shade and in sun, where the
  1 cm cut-out picture read as a black sheet.
- **A recess deeper than about 10 cm draws black in this page, whatever
  stands in it.** The ambient occlusion takes the sky's light and the
  car's shadow hull the sun's; a metal there gets no reflection either.
  Probed with rays, the silencer and cross-member were there, 18 cm in,
  and not seen. What gives them: a faint glow of their own in the material
  (0.05 to 0.08 of white; round the silencer a picture, brightest where
  the barrel looks out at the opening). The same for a lamp's inside.
- **A lamp's glow is a picture, and its surroundings take it.** The page
  sets `Brakelight` to thirty times white; multiplied by a small picture
  (a core of 0.6 falling to 0.02 at the edge, written sRGB-encoded) only
  the core burns out and the edge is deep red. The back plate and bowl
  are the same material with coordinates in the picture's dim skirt, so
  they glow as if lit by the blocks: the layers a judge asked for.
- **A lens that shows in Bevy is a metal film.** Premultiplied glass with
  a dark colour mirrors a sixth of the sky at most (reflectance 1.0) and
  did not show over a red inside. Drawn as metal (colour 0.3, alpha 0.08,
  roughness 0.1; `effects.rs`, `lamps`, by the name `LampLens`) it carries
  a sheen and has no colour of its own to fog the lamp. The dome's crest
  is a third of the way up so most of it leans back at the sky; a camera
  above the lamp sees the ground in an upright lens.
- **A pipe is turned about its own axis with a lip**: outer wall, chamfer,
  land, chamfer, bore, bottom, each strip with its own normals; a ramp
  picture down its length for the heat stain and another for the soot.
  It comes through a round cut-out with a 14 mm gap and a sleeve.
- **The grid stands 3.7 m up**: a held camera (`look at`) at height 0.8 is
  under the ground. It moves only while the game runs: set it, unpause a
  quarter second, pause, take. The sun stands toward -x and -z, 14
  degrees up: `put 880 0` and `put 960 0` are stretches with the sun
  behind the camera (the grid is in the grandstand's shadow).

Gaps: the lens's sheen is broad and milky, not a crisp picture of the sky
(the place's cubes are coarse and the film is rough); the sun's glint on
the dome was worked out, not seen (needs the sun 5 to 60 degrees off the
car's line); the silencer is a smooth barrel; no judge has seen it yet.

### Three shapes from one body (2026-11-20, night; the tenth builder's helper B)

The critic's first: "eight cars are one body recoloured ... the field reads
as clones". What was weighed, measured on the file: a whole second body is
49,199 triangles and 1.27 MB (and a cabin, glass and arches to fit again);
a kit hung from a node is 650 to 950 triangles and 30 to 63 KB. Made as
kits (`gtcar.py`: `kit_b`, `kit_c`, `build_kits`; the page: `game.rs`,
`SHAPES`, `shapes`).

- **What changes a car's outline from behind is little geometry**: where
  the wing stands (above the roof on necks; none, with a ducktail and a
  fin; low and far back on plates from the corners) and the lamps' figure
  (blocks in two units; one bar the tail's width; two rings a side). With
  every car one grey (`?grey=1`) the three are told apart at grid
  distances by those two alone.
- **A shape is a node; the page removes the other two** before `Update`
  (a part found by `rig`, `repaint` or `lamps` and then despawned would be
  written to after it is gone). Each car then draws no more than before.
- **Every kit uses materials the car already has** (`Paint`, `Carbon`,
  `Brakelight`, `Taillens`, `LampLens`, `LampHousing`, `Reflector`): no new
  picture, no new pipeline. A lit part's glow is the lamp's small picture:
  give a block the whole picture (a hot middle) and a dim part one texel
  of its skirt (0.02, 0.02).
- **A painted kit part takes its place in the livery by the body's own
  projections** (`lay_uv(o, "body")`, or `"wing"` with `NOTES["wing"]` set
  to that wing): the livery is painted once per scheme from the one body's
  places, and a part standing where the body is not takes the flat view's
  colours there. Keep a second wing inside the WING panel (chord 0.36 m,
  half span 0.95 m at most) or it paints over the screen's banner.
- **The livery inside the car's file is dropped** (1.0 MB): the paint is
  white in the file; Blender's exporter still writes the coordinates.
- **The grid's order is not `FIELD`'s**: from the front blue or yellow,
  green, white, the player, black, teal, pink. Look before saying which
  car stands beside which. And looking along +z, +x is on the LEFT.
- The tail's form in the same sitting: `tail_y` tucks the bumper 10 cm
  under below the band (not at the corners: `round_ends` moves the last
  three sections by the same offset and they cross past about 0.3 m);
  the diffuser's blades are flat plates with a level foot, a carbon roof
  and a trailing lip; the wing's elements are aerofoils (`aerofoil`) and
  its endplates 6 mm.

Gaps: the upper fascia is still one plane between the band and the deck;
the fin of B is a line from straight behind (it tells from the side); no
bloom or spill was added to any lamp; whole second bodies (roofline, tail
height in the body itself) were not made, by their price.
### The turning wheel and the slick (2026-11-20, night; the eye's tenth builder, helper W)

The critic of the cars: "turning wheels are smooth dark dishes with a red
dot and a yellow smear: toy hubcaps, no spoke streaks, no bright rim lip";
"rear tyres from behind are grey-tan matte cylinders ... nothing says they
turn"; "standing wheel: thin twisted ribbon spokes". What was found and
made (`gtcar.py`: `wheel_meshes`, `tyre_section`, `tyre_picture`,
`small_picture`; `app/src/game.rs`: `rig`, `seen_turning`, `stages`,
`at_speed`):

- **How the games draw a wheel at speed.** A wheel has a second object,
  shown in place of the spokes above a speed: a dish with a picture of
  the spokes already smeared round (Assetto Corsa's cars name it
  `RIM_BLUR_xx` beside `RIM_xx` in the wheel's node, by the modders'
  threads on overtake.gg and gtplanet.net; some cars swap the picture
  again at higher speeds). BeamNG's is a post-process that smears the
  wheel's own pixels round its hub. Read from `c03` and `r16`: what is
  the same all the way round stays sharp (the lip, the stripe on the
  wall, the nut's glint, the caliper behind); the spokes are soft fans
  that still show their count at low speed and close to an even disc at
  high; the disc and caliper are seen through them.
- **The picture is the shutter's.** A spoke seen for a 180 degree shutter
  at 60 frames a second is drawn out over (speed / tyre radius) / 120
  radians: 21 degrees at 60 km/h, 41 at 120, 86 at 250. Each stand-in is
  one pair of spokes in polar coordinates (64 by 64, repeated five times
  round), box-blurred over that arc; its alpha is the share of the time
  a spoke covers the place. Three of them (22, 50 and all round), faded
  one into the next: the next comes in whole before the last goes out.
- **What is the same all the way round is made once and never turned**
  (`...Barrel`: barrel, lip, hub). A part turned at the wheel's own rate
  moves half way round between frames, and the page's blur of motion
  smears along that. So nothing turns faster than 20 radians a second
  on screen: above it the stand-ins turn at a rate that falls as the
  wheel's rises (`seen_turning`: 20 down to 3), as a wheel on film
  does, and the streaks drift.
- **A blended material from a glTF file is made a cut-out here**
  (`scenery.rs`, for leaves: every material that is not opaque becomes
  `Mask(0.4)`). The stand-in before this one was drawn so, and that is
  why it was a dark dish; the first try of these drew as hard-edged
  petals. `Streak*` is excepted by name there.
- **A slick from behind is tone and section.** The section is a wall
  that bulges 6 mm past the tread, a squared quarter-round shoulder
  (a superellipse of 2.7, 56 by 81 mm) and a tread crowned by 2.5 mm,
  with the section's own normals written to both meshes that meet at
  the wall's top (`set_turned_normals`), so they shade as one. The low
  sun behind the camera lights the tyre's back face head on and the
  road at a slant (a quarter of it): rubber at its true 2 % reads as
  pale as the road. The picture is painted darker than true for that.
- **The barrel's inside is dark, matt and closed behind.** As the
  wheel's own bright metal it mirrored the sky and the kerb, and behind
  the see-through streaks the wheel read as "an empty bright bowl" (the
  piece's judge); the stand-in before it had been nearer the references
  in tone only because it was a dark cut-out. With the well dark the
  streaks have something to be paler than.
- **Triangles**: a wheel was about 6,400 (two whole tyres, two rims);
  it is 4,900: the tyre's lettered wall alone has a stand-in, the tread
  is one mesh whose picture is already drawn out round it.

### The tail's face, and what the lamps throw (2026-11-20, late night; the tenth builder's helper T)

The critic's third and eighth: "a flat upright wall"; "no bloom, no spill
on body or road, a small step under braking". `gtcar.py`: `tail_y`,
`round_ends`, `body_cage` (TAIL_ROWS), `lamp_spill`, `spill_outlines`;
the page: `effects.rs`, `lamps`. Kept as `car/gt-race-car` v10.

- **A function that parts are set by is nothing unless the surface is
  made from it.** `tail_y(x, z)` said the tail was crowned and leaned;
  the cage's tail was six tall quads with corners only at the floor and
  the deck, so the body was a plane leaning the wrong way (its top
  furthest back) and the lamps, mesh and frame, all set by `tail_y`,
  stood 5 to 13 cm behind it. Rays against the body beside the function
  (a table of y by x and z, twenty lines of script) showed it in one
  run; three tails had been judged "flat" without it. The face now has
  five rows of its own between foot and deck, each point on `tail_y`,
  and the body follows it to about a centimetre.
- **Sections drawn up to a face keep their order if each is moved in
  proportion** (`y' = from + (y - from) * (face - from) / (end - from)`),
  whatever the face's wrap; moved by one offset times a smooth step they
  cross once the offset passes two thirds of the distance between them.
- **What reads as form from the chase view is the side view more than
  the plan.** 20 cm of wrap at the corners is 5 cm on the screen from
  12 degrees above. The deck's edge rolling into a face that leans 18
  to 28 degrees (no crease along it, the deck falling 3.5 cm to its
  edge, crowned 4.5 cm across) gives a band of sky along the tail's top
  in shade and a line of sun on it in sun; the foot tucked 10 cm under
  goes dark. Remove a kick at a deck's end before anything else: it
  draws a hard top to the wall.
- **Lamp spill without a light: sheets whose corners say how bright.**
  Rings round each lit figure (0, 3, 7.5, 14, 24 cm out: 1, 0.55, 0.24,
  0.07, 0), laid 6 mm proud of the body before its cuts and, inside the
  band, just before the mesh; a patch on the ground behind lit as
  `dy * h / r^4` from the figures' edges. The first texture coordinate
  is the brightness, read through a 64-texel ramp (kept off the
  picture's ends: a repeating sampler mixes the first texel with the
  last). In the file the material is white with alpha 0 (nothing, in
  any scene that does not know it); the page makes it unlit, added
  (`AlphaMode::Add`, which is the premultiplied pipeline the lens
  already uses: none new), unfogged, and sets its colour only when the
  brake changes. The ghost's are hidden.
- **Thrown light is judged at a tenth of the first guess.** At 1.2
  (tail) and 0.4 (road) of white the tail was washed red and the road
  carried a blot; 0.35 on the tail reads as the lamps' bloom, 0.04 on
  the road as a faint red under the tail. Measure a faint thing (a
  patch's mean colour with and without, at several places down the
  frame) instead of looking for it in a small picture: the first
  measure was taken at one place and missed that the patch, 3.5 cm over
  the car's own ground, was under the page's road near the car (the
  car stands a little low and nose down) and showed only at its far
  end. It lies 10 cm up now: 9 to 28 levels of 255 by the tail, 2 at
  the frame's foot.

Gaps: the band is still a rounded rectangle in one depth (no second
layer, no set-in pipes' surround); the lamp units are on chords of the
crown, not bent with it; the road's patch is flat in the car's frame
(it lifts with the tail under braking, a few centimetres); the fin of
shape B is still a line from straight behind; `gtcar_shadow.glb` is
written and loaded by nothing (each car's shadow is its own meshes').
### The front lamps, the cabin and the small parts (2026-11-20, night; the eye's tenth builder, helper C)

The critic of the cars: front lamps "white claw-strokes on the wing: no
housing, lens or depth"; "the windscreen reads as absent ... no wiper";
"side glass is a crude thick black net with no cabin behind it"; "a blank
white helmet: no visor, hands or wheel"; "wedge mirrors on stalks, bent-rod
canards, fat tow hooks"; "a pale dome above the engine cover". What was
made (`gtcar.py`: `build_faces`, `turned`, `build_aero`, `build_cabin`,
`make_materials`; `props.py`: `driver`), judged in the page on the grid
(`target/eye10/cars.sh`, `cabin.sh`) beside `r07`, `r18`, `c02`, `c03`:

- **The old front lens was never drawn.** Its material was `Lens`, a
  blended one, and the page makes every blended material of a glTF file a
  cut-out (`scenery.rs`) unless its name is one the page sets itself. The
  lamp was bare strokes for that reason alone. The lens is now `LampLens`,
  the name `effects.rs` (`lamps`) makes a mirroring film: one material for
  the covers at both ends of the car, no line of Rust added.
- **A lamp on a curved wing is set by two rays, not one.** The housing is
  cage cells pushed in (`recess`), so its floor is a curved surface; the
  unit is laid out in the patch's own (t along the lamp, u across it) and
  each place is found by a ray along the patch's normal that must meet the
  floor at least 34 mm under the skin (the skin is the lens's own mesh,
  kept as a `BVHTree` before the lens is set down): a place on the rim or
  the paint answers None and nothing is stood there. What stands: a bed of
  facets stepped like a reflector's flutes (`ReflectorLit`, which glows a
  little), three projectors turned about one axis (`turned`: a dark ring,
  a chrome bowl, a lit core), a light guide, an amber block.
- **`new_object` turns every face "outward" unless told `keep=True`.** A
  part made of faces that each stand alone (`emit`, `lattice`, `turned`)
  has no outside to find, and comes out with faces culled at random in the
  page. Give such an object `keep=True` and turn its few closed solids
  yourself (`recalc_face_normals` over just their faces).
- **A cabin is a recess: it glows a little or it is black.** `Interior`,
  `Cage`, `Seat`, `Harness`, the wheel's `Suede` and the net each carry a
  glow of 0.012 to 0.05. A pale cage with a glow (0.66 and 0.05) drew its
  door bars as a white cross brighter than the helmet in every window: the
  cage is mid grey (0.30, glow 0.022) so that the helmet is the brightest
  thing inside.
- **A net is modelled webbing** (`lattice` again: diamonds of 32 mm, bars
  of 5 mm, a taped frame, about 500 triangles), red, two-sided, over the
  driver's part of the opening only. The cut-out picture's cells were 7 cm
  squares of black ribbon.
- **The helmet is one shell whose faces are given out by where they are**
  (`props.py`, `driver`): a visor across the front, a band in the suit's
  colour above it, a stripe in the trim's over the crown, white between.
  Three nested spheres had left the visor buried inside the shell but for
  a thumb's width at the front. Gloves take the brighter of the car's two
  colours; the wheel is pale suede with a mark at its top.
- **Small parts read by their outline at six metres.** A mirror as a round
  pod on an upright pylon read as "a ball on a stick": it is broad, low
  (19 by 8 cm), with its glass set in, held from its side by a flat blade.
  A dive plane 3 cm wide at its nose and 12 mm thick read as a bent rod:
  5 cm to 15 cm wide, 5 mm thin, with a fence turned up at its edge. The
  roof scoop painted in the roof's colours was "a pale dome": bare carbon
  with a lip round an open mouth.
- **A cast spoke is one skin.** The standing wheel's spokes were four
  prisms each, every prism with corners of its own and a ridge down its
  face: shaded flat piece by piece ("folded card", the wheels' judge). One
  loft of seven stations sharing their corners, a face crowned 5 mm over
  five points, flared by a third into the hub and a half into the barrel:
  the face shades as one curve and only the edge to the flank stays hard
  (`wheel_meshes`, `ring`; 1,760 triangles a car more). The stand-ins for
  speed are drawn from `spoke_half`, which is as it was.
- **Blender waits behind whoever times frames** (`blender1.sh` waits up to
  twenty minutes while a `carcost` run holds the GPU's mark): with five
  helpers each owing one cost run, a round of the car was 15 minutes of
  waiting for 10 seconds of Blender. Make every change you can foresee in
  one run.

Gaps: the lens's highlight is the broad sheen the tail's has; the bed's
flutes do not read at grid distance (it is in the housing's shade); the
banner and the glass's own reflection are as they were (the glass is the
mirror's helper's); the spokes were looked at once, at grid distance, not
close; panel lines were not touched; no judge has seen any of it.

## What a car mirrors: paint, glass, rubber and the place round them (racing, V12)

Asked by the critic of 2026-11-20 (second of eighteen): "Paint, glass and
rubber are not materials. Bodies reflect no sky, stands or road; the only
highlight is one small sun spot ... tyres turn pale grey-beige in sun."

### The method

- **A car mirrors the place it is in, not a sky.** In a race the games
  this is held against give every car cubes of its surroundings: Forza
  Motorsport (2023) mixes cube maps, screen-space reflections (wet road),
  planar ones (mirrors) and, on car bodies only, traced rays (Digital
  Foundry's review, as summarised at
  neogaf.com/threads/...forza-motorsport-on-xbox-series-x-s-the-digital-foundry-tech-review.1661971);
  Gran Turismo 7 on the first PS5 traced rays only in replays, menus and
  Scapes and raced on cubes made as the game runs ("dynamic cube maps",
  "low-resolution cube mapping": gamingbolt.com's graphics analysis, the
  Beyond3D thread on GT7), its PS5 Pro version tracing them in races too,
  "reflections now more accurately correspond to the world around you and
  update more frequently" (pushsquare.com, 2024-11, citing Digital
  Foundry). Read from those: a cube round the car that lags and is coarse
  is the kind of thing these games ship; a sky alone is not.
- **A cube is taken at a place and is right only there**: engines take
  them beforehand at many places (Unreal's reflection captures, Unity's
  reflection probes), use the nearest, and correct it for where the
  surface is inside the probe's box; for the player's car a cube is made
  anew as the game runs, a face or two a frame.
- **Each cube has smaller sizes blurred as a rough surface mirrors**
  (the split-sum approximation: Karis, "Real Shading in Unreal Engine 4",
  SIGGRAPH 2013; Bevy's own `light_probe/environment_map.rs` names it):
  the size is chosen by the surface's roughness, so rubber and road take
  a blur of the place and paint the sharp picture.
- **Paint is two layers**: a coloured base (with or without flake) under
  a clear coat that mirrors sharply, a twenty-fifth of the light head-on
  and nearly all of it at a slant (Unreal's clear coat shading model,
  unrealengine.com "Improved shading models in 4.25"; Stride's manual,
  "Clear-coat shading"; Filament's document, "Clear coat model").
- **Glass mirrors the place and shows the cabin; rubber is black**: a
  tyre gives back about 2 % of the light and its shine is weak and wide.

### What gives each part here

- **Cubes of the place**: `games/racing/tools/probes-take.sh` holds the
  game's own camera at each place (`look at`, `?lookfov=94`, a square
  page) and takes six looks with no cars, no tone mapping and no bloom
  (`?probe=take&tone=none&off=bloom,others&ev=14.3`), and
  `tools/probes.py` (numpy from Blender's Python, pictures through
  ffmpeg) makes each a cube of 128 a face with seven smaller sizes, each
  a GGX blur for its roughness, all in one JPEG of 1.1 MB. Checked: the
  tile of a cube shows the pit building on one face, the stand on
  another, sky above, road below (`target/eye2/light/take0/tile0.jpg`).
- **The nearest cube used**: `app/src/probes.rs` puts the cube nearest
  the car the camera is on in the place of the sky as what the whole view
  mirrors (the light from the sky on the scene is left alone). Checked in
  the page, on and off side by side.
- **Not given: a probe with a box, many at once.** Bevy 0.20's
  `LightProbe` with an `EnvironmentMapLight` needs arrays of textures,
  which WebGPU in a browser does not give it; it says so in
  `bevy_pbr/src/light_probe/environment_map.rs` and draws nothing. A view
  has one cube, so every car in the picture mirrors the place of the car
  the camera is on, uncorrected, and the cube changes in one step every
  8 m.
- **The two layers of paint**: Bevy's `StandardMaterial::clearcoat`,
  after a mend. As it comes it drew "a flat grey film" (`PITFALLS.md`):
  with a pass of normals drawn first (SSAO's) and no MSAA, the fragment
  shader reads the surface's normal from that pass and never sets the
  coat's (`pbr_fragment.wesl`, `LOAD_PREPASS_NORMALS`), so the coat's
  Fresnel term is 1 everywhere. `probes.rs::coat` adds the line to the
  shader's source before anything is drawn. Checked in the page: before,
  grey cars (`target/eye2/light/paints.jpg`); after, paint
  (`paints2.jpg`).
- **Rubber**: the model's numbers changed as it loads (`main.rs::tile`):
  a quarter of the shine, the wall's picture 0.7 as bright.

- **A cube drawn as the game runs** (2026-11-20, late; the critic: "one
  car-less 128-pixel cube, sky alone for most of the lap, cannot put
  road, kerbs, hoardings or the car ahead on the paint"). It can be had
  in Bevy 0.20.1 in a browser, and replaces the cubes taken beforehand
  (`?off=live` for those). `app/src/mirror.rs`, whose head says the
  parts in order:
  - a second camera on `RenderLayers` 1 only, at the waist of the car
    the game's camera is on, looks along one face of a cube a frame
    into a picture of 256 pixels in 16-bit floats; the face drawn the
    frame before is copied into the cube (`copy_texture_to_texture`)
    and each smaller size of that face is drawn from the size above
    with a blur as wide as that size's roughness mirrors (one fragment
    shader, 49 to 169 taps; a view of one size of the whole cube is
    read while a view of the next size of one face is written). A
    camera cannot draw into a cube's face directly: its target is an
    `Image`'s own view, which for a cube is the whole cube.
  - what is on layer 1: meshes of the standard and the ground's
    material 3 m long or more and 0.8 m the next way (4,632 of the
    scene's 42 thousand), and the other cars' bodies without
    their wheels; nothing else is drawn or looked at closely. The car
    the cube stands in is taken off the layer.
  - the cube's camera has the sky, the sky's light, the fog, and a sun
    of its own on layer 1 with one shadow picture reaching 90 m: without
    it the road mirrored on a car standing in a stand's shade is sunlit.
  - Bevy reads the cube at size `roughness * (sizes - 1)`: rubber and
    road take the small blurred sizes, a clear coat the sharp one.
  - every pipeline the cube's camera needs is made behind the loading
    bar: while `first.rs` carries the game's camera round the lap, this
    one looks ahead and behind in turn through a lens of 170 degrees.
  - what was looked at: three balls over the car (`?mirrorball=1`: a
    mirror, roughness 0.3 and 0.6) show road, kerbs, stand, pit
    building and sky the right way round, in sun and in shade
    (`games/racing/target/eye10p/a2/pair.jpg`).
- **The materials a mirror depends on** are set after the model loads,
  in `app/src/paint.rs` (its head says each and why). Second round
  (2026-11-20, after the first's judge: "the coat mirrors a blurred,
  shapeless surround and pays for it in colour"):
  - **Under a clear coat the colour has no mirror of its own**:
    `metallic` 0 and `reflectance` 0, the livery at 0.6 of its picture,
    half a coat at roughness 0.05 (a whole one put four tenths of
    the sky over the deck from the far chase view in shade). Measured first, with the test
    balls at roughness 0.02, 0.05 and 0.1 (`?mirrorball=1&ball0=0.02&
    ball1=0.05&ball2=0.1`): the cube had edges at all three (stand,
    seats, pit building, clouds, the road's line), and the mirrored sky
    is as bright as the sky. The grey was not the cube's: the colour's
    own layer (a quarter metal at roughness 0.5) mirrored a blur of the
    sky, whole at a slant, over the coat's sharp picture, and its wide
    lobe of the sun made the red salmon. Bevy gives a layer under a
    coat the same mirror as one in air; Filament lowers it (a coat's
    index against the base's), which for paint is nearly none.
  - **The red in numbers** (`4-sun-near` tail; `1-grid-near` tail;
    `2-held-rear34` deck): before any of it 253 105 74, 62 19 19,
    saturation 0.43; first round 221 93 66, 43 22 22, 0.12; now
    227 27 0, 55 9 9, 0.37. Hue 7 degrees in sun, 0 in shade.
  - **A mirror no sharper than a pixel can draw** (`probes.rs::coat`,
    in Bevy's shader source beside the coat's mend): the normal's
    change across a pixel is added to the roughness (Tokuyoshi and
    Kaplanyan 2019). It is what lets the coat be 0.05 and small metal
    0.2 without white specks on cars 40 m off. `?off=specaa`.
  - Carbon 0.22 of its weave under a satin coat (0.6 at roughness
    0.3); glass 0.6 opaque with `reflectance` 1.15.
  - **Glass was drawn with the normal of what stood behind it** (the
    pass of normals SSAO needs does not hold what blends, and Bevy
    reads every normal from it): mended in the same place in the
    shader (`?off=glassfix`); `PITFALLS.md` has it.
  These belong in `tools/gtcar.py` when the model is next made (Paint:
  metal 0, specular 0, coat 0.5 at 0.05; Carbon: the weave darkened,
  `coat=0.6` at 0.3, roughness 0.4; Fastener, RimLip, ExhaustTip,
  Reflector, LampHousing, WheelNut: roughness 0.2; MirrorGlass 0.12;
  Glass alpha 0.6).
- **What the cube costs in passes** (V17 counts them): the cube's
  camera is two passes (what is solid, and the copy to its picture),
  its sun's shadow one, and the smaller sizes were eight. Now three:
  the 128 and 64 pixel sizes every time a face comes, one of the six
  blurred sizes in turn (`mirror.rs::blur`; `?mirrorall=1` for eight).
  Nothing that blends or is cut out is in the cube (what blends was a
  pass of its own on the faces that held any: glass, and ground whose
  material blends), and of another car only its body. Counted from
  the browser's calls on the grid and through the start: 28.0 passes
  a frame before the cube, 39.7 and 40.0 with it as first made, 34.0
  and 34.0 now (`games/racing/target/passes.sh`, kept beside the
  pictures as `eye10/paint2-passes.sh`). `?mirrorkinds=1` lists the
  kinds of material in the cube, each a pipeline of its camera's own.

### Tried here

- 2026-11-20, racing: 34 cubes from 74 m before the line to 190 m after
  it (the grid and Turn 1), the coat mended and on (colour half a metal
  at roughness 0.35 under a coat at 0.05), rubber dulled. Pictures and the
  same with all of it off: `games/racing/target/eye2/light/`. No judge
  yet. Kept as `light/place-cubes` in the library.

### Gaps

- (Closed 2026-11-20 by the cube drawn as the game runs: the cubes
  covered one place of the lap, and no car was in any.)
- One cube for the whole view: every car in the picture mirrors the
  place of the car the camera is on, uncorrected for where it stands.
- The cube has no trees, people, grass, smoke or lamps' glow in it, the
  cars in it have no wheels, and a face is as old as six frames.
- Nothing mirrors in the road (no screen-space reflection; not looked
  into here).
- The paint has no flake and no orange peel in the coat.

