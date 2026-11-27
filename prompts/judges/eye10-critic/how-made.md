# How the cars are made now

- **The page**: the game is a web page drawn with WebGPU in a browser.
  It has no ray tracing and no screen-space reflections; a view has one
  cube picture of surroundings that everything in it mirrors.
- **Body**: all eight cars are one model, made by a script (a smooth
  surface over a cage of sections, with panels, grooves and parts cut
  into it and set in; about 92,000 triangles). Each car has its own
  livery picture (4,096 pixels square over the whole body) and number.
- **Wheels and tyres**: a modelled wheel (spokes, a brake disc, a
  caliper) is drawn while the wheel turns slower than about 30 km/h;
  above that a smooth stand-in is drawn in its place (the spokes and
  the tyre's wall averaged round, as a turning wheel blurs). The tyre
  is one rubber material with a picture for its wall.
- **Paint**: the livery's colour under a clear coat. It mirrors a cube
  picture of the place (128 pixels a face, taken beforehand with no
  cars in it; thirty-four of them between the grid and the first
  corner, the sky alone elsewhere on the lap); every car in view
  mirrors the same cube. No car mirrors another car, the road's
  markings as it passes, or anything that moves.
- **Glass**: a thin dark sheet, a third opaque, over a modelled cabin
  (a cage, a seat, a dash).
- **Lamps**: rear units are modelled (a housing, lit elements that
  brighten with the brake, a lens); the front lamps are as the
  pictures show.
- **The driver**: as the pictures show.
