# The paint, second round: gloss that lies on the colour (helper Q)

Read `brief-common.md` beside this file first; it holds the rules.
Your worktree: <repo>
(branch `eye10-paint`, now at the builder's merged head: three shapes
of car, new wheels, and the helper before you's `mirror.rs` and
`paint.rs`), your port 7898 (a page is served there; build with the
worktree's `games/racing/target/build.sh`; its `app/assets/gt` and
`bc/gt` are the merged cars').
Also read: `docs/MAKING_ASSETS.md`, "What a car mirrors" to the end of
what the helper before you added; `app/src/paint.rs` whole and the top
of `app/src/mirror.rs`; and **the judge's answer to the first round,
whole**: `M/games/racing/target/eye10/judge-paint/answer.md`.

The helper before you proved that this page can draw a cube of the
place as the game runs (a face a frame, 256 pixels, its own blur for
smaller sizes: test balls mirror the place, `?mirrorball=1`). Its
paint (`paint.rs`: metallic 0.25, roughness 0.5, a coat at roughness
0.1, the livery at 0.36 brightness) was judged: "better than before:
no ... the red is darker and greyer in every view"; "can it reach the
bar as made: no. As made, the coat mirrors a blurred, shapeless
surround and pays for it in colour, so more of it gives a greyer car,
not a glossier one. What would do it: a clear layer over an undimmed
red that mirrors a surround with edges (sky/ground split, horizon,
stands, gantry, the car alongside), so the gloss lies on the colour
instead of replacing it; a hard sun highlight and small glints on
edges, rivets and exhaust; one hue held from sun to shade; carbon that
is black with a satin sheen in sun; glass that carries the sky."

Your piece is that sentence, on the player's car first, in the page:

1. **Measure before changing**: with the test balls and on the car's
   deck and flank, what the coat mirrors at coat roughness 0.02, 0.05
   and 0.1 (is the gantry, the grandstand's edge, the horizon, the car
   alongside to be found in the paint? at which size of the cube?),
   and how bright the mirrored sky is against the sky itself (a mirror
   shows the place at its own brightness; a coat head-on gives back a
   twenty-fifth). If the cube has no edges at the coat's roughness,
   the cube or its blur is the fault: mend that first.
2. **The colour undimmed**: the livery at its own brightness under the
   coat, one hue from sun to shade (measure the red's hue and
   saturation on the tail, deck and flank in `4-sun-near`,
   `1-grid-near`, `2-held-rear34` against r02's and c03's red, and
   against `cars/before/`), no grey film over the decals in shade.
3. **Light that says lacquer**: a hard highlight from the sun where a
   surface turns toward it, small glints on rivets, edges and exhaust
   rims; carbon black with a satin sheen in sun; glass that carries the
   sky and is seen as glass (the windscreen and the rear screen).
4. The white speckle on far sunlit cars the helper before you did not
   reach (take `look apex` and `look beside` as cars pass, find what it
   is, then mend it).

Each round: `cars.sh <tag> 7898 '' all`, look at the sheet, then at
`4-sun-near`, `1-grid-near`, `1-grid-far`, `2-held-rear34`,
`2-held-front34` beside `cars/before/` and r02, r12, r03, c03. Say
before any judge whether you would call it better than `cars/before/`,
view by view; if a view is worse than before, do not leave it so.
Leave the cube's cost as it is or lower (the helper before you: one
more camera, one 2048 shadow layer for the mirror's sun, 211
pipelines, none after the title); if you can drop the mirror's shadow
layer without the shaded grid mirroring a sunlit road, do.

Other helpers are changing `gtcar.py`, `effects.rs` (`lamps`) and the
cabin at this moment: touch none of it; materials are changed by name
in `paint.rs`. Hand back within about seventy minutes with the tree
committed; your report names the pictures for the next judge (the same
views as `judge-paint/now/`).
