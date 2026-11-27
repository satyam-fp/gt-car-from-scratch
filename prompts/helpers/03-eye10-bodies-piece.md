# Bodies: the interim note (helper B, branch `eye10-body`, 2026-11-20)

## What was chosen, and the price of each way

Measured on the car's file as made now (`gtcar.py`, read back from the glb):

| way | triangles in the file | bytes in the file (and on the GPU) | drawn per car |
|---|---|---|---|
| a whole second body (the cage built again with other curves, cut, laid out, painted) | 49,199 (the body's mesh, all its materials) | 1.27 MB | the same as now |
| a kit on the one body (what differs hangs from a node) | B 652, C 948 | B 30 KB, C 63 KB | A 91,992; B 90,203; C 90,499 (was 91,773) |

The livery never drawn was 1.0 MB of the file (3.95 MB to 2.96 MB with both
kits in it). Two more whole bodies would have cost 2.5 MB against the 1.0
given back, and a cabin, glass and arches that had to be fitted to each;
two kits cost 0.09 MB. **Kits**, so: one body, cabin, wheels, mesh, pipes
and diffuser, and under three nodes `ShapeA`, `ShapeB`, `ShapeC` what makes
the outline and the lamps. The page gives each car one node and removes
the other two (`game.rs`, `SHAPES` and `shapes`, 41 lines added).

## What differs

- **A** (red 7 the player's, green 31): the high two-element wing on swan
  necks above the roof line, a roof scoop, lamp units of five blocks.
- **B** (blue 12, black 55, pink 90): no wing; a ducktail right across the
  tail (the lip 12 cm over the deck, 7 cm behind the face), a fin from the
  roof's end to the tail, and one lit bar the tail's whole width (a strip
  that is the tail lamp over ten long blocks that are the brake lamp).
- **C** (yellow 23, white 4, teal 61): a low single wing far back (its top
  under the roof, its trailing edge 2.34 m behind the origin), carried on
  two plates from the body's corners; a clean roof; two round lamps a side
  (a lit ring, a chrome cone, a disc with a hot middle).
- On the grid no car stands beside one of its own shape (from the front:
  blue or yellow, green A, white C, the player's red A, black B, teal C,
  pink B).
- Liveries: four layouts of the colour blocks where there were two (a
  wedge; a pale lower body; the rear half another colour behind a raked
  line with a hoop over the roof; a belt along the flank with one broad
  stripe over the top), each car its own title sponsor on wing, sill,
  bonnet, screen and tail (TESSARO only on red), wings carbon, navy,
  white or black, the number on the fin of B.

## Pictures (the page, port 7897; `cars/` here)

- `cars/body3.jpg` (sheet of `cars/body3/`): the far and near chase view
  on the grid; the whole field from behind and above; low behind white 4
  (C), green 31 (A), black 55 (B); three-quarter behind C and B.
- `cars/body2.jpg`: the round before (B on white, to compare the same car
  in two shapes).
- `cars/body4grey.jpg`: the same views with every car one grey (`&grey=1`).
- `cars/before.jpg`: the build before.

## Deviation from "one first"

B was made first, but C's kit was written in the same sitting before B was
looked at in the page (it is 948 triangles and one function): both were
looked at together in `body2`/`body3`. Nothing of C had to be undone.

## What a third costs

As measured: 63 KB in the file, nothing more per car drawn (each car has
one kit), no picture, no material, no pipeline (every kit uses materials
the car already has). A fourth would cost the same order.
