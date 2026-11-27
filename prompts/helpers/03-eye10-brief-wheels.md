# Wheels and tyres, one piece first; then lamps, glass and the cabin (helper W)

Read `brief-common.md` beside this file first; it holds the rules.
Your worktree: <repo>
(branch `eye10-model`), your port 7899.
Also read: `docs/MAKING_ASSETS.md`, "A race car, from behind" (from
"### The method" to the section's end: how the reference games make
each part, what gives it here, what was tried and each judge's words);
in `games/racing/tools/gtcar.py` its head (the first 110 lines) and the
functions you change; in `app/src/game.rs` the functions `rig` and
`at_speed`.

The car is one script, `games/racing/tools/gtcar.py`, run in Blender
without a window (`tools/blender1.sh --background --python
games/racing/tools/gtcar.py -- <out dir>`; `--only red` writes one
livery; `tools/fetch-assets.sh` has the line that makes the game's
files in `app/assets/gt`). Another helper (B) is changing the same
script at the same time, in its own worktree: the body's cage, the
aero, the tail, the liveries (`body_cage`, `build_body`, `build_aero`,
`build_tail`, `SCHEMES`, `paint_livery`). **Yours are `wheel_meshes`,
`build_wheels`, `tyre_picture`, `build_cabin`, the front lamps and the
small parts**; change nothing in B's functions, so that the two
branches merge. A third helper (P) has the paint, the glass's material
and what they mirror (`app/src/probes.rs`): leave materials' mirror and
coat to it.

## The piece, first, on the player's car alone

**The turning wheel and the tyre.** The critic: "4. Turning wheels are
smooth dark dishes with a red dot and a yellow smear: toy hubcaps, no
spoke streaks, no bright rim lip" (trackside, close, at 45 to 67 km/h);
"5. Rear tyres from behind are grey-tan matte cylinders, lighter than
the shadowed road, with no shoulder or tread face; nothing says they
turn" (near chase: where the player looks all race); "11. Standing
wheel: thin twisted ribbon spokes, a striped-texture disc, an oversized
red nut"; "(a) as made: no. Swapping to a stand-in is the right method,
but averaging it round erases what the eye wants: streaked spokes, a
sharp bright rim lip, a still caliper and disc behind, cross-faded over
two or three stages, not one switch at 30 km/h. Standing spokes need
thickness; tyres need a rounded shoulder, a tread face and near-black
rubber." Two judges of the last panel named "plain disc wheels" in
their first fault.

Find the way before making it: how do those games draw a wheel at 60,
120 and 250 km/h (the stand-in's stages, what stays sharp: the rim's
lip, the caliper, the disc's bell; what streaks), and a slick from
behind (the shoulder's curve, a matt worn band between glossier
shoulders, the wall's lettering, near-black)? `ref/car/c03.jpg`,
`r16`, `r02`, `r23`, `r24` show them; add what you find to the car's
section of `docs/MAKING_ASSETS.md` in a few lines.

Judge each round in the page: the near chase view on the grid and in
sun (`cars.sh ... grid` and `sun`: `1-grid-near`, `4-sun-near`,
`2-held-low-behind`, `2-held-wheel`), and from beside the track as the
car passes at 50 to 70 km/h and at speed (write that script: `look
apex` in the first lap, as `M/games/racing/target/panel-14/2-trackside-apex-3.jpg`
was taken; `games/racing/tools/takes.mjs` shows how). When the piece is
whole on the player's car, **stop and write an interim note** to
`M/games/racing/target/eye10/wheels-piece.md` (what was made, the
pictures to judge: the wheel turning from beside the track and the
tyres from the near chase, your build and the build before, beside c03
and r02; one sheet of them), then go on: the builder has a judge look
at it while you work.

## Then, in the critic's order, as far as you get

- **Front lamps** (7: "white claw-strokes on the wing: no housing, lens
  or depth"; "(d) ... The front lamps must be rebuilt as a housing with
  elements behind a lens"): the way the tail's lamps were made depth
  first (`tail_lamps`, `lamp_space`).
- **The windscreen, the side glass and what is behind them** (6: "The
  windscreen reads as absent: an open cage and a helmet, no sky on
  glass, no wiper"; 12: "Side glass is a crude thick black net with no
  cabin behind it"; "(c) ... a banner and wiper, a rear screen, and a
  cabin lit enough to show seat and helmet through it"): the modelled
  parts (a sun strip that reads as a banner, a wiper, a finer net or
  none, a cabin with tone enough to be seen: a recess deeper than 10 cm
  draws black in this page unless its material glows a little).
- **The driver** (15: "a blank white helmet: no visor, hands or wheel";
  "(f) ... a visor, a helmet design and hands on a wheel").
- **Small parts** (13: mirrors on stalks, bent-rod canards, fat tow
  hooks; 14: "A pale dome above the engine cover in chase reads as
  neither roof, scoop nor helmet").

Triangles: the car is 91,773 now; a wheel is drawn four times a car and
eight cars are in sight on the grid. Say what each part adds.
