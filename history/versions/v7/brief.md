# Eight cars told apart by more than paint; then the tail's form (helper B)

Read `brief-common.md` beside this file first; it holds the rules.
Your worktree: <repo>
(branch `eye10-body`), your port 7897.
Also read: `docs/MAKING_ASSETS.md`, "A race car, from behind" (from
"### The method" to the section's end: how the reference games make
each part, what was tried here and each judge's words); in
`games/racing/tools/gtcar.py` its head (the first 110 lines) and the
functions you change; in `app/src/game.rs` how the car's model is
loaded and given to each car (`Source`, `FIELD`, `repaint`, `rig`).

The car is one script, `games/racing/tools/gtcar.py`, run in Blender
without a window (`tools/blender1.sh --background --python
games/racing/tools/gtcar.py -- <out dir>`; `--only red` writes one
livery; `tools/fetch-assets.sh` has the line that makes the game's
files in `app/assets/gt`). Another helper (W) is changing the same
script at the same time, in its own worktree: `wheel_meshes`,
`build_wheels`, `tyre_picture`, `build_cabin`, the front lamps and the
small parts. **Yours are the body's cage, the aero, the tail and the
liveries** (`body_cage`, `build_body`, `build_aero`, `build_tail` and
what they call, `SCHEMES`, `paint_livery`); change nothing in W's
functions, so that the two branches merge. A third helper (P) has the
paint and what it mirrors (`app/src/probes.rs`): leave materials'
mirror and coat to it.

## The piece

The critic's first of sixteen: "Eight cars are one body recoloured,
with the same stickers in the same places and TESSARO on every wing;
the field reads as clones" (the grid, the chase view, trackside),
against the references in play, where "every car ahead has its own
silhouette and tail-lamp signature"; "(e) as made: no. One model in
eight liveries cannot. The scripted cage could give three or four
bodies differing in roofline, tail height, lamp signature and wing
mount, with liveries that differ in layout, not only colour." All
three judges of the last panel said "one body eight times".

What a player must be able to do: tell which car is ahead **from
behind at 8 to 40 m, by shape and lamps, with the colour taken away**
(make that picture: the grid from the far chase view in grey), and
from the side as cars pass.

Bounds decide how. The car's file is 3.95 MB, of which a livery of 1.1
MB that the page never draws (each car's own replaces it: drop it from
the file) and the painted body about a third of 92,000 triangles; V17
allows the page to fetch and hold no more than now. So: share between
bodies everything that does not differ (wheels, cabin, underbody), and
choose between whole second and third bodies in one file (the page
showing each car its own by a node's name) and one body with kits that
change its outline (wing and its mounts, the tail's height and lip, the
lamp signature, the roof's scoop or fin, the diffuser), by what each
costs to fetch and hold; say the price of each before making all.
Three shapes among eight cars is the least; the liveries then differ
in layout (where the number, the stripes and the names sit; no one
name on every wing), not only in colour. Invented names only: real
makers' badges, liveries and car shapes are not copied.

**One first**: make the second shape alone, put it in the page beside
the first on the grid (the car ahead of the player and the player's),
look at it from the far and near chase views and in grey, and write an
interim note to `M/games/racing/target/eye10/bodies-piece.md` (what
differs, the pictures, what a third costs) before making the rest.
The page's side (`game.rs`: which car shows which shape; the shadow
hull `gtcar_shadow.glb`; `first.rs` waits for the cars' wheels) is
yours too; keep the change small and name its lines.

## Then the tail's form, on every shape

The critic's third: "The tail the player watches all race is a flat
upright wall: slab fascia, rectangular mesh, plank wing with thick
endplates, bent blade strakes" (near chase, against r02 in play; c03,
c04 the ceiling); "(g) as made: no. Before all of these, the tail's
form: crown and depth (recessed grille, set-in exhausts, a diffuser
with volume, a thin wing section), and grounding (dark tyres, a contact
shadow). No material rescues a flat wall." And its eighth, the rear
lamps: "evenly lit boxes of square dots: no bloom, no spill on body or
road, a small step under braking" (`app/src/effects.rs`, `lamps`; a
larger step between tail and brake, a hot core).

Large form before recesses: the fascia's crown in plan and in side
view (it leans and curves; it is not a wall), a wing with an aerofoil's
section and thin shaped endplates, a diffuser that is a ramped tunnel
with straight strakes. Judge each round in the near chase view on the
grid and in sun (`cars.sh`: `1-grid-near`, `4-sun-near`,
`2-held-low-behind`) beside `r02`, `c03`, `c04`.

Triangles: the car is 91,773 now and eight are in sight on the grid.
Say what each shape adds to the file and to what is drawn.
