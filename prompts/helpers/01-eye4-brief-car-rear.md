# The car from behind, as a model: one piece first (V12; the critic's first of eighteen) (2026-11-20, noon)

You are a helper of the builder of the racing game's look. Read, in this order, and no more
before you begin:

1. This file.
2. `<repo>/games/racing/target/eye2/brief-common.md`
   (where you are and the rules that bind every helper), **with the corrections below**.
3. The head of `games/racing/tools/gtcar.py` (lines 1 to 70: what it makes and what the game
   is given), and of `docs/MAKING_ASSETS.md` (lines 1 to 44: what an entry is; the two rows
   for a car in "Tried here").

BUILDER below is `<repo>`.

## Corrections to the common brief

- Your worktree is `<repo>` (YOURS), branch
  `eye-car`, at commit `232014e`: check `git -C YOURS log -1`. Your port is **7898**. Your
  evidence folder is `YOURS/games/racing/target/eye4/car/` (never a temporary folder).
- The games the line is held against are **Gran Turismo 7, Forza Motorsport (2023) and F1 24**.
- **Your report is your last message only. Write no report file.**
- The race has a field of eight cars, each in its own paint (`livery_*.jpg`, all written by
  `gtcar.py`), each with a driver (`props/driver_*.glb`, from `props.py`: leave them).
- **You need no cargo build to see a new model in the page.** The page loads
  `assets/gt/gtcar.glb`, `gtcar_shadow.glb` and the liveries when it starts. YOURS has a built
  page in `games/racing/app/web`; after `gtcar.py` writes into `YOURS/games/racing/app/assets/gt`,
  copy those files to `YOURS/games/racing/app/web/assets/gt/` and look. Serve with
  `python3 YOURS/tools/serve.py YOURS/games/racing/app/web --port 7898` in the background (stop
  it by its process number when you are done). Only if the page's code must change (see "The
  page's side") build with `sh YOURS/games/racing/target/build.sh`.
- Blender only through the lock: `sh BUILDER/games/racing/target/eye4/blender1.sh --python YOURS/games/racing/tools/gtcar.py -- <out-dir> [--check <pictures-dir>] [--views rearclose,chase,rear34] [--size 2048]`
  (it is `Blender -b -t 4` behind a lock, one at a time on the machine). `gtcar.py` takes about
  five seconds without `--check`; a round of check pictures takes longer.
- Looks at the page only through the lock, as the common brief says
  (`sh BUILDER/games/racing/target/eye2/page1.sh sh <your script>`). A script to copy:
  `BUILDER/games/racing/target/eye3/look2.sh` (after the two Enters wait for a station as well:
  a demo races behind the menus). Take all the pictures of a round in one turn of the lock.
  `game.ask('view 1')` is the near chase view (the one the critic's pictures use), `view 0` the
  far chase; `game.ask('pause 1')`; `game.ask('look at x y z x y z')` holds a camera at a place
  looking at another, for a picture low behind a car on the grid as `r13` is taken.
- Before every Blender run or look:
  `node -e "import('<repo>/tools/browser.mjs').then(m => console.log(m.disk(), m.room()))"`.
  Under 20 GB of disk or `short: 2`: start nothing, wait five minutes, look again. Start no
  agents. A foreground command is moved to the background after about three minutes: wait on a
  file with `sh BUILDER/games/racing/target/eye2/wait-file.sh 160 <file>`.
- Stop and report when `python3 YOURS/tools/prompts.py --usage` shows you hold more than about
  300 thousand tokens, finished or not, and say what is left. **Have the rear in the page and
  looked at by 200 thousand**: two asset studies here spent half their room before a first
  working picture.

## The line and what was said

V12 (taste; `DESIGN.md`): "It is not a prototype to the eye. Shown the five views and a lap of
video: 'Would you take this for a finished game?'" judged by three fresh agents against the
three games, who say yes only if they would not tell it apart from them.

A fresh critic this morning, from takes of the game beside the references, put this first of
eighteen differences a player would notice:

> 1. **The car followed is a blank slab from behind.** The view played all race shows a flat red
>    panel with sticker text, two flat rectangles for lamps, no rear window and no shut-lines.
>    The references show lamps with depth and lenses, glass with a cabin behind it, mesh, panel
>    gaps and tyre tread. Where: `1-grid-near-clean`, `1-views-turn-6-1-near-clean`,
>    `1-lap1-chicane-apex-clean`, `1-lap2-braking-hairpin-near-clean`. Done right: r02, r03, r13, r14.
> 2. **Paint, glass and rubber are not materials.** Bodies reflect no sky, stands or road ...
>    Side windows are black holes with a cage, tyres turn pale grey-beige in sun, and wheels are
>    plain dark dishes with no spokes. ...
>
> **The cars.** No as made. The shape and livery hold from the side, but the rear is unmodelled
> and the surfaces are flat colour with decals. It needs a modelled rear (lamps, glass, grilles,
> shut-lines), paint and glass that reflect the surroundings, black rubber, and wheels with spokes.

The second (what the paint, glass and rubber mirror: reflections of the place, how the page
shades them) is **another helper's piece, being made now** in `app/src`: do not work on what
the page mirrors. Yours is the **model**: what there is to see from behind.

The game's pictures as the critic had them: `BUILDER/games/racing/target/panel-eye3/1-grid-near-clean.jpg`
(look at this first: it is the car as it is), `1-views-turn-6-1-near-clean.jpg`,
`1-lap1-chicane-apex-clean.jpg`, `1-lap2-braking-hairpin-near-clean.jpg`. The references:
`YOURS/games/racing/target/ref/r13.jpg` (Gran Turismo 7, low behind a car on the grid),
`r14.jpg` (Forza Motorsport, low chase into a corner, a race car's tail, lamps on),
`r02.jpg`, `r03.jpg`, `r12.jpg` (chase views at a player's distance).

What I (the builder) see in `1-grid-near-clean.jpg` beside `r13` and `r14`: the tail is one
smooth red surface with words on it; the lamps are two flat glowing rectangles with nothing
inside and no lens over them; where a rear window would be there are black louvres and nothing
behind; no line anywhere says where one panel ends and the next begins; the openings (the
exhaust's mesh) are the only depth; the tyres show no tread and the wheel no spokes from
behind; the wing's posts are plain blades. In `r14` a race car's tail at the same distance has
a lamp cluster of several lit elements behind a lens in a recessed housing, a window with the
cage and seat seen through it, an exhaust in a cut panel, a duct, a boot shut-line, a bumper
that is a separate piece with a dark gap above it, fasteners, and tyres that are black with a
tread edge.

## The piece

**The rear of the one car, as the chase views see it** (from the tail panel to the back of the
roof, the wing and its posts, the diffuser, the rear tyres and wheels as seen from behind and
from three-quarters behind): the piece the player looks at all race. Not the nose, not the
sides, not the cabin as the inside view sees it, except where the same function makes them.

It is seen from 4 to 8 m behind in play (the near and far chase views: the car is 300 to 700
pixels wide in a 1920 picture) and from 2 to 3 m low behind on the grid. Judge it at those
distances, in the page, standing on the grid and at Turn 1.

## Find the way first (a quarter of an hour, then write the entry)

How do the three games build a GT race car's rear, lamps, glass, panel gaps, tyres and wheels?
What I believe, to be checked and added to (Polyphony's and Turn 10's talks and interviews on
car modelling; Digital Foundry's breakdowns; what vehicle artists write of game cars on
polycount, 80.lv, ArtStation; the glTF and Bevy manuals for what a page can draw):

- **Panels are separate pieces with an edge**, so a shut-line is a real dark gap with a rolled
  edge that catches a highlight, not a painted line; bumper, boot or engine cover, wings,
  doors each end where the real ones do.
- **A lamp is built from the inside out**: a housing set into the body, a reflector or a row
  of LED elements with their own shapes, the lit parts as separate emissive pieces, and a
  clear or red lens over them with its own highlight (often fluting in a normal map). Depth
  is seen because the lens and what is behind it move against each other as the view moves.
- **Glass is a thin layer with what is behind it modelled**: the cage, the seat's back, a
  bulkhead, a rear deck, seen dimly through a tinted, reflecting window; a race car's rear
  window is often polycarbonate with vents or fasteners round its edge.
- **Openings are open**: mesh grilles with dark depth behind them, the arch backs open to the
  tyre, ducts with walls; a diffuser of real strakes with shadow between.
- **Tyres**: black rubber with a tread or slick surface that has a worn band and an edge
  radius, sidewall lettering in a normal or colour map; **wheels** with modelled spokes, a
  disc and caliper behind them (the game shows a blurred stand-in at speed already).
- **Small things that say race car**: wing mounts with brackets and fasteners, a rain light
  with its own elements, tow strap, quick-release pins, a number plate panel, exhaust tips
  with wall thickness and a dark inside, heat staining.
- **Weight**: such a car is some hundreds of thousands of triangles in those games; here
  eight are drawn in a browser. See "Weight" below.

Then write the method as a section of its own at the end of `docs/MAKING_ASSETS.md`
("A race car, from behind" or the like: the method, each part with where it was learned; what
gives each part on this machine, **which is the script `gtcar.py` in Blender 5.1 and what
Bevy 0.20 draws from a glTF file**, and how you checked; tried here; gaps). Change nothing
else in that file.

**References at the distance it will be judged.** The reference set has only `r13` and `r14`
close behind a car. Fetch two to four more official pictures of GT-class race cars from behind
in those three games (press kits, the makers' own sites, magazines' screenshots: pictures as
data, not for shipping) into `YOURS/games/racing/target/ref/car/` as `c01.jpg` ..., and write
each one's address and what it shows in `YOURS/games/racing/target/ref/car/links.txt`. Put
your pictures beside these as well as beside `r13` and `r14`.

## How the car is made now (what you change)

`games/racing/tools/gtcar.py` (2,467 lines; yours for this piece): the body is a control cage
lofted from cross-sections under a subdivision surface, openings are cage cells pushed in,
`tail_cutters` cuts the tail's openings, `wheel_meshes` makes tyre, rim, nut, disc, the paint's
coordinates are laid by projection and the livery painted in numpy (`VIEW` near line 2132
lists the check pictures: `rearclose`, `chase`, `rear34`, `wheel` among them). Read the parts
you change; do not read it whole. Its judged history is in `docs/MAKING_ASSETS.md`'s table
(the first pass's judge: "the tail ... is a flat full-width slab") and in the library
(`python3 YOURS/tools/keep.py --list`: `car/gt-race-car` v1 to v4, `car/gt-race-car-tries`).
If the way you find says the cage-and-subdivision body cannot carry real panel gaps or set-in
lamps, say so and change how the rear is made (separate panel meshes, bevelled booleans,
whatever the method gives): this is a change in how a part is made, and that is allowed. Keep
the shape of the car and its liveries' layout unless the rear's new parts need the tail's
rectangle of the livery painted anew.

**What the game is given must hold** (the page's code is written to it; lines 24 to 46 of the
script say it): the root `GTCar`, the four wheel nodes and what hangs under each by name, the
materials by name (`Paint`, `Glass`, `Brakelight`, `Taillens`, `Rainlight`, `Rubber`,
`Tyrewall`, `Wheel` and the rest), the driver's eye point, the size (2.2 m wide; the tail
near 2.08 m behind the origin), `gtcar_shadow.glb`. New parts may have new materials with new
names; a part that must light when the car brakes is of material `Brakelight` (bright) or
`Taillens` (the lens) so that `app/src/effects.rs` (line 238) lights it.

## The page's side

Yours only if the model needs it, the smallest change, said in your report:
`games/racing/app/src/effects.rs` (the lamps under braking). `app/src/game.rs` (how the cars
are placed and drawn: lines 660 to 900 treat `Glass` and `Paint` by name and swap the wheels'
stand-ins at speed) is another builder's: read it to know what the page does with your names,
do not change it. If a thing you model does not show in the page as it does in Blender (glass
drawn black, a lens that hides what is behind it), find why and say exactly what the page
would have to do; if it is one small material value in `game.rs`, name the line, do not edit.

## Weight

Say in your report, before and after: triangles of `gtcar.glb` (and how many the rear's new
parts add), the file's size, the liveries' sizes. Eight cars are drawn, and the page's whole
download is held to 80 MB (V11) and its memory to 2.5 GB (V14: it is at 3.6): keep the model
under about twice its triangles and under 6 MB, no new picture larger than 1024 square, and
print `game.state.frame` on the grid with the old model and the new.

## Rounds, and what to hand back

1. The method's entry and the references (by about 110 thousand tokens held).
2. The rear made the new way, the check pictures in Blender (`rearclose`, `chase`, `rear34`),
   then **in the page**: the near chase view standing on the grid, the far chase view at
   Turn 1 (station 60 to 100), and a low picture from behind on the grid as `r13`'s, each
   beside the reference (`node YOURS/tools/beside.mjs <out.jpg> <reference> <yours>`) and
   beside the same view with the old model (`BUILDER/games/racing/app/assets/gt/gtcar.glb` is
   the old one; keep a copy as `YOURS/games/racing/target/eye4/car/old/`). Read the pictures
   yourself and say whether you would tell it apart and by what.
3. One more round on what you named; then stop. Keep each version in the library at the time
   it is made: `python3 YOURS/tools/keep.py car/gt-race-car --game racing --files <the glb and liveries> --made-by YOURS/games/racing/tools/gtcar.py --command "..." --brief BUILDER/games/racing/target/eye4/brief-car-rear.md --pictures <a picture from the page> --note "..."`
   (its top says how; a version you think poor is kept too).

Commit after every step that works (`gtcar.py`, the entry in `docs/MAKING_ASSETS.md`), plain
messages naming V12, no attribution lines or co-author trailers of any kind. Never push.

Your last message, short: the commits; the method's parts and which the rear has and has not;
the pictures a judge should be given, by absolute path (yours beside each reference, and the
old model in the same views); triangles, sizes and frame times before and after; whether you
would tell it apart from `r13`, `r14` and your new references, and by what; what the wheels,
tyres, sides and nose would need by the same way (so the rest can be made after a judge); what
is kept in the library; what the repository should have told you.
