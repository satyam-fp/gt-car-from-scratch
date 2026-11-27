# The car's tail, the way changed: depth first, one part first (V12) (2026-11-20, afternoon)

You are a helper of the builder of the racing game's look (`games/racing` in the Tachyon
repository: a circuit racer in the browser, drawn with Bevy through WebGPU, held against
Gran Turismo 7, Forza Motorsport (2023) and F1 24). You have **one piece of work**: the
followed car's tail made again by a changed way, **one part first**, proved in the game's own
picture. Do not read `docs/BUILDING_A_GAME.md` or `games/racing/PLAN.md`.

BUILDER is `<repo>`.
YOURS is `<repo>`, branch `eye-car`, at the
commit named in the message that started you (check `git -C YOURS log -1`). Port **7898**.
Evidence goes in `YOURS/games/racing/target/eye5/car/` (never a temporary folder).

## Read, in this order, and no more before you begin

1. This file.
2. `BUILDER/games/racing/target/eye4/brief-car-rear.md`, **only its section "Corrections to
   the common brief"** (lines 14 to 52: how to run Blender behind the lock, how to look at the
   page behind the lock, that a new model needs no cargo build, the room on the machine). All
   of it holds, except: your evidence folder and commit are as above, and stop at **250
   thousand** tokens held (`python3 YOURS/tools/prompts.py --usage`).
3. `YOURS/games/racing/SCORE.md` lines 905 to 951: the judge of the tail as it now is, whole.
   This brief is written from it.
4. `YOURS/docs/MAKING_ASSETS.md`, "A race car, from behind" (find it by its heading; about
   170 lines): the method as found, what was tried, the gaps. You add to it at the end.
5. The head of `YOURS/games/racing/tools/gtcar.py` (lines 1 to 70), then only the functions
   you change (grep for `Taillens`, `Brakelight`, `mesh`, `exhaust`).
6. `YOURS/games/racing/app/src/effects.rs::lamps` (forty lines: how the page lights a lamp;
   it lights every material named `Brakelight`, and `Taillens` dimly).

## The line, and what its judge said

V12 (taste): "It is not a prototype to the eye. Shown the five views and a lap of video:
'Would you take this for a finished game?'" Three fresh agents say yes only if they would not
tell it apart from the three games. V6 (measured part): "Paint with depth that reflects sky
and surroundings, moving as the car moves; glass, lamps, tyres and wheels each a different
material; brake lights come on with the brakes."

The tail was remade once this noon by adding parts onto a simple hull, judged in Blender. Its
judge: **"The tail reads as a flat upright board with parts laid on it, not a built car: the
lamps are flat glowing tiles with no lens or housing depth, the 'mesh' panel is a black sheet
with nothing behind it, and the exhaust is a grey capsule with two hoops sitting on the sheet
instead of pipes coming through a cut-out."** "Can it reach the bar as made: no." "The rest of
the car by the same way: no, change the way first ... build depth first (recesses, things
behind openings, bevels) before decals and fixings; make hard parts from clean profiles, not
warped shapes; judge every step in the game's own picture at player distance beside c03/c04/
r02, not in the Blender render." It did **not** fault: the layout of the tail, the decals and
lettering, the lamp's outline, the stance, the contact shadow. Keep those.

So this is the third try at this tail, and it must not be the second try again. The rule
that binds it (the procedure's): a part its judge calls "no as made" is made a new way, the
way is proved on **one piece first**, a fresh judge sees that piece beside the reference of
the same thing, and only then is the rest made that way.

## The one piece

**The tail panel between the lamps, and the two lamp units**, nothing else:

1. **A lamp unit with depth.** A housing recessed into the tail (a box 4 to 7 cm deep with
   dark walls and a back), the emitting elements standing on its back wall (the bars the
   judge liked the outline of), a reflector or chrome surround that catches light, and a
   **clear lens over the opening with a bevelled rim**, so that from the chase camera the
   elements sit visibly behind a glass that carries a highlight. The lens must not be lit
   all over (that is what made the first lamp a flat tile: read `effects.rs::lamps`; the
   page lights by material name: name the emitter `Brakelight`, and give the lens a name
   the page does not light, or change the forty lines so that `Taillens` is glass).
2. **The mesh with what is behind it.** The black sheet becomes an opening: a recess with a
   real grille in front (a picture with holes drawn as a cut-out, `alphaMode: MASK` in the
   glTF, which Bevy draws with depth; or modelled bars if the triangles are cheap) and,
   15 to 30 cm behind it, things: the exhaust as **two pipes with length coming through a
   cut-out** with a heat-stained tip and a dark inside, a gearbox or crash-structure block,
   a cross-member. Dark, but lit enough at the front that the depth reads.
3. **Bevels on the edges of that panel and those openings**: every edge the sun or the sky
   can catch has a 3 to 6 mm chamfer with its own normals, so a line of light runs along
   it. Cuts are gaps with a shadow inside, not drawn lines.

Hard parts from clean profiles: build each from a section swept or extruded along a straight
or a clean arc in its own space, then place it. Do not shrink-wrap or bend a finished part
onto the hull.

Not in this piece (do not start them): the diffuser, the wing, the tyres, the haunches, the
sides and nose, the liveries. If the lamp and the mesh are proved, the builder has the rest
made that way.

## How it is judged, at every step

- **In the page, never in Blender's render alone.** After each change: run `gtcar.py`, copy
  what it wrote to `YOURS/games/racing/app/web/assets/gt/`, and take the same three pictures
  behind the lock, 1920 by 1080: (a) low on the grid 3 m behind the player's car (`look at`,
  as r13 is taken), (b) the near chase view (`view 1`) on the pit straight, (c) the far
  chase (`view 0`) braking into Turn 1 with the lamps lit. Every game picture so far has the
  tail in shade with a low sun ahead: also take (a) or (b) **somewhere on the lap where the
  sun is behind the camera** (drive the lap with `?auto=1` and print `game.state.station`
  to find a stretch that runs away from the sun; the back straight after the hairpin is a
  guess).
- Put each beside the reference of the same thing with
  `node YOURS/tools/beside.mjs --rows <out.jpg> <reference> <yours>` (1600 wide):
  `YOURS/games/racing/target/ref/car/c03.jpg`, `c04.jpg` (GT cars from behind, close) and
  `target/ref/r02.jpg`, `r13.jpg`, `r14.jpg` (in play, and lamps lit). Read the pictures
  yourself and write one line per round in `YOURS/games/racing/target/eye5/car/rounds.md`:
  what a player would still tell apart first.
- The paint now mirrors cubes of the place (`?off=probes` draws it without): it was not in
  the build the judge saw. Take one pair with and without.
- Frame time: print `game.state.frame` on the grid with the field of eight, before and
  after. Triangles: the car is drawn eight times; the whole model is 88,884 now. Say what
  the piece adds; more than 15,000 a car needs a reason.
- **Say yourself whether you would tell it apart, and by what, before you report.** If after
  three rounds the lamp or the mesh still reads flat in the page and what is left is not
  tuning but something the page cannot draw (glass with a highlight, a cut-out with depth),
  stop and say what is missing: do not polish.

## Rules

- Yours: `games/racing/tools/gtcar.py`, the car's files under `app/assets/gt/`, `effects.rs`
  `lamps` only (then build: `sh YOURS/games/racing/target/build.sh`, which goes through
  `tools/cargo1.sh`; a build folder is cloned into YOURS), your addition at the end of the
  car's section in `docs/MAKING_ASSETS.md`. Nothing else. Not `sim/`, `game.rs`, `game.js`,
  `PLAN.md`, `SCORE.md`, `JOURNAL.md`.
- Keep the old model first, and every version you look at in the page:
  `python3 YOURS/tools/keep.py car/gt-race-car --game racing --files <the glb and liveries, absolute paths> --made-by YOURS/games/racing/tools/gtcar.py --command "<how>" --brief BUILDER/games/racing/target/eye5/brief-car-depth.md --pictures <a picture from the page> --note "<what this version is>"`.
- Commit after every step that draws, plain messages naming V12, **no attribution lines or
  co-author trailers of any kind**. Never push. No pull requests. Start no agents.
- Change nothing in the person's Blender set-up; install nothing; download no program. Do
  not use Higgsfield, BlenderKit or the Mixar tools. Never drive a person's browser. Never
  use or stop a server on a port other than 7898. If the session refuses an action, stop
  that action and say so.
- Nothing is asked of the person. Decide for yourself and say what you decided.

## Your report (your last message; write no report file)

Short: the commits; what the piece has of the list above and what it has not; the pictures a
judge should be given, by absolute path (yours beside the references, the same views of the
tail as it was: `BUILDER/games/racing/target/eye4/car/new/`); triangles and frame time; whether
you would tell it apart and by what; what is kept in the library; what this brief should have
told you.
