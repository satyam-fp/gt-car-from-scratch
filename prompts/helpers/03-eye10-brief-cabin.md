# Front lamps, glass and what is behind it, the driver, small parts (helper C)

Read `brief-common.md` beside this file first; it holds the rules.
Your worktree: <repo>
(branch `eye10-model`), your port 7899 (a page is served there already;
the worktree has a `games/racing/target/build.sh`).
Also read: `docs/MAKING_ASSETS.md`, "A race car, from behind" (from
"### The method" to the end of the car's sections: two helpers before
you added "Three shapes from one body" and the wheels' part); in
`games/racing/tools/gtcar.py` its head and the functions you change.

**First, before anything of your own:** your branch now holds two
helpers' work merged an hour ago and never yet built together (three
shapes of car as kits `ShapeA/B/C` with new liveries; the wheel in
parts with three stand-ins). The assets in your worktree are the
wheels' helper's alone. Run the merged `gtcar.py` once for all eight
liveries into `app/assets/gt`, make the twins again
(`games/racing/tools/compress.py --only gt/`), build, and look at the
page (`cars.sh c0 7899 '' grid`): three shapes on the grid, wheels with
spokes, every car in its own livery, nothing missing. Write what you
found in one or two lines to `M/games/racing/target/eye10/merged-ok.md`
(or what is broken, and mend it if it is small). Then your piece.

## Your piece, in the critic's order

- **Front lamps** (its 7: "white claw-strokes on the wing: no housing,
  lens or depth"; "(d) ... The front lamps must be rebuilt as a housing
  with elements behind a lens"): the way the tail's lamps were made
  depth first (`tail_lamps`, `lamp_space`, `emit`): a housing cut into
  the wing, a dark bezel, lit elements, a chrome bed, a lens that
  carries a highlight (`LampLens`). The wheels' helper left them
  because they hang on `body_cage`'s notes: those are settled now.
- **The windscreen, the side glass and what is behind them** (6: "The
  windscreen reads as absent: an open cage and a helmet, no sky on
  glass, no wiper"; 12: "Side glass is a crude thick black net with no
  cabin behind it"; "(c) ... a banner and wiper, a rear screen, and a
  cabin lit enough to show seat and helmet through it"): the modelled
  parts only (a sun strip that reads as a banner with the car's title
  on it, a wiper, a finer net or none, a cabin with tone enough to be
  seen: a recess deeper than 10 cm draws black in this page unless its
  material glows a little). The glass's own material and what it
  mirrors is helper P's (`app/src/mirror.rs`, `probes.rs`): leave it.
- **The driver** (15: "a blank white helmet: no visor, hands or wheel";
  "(f) ... a visor, a helmet design and hands on a wheel").
- **Small parts** (13: "wedge mirrors on stalks, bent-rod canards, fat
  tow hooks, drawn panel lines"; 14: "A pale dome above the engine
  cover in chase reads as neither roof, scoop nor helmet").
- **The standing wheel's spokes**, if there is room: the wheels' judge
  said "built of straight flat pieces with steps and kinks ... folded
  card, not cast metal" (`wheel_meshes`: smooth cast shapes; the three
  stand-ins `Streak1..3` are drawn from the spokes and must follow).

Judge each round in the page: `2-held-front34`, `2-held-wheel`,
`2-held-cabin`, `2-held-side`, `1-grid-near` and `1-grid-bumper` of
`cars.sh`, beside `r07`, `r18`, `r12`, `c02`, `c03`.

Another helper (T) is changing `gtcar.py` in its own worktree at the
same time: the tail's face (`tail_y`, `build_tail` and what they call,
`build_kits`) and `app/src/effects.rs`'s `lamps` (rear lamps). Change
nothing there; if the front lamps need a line in `effects.rs`, add a
function of your own beside `lamps`. Keep the car in the library when
it is made again (`python3 tools/keep.py car/gt-race-car ...`).
