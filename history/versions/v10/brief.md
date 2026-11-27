# The tail's form and the rear lamps' light (helper T)

Read `brief-common.md` beside this file first; it holds the rules.
Your worktree: <repo>
(branch `eye10-body`), your port 7897 (a page of this branch is served
there already; the worktree has a `games/racing/target/build.sh`).
Also read: `docs/MAKING_ASSETS.md`, "A race car, from behind" (from
"### The method" to the end of "Three shapes from one body", the helper
before you wrote the last part); `M/games/racing/target/eye10/bodies-piece.md`
(what that helper made: three shapes as kits on one body); in
`games/racing/tools/gtcar.py` its head and the functions you change; in
`app/src/effects.rs` the function `lamps`.

The helper before you in this worktree made the eight cars three shapes
(`ShapeA/B/C`), a diffuser of straight plates, a wing of aerofoil
sections. It left, and these are yours:

1. **The fascia above the band is still one plane.** The critic's
   third of sixteen: "The tail the player watches all race is a flat
   upright wall: slab fascia, rectangular mesh ..." against r02 in play
   and c03, c04 (the ceiling: "recessed, layered, curved"); "(g) as
   made: no ... the tail's form: crown and depth ... No material
   rescues a flat wall." Give the tail's face a crown in plan (it wraps
   toward the corners; the helper before you found the last sections
   cross there) and in side view (it leans, the deck's edge rolls into
   it), on all three shapes, large form before recesses. Judge each
   round first in the near chase view on the grid and in sun (`cars.sh`:
   `1-grid-near`, `4-sun-near`, `2-held-low-behind`, `2-held-rear34`)
   beside `r02`, `c03`, `c04`, in colour and with `&grey=1`.
2. **The rear lamps' light.** The critic's eighth: "Rear lamps are
   evenly lit boxes of square dots: no bloom, no spill on body or road,
   a small step under braking" (`cars/before/3-t1-braking-near.jpg`,
   `1-grid-near.jpg` against r10, r11 in play; c01); "(d) ... The rear
   units are close: add bloom, spill on fascia and road, and a large
   brake step." For each of the three lamp figures (blocks, the bar,
   the rings): a tail-lamp state that is plainly dimmer than the brake
   state, a hot core that blooms under braking, light on the fascia
   round the lamp and a faint red on the road behind (a picture laid
   under the tail that brightens with the brake costs no light and no
   pipeline; a real light costs a pass: say which you chose and what it
   costs). Judge it in `3-t1-braking-near` and on the grid.
3. If there is room after those: the shadow hull is one for all three
   shapes (`gtcar_shadow.glb`: a car with no wing casts a wing's
   shadow); the fin of shape B is a line from straight behind.

Another helper (W) is changing `gtcar.py` in its own worktree at the
same time: `wheel_meshes`, `build_wheels`, `tyre_picture`,
`build_cabin`, the front lamps and small parts; a third (P) has the
paint and what it mirrors. Change nothing of theirs. `effects.rs`'s
`lamps` is yours; `exhaust.rs` is nobody's of ours.

Keep the car in the library when it is made again (`python3
tools/keep.py car/gt-race-car ...`, as the helper before you did for
v7).
