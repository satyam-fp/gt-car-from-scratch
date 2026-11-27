# Every judge's verdict on the GT car (extracted from games/racing/SCORE.md)

## The car from behind, as a model, one piece (2026-11-20, noon, the eye's track; V12)

The critic's first ("a blank slab from behind"; "the cars: no as made"). A helper remade the
rear in `tools/gtcar.py` after finding the way (`docs/MAKING_ASSETS.md`, "A race car, from
behind"); its own verdict: told apart (flat mesh, lamps without a lens highlight, flat tyres,
paint that mirrors nothing). One fresh agent (Fable), from files only
(`target/eye4/car-judge-brief.md`; the helper's pictures from the page in `target/eye4/car/`,
two of the merged page, r02, r03, r12, r13, r14 and the new `target/ref/car/c01` to `c04`),
on a build without the cubes the paint now mirrors. Its answer, whole:

        rear told apart: yes

        first: The tail reads as a flat upright board with parts laid on it, not a built car: the lamps are flat glowing tiles with no lens or housing depth, the "mesh" panel is a black sheet with nothing behind it, and the exhaust is a grey capsule with two hoops sitting on the sheet instead of pipes coming through a cut-out. Shows in car/new/grid-near.jpg and the lower half of grid-near-old-over-new-crop.jpg; set against ref/car/c04.jpg and c03.jpg it is plain at once.

        also:
        - Paint and carbon mirror nothing and carry no highlight; with the sun ahead the whole rear is one murky dark-red matte patch, so no surface shape reads. This is the other piece, but it is the biggest single tell at chase distance. car/new/t1-far.jpg, crowd/e/new/grid.jpg vs ref/r02.jpg, r03.jpg, r14.jpg.
        - Rear tyres from behind are featureless black lumps: no shoulder curve, tread, sidewall or arch opening behind them, and they merge with the underbody shadow. car/new/grid-near.jpg, crowd/e/new/grid-near.jpg vs c03.jpg, c01.jpg.
        - Diffuser is a row of loose thin fins hung from a bar, leaning at uneven angles, with no tunnel or floor between them; in the Blender render the strakes are bent and the pieces between them are blobby. car/new/grid-near.jpg, v1/rearclose.jpg, v1/rear34.jpg vs c04.jpg.
        - Wing is a thick flat plank with slab end plates on two plain straight posts; no aerofoil section, no swan-neck or drilled bracket, no end-plate shaping. The lettering on it is cut off at its lower edge and soft. car/new/grid-near.jpg, t1-far.jpg vs c01.jpg, c03.jpg.
        - No edge on the car catches light: panel cuts and the tail-panel rim are thin drawn lines, not gaps with a bevel and a shadow; fixings are flat dots. grid-near-old-over-new-crop.jpg, v1/rearclose.jpg vs c04.jpg.
        - Rear deck and haunches are flat facets with a washed-out, grainy pinkish texture and faint banded stripes; no compound curve over the wheels, and the black corner pieces meet the tail at a hard box-like chamfer. car/new/t1-far.jpg, crowd/e/new/grid.jpg vs c02.jpg, c03.jpg.
        - Lit lamps are clipped pink-white squares that throw no glow onto the panel or road and show no layered elements behind a lens. car/new/grid-near.jpg vs r13.jpg, r14.jpg, c01.jpg.
        - Nothing is seen through the car: no cabin, cage or engine bay under the rear opening, only a black louvre block. car/new/t1-far.jpg vs c02.jpg, c04.jpg.
        - Every car on the grid has the same tail in another colour. crowd/e/new/grid.jpg, car/new/t1-far.jpg vs r03.jpg, r12.jpg.
        - In the near view the wing's board fills the middle of the screen and hides the cars ahead. car/new/grid-near.jpg, crowd/e/new/grid-near.jpg.

        not given away by:
        - The layout: inset dark tail panel, lamp clusters at its ends, centre exhaust, rain light, tow hook, sponsor strip, diffuser, big wing. It is the right set of things in the right places for a GT car.
        - Decals and lettering on the tail: crisp, well placed, believable as a livery at both distances.
        - Lamp cluster outline (the arrowed housing with separate elements) reads as a modern lamp at 6 to 8 m.
        - Overall silhouette and stance at far chase distance (wide, low, wing above the roofline).
        - The car sits on the road: contact shadow under it is right.
        - Wheels and tyre sidewalls seen three-quarter on the other cars (rims, calipers, yellow stripe) in t1-far.jpg.

        better than before: yes. The old tail was a bare painted slab with two plain red bars and a black rectangle; the new one has a recessed panel, lamp clusters with elements, panel cuts, fixings, a rain-light grid and a bumper strip. A clear step in what is there, none in how it is lit.

        can it reach the bar as made: no.
        - At far chase distance (t1-far) it would come close once the drawing is fixed; at the near view and low on the grid the model itself fails.
        - The model needs: real depth (lamp housing with lens and layered elements inside; an open mesh with exhaust pipes, gearbox or crash structure seen behind it; exhaust tips with length through a cut-out); a bevel on every panel edge and cuts modelled as gaps; diffuser rebuilt as clean straight strakes on a ramped floor with fixings; wing with an aerofoil section, shaped end plates and proper bracket or swan-neck mounts; tyres with shoulder, tread and sidewall, and arch openings behind them; curved haunches instead of flat facets; a sharper deck texture; something visible under the rear opening.
        - The game's drawing needs: paint clearcoat and carbon that reflect sky and track; fill or bounce light so a backlit rear is not a flat dark patch; contact darkening in recesses; lamps with a hot core, falloff and glow onto panel and road; mesh drawn as cut-out so depth shows; a near camera that sees over or under the wing.

        the rest of the car by the same way: no, change the way first. (I infer the way from the result: detail parts and drawn lines added onto a simple hull, judged in Blender.) That gives the right list of parts but flat ones, and sides and nose are large painted surfaces where flatness and missing reflections show more than here. Change: land the reflection and paint piece first so surfaces can be judged; build depth first (recesses, things behind openings, bevels) before decals and fixings; make hard parts from clean profiles, not warped shapes (the strakes show this); judge every step in the game's own picture at player distance beside c03/c04/r02, not in the Blender render.

        how sure: Fairly sure of "yes". Could not judge: motion (no video), lamps switching, tyres turning, suspension movement; the car sunlit from behind (every game picture has the rear in shade with a low sun ahead, which hides shape and tyre detail and may overstate the flatness); the true low 2 to 3 m grid view (only chase views given); how much the separate reflection piece will close the gap. c01 to c04, r13 and r14 are publicity or photo-mode pictures, finer than what a player sees in play; against the gameplay views r02, r03 and r12 the gap is smaller and mostly shading. No zoomed crops of the new car beyond the one supplied, so fine detail is read from 1920-wide JPEGs.

What follows from it: the plan's "The eye's track" (the way changes before the sides, nose and
wheels are made; the paint's piece is merged and goes to a judge with the car's next piece).
## The car's tail panel and lamps, depth first, one piece (2026-11-20, afternoon, the eye's track; V12)

The judge of the tail at noon said "can it reach the bar as made: no ... change the way first"
(the section "The car from behind, as a model" above). A helper made **one piece** the changed
way (`target/eye5/brief-car-depth.md` in the eye's worktree: the tail panel between the lamps
and the two lamp units; depth first, hard parts from clean profiles, each of three rounds
looked at in the game's page): lamp units with a housing, elements, a rim and a lens; the mesh
as modelled wire over a bay cut 42 cm into the body with a silencer, a cross-member and two
pipes through a heat shield; bevels on those edges; 2,889 triangles more a car (91,773). Its
own verdict: told apart, "but no longer by 'a flat board with parts laid on'": by the milky
lens and the plain silencer. One fresh agent (Fable), from files only
(`target/eye5/car-judge-brief.md`; the helper's pictures from the page in
`.claude/worktrees/eye-car/games/racing/target/eye5/car/`, the same views of the tail as it
was, c01 to c04, r02, r03, r12, r13, r14), with the cubes the paint mirrors on. Its answer,
whole:

        piece told apart: yes

        first: The mesh and what is behind it are too light and too coarse. It is a pale grey diamond lattice, evenly lit, over a pale flat V-brace and a pale cylinder, so the opening reads as a grey chain-link sheet and not a dark cavity behind fine black mesh; at chase distance it becomes a grey patterned rectangle. Shows in v3/page/c-t1-far.jpg, and close in v3/page/a-grid-close.jpg against ref/car/c04.jpg.

        also:
        - Lit lamps are five square tiles inside a neon outline, a flat washed salmon-pink with no hot core, no falloff and no bloom. Nothing spills onto the housing, mesh or road. (v3/page/crop-a.jpg, v3/page/b-chase-near.jpg against ref/r14.jpg, ref/car/c01.jpg)
        - No lens is visible over the lamps: no glass highlight, no reflection, no thickness. Unlit in sun they are flat red squares on a flat dark red plate with a pale line round it. (v3/page/crop-d2.jpg, v3/page/d-sun-behind-2.jpg)
        - Braking does not read at distance: the lit lamps into turn 1 are barely brighter than the unlit ones in sun. (v3/page/c-t1-far.jpg against ref/r03.jpg)
        - The amber element at the inner end of each lit lamp shows as a dark brownish blot, like a dead tile. (v3/page/crop-a.jpg, v3/page/b-chase-near.jpg)
        - The "ZORVANE" plate is a flat pale card hanging in the middle of the mesh, the brightest thing in the panel after the lamps. (v3/page/a-grid-close.jpg, v3/page/d-sun-behind.jpg)
        - Nothing in the recess is shadowed. The brace and cylinder behind the mesh are as bright as the mesh in front, and the pipes and lamp housings cast no shadow, so depth that is modelled does not show at 4 to 8 m. (v3/page/d-sun-behind-3.jpg, v3/page/b-chase-near.jpg)
        - The exhaust plate is a flat black rounded slab set in front of the mesh, and the pipes are short thick stubs; it still reads as a part put on. (v3/page/a-grid-close.jpg, v3/page/crop-d2.jpg)
        - The rim of the opening is a thin dark line with no bevel that catches light, and the fasteners are bright white dots with no recess or washer. (v3/page/crops.jpg against ref/car/c04.jpg)

        not given away by:
        - The two pipes: dark bores, wall thickness and blued, gold-tinted tips, close and in sun.
        - The lamp housings stand proud of the mesh with a visible side wall and dark bezel in the oblique grid view (right lamp, v3/page/a-grid-close.jpg).
        - There is something behind the mesh at all, and the mesh is see-through, not a sheet.
        - The shape and layout of the piece (arrow-ended lamp units, centre exhaust, mesh between) is a believable GT tail.
        - The opening's rounded corners and the dark frame separating it from the red body.

        is it still "a flat board with parts laid on it": no, close up: it is now a recessed opening with housings in it, things behind it and pipes through it. At chase distance it still looks like one, because the recess is as bright as the body, nothing in it casts shadow, and the red face around it is still a flat upright slab.

        better than before: yes, by depth at the grid and near chase: real mesh with things behind it in place of the black sheet, pipes on a plate in place of the grey capsule, housings with side walls. Two qualifications:
        - The lamp elements are much the same square tiles as before.
        - At the far chase the old black panel was closer in tone to the references' dark tails than the new grey mesh. (old/page/c-t1-far.jpg against v3/page/c-t1-far.jpg)

        can the piece reach the bar as made: yes. The structure is right; the faults are tone, scale and drawing.
        The model needs:
        - Black mesh at about a third of the present cell size, or honeycomb.
        - Dark, real shapes behind it (gearbox, crash structure, pipe runs, heat shield) instead of a pale flat V.
        - A lens shell with thickness over each lamp, with a reflector and a light-guide strip or small round emitters in place of the five tiles, and a smoked dark-red unlit state.
        - Longer pipes with a rolled lip, and a shaped heat-stained surround in place of the slab.
        - A wider bevel on the opening's rim, recessed dark fasteners, and the name plate set into a mount.
        The game's drawing needs:
        - Occlusion in the recess so the cavity goes dark, and contact shadows from pipes and housings.
        - A glass highlight and reflection on the lens.
        - Emission with a hot core, bloom and falloff, a clear step between tail and brake, and spill onto the housing and road.
        - Mesh that fades to dark at distance, not to grey.

        the rest of the car by this way: yes, but change the way first in three respects:
        - Set tone against the references before detail (dark cavities, black mesh, deep reds): this piece gained depth and lost it again to brightness.
        - Judge each round first at 6 to 8 m in the chase view, then close: the piece improved most at 2 to 3 m and least where the player spends the race.
        - For the diffuser, wing, tyres, deck and nose, put large form before recesses (curvature, thickness, section): their fault is flat cards and slabs, not missing recesses. Do the tyres and diffuser first, since they share every frame with this piece.

        outside the piece:
        - Diffuser strakes are thin flat blades standing apart like cards, with no tunnel or floor behind them. (v3/page/a-grid-close.jpg, v3/page/d-sun-behind-2.jpg)
        - The tail face is a flat upright red slab with a hard top edge and no sculpting. (v3/page/b-chase-near.jpg against ref/car/c03.jpg)
        - Rear tyres are smooth dark blobs with no sidewall, tread shoulder or wheel visible. (v3/page/a-grid-low.jpg)
        - The wing is a flat black plank with large lettering on thin posts; with the mirror on, its right end plate shows a blotchy tan patch. (v3/page/a-grid-close.jpg)
        - The paint mirrors nothing readable: no horizon, sky gradient or grandstand in the red, only a broad soft sheen like satin plastic, and dull maroon in shade. Mirror off and on are almost the same from behind (deck and haunches slightly darker and warmer, wing underside slightly milkier). (judge/v3-probes-off-on.jpg, v3/page/b-chase-near.jpg against v3/page/b-chase-near-noprobes.jpg, ref/car/c03.jpg)
        - The roof and cockpit dome behind the wing is grainy and speckled. (v3/page/a-grid-close.jpg)
        - Sponsor lettering is large, evenly spaced plain white words, like labels. (v3/page/d-sun-behind.jpg)
        - The rain light is a flat block of red squares, and the tow ring a flat red hoop. (v3/page/crop-a.jpg)

        how sure:
        - Sure of the verdict and the first fault.
        - No video, so I could not judge mesh shimmer in motion, the lamps switching on, or bloom over time.
        - No three-quarter view of the tail, so the depth of the recess is inferred from one oblique grid frame.
        - I cannot tell whether a lens exists in the model and is not drawn, or is absent.
        - c03 and c04 are photo-mode pictures, not play; the play-distance references (r02, r03, r12) are of other cars, and none is at dusk with lamps lit at the same range.
        - The mirror pair is one place, in shade, from behind, where the paint has least to mirror.
        - I did not open four of the pair files (the three old-against-new pairs and judge/v3-sun-behind-c04.jpg aside, which I did open): judge/v3-chase-near-old-new.jpg, judge/v3-t1-far-old-new.jpg, judge/v3-sun-behind-old-new.jpg. I judged old against new from the full frames instead, and did not open the old sun-behind frame other than old/page/d-sun-behind-2.jpg.

What follows from it: the plan's "The eye's track" (the car goes on by this way with the
judge's three changes: tone before detail, each round judged at 6 to 8 m first, large form
before recesses; the piece's own list, then tyres and diffuser). The paint's cubes had no
judge of their own until this one: "mirrors nothing readable".

## A fresh critic's whole list for the cars (2026-11-20, late night, the eye's track; V12)

Before anything was built: two of the last panel's three judges put the cars first. One
fresh agent (Fable), from files only (`target/eye10/critic/brief.md`; nothing of any
earlier list): this game's cars at the distances the game shows them, twenty-eight
pictures of the merged build (`target/eye10/cars.sh`: the title, the grid from the
three views, a camera held near the player's car, braking for Turn 1 among the field,
the car alone in sun; and thirteen of panel 14's takes from a race), beside r02, r03,
r07, r10 to r14, r16 to r18, r23, r24 and c01 to c04, with eleven lines on how each
part is made now (`how-made.md`). Its list, whole:

    **1. Differences a player would notice, worst first**

    1. Eight cars are one body recoloured, with the same stickers in the same places and TESSARO on every wing; the field reads as clones. `2-held-rear34`, `1-grid-near`, `5-race-2-trackside-beside-1` (grid, chase, trackside) vs r03, r12 (in play): every car ahead has its own silhouette and tail-lamp signature.
    2. Paint does not read as paint: muddy matte in shade, flat orange-red in sun, no highlight running along a form, no darkening toward the road. `1-grid-near`, `4-sun-near`, `2-held-front34` vs r02, r12 (in play); c01, c03 (publicity: the ceiling).
    3. The tail the player watches all race is a flat upright wall: slab fascia, rectangular mesh, plank wing with thick endplates, bent blade strakes. `2-held-low-behind`, `4-sun-near` (near chase) vs r02 (in play); c03, c04 (publicity): recessed, layered, curved.
    4. Turning wheels are smooth dark dishes with a red dot and a yellow smear: toy hubcaps, no spoke streaks, no bright rim lip. `5-race-2-trackside-apex-2`, `-apex-3` (trackside, close) vs c03, r16 (both publicity).
    5. Rear tyres from behind are grey-tan matte cylinders, lighter than the shadowed road, with no shoulder or tread face; nothing says they turn. `4-sun-near`, `5-race-1-lap2-braking-hairpin-near-clean` (near chase) vs r02 (in play): tyres are the darkest thing on the car.
    6. The windscreen reads as absent: an open cage and a helmet, no sky on glass, no wiper. `2-held-front34` (held) vs r07, r18 (publicity); r12 (in play), where glass carries a reflection.
    7. Front lamps are white claw-strokes on the wing: no housing, lens or depth. `2-held-wheel`, `2-held-front34` vs r07, r18 (publicity).
    8. Rear lamps are evenly lit boxes of square dots: no bloom, no spill on body or road, a small step under braking. `3-t1-braking-near`, `1-grid-near` vs r10, r11 (in play); c01 (publicity).
    9. The carbon wing is a sharp mirror: a strip of hoardings under its lip, a gantry-coloured line across its face. `5-race-1-views-back-straight-1-near-clean`, `2-held-low-behind` vs r02.
    10. Sunlit cars at distance sparkle with white speckle. `5-race-2-trackside-beside-1` (#55 and the teal car) vs r03.
    11. Standing wheel: thin twisted ribbon spokes, a striped-texture disc, an oversized red nut. `2-held-wheel` (close) vs c01, r17 (publicity).
    12. Side glass is a crude thick black net with no cabin behind it. `2-held-cabin`, `2-held-side` vs c02, r07 (publicity).
    13. Small parts are toy-scale or wire: wedge mirrors on stalks, bent-rod canards, fat tow hooks, drawn panel lines. `2-held-wheel`, `2-held-cabin` vs c03.
    14. A pale dome above the engine cover in chase reads as neither roof, scoop nor helmet. `1-grid-near`, `2-held-low-behind` vs r02.
    15. The driver is a blank white helmet: no visor, hands or wheel. `2-held-front34` vs r24, r07 (publicity).
    16. Cars are showroom-clean: no rubber pick-up, brake dust or grime. `5-race-2-trackside-apex-2` vs r14 (publicity; least weight).

    **2. Part by part**

    (a) as made: no. Swapping to a stand-in is the right method, but averaging it round erases what the eye wants: streaked spokes, a sharp bright rim lip, a still caliper and disc behind, cross-faded over two or three stages, not one switch at 30 km/h. Standing spokes need thickness; tyres need a rounded shoulder, a tread face and near-black rubber.

    (b) as made: no. One car-less 128-pixel cube, sky alone for most of the lap, cannot put road, kerbs, hoardings or the car ahead on the paint, and that is what in-play paint in GT7 and Forza is. A cube drawn live at the player's car (a face or two a frame, 256 pixels, blurred by roughness, with road and low-detail cars in it) would, with roughness per material so carbon and rubber stop mirroring.

    (c) as made: no. A thin dark sheet a third opaque disappears. Glass needs strong grazing reflection of sky, a tint, a banner and wiper, a rear screen, and a cabin lit enough to show seat and helmet through it.

    (d) as made: no. The rear units are close: add bloom, spill on fascia and road, and a large brake step. The front lamps must be rebuilt as a housing with elements behind a lens.

    (e) as made: no. One model in eight liveries cannot. The scripted cage could give three or four bodies differing in roofline, tail height, lamp signature and wing mount, with liveries that differ in layout, not only colour.

    (f) as made: yes at chase distance, where only a helmet shows. For the grid and title it needs a visor, a helmet design and hands on a wheel that turns.

    (g) as made: no. Before all of these, the tail's form: crown and depth (recessed grille, set-in exhausts, a diffuser with volume, a thin wing section), and grounding (dark tyres, a contact shadow). No material rescues a flat wall.

    **3. The one part first**

    The paint and what it reflects, on the player's tail and rear deck, with a live cube. It is the one part whose ceiling is set by the page (no ray tracing, no screen-space reflections) and not by modelling hours; if it fails, nothing else carries the cars. Judge it in near chase, in sun on the back straight and in shade on the grid (the framings of `4-sun-near` and `1-grid-near`), beside r02 and r12 (in play). c01 and c03 are publicity: the ceiling, not the test.

## The reading of V17: what the cars may cost (2026-11-20, late night, the eye's track; while the first pieces were built)

One fresh agent (Fable; `target/eye10/brief-read-v17.md`), given the design's rules, the
rows V10, V11, V12, V14, V16 and V17, the entry that added V17, the tool and the three runs
of the build before. What was done with it is in `DESIGN.md`, the entry's "Its reading".
Its reading, whole:

    **1. Clauses and the tool** (`games/racing/tools/carcost.mjs`)

    - **(a)** The page's own count (`game.state.holds`), first round, read over 70 s after Enter. The tool's bars are not the row's: heap 450 (row 455), entities 47,246 (row 49,057; no run's number). As shipped it fails the build before on the bars run (453 > 450).
    - **(b)** Summed resource sizes, first round: makeable. The bar is a rounded print compared unrounded; the build before fails at 122.04.
    - **(c)** rAF intervals. `> 33` counts every 33.3 ms frame (the printed rows show it), so "none over 33" means no dropped frame, the 99 % is dead, and "less one point" is overridden by "and one". One address gives verdicts from one round.
    - **(d)** Made as written, through 20 s of race in far chase only.
    - "First seconds no worse" has no number and no test: not made.

    **2. What all four miss**

    - GPU memory the program does not count: the cube's faces, mips and depth, mirror targets. The entry leaves it to the builder's word (rule 2). Measure: sum `createTexture`/`createBuffer` bytes in the counter already injected.
    - Work under the 16.7 ms cliff: more passes, bodies that no longer batch. Measure: `beginRenderPass` and draw calls per frame per view, same counter, against the build before; unmoved by load.
    - Cost at speed: in three of four views the cars stand. V16's "three-lap half of V10 no worse" is absent from V17's row. Restore it.
    - Pipelines first needed after 20 s (blur stages, other views, a ghost). Run the counter through a lap of all four views.
    - Time to the title: printed (12.1 to 12.9 s), unbarred. Bar it against the build before.

    **3. Bars**

    - 349 MB: firm (215 + 134 in all three visits), truly sourced. It holds the 17.8 MB of cubes to be given back; if the live cube is uncounted, (a) passes by construction.
    - Heap 455: not firm (one build: 437, 439, 453). Truly called the builder's own.
    - Entities 49,057: 1,983 over the build, about 250 a car free. "The cars may add nothing" is untrue of it.
    - 122.0: truly sourced, but for the rounding. (d): firm.
    - (c): movable. The same build at load 8 or less gave the start 100, 94.4 and 83.3 % on time (0, 61, 169 late). A one-frame margin fails a free change and passes a costly one after a bad baseline.

    **4. Contradictions**

    - V16(a) holds the same heap count to 450; V17 says 455, the build reads 453: a bar moved to fit the build, with no entry changing V16 (rule 4).
    - V11: V17(b) drops V16's "V11's 80 MB stands".
    - V10: (c) claims V10's rule; `> 33` forbids the 1 % V10 allows.
    - "Bodies that differ" against "all the same car" (The game): needs its own entry.

    **5. Verdict**

    Change it first: one heap bar with V16 and the tool's bars made the row's; entities at the build's count; textures, passes and draws counted and barred; threshold 34 ms and a margin wider than the build's own spread; V10's lap restored.

## The turning wheel and the tyre, one piece first (2026-11-20, late night, the eye's track; V12)

The critic's items 4, 5 and 11 and its "(a) as made: no". A helper remade the wheel in
parts that turn and parts that do not (a barrel, lip and hub never turned; ten spokes; three
stand-ins of the spokes as a shutter leaves them at about 60, 120 and 250 km/h, cross-faded
by speed; the caliper held behind) and the slick (a new section, a scrubbed band): branch
`eye10-model` at `893a553`, `target/eye10/wheels-piece.md`. Its own reading: turning it
reads as a spoked wheel now, paler and flatter than c03; tyres in sun still paler than
r02's. One fresh agent (Fable), from files only, a first look as a file of its own
(`target/eye10/judge-wheels/first-look.md`, then `questions.md`; `now/`, `before/`, `ref/`
there). Its first look and its answer, whole:

    FIRST LOOK (as written to <repo>/games/racing/target/eye10/judge-wheels/first-look.txt before questions.md was opened)

    a-apex-1 (blue 12, three-quarter front, slow corner)
    Both wheels read as turning. The front wheel face is a pale grey disc with the spokes smeared into a soft fan; the hub is a light blob; the yellow caliper stands still and sharp behind it, which is right. The rear wheel is a paler, emptier dish. The tyres are a dull brown-grey, not rubber black, with one thin orange-yellow line drawn round the sidewall and no lettering to be seen. They sit on the road with a shadow under them. On the cars further off the wheels are small grey discs with a fleck of yellow.

    a-apex-2 (blue 12, square side-on, close; the clearest moving view)
    Spokes are blurred into about ten soft wedges that I can still count, a half-blur that suits a slow corner. The centre nut is sharp, the caliper is sharp and does not turn. The rim lip is a clean pale ring, a little ragged and speckled on the right of the front wheel. The gaps between the spokes are nearly the same grey as the spokes, so the wheel is flat and low in contrast: I do not feel a deep dark space with a brake disc in it. Low in both rims there is pale blue-grey, and in the rear one a streak of green, as if the sky and the green track arrow show in or through the wheel. The tyre is a flat matt brown-grey ring with a hairline yellow circle; all the lettering has gone and has left no ghost band; there is no sidewall roundness, no shoulder, no bulge where it meets the road. It looks like a plain ring cut out of card. The yellow car's wheel at the left edge looks the same.

    a-apex-3 (blue 12 going away, rear three-quarter)
    The rear wheel is seen at an angle and looks like an empty shiny bowl: a bright sky-blue and white inside, a white cap floating in the middle, and only two or three dark wedge shapes where spokes should be. It reads as hollow, a cup with nothing in it, and too bright and blue for the inside of a wheel. The front wheel, nearly edge-on, has the same blue inside. Tyres brown-grey with the yellow hairline. The yellow car at the left edge has a darker wheel with blurred wedges and a large yellow caliper, and looks better than the blue car's.

    b-120 (red 7, side-on, about 125 km/h, in shadow)
    The spokes are gone entirely. The front wheel is a smooth dark grey disc with a pale rim ring, a soft blurred hub and the yellow caliper sharp behind; it reads as spinning fast. The rear wheel is a pale grey cone shaded light to dark, with a yellow caliper and a soft hub; it looks like a smooth funnel or a bare hubcap more than a spoked wheel at speed. The two wheels do not look alike. Tyres are black here, the yellow line barely there. Nothing else in the picture says speed, so the wheels carry it alone.

    4-sun-near (the player's view, sun)
    Only the bottoms of the two rear tyres show, either side of the diffuser. They are wide, khaki-brown in the sun rather than black, with pale lengthwise streaks down the tread like ribs or dust smeared by rolling. They sit on the road with a soft dark edge under them. Being so near the road's own colour they do not stand out as black rubber.

    1-grid-near (the player's view, shade)
    Two near-black blocks under the car, with very faint upright stripes, merging with the car's own shadow. Nothing wrong and nothing to look at. The cars ahead show the same small black blocks.

    2-held-wheel (standing, close on the front wheel)
    A ten-spoke wheel. The rim lip is a clean bright ring, the centre has a modelled hex nut, behind is a dark disc with curved slots and a big plain yellow caliper with no detail on it. The spokes are the weak part: each is built of three or so straight flat pieces with steps and kinks between them, lit in hard light and dark rectangles, like folded card and not cast metal. The inside of the barrel low down is pale and grainy. The tyre is the best part: crisp grey "ONDRAX" four times and small "RACE SLICK GT" on the sidewall, a thin yellow ring, a slight shading at the shoulder. It is a perfect circle with no flattening where it meets the ground. The whole thing is dim in the shade.

    2-held-side (standing, whole car side-on)
    At this distance both wheels look good: spokes read as spokes, lettering is legible on both tyres, calipers show yellow, rims catch a little light. The kinks in the spokes can still just be seen. Tyres black, round, standing on the road.

    2-held-low-behind (standing, low behind)
    The rear tyres are two tall near-black slabs with rounded lower corners and faint upright stripes; wide, as they should be on such a car, but nearly featureless, with no visible shoulder curve or sidewall and little to tell rubber from shadow.

    ANSWERS

        told apart: turning from beside the track: yes. The tyres from behind in the chase view: yes in sun (4-sun-near), no in shade (1-grid-near). Standing on the grid: yes close (2-held-wheel), barely at whole-car distance (2-held-side).

        first: The turning wheel has no depth or darkness: the inside of the rim is a pale, sky-blue-lit shell and the smeared spokes are nearly the same grey as the gaps, so it reads as an empty bright bowl or a flat pale disc, where c03 and r16 show a dark, deep dish with the brake inside and streaked highlights. Worst in a-apex-3 (rear wheel a hollow blue cup with a floating cap), also a-apex-2 and the rear wheel of b-120.

        then:
        - Standing spokes are built of straight flat pieces with steps and kinks, lit in hard light and dark rectangles: folded card, not cast metal (2-held-wheel; just visible in 2-held-side).
        - Moving tyres are a flat matt brown-grey ring with no rounded sidewall, no shoulder, no bulge at the road, and only a hairline yellow circle; c03's tyre is black, rounded, with a broad soft smeared band (a-apex-2, a-apex-1, a-apex-3).
        - Front and rear wheels of one car at one speed do not match: front a dark flat disc, rear a pale cone lighter inside than the shaded car around it (b-120).
        - In sun the chase-view tyres are khaki-brown, the tone of the road, with pale rib-like streaks; r02's are near-black slivers (4-sun-near).
        - Track colour and sky show low inside the rim, a green streak and blue-grey, as if the wheel were see-through or mirror-like (a-apex-2 rear wheel; a-apex-3).
        - The rim lip is ragged and speckled along one side when moving (a-apex-2 front wheel).
        - The caliper is a large plain yellow slab with no detail and the barrel floor is pale and grainy (2-held-wheel).
        - The standing tyre is a perfect circle with no flattening at the ground, and from low behind a featureless black slab with stripes, no shoulder curve (2-held-wheel, 2-held-low-behind).
        - Only the wheels say speed at 125 km/h; the car and ground are sharp, so the smooth discs read partly as hubcaps (b-120). c03 and r16 blur the whole scene, but they are publicity pictures.

        not given away by: The sidewall lettering and thin yellow ring standing (crisp, right size, 2-held-wheel, 2-held-side); the clean rim lip and modelled centre nut standing; the caliper staying still while the wheel turns; blur that grows with speed (countable wedges at 42 km/h, smooth at 125) and lettering that vanishes in motion; the front wheel of b-120 as a dark spinning disc, close to c03's; tyre width, stance and contact shadow from behind; the chase-view tyres in shade (1-grid-near); the whole wheel at whole-car distance (2-held-side) and on far cars (a-apex-1).

        better than before: yes. Standing: straight, even spokes replace tangled crooked ones, the lettering is larger and legible, a metal nut replaces the red one (2-held-wheel, 2-held-side). Turning: the wheel now shows spokes sweeping, graded by speed, where before it was a spokeless dark dish with rings and a sharp red nut at any speed. But before's dish was darker and deeper, nearer c03 in tone; the new one is paler and flatter. From behind: faint streaks on the tread where before it was plain; a small change, the colour in sun is unchanged.

        can it reach the bar as made: no as a whole. Turning and chase view can, by tone and shading alone: a dark barrel that does not pick up sky or show the track through it, the disc and caliper read behind a smear with real contrast and radial highlight streaks, front and rear lit alike, a black tyre with a rounded sidewall and a soft smeared marking band, darker rubber in sun. Standing cannot: the spokes must be remodelled as smooth cast shapes with clean shading, the caliper given detail, the tyre a shoulder and a flattened contact.

        Where the references do not show the thing: no reference shows a standing wheel close; I judged the grid view by the modelling and material quality visible in c03 and r16 and by what those games' wheels are known to look like at rest. r02, the only in-play reference, shows the chase-view tyres only as dark slivers with no tread detail; I judged that view by tone and grounding alone. c03 and r16 are publicity or photo-mode pictures with whole-scene blur; no reference shows a trackside wheel in ordinary play, so the turning judgement is against a higher finish than play would show.

    Only first-look.txt was written in the folder; enlarged crops used for looking are in /private/tmp/claude-501/<claude-project>/1b11d2b1-94f2-4513-976e-89d0e172af2f/scratchpad/jw/.

## The paint and what it mirrors, one piece first (2026-11-20, late night, the eye's track; V12)

The critic's second of sixteen and the part it said to make first ("(b) as made: no ... A
cube drawn live at the player's car ... would"). A helper found that the page can draw a
cube of the place as the game runs (`app/src/mirror.rs`: a second camera draws one face a
frame at 256 pixels, what a mirror needs and no more, its own blur for the smaller sizes;
test balls mirror the place) and set the paint anew (`app/src/paint.rs`: less of a metal,
rougher, a coat at 0.1, the livery dimmed; carbon without a coat): branch `eye10-paint` at
its fourth commit. Its own reading: "Would I tell it from the references? Yes, at once ...
The balls prove the cube; the body barely shows it." One fresh agent (Fable), from files
only, a first look as a file of its own (`target/eye10/judge-paint/first-look.md`, then
`questions.md`; `now/`, `before/`, `ref/` there). Its first look and its answer, whole:

    Both parts follow: the first look as written to `<repo>/games/racing/target/eye10/judge-paint/first-look.txt` before `questions.md` was opened, then the answers. Nothing else in the repository was read or changed; crops for looking went to the scratchpad.

    ## FIRST LOOK (verbatim from first-look.txt)

    **4-sun-near**
    The tail panel is a flat, even orange-red, lit like a painted board or a matt vinyl wrap. There is no highlight on it, no hot spot from the low sun, and nothing of the sky, the road or the kerbs shows in it. Its only variation is a faint blotchy darkening toward the left and right ends. Sponsor lettering is crisp and cream; small rivet dots sit along the panel edges. The deck under the wing carries cream, yellow, dark red and navy stripes with a blue-violet cast over the left half, which reads as a soft sky tint or the wing's shadow, not as a mirrored thing. The roof ahead is a different red: rose-crimson, not the orange-red of the tail. The wing is a flat brown-grey slab with no weave and no gloss, like unpainted plastic. The tyres are warm grey-brown, lighter than rubber, with no sidewall. The exhaust is two dark tubes in a flat grey plate, without metal gleam. The mesh reads as mesh. The lamps are unlit dull red blocks. Diffuser fins are flat grey. Nothing on the car says "lacquer".

    **4-sun-far**
    The same at smaller size: a red-orange slab for a tail, striped deck with the same blue cast, pinkish roof and scoop, dark tube frame seen through the rear opening. No highlights and no reflections anywhere. It reads as a clean, matt, toy-like model.

    **1-grid-near (shade)**
    The tail drops to dark oxblood and its lettering dims. A faint warm orange smear lies across the panel near the TESSARO name, like a very blurred reflection of something warm. The upward faces (deck, haunches) are no longer red: they are gunmetal grey with soft amber patches and one red glowing patch on the right haunch. They read as dull polished metal or a grey shell picking up blurred surroundings, not as red paint in shadow. The wing is near black with a thin lighter edge. The lit tail lamps are the brightest and most convincing thing. The exhaust rims pick up a bronze gleam.

    **1-grid-far (shade)**
    The roof, scoop, deck and haunches read pale pewter-silver with cream-warm highlights. The car looks like a silver car with a red tail board; the white car beside it looks to be made of the same stuff. The shine is broad and shapeless: I cannot find the grandstand, the gantry, a horizon or a cloud in it. Red survives only on the vertical rear panel, dark.

    **3-t1-braking-near (sun, among cars)**
    My car's tail is again flat orange-red, with a little darkening at the corners and under the wing. Its haunches beside the wing are greyish. The white car at left has a cream-white flank, flat lit, with crisp decals and a panel line; nothing of the road, the kerb or my red car shows in its side. Its wheel is a flat light-grey disc, like plastic; the tyre is grey with a thin yellow ring. The wing is dark brown-grey and matt.

    **2-held-front34 (shade)**
    The body is a dusty brick-rose red with low contrast, like primer or a faded satin wrap. A milky veil lies over the bonnet: the cream stripes and number roundels wash toward grey-pink and are hard to read. There is a broad, soft, lighter sheen on the bonnet and front wing tops with no shape in it, and one narrower highlight along the wing crest and nose edge. The door stripes and stickers are present but dim. Sills and splitter are dark matt grey. The windscreen shows no glass: I look straight in at the cage and helmet. The wheels are bright flat grey spokes with a yellow caliper and red nut, like plastic. The white lamp signature is crisp and bright. The far pink car reads pastel.

    **2-held-low-behind (shade)**
    The tail is dark oxblood, nearly flat, a little lighter toward its top edge. Across the black wing runs one thin sharp line, green at left, red in the middle, pale after: either a mirror-sharp sliver of the gantry banner or a fault; it looks like a fault. The roof bubble beyond is glossy silver-white, like chrome. The exhaust tips gleam bronze. The diffuser strakes are black with a soft sheen. The right end plate is brown-orange and flat.

    **2-held-rear34 (shade)**
    This is where a coat shows most. The flank and rear haunch carry smeared warm bands, orange and yellow, over dark grey-black, with pale soft smudges on the haunch; I cannot tell livery stripe from reflection. It looks like gloss over a dark body mirroring a blurred, low-detail world: no pit building, no gantry, no grass edge, no sky line can be picked out. The roof is dull maroon with a fine panel line; the engine cover is silver. The number panel on the door is veiled and milky. The exhaust tips have a blue-gold heat tint, which is good. The wheels are grey turbine spokes, flat lit; the tyres have a thin yellow line and lettering. The end plate is a flat orange-brown card.

    **In sum:** in sun the car is a matt, evenly coloured model with no highlight and no world in it. In shade the upper surfaces turn grey-silver and smeary and lose their red, the vertical tail goes dark and flat, and the reflections that do appear have no recognisable shapes.

    ## ANSWERS

        told apart: yes in sun; yes in shade.

        first: The gloss here has no edges and takes the colour away instead of lying over it: in shade the upward faces turn a shapeless pewter-grey and the car reads as a silver car with a red tail board (1-grid-far), and in sun the same paint is a flat chalky salmon slab with no highlight and nothing on it (4-sun-near). The references' paint keeps one deep colour under crisp light and dark shapes (r02's red engine cover, c03's door).

        then:
        - In sun the tail, which fills the player's view all race, is one even salmon-orange face: no sun highlight, no dark-ground/bright-sky split, no gradient (4-sun-near, 4-sun-far, 3-t1-braking-near). Part of this is the shape's: a flat upright face has no curve to carry a highlight. The paint's part is that even a flat lacquered face would mirror the road and horizon behind the camera, and this one mirrors nothing.
        - In shade the red is lost from every up-facing panel: the haunches, red in sun, are grey when sampled (saturation about 0.04 to 0.15) (1-grid-near, 1-grid-far). Some of the pale is livery (cream and navy deck stripes, cream roof panels), but the red parts go grey too.
        - It is not one red: orange-salmon tail and rose roof in sun (4-sun-near), oxblood tail and gunmetal deck in shade (1-grid-near), dusty brick on the bonnet (2-held-front34). In the references a car's colour keeps its hue across light and only its brightness changes.
        - A milky grey film over the livery in shade: BREVIK and ONDRAX nearly vanish, and the door number panel and sticker rows go grey and soft (1-grid-near, 2-held-rear34, 2-held-front34).
        - The carbon wing in sun is a flat warm brown-grey card with no weave, no satin sheen and no light edge (4-sun-near, 3-t1-braking-near). The references' wings are near black with a satin gradient (r02, r03, c03). In shade it goes near black and passes.
        - No glass anywhere: the rear opening and windscreen are holes onto the cage and helmet, with no sheen or sky in them (4-sun-far, 2-held-front34). The open rear is the model's doing; a screen with no reflection is the surface's.
        - No small hard glints in sun: rivets, panel edges, exhaust rims and the exhaust plate are all dull (4-sun-near). The references have pin-sharp sun glints (c03 handle and bolt heads, r03 Corvette tail).
        - Wing, tyres, diffuser and road sit at the same putty value in sun, so the red has nothing black to sit against and looks more washed (4-sun-near). This is not a paint fault but it makes the paint look wrong.
        - The white car a metre away mirrors nothing in its flank: no kerb, no road band, no red from my car (3-t1-braking-near). r03's Aston flank carries a dark road band and the trackside.
        - The thin green/red/white line across the wing (2-held-low-behind) is the gantry banner seen through the slot between the two wing elements, not a reflection as my first look guessed. It reads as a glitch; it is the shape's, not the paint's, and was there before.

        not given away by: the crisp sponsor lettering and livery layout in sun; panel lines and rivet dots; the mesh and the bright metal behind it; the lit tail lamps' glow in shade; the blue-gold heat tint on the exhaust tips (2-held-rear34); the black wing in shade; the cool sky tone on up-facing panels in shade, which is the right direction but far too strong; the smooth glossy sky gradient on the roof dome (2-held-low-behind); the wing's shadow on the deck in sun.

        what shows in the paint:
        - 4-sun-near: nothing recognisable. A blue-violet cast on the deck under the wing (sky-filled shadow or sky tint, no cloud); the tail shows no road, horizon or kerb.
        - 4-sun-far: nothing.
        - 1-grid-near: a cool grey-blue sky tone on deck and haunches with no cloud shape; no grandstand, gantry or neighbouring car's lamps though all are close. The orange swirl on the tail is in the paint texture (also in before/), not mirrored.
        - 1-grid-far: the same sky-toned shine on roof, scoop and haunches with warm highlights on the scoop top; no shape in it.
        - 3-t1-braking-near: nothing on my tail; nothing in the white car's flank.
        - 2-held-front34: a soft pale sky sheen on bonnet and front wing tops; the race-control building directly behind and the white grid line beside the car do not appear.
        - 2-held-low-behind: a smooth sky gradient on the roof dome, the one place sky convincingly shows; nothing on the tail or wing.
        - 2-held-rear34: a grey film over flank and haunch; no pit wall, garages, road or grid line; heat tint on the exhaust tips.
        - The references mirror: r12 (shade) has readable clouds and sky in the rear glass, a sky gradient over the roof and light catching the shoulders. r03 has a dark road and trackside band along the Aston's flank, trees in its glass, bright sky on its deck and sun glints on the Corvette. c03 has a hard-edged tree line and ground in the door, sky in the side glass and glints on handle, mirror and bolts.
        - Where the references do not show it: r02 (sun, chase) shows little mirrored scenery, so in sun I judged by its colour depth, the crisp wing shadow on the red cover, the clean gradients and the lens highlights. No reference shows a red car in shade from the chase view (r12 is grey, c03 is overcast and a publicity picture), so in shade I judged by r12's glass and gradients and c03's red. No reference has a flat upright tail.

        better than before: no. No recognisable reflection has appeared in any picture, and the red is darker and greyer in every view. Sampled on the tail in shade, saturation fell from about 0.6 to 0.4 and brightness by a third (1-grid-near, 1-grid-far, 2-held-low-behind). The livery, clear in before/2-held-rear34 and 2-held-front34, now sits under a grey film; the wing in sun is a shade lighter and browner. The one gain is that the tail in sun no longer burns out to clipped orange (4-sun-far). Net: worse in shade, about level in sun.

        can it reach the bar as made: no. As made, the coat mirrors a blurred, shapeless surround and pays for it in colour, so more of it gives a greyer car, not a glossier one. What would do it: a clear layer over an undimmed red that mirrors a surround with edges (sky/ground split, horizon, stands, gantry, the car alongside), so the gloss lies on the colour instead of replacing it; a hard sun highlight and small glints on edges, rivets and exhaust; one hue held from sun to shade; carbon that is black with a satin sheen in sun; glass that carries the sky. Even then the flat upright tail will show only one patch of the world and no travelling highlight; that remainder is the shape's.

## The panel on the cars remade: V12 (2026-11-20, near midnight, the eye's track)

Three fresh judges (Fable, each alone, each with a folder of its own, `target/panel-16-judges/judge-1` to
`judge-3`, a first look as a file of its own there (`first-look.md`, then `questions.md`: the fixed brief
with V12 alone); none told of another or of what was built) judged V12 from one run of the takes' parts
1 to 3 (`target/panel-16/`, 57 files in 5.9 minutes) on the frozen build of commit `adac44e` on port 7897:
the cars remade (three shapes from one body, liveries that differ in layout, wheels in parts with three
stand-ins for speed, a slick with a scrubbed band, the tail's face crowned and leaning, what the rear
lamps throw, front lamps behind a lens, a wiper, a net of webbing, a driver with a visor, a cube of the
place drawn as the game runs and paint set anew under it), nothing else changed since the last panel's
build but track A's qualifying. A critic (Fable, `target/brief-critic-16.md`) after all three had answered.

| line | 1 | 2 | 3 | the last panel |
|---|---|---|---|---|
| V12 | no | no | no | no, no, no |

| judge | its first fault now | the last panel's first fault | the same? |
|---|---|---|---|
| 1 | the ground off the tarmac: "flat, tiled ground with hard seams - grass as a carpet of identical tufts ending in a ruled line at the dirt, gravel as a flat texture with dotted pebbles and a square-edged patch of another gravel" | the cars ("the same body with plain disc wheels ... a near-empty cabin and paint that carries a soft sheen but no reflection") | no: the cars are its first "also" ("paint and glass carry almost no reflection of the place, rear tyres are featureless black shapes, and all eight cars are one body in different paint") |
| 2 | the ground beside the road: "the gravel trap is a flat speckled sheet with a pasted-on brown patch, and the grass bank behind the Armco is visibly faceted into striped triangles with black-stump trees" | "the world beside the track is an unfurnished blockout" (bare pit lane, a box of a pit building, a wedge of a grandstand) | in part: still what stands beside the track, now the gravel and the bank where it was the pit lane and buildings (those are its second "also"); the cars, its first "also" last time, are now only "car paint mirrors nothing of the world around it" inside its first "also" on light in shade |
| 3 | the venue "modelled but not dressed or lived in (an empty, unmarked pit lane with weeds in it and dark empty garages, no person anywhere but the stand, a featureless sheet of gravel with one pasted-on patch, a faceted banded grass mound, plain slab walls)" | the cars ("paint that mirrors neither sky nor track, black panes for glass ... plain dish wheels and smooth black tyres") | no: the cars are its second "also" ("hold up in full sun from low ... but their paint and glass do not mirror the place they are in, and in shade or from further off they go flat and muddy") |

The line fails as before. The cars, first for two of three last time, are first for none; all three still
name them lower down, and all three in the same words: the paint mirrors nothing of the place. Judge 1
still sees one body in different paint. Wheels and tyres are named by one (rear tyres from behind), glass
by two, lamps by none; the first looks call the car's tail "the most finished thing in the game" (2) and
the apex pictures "the best pictures here" (1, 3).

### Judge 1

    First look, judge 1 (written before reading questions.md)

    Seen: index.md, 1-title, 1-grid-clean, 1-grid-first-visit, 1-lap1-braking-hairpin (+clean), 1-lap1-hairpin-apex,
    1-views-back-straight-3-bumper, 2-trackside-apex-1 and -3, 2-trackside-beside-1 and -3, 2-lights-pits, 2-lights-stands,
    3-lap-sheet-01 and -03.

    1. What it is: a circuit racer of the Gran Turismo / Forza / GRID kind. Eight closed-cockpit GT cars with invented
       sponsor liveries on one hill circuit ("Valmore Park") at a low, golden evening sun, chase camera by default, with a
       broadcast-style display (place, tower with gaps, sector times, map, gear/speed/revs). It reads at a glance as a real
       racing game, not a prototype: roughly the look of a good PS3-to-early-PS4 racer or the top of mobile, not of today's best.
    2. Grid: the eye goes to the red car's tail (lit brake lights, mesh, wing, readable decals), then up the road to the start
       gantry and lights, then the crowd in the stand. The stand, banners, gantry and long shadow across the road sell a place.
       The grass verge is a flat, very saturated green with dark speckle; the pit building on the right is plain and empty.
    3. Braking, chase: eye goes to the car, then the green chevron line and the two cars ahead, then the 200 board. Road has
       convincing wear and a long car shadow; the bottom third of the frame is a heavy blur smear even at about 110 km/h. The
       scene beyond the road is thin here: one even wall of same-looking trees, a rail, a small hut. A rival's front wheel pokes
       into the bottom-left corner, cut by the frame (and by the map when the display is up).
    4. Apex from low (trackside): the best pictures. Eye goes straight to the blue no.12: livery, number panel, yellow-walled
       tyres, brake disc, paint catching the sky. Kerb is painted and worn. What gives it away: the foreground grass is a carpet
       of identical little tufts with a hard line where it stops at the dirt; wheels are simple; no driver visible in the dark glass.
    5. Beside the track: eye goes to the string of differently coloured cars, then follows the road up the hill through the
       esses to the far hills - a real sense of a circuit laid on land. Unfinished here: the gravel trap is a flat texture with
       dotted pebbles and a square-edged patch of a different orange gravel in the middle; a row of white boards along the
       inside reads as placeholder; tree shadows are fine.
    6. Pit straight from above: eye goes to the staggered grid of eight, then the full grandstand, then the hills. Composition
       is right. But the pit lane is bare tarmac - no crews, no kit, no cars, no people anywhere but the stand - and the pit
       building is boxes with dark glass. The grass strip between track and pit wall is a flat green band.
    7. Grid from outside the fence (2-lights-stands): dark and muddy, nearly all wall and fence; the distant hill shows blotchy,
       low-resolution patches of forest like a painted backdrop. The weakest picture.
    8. Film sheets: holds together in motion - cars bunch through turn 1, the player goes side by side with the green car, the
       display updates sensibly (sector best banner, gaps). Light changes round the lap. Several frames show the green car and
       the player's car door-to-door at 0.01 s for seconds on end, looking pressed together; no smoke, dust, sparks or marks
       come off any car anywhere; nobody leaves the road.
    9. Cars overall: all eight look like the same body (maybe two) in different paint. Good liveries; the shape itself is
       a bit faceted at the wing/diffuser and the cockpit is opaque.
    10. Unfinished, in order of how much it shows: grass and gravel (flat, tiled, hard edges); empty pit lane and lifeless
       trackside (no marshals, crews, people off the stand); one-species tree wall and painted far hills; no particles or
       effects off the cars; same-bodied field. Display and title are the most finished things here - they look shipped.

        V12 no
        fault: Everything off the tarmac is flat, tiled ground with hard seams - grass as a carpet of identical tufts ending in a ruled line at the dirt, gravel as a flat texture with dotted pebbles and a square-edged patch of another gravel - where r06, r19 and r09 show ground that is grown, worn and blended into the kerb.
        where: 2-trackside-apex-1.jpg (the whole foreground) and 2-trackside-beside-1.jpg (the gravel trap); the same in the verges of 1-grid-clean.jpg and 2-lights-pits.jpg
        also: The car that fills the default view is flat beside r04/r07: paint and glass carry almost no reflection of the place, rear tyres are featureless black shapes, and all eight cars are one body in different paint (1-grid-near-clean.jpg; 2-trackside-apex-2.jpg against -4).
        also: The venue is empty beyond the one grandstand: bare pit lane with no crews, kit or cars, box pit building with dark glass, no marshals or people at any corner, an even one-species tree wall and a blotchy painted far hill (2-lights-pits.jpg against r20/r19; 2-lights-stands.jpg).
        also: Nothing comes off the cars in the film - no tyre smoke, dust, sparks or marks through a whole first lap of close racing - and the green car sits pressed against the player's flank at 0.01 s from about 0:49 to 0:55 (3-lap-sheet-03.jpg, top row).

    Notes for the caller: I did not open the game or run look.mjs; judged from the takes and references r04, r05, r06, r07, r09, r14, r17, r19, r20. No view was lacking. Files: <repo>/games/racing/target/panel-16-judges/judge-1/first-look.txt (written before questions.md was read). Nothing else created or changed.

### Judge 2

    First look, judge 2. Written after the index, the grid (clean and first-visit), the hairpin braking zone
    (far, far with display, near), the four Turn 1 apex pictures, the four Turn 1 beside-the-track pictures,
    the pit straight from above, the grid from the stands, and film sheets 01 and 02. Nothing else read yet.

    1. What it is: a circuit racer with eight made-up GT cars on a made-up parkland track ("Valmore Park") in low
       evening sun, with a broadcast-style display. It reads as a real 3D racing game of roughly the Gran Turismo 5 /
       early Assetto Corsa generation, not as a prototype: at a glance I would take it for a shipped console game from
       about 2010-2013, not for one of today's.
    2. Grid: my eye goes first to the red car's tail (lit lamps, mesh, exhausts, sponsor lettering), then up to the
       gantry and its name board, then the crowd. The grandstand is full and reads as people. The right side (pit
       building) is plainer and darker, and the lower half of the frame is a large sheet of evenly grey asphalt.
    3. Chase under braking: eye goes to the lit brake lamps, then straight to the tree line, which is one continuous
       wall of the same green at the same height across the whole frame. The road blurs at the bottom, the car casts a
       long clean shadow, there is a 200 board and Armco. The car itself sits flat; nothing in a still says "braking
       hard" except the lamps. A green chevron racing line floats on the road.
    4. Near chase: the car holds up well close: livery, numbers, diffuser fins, glowing exhaust tips. The back of
       the car is the most finished thing in the game.
    5. Apex from low: the best pictures. Eye goes to the leading car's number panel and sponsor block, then the
       yellow-lined tyres and calipers, then the worn red-and-white kerb. Liveries are distinct per car and crisp.
       The grass nearest the lens is a carpet of identical spikes; the far fence, tyre wall and small stand are thin.
    6. Beside the track (from above, behind the barrier): the weakest set. Eye goes to the big empty gravel trap in
       the foreground: a flat tan texture with scattered dark specks and one odd brown patch. The far barrier
       carries a row of blank white boards. The distant grass bank has stripes/terraces in its shading. Cars at this
       distance look good and bunch believably; two of them (55 and the teal one) look merged into each other.
    7. Pit straight from above: a complete, readable place: full stand, gantry, grid boxes, pit lane, garages, race
       control, flags, hills behind. Eye goes down the line of cars to the gantry. But the pit lane and paddock are
       deserted: no crew, no equipment, no one on the pit wall, no marshals anywhere. The stand's side wall and the
       trackside wall are bare slabs.
    8. Grid from the stands: dark and muddy through the fence; the hillside behind shows blotchy low-detail tree
       patches; this is the one picture that looks like an older or cheaper game.
    9. Film sheets: it holds together in motion as far as stills can say: the field stays in a pack through the
       first corners, cars go side by side, one runs wide and kicks dust, the light turns with the track (glare into
       the sun on the Sweep), a sector banner appears, a bridge with boards crosses the back straight.
    10. Display: clean, modern, legible; place/lap, tower with gaps, timing, map, gear and speed. It looks like the
        most "current" part of the game, and it is fairly large on the screen.
    11. What looks unfinished: no people outside the grandstand (pits, marshals' posts, pit wall); blank white
        boards at Turn 1; the gravel; the uniform tree wall and blotchy far hills; plain slab walls; asphalt with
        little variation away from Turn 1's tyre marks; no smoke, heat, sparks or visible body movement under
        braking; the sky is heavy grey one way and blue the other, which makes some views dull and flat.

    V12 no
    fault: Once the camera leaves the driver's seat the ground beside the road reads as stand-in terrain, not a resolved place: the gravel trap is a flat speckled sheet with a pasted-on brown patch, and the grass bank behind the Armco is visibly faceted into striped triangles with black-stump trees, where the reference games resolve every such surface.
    where: 2-trackside-beside-1.jpg (also -3 and -4): the foreground gravel, and the bank to the right behind the barrier
    also: Light in shade is flat and muddy and car paint mirrors nothing of the world around it: in 2-lights-stands.jpg the pit building, wall and far hill sink into one dull grey-green with blotchy tree patches (against r07, r17, r09).
    also: The circuit is deserted outside the one grandstand: no crew, equipment, vehicles or marshals in the pit lane, garages, pit wall or posts in 2-lights-pits.jpg (r12 and r20 are populated).
    also: In the heaviest braking zone (1-lap1-braking-hairpin-clean.jpg) the backdrop is one uniform wall of the same tree at one height, and the car shows no braking beyond its lamps: it sits level, with no disc glow and no smoke.

### Judge 3

    First look, judge 3 (written before reading the questions)

    1. What it is: a circuit racer of the Gran Turismo / Forza / GRID kind in a browser: eight invented GT cars in full sponsor liveries on one invented hill circuit ("Valmore Park") in low evening sun, with a broadcast-style display. At a glance it reads as a real commercial racing game of about the PS3-to-early-PS4 years, not as a prototype; it does not read as a current one.

    2. Grid (1-grid-clean, near, first-visit): my eye goes first to the red car's lit tail lamps and the lettering on its wing, then up the road to the gantry and its name board, then to the crowd in the stand. The stand, gantry, pit boxes and far hills make a believable place. The road under the car is a flat grey noise with no rubber, grid paint almost absent from this angle, and the pit wall is a plain slab.

    3. Chase under braking (1-lap1-braking-hairpin, lap2 near): the eye goes to the car and its glowing lamps and exhausts, then to the green arrows on the road, then to a wall of trees that is all one green and one height. A neighbour's front wheel pokes huge into the bottom-left corner, half under the map. The car's own shadow is a very large, very black blob that takes a third of the road. Nothing says "heavy braking" but the lamps: no nose dive I can see, no smoke, no heat.

    4. Apex from low (2-trackside-apex-1..4): the best pictures here. The eye goes straight to the car: paint with a sheen, crisp decals, yellow calipers, yellow tyre bands, spinning wheels, worn paint on the kerb, dirt verge between kerb and grass. These could pass for a mid-budget game's photo mode. Weaknesses: grass is a carpet of the same little spikes; cabin glass is dark and I cannot make out a driver; the stand behind is pale and small.

    5. Cars from beside the track (2-trackside-beside-1..4): the weakest. The eye goes to the big flat sheet of gravel in the foreground with one orange-brown patch that looks pasted on, then to the cars, which are small and go muddy in the tree shade. In two pictures a teal car and number 55 seem to be drawn half inside each other. The grass mound behind the barrier shows stepped bands like contour lines.

    6. Pit straight from above (2-lights-pits): reads as a real venue: full stand, hoardings, gantry, garages, a control tower, flags, wooded hills. But the pit lane is empty and bare (no people, no kit, no cars, no painted boxes), the end of the stand is a blank tan wedge, and verges are flat green. 2-lights-stands is murky: half the frame is a dark wall and fence, and the far hillside has blotchy tree patches.

    7. Film sheets (01 to 04): one steady evening light all round the lap, a recognisable track with kerbs, tyre walls, catch fencing, marker boards, bridges, dark rubber lines; a dust puff once when a car runs wide. The field is close and it looks like a race. For about ten seconds the green 31 sits door to door with the player and several times a rival fills the left edge, cut by the camera. Away from the pit straight the surroundings are mostly trees and fence: few landmarks.

    8. Display: clean, legible, in one consistent style (red place box, tower with gaps, sector boxes, rev lights, map). It looks professional. The map and the tower cover a lot of the left side.

    9. Unfinished or thin, as I see it: empty pit lane and no people anywhere but the stand; flat gravel and the pasted patch; banded mound; samey trees; no driver visible; overlapping cars; rivals' wheels cutting into the camera; pitch-black car shadows and murky shaded sides; no brake/tyre effects beyond lamps, exhaust glow and one dust puff; bumper view is mostly blurred road.

    V12 no
    fault: Away from the cars and the main grandstand the venue is modelled but not dressed or lived in (an empty, unmarked pit lane with weeds in it and dark empty garages, no person anywhere but the stand, a featureless sheet of gravel with one pasted-on patch, a faceted banded grass mound, plain slab walls), which gives it away as unfinished at once beside the dense, worked pit straights and trackside of GT7, Forza Motorsport and F1 24 (r09, r12, r20, r16).
    where: 2-lights-pits.jpg, the right half of the picture (pit lane and buildings); the same fault in the lower half and the mound of 2-trackside-beside-1.jpg
    also: The road and ground are matte and uniform under a low sun: no sheen on the asphalt towards the light, no cracks, seams or grid boxes to be seen from the chase view, and the player's car throws one pitch-black blob of shadow across a third of the road (1-grid-clean.jpg, 1-lap1-braking-hairpin-clean.jpg; against r04, r09, r12).
    also: The cars hold up in full sun from low (2-trackside-apex-2.jpg) but their paint and glass do not mirror the place they are in, and in shade or from further off they go flat and muddy (2-trackside-beside-3.jpg, 2-lights-stands.jpg; against r07, r16, r24). (On enlarging, the teal car and 55 of my first look are side by side, not overlapping, and drivers are present: not faults.)
    also: The heaviest braking zone shows nothing of braking but lamps and exhaust glow (no pitch, smoke or disc glow), the tree line there is one green wall, and rivals' wheels are cut through by the camera at the frame's left edge (1-lap1-braking-hairpin-clean.jpg bottom left; 3-lap-sheet-01.jpg at 0:07 and 0:09; 3-lap-sheet-03.jpg 0:49 to 0:59).

### The critic's list after it

    **1. Differences a player would notice, worst first**

    1. Paint mirrors nothing: one broad highlight, no sky, kerb or neighbour in it; flat in shade. `2-trackside-apex-2.jpg`, `1-grid-near-clean.jpg` vs r13, r07.
    2. Cars from beside the track are jagged dark toys: stair-stepped edges, crawling wings and mesh, white-disc wheels, no lens blur. `2-trackside-beside-1.jpg` to `-4.jpg` vs r19, r08.
    3. Pit building is bare boxes: flat dark glazing, empty lane, void garages, nobody on wall or balcony. `2-lights-pits.jpg` vs r20, r12, r09.
    4. No life beside the track away from the stand: no marshals, cameras, tents; blank white board backs. `2-trackside-beside-4.jpg` vs r19, r08.
    5. Road is matt: no sheen toward the low sun, no rubber on straights, no grid numbers or launch marks. `1-grid-clean.jpg`, `2-lights-pits.jpg` vs r04, r09, r12.
    6. Glass reads black from kerb and chase; the driver shows only from above. `2-trackside-apex-2.jpg` vs r07, r24.
    7. Gravel is a flat photo with stamped pebbles and a hard-edged brown patch. `2-trackside-beside-1.jpg` vs r19.
    8. Grass is one saturated green with sparse spike tufts; infield olive with faceted mounds. `1-lap1-hairpin-apex.jpg`, `2-trackside-beside-2.jpg` vs r15, r08.
    9. Walls and armco are untextured slabs; armco sparkles with white specks. `1-grid-clean.jpg`, `1-lap1-braking-hairpin-clean.jpg` vs r04, r09.
    10. Cars 60 m ahead dissolve to dark noise, lamps unreadable. `1-lap1-braking-hairpin-clean.jpg` vs r03.
    11. Heavy braking shows lamps only: no smoke, dust or heat. `1-lap2-braking-hairpin-near-clean.jpg` vs r15, r08.
    12. Far hills carry hard-edged forest blobs and banding; trees are one green wall. `2-lights-stands.jpg`, `1-lap1-braking-hairpin-clean.jpg` vs r08, r03.
    13. Kerbs are clean flat paint: no ridges, rubber or dirt. `2-trackside-apex-1.jpg` vs r16, r23.

    **2. The first six**

    1. As made: no. It needs its real surroundings mirrored sharply (a cube captured at the car each frame, or screen reflections) under a clear coat.
    2. As made: no. Edge smoothing fails on thin parts; needs temporal or supersampled smoothing, simpler far models, and a long lens with blur on those cameras.
    3. As made: no. Boxes with painted panes cannot pass; needs modelled mullions, reflecting glass, lit garages with cars, kit and crew, people on the wall.
    4. As made: no; nothing is made there. Needs marshal posts with figures, camera towers, tents, vehicles, printed boards.
    5. As made: yes. Same surface plus a roughness map that glints at low angles, and decals for numbers, rubber and patches.
    6. As made: yes. A cabin and driver exist; lighten the tint, light the cabin, put sky on the screen.

    **3. The cars**

    By distance, worst first:
    - Beside the track (`2-trackside-beside-1.jpg` to `-4.jpg`): jagged; dark and flat in shade; wheels glare white; eight read as one silhouette in eight colours (r19).
    - Cars ahead in chase (`1-lap1-braking-hairpin-clean.jpg`): mesh and decals shimmer to noise by 50 m (r03 keeps shape and lamps).
    - Own car, chase and grid (`1-grid-near-clean.jpg`): tail flat red in shade; tyres smooth black drums; wing a slab without weave or thickness; diffuser blades paper-thin (r13, r14). Lamps, mesh, decals and fasteners hold.
    - From the kerb (`2-trackside-apex-2.jpg`, `-4.jpg`): told by mirrorless paint, unlit headlamps, black glass, void grille, bare tyre walls (r07, r16).
    - Film (`3-lap-sheet-01.jpg` to `-04.jpg`): passes at sheet size; the field ahead smudges.

    By part:
    - Paint and what it mirrors: as made: no (see 2.1). Decals and panel lines are at the bar.
    - Wheels and tyres: as made: yes. Add sidewall print and a rounded shoulder, a disc behind the spokes, more than one rim and finish; every rim seen is one silver design.
    - Glass and cabin: as made: yes (see 2.6).
    - Lamps: as made: yes. Tail lamps are near the bar and need glow that survives distance; headlamps are unlit and need lit elements and flare (r07).
    - Shapes that tell the eight apart: as made: no. They appear to be wing, scoop and lamp variants of one mid-engined body; r19's field needs three or more distinct proportions.

