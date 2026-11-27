# GT car: what the references say (written before modelling)

Looked at r07 (GT7, GT500 cars nose-on low), r16 (Forza, prototype and GT from the side-rear),
r24 (F1 24, low front), r13/r14 (Forza, rear of a road coupe and of a wide-body racer at dusk),
car-now.jpg (the present car, chase view).

Proportions (r07, r16): roof about 1.2 m on a body 2.0-2.2 m wide: width over height near 1.8.
Tyres fill the arches: gap under 4 cm, tyre top within a hand of the fender top. Tyre is about
60% of the body's height at the axle. Ground clearance a thin dark line; the splitter is the
lowest, foremost thing. Cab forward: screen base over the front axle's rear, a long flat tail.

What makes them read as race cars at a glance:
1. Stance: wide flared arches standing out from a pinched waist, wheels flush with the arch lip.
2. A big rear wing as high as the roof, as wide as the body, on swan necks, endplates with decals.
3. A deep black splitter out ahead of the nose, with dive planes on the bumper corners.
4. A black lower body: sills, skirts, diffuser; the colour sits above a dark base.
5. Openings with black depth: mouth, brake ducts, bonnet extractor, fender louvres, side intakes.
6. A dense livery: big angular colour blocks, number panels, a screen banner, 20+ small decals.
7. Dark multi-spoke wheels, fat slick tyres with lettering and a stripe.
8. Lamps as bright LED strips with housing depth (r07 white rows; r13 red outlines).
9. Seen through glass: cage tubes, a helmet, net.
10. Panel cuts, vents, quick-release pins: lines breaking every large surface.
11. Clear-coat paint with the sky in it; carbon satin beside it.
12. Antennae, mirrors on stalks, wiper, tow loops: small sticking-out things.

From the chase camera (7 m back, 2.2 m up) the player sees: the wing's upper face (a wordmark
across it), endplates, the engine cover and roof (number, stripes, scoop, louvres), the rear
panel (lamps left and right, wide and bright; r13, r14), the diffuser and exhausts in shadow,
the rear tyres' width poking under the body corners, the rear bumper decals. So: rear lamps
wide LED bars set into a recessed black panel, a wing with a light wordmark on carbon, roof
number, strong centre stripes, diffuser strakes, rear tyre faces visible.

Decisions: driver stays where the game has him (central seat, x=0): the car is a single-seat
central-drive GT, which is also its own invention. Tyre visual centre sits ~4 cm inboard of
the wheel node so the car is 2.2 m wide rather than 2.3.

## Stages, as built (2026-11-19)

a. Proportions (target/gtcar/a, b): the first cage was a smooth concept car: fixed by a sill
   standing out under a cut-in door, wings with flat tops and a wall down to the bonnet and
   engine cover, creases along shoulder, sill and arch, a nose and tail face. The side then
   read as a GT1/GT3 coupe beside r16.
b. Openings by pushing cage cells in (mouth, ducts, bonnet extractor, wing louvres, vent
   behind the front wheel, intake ahead of the rear, tail panel, engine cover); aero as
   separate parts set on the body by ray casts.
c. Wheels: first ten thin spokes read as loose sticks close up; now seven forked spokes
   under a flat boss. Sidewall lettering was mirrored at first (u flipped).
d. Lamps: tail lamps rebuilt as housings standing on the recessed panel with bracket-shaped
   LED bars; headlamp housing enlarged round the corner, LED blocks, a running strip, a lens
   subdivided from the same cage cells.
e. Livery by projection: found the tail read all black from the chase camera (tail made the
   car's colour again), scheme edges stair-stepped at 6 m (soft edges), decals clipped where
   side and top panels meet at the shoulder (moved off the seam), the wing's name unreadable
   from behind on the upper faces (moved to the flap's under face, which is what a chase
   camera sees).

Found in the game's code, not in the brief: the wheel nodes must hang from a root whose own
frame is z up (game.rs moves them along z and steers about z); a spinning part's rotation is
overwritten (so right wheels cannot be turned copies); the simulation's body box ends 1.89 m
behind the origin (tail shortened from 2.22 to 2.08).
