# The paint and what it mirrors, one piece first (helper P)

Read `brief-common.md` beside this file first; it holds the rules.
Your worktree: <repo>
(branch `eye10-paint`), your port 7898.
Also read: `docs/MAKING_ASSETS.md`, "What a car mirrors: paint, glass,
rubber and the place round them" (the method as the reference games do
it, what gives each part here now, the gaps); `app/src/probes.rs`
whole; in `app/src/game.rs` the function `repaint`.

## The piece

The critic's worst fault on the player's own car, and the part it says
to make first: **the paint and what it reflects, on the player's tail
and rear deck.** Its words: "Paint does not read as paint: muddy matte
in shade, flat orange-red in sun, no highlight running along a form, no
darkening toward the road"; "(b) as made: no. One car-less 128-pixel
cube, sky alone for most of the lap, cannot put road, kerbs, hoardings
or the car ahead on the paint, and that is what in-play paint in GT7
and Forza is. A cube drawn live at the player's car (a face or two a
frame, 256 pixels, blurred by roughness, with road and low-detail cars
in it) would, with roughness per material so carbon and rubber stop
mirroring"; also its items 9 (the carbon wing is a sharp mirror) and 10
(sunlit cars at distance sparkle with white speckle), and for glass
"(c) ... strong grazing reflection of sky, a tint" (the glass's
material only; its modelled parts are another helper's).

It is to be judged **in the near chase view, in sun on the back
straight and in shade on the grid** (the framings of
`cars/before/4-sun-near.jpg` and `1-grid-near.jpg`), beside `r02` and
`r12` (in play).

## What must be found out, in this order

1. **Can this page draw a cube of the place as the game runs?** Bevy
   0.20.1 in a browser: its source is under `~/.cargo/registry/src/`.
   A camera that draws into one face of a cube picture (a render
   target that is a view of one layer); what such a view costs when it
   draws only what a mirror needs (the road, kerbs, hoardings, the
   stands and buildings as they are or lighter, the sky, the other
   cars; not the woods' hundred thousand cards, not grass blades, no
   shadows of its own if they cost a pass, no SSAO, no bloom):
   `RenderLayers`, or what else restricts a view; a face or two a
   frame; smaller sizes for rough surfaces (Bevy's
   `GeneratedEnvironmentMapLight`, if it runs in a browser, or a plain
   halving of your own, or the sharp size alone for the coat with the
   cubes taken beforehand kept for rough surfaces). `docs/PITFALLS.md`
   lists what fails with no message: look at a picture after every
   step. Every pipeline it needs must be made before the title
   (`first.rs`).
2. **If it cannot be had** inside V17 (frames over 33 ms on the grid or
   at the start, or a silent failure you cannot mend in an hour or
   two): say exactly what fails and where in Bevy, and make the best
   that can be had instead (cubes taken beforehand round the whole lap
   with `tools/probes-take.sh` and `tools/probes.py`, at what spacing
   and megabytes; a blend between neighbours if a view can have it),
   and say what a player will still tell.
3. **The paint itself**, held against `r02` and `r12` at chase
   distance: the colour in shade and in sun (measure pixels of the
   references' paint and the game's, lit and unlit sides), a highlight
   that runs along the form, darkening toward the road (the road
   mirrored low on the body), the coat's sharpness; carbon and rubber
   rough enough not to mirror (the wing's top a dull sheen); the white
   speckle on far sunlit cars (find what it is first: specular
   aliasing on small parts is the likely thing); the glass's material
   (a tint, sky at a grazing angle).

Keep what you change of materials in `probes.rs` or a new file of your
own (a system after `game.rs`'s `repaint`) where you can, so that
`game.rs` merges cleanly with the other helpers' work. The model
(`tools/gtcar.py`) is two other helpers' at this moment: do not change
it; if a material's numbers must change in the model, say which in your
report.

Give back what you no longer need (the thirty-four cubes are 17.8 MB on
the GPU and 1.1 MB to fetch, if a cube drawn as the game runs replaces
them).

Your report also says, for the judge that follows you: the two
pictures to judge (near chase in sun, near chase on the grid in shade)
of your build and of the build before, as files at 1920 by 1080, and
one sheet of the four beside `r02` and `r12`.
