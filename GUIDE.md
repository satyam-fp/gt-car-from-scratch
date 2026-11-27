# Building a detailed GT race car from nothing with Claude

A teaching guide, reconstructed from how Claude actually built the GT car in the
Tachyon racing game (`games/racing/tools/gtcar.py`, 19–21 Nov 2026).

No model was downloaded and nothing was AI-generated. The car is one Python
script that Blender runs without a window. In about 35 seconds it writes:

| What | Number |
| --- | --- |
| Script | `gtcar.py`, 3,809 lines of bpy + bmesh + numpy |
| Car | `gtcar.glb`, 94,079 triangles, 3.1 MB, three body kits (A/B/C) |
| Liveries | 8 JPEGs (red and blue at 4096², six at 2048²), painted pixel by pixel in numpy |
| Shadow hull | `gtcar_shadow.glb`, 3,714 triangles |
| History | 35 commits, 15 kept versions and several fresh-judge rounds, over 3 days |

On 2026-11-27 the script was re-run from this pack. It gave the same `.glb`
size (3,129,024 bytes) as the shipped file, and byte-identical red and blue
liveries. See `output/rebuilt-2026-11-27/`.

---

## 1. Why a script, and not a download or an AI model

Read `docs/PLAN-decision-to-model-the-car.md`. In short:

- **Downloading failed.** No free GT3-class car could be fetched without an
  account: Poly Haven and Khronos have none, and the free ones on OpenGameArt
  and itch.io look like toys. The Khronos concept car with bolted-on aero
  (`tools/aero.py`) was judged *"a smooth, swollen road-car shell with a wing
  bolted on"*.
- **Image-to-3D was rejected.** It would give *"a fused lump with painted-on
  wheels and somebody's real car in it"*.
- **A script can make what a GT car is made of:**
  - a body lofted from cross-sections under a subdivision surface
  - arches, vents and panel lines cut into that body
  - lathed wheels and tyres
  - glass, a roll cage and a seat
  - a livery painted into UVs that the script lays out itself.

  The script also keeps the simulation's wheel positions and tyre radius
  exactly, so the car still drives the same.

**Lesson:** decide this deliberately. A script wins when the object is made
of regular engineered parts and has a contract with code: wheel nodes, node
names, material names, scale.

---

## 2. The loop that made it good

The first version was built in one afternoon and looked like a race car in Blender.
Everything after that came from one loop:

```
references  ->  write down what makes it read  ->  build (one piece first)
     ^                                                   |
     |                                                   v
 fix list  <-  FRESH judge (did not build it)  <-  look in the GAME, at the player's distance,
                answers in a fixed form            beside a reference picture
```

Here is what each step looked like in practice.

1. **References first, in words.** Before any modelling, Claude looked at
   screenshots from GT7, Forza and F1 24. It wrote `judgements/first-pass-notes.md`:
   proportions in metres (*"width over height near 1.8"*, *"tyre gap under 4 cm"*),
   **12 things that make a GT car read as a race car** (stance, wing, splitter,
   black lower body, openings with depth, a dense livery…), and what the chase
   camera actually sees. Every later decision traces back to this list.
2. **Read the contract with the game.** Before building, find out what the code
   expects. For this car:
   - wheel nodes `WheelFrontL` and the others, under a z-up root, at fixed centres
   - the game overwrites the spin rotation, so right-hand wheels must be meshes
     of their own
   - the physics body ends 1.89 m behind the origin, so the tail was shortened
   - material names the game looks up (`Paint`, `Brakelight`, `Glass`…).

   All of this is in the header of `gtcar.py` (lines 1–112). Write the contract
   down at the top of your script.
3. **Block out, then add parts in stages.** Each stage gets check renders from
   fixed cameras (front34, rear34, side, chase, rearclose, wheel, cabin, top).
   Each render is put beside a reference with `beside.sh`. See
   `pictures/progression-*.jpg` and the stage notes below.
4. **Put it in the game before judging.** *"What a model looks like in Blender
   is not what a page draws."* A Blender render with soft studio light hides
   flatness.
5. **Use a fresh judge.** A different agent that did not build the piece gets
   only picture files and references. It answers in a fixed form:
   `told apart: yes|no / first: / also: / not given away by: / can it reach the bar as made: / how sure:`.
   See `prompts/judges/`. Builders always think their work is better than it is.
   Every builder's own verdict here was kinder than the judge's.
6. **One piece first.** When a judge says *"can't reach the bar as made"*,
   rebuild one piece the new way (for example, only the tail panel and lamps).
   Judge that piece, and only then do the rest.

### The three rules the judges forced (worth more than any code)

From `judgements/SCORE-car-sections.md`, after the tail was judged *"a flat
upright board with parts laid on it"*:

1. **Depth first:** recesses, things behind openings, bevels. Decals and
   fasteners come after. *"Geometry made by script reads as flat unless it has
   depth behind openings, bevelled edges and a surface that answers light."*
2. **Tone against the references before detail.** A recess must be dark and a
   mesh black. The depth that was modelled got lost again because the inside
   was lit too brightly.
3. **Judge each round at play distance first (6–8 m chase), then close up.**
   Do large form (curvature, thickness, section) before small recesses.

Also: **hard parts come from clean profiles** (lathe, prism, extruded outline),
never from warped shapes. The diffuser strakes show what happens otherwise.

---

## 3. The timeline (what changed, and why)

`history/versions/HOW.md` has every version, and `history/gtcar-by-commit/INDEX.txt`
has every commit, with the file at that commit.

| When | Step | What triggered it |
| --- | --- | --- |
| 19 Nov 14:09 | **Commit 01, 745 lines:** body cage + wheels | the plan's decision to model the car |
| 14:21–14:50 | Commits 02–09: openings, aero, lamps, cabin, livery by projection, shut lines, `--steer/--bump` | stages a→h in `pictures/01-first-pass-tries/` |
| 19 Nov | **v1** shipped (76,807 tris) | judge 1: *"tail a flat slab… pictogram lamps… comb diffuser… no tyre showing"* |
| 19 Nov 18:00 | **v2/v3:** curved tail, lamp units under lenses, wheel blur stand-ins, dark glass, a denser 4096 livery | the 11-point list in `prompts/helpers/00-pass2-brief.md` |
| 20 Nov | **v4:** a field of 8, with six more liveries and drivers (`props.py`) | the game needed 8 cars |
| 20 Nov noon | **v5:** rear remade as parts on a hull | critic: *"a blank slab from behind"* → judge: **"no as made; change the way first"** |
| 20 Nov 13:19 | **v6:** the tail made depth-first (modelled mesh bars, a bay with silencer and pipes, a domed lens) | judge: **"can reach the bar as made: yes"** + the 3 rules |
| 20 Nov night | **v7–v11:** parallel helpers (bodies/kits, wheels, tail face `tail_y`, front lamps + cabin, paint) | `prompts/helpers/03-eye10-brief-*.md` |
| 20 Nov 23:26 | **v12:** all of it merged into one car, three shapes | panel 16 |
| 21 Nov | v13 mirrors on arms; v14/v15 car 7's livery (MIXAR; the driver's name left to the game) | owner's request |

---

## 4. Tour of `gtcar.py` (the techniques worth copying)

Line numbers refer to `kit/tools/gtcar.py`.

### 4.1 The contract and small tools (lines 145–360)
- `WHEELS`, `TYRE_R`, `FA`/`RA`: wheel centres and arch geometry, taken from
  the simulation.
- `curve(keys, soft)`: a smooth 1-D function through key points (linear
  interpolation, then a Hann-window blur). **The whole body is defined by
  about 15 of these curves along the car's length**: width `W`, shoulder
  height `ZS`, valley `ZV`/`XV`, cowl `ZCF`, roof `ZCR`, floor `ZF`, and so on.
  To change the car's look, edit a curve's keys.
- `material(...)`: one Principled BSDF factory. Every material is named,
  because the game finds materials by name.
- Primitives: `lathe` (wheels, lamps, pipes), `prism`, `box`, `tube`
  (cage, stays), `plate` (fins, endplates).

### 4.2 The body: a control cage lofted from sections (lines 360–720)
- `stations()` lists the positions along the car where a cross-section is
  taken. Near the arches the stations follow the arch circle (`THETAS`), so the
  arch is part of the grid. A **shut line is three stations close together with
  the middle one set in**, which gives a real groove after subdivision.
- `section(y, arch, theta)` returns the **14 points of half a cross-section**:
  floor → sill → side → shoulder → wing top → bonnet or cabin rows → roof
  centre. The special cases (door cut-in above a standing sill, open arches,
  tail corners cut away behind the wheels) are all `if` branches here.
- `tail_y(x, z)` is **the single function that defines the tail's face.** The
  cage's last section, the face's own rows and every tail part are placed from
  it. *"Change the tail's form there and nowhere else."*
- `body_cage()` makes a grid of faces from the sections. `recess()` pushes cage
  cells inward to make openings: an inset rim stays in the paint, the walls go
  dark, and creases are set on the edges.
- `build_body()`: mirror in X → remove doubles → `face_out` (normals made
  consistent) → **Subdivision Surface level 2**, applied.

### 4.3 Real cuts (lines 735–870)
- `carve(body, cutters)`: the openings are **EXACT boolean DIFFERENCEs** with
  `material_mode="TRANSFER"`, so the inside of each cut gets the cutter's
  material (dark).
- `groove_cutter`, `tail_cutters`: shut lines and the tail band are cut as
  real gaps a few millimetres wide, not painted lines.
- `class Surface` (line 844) is a BVH tree of the body. **Every part placed
  "on" the body (aero, mirrors, lamps) is set there by ray casts.** That is how
  parts sit on a curved surface with no gaps and no clipping.

### 4.4 Aero, tail, kits (lines 872–1900)
- `aerofoil()`: a real wing section with chord, thickness, camber and a flap.
  `ENDPLATE` is a shaped outline. Swan-neck mounts and brackets are separate parts.
- `build_tail`, `tail_lamps`, `tail_mesh`, `tail_bay`: **depth first**:
  - lamps built from the inside: housing → chrome bowl → light-guide blade
    (`Taillens`) → brake blocks (`Brakelight`) → a domed lens with a
    chamfered rim
  - `lattice()` mesh bars over a bay 42 cm deep, with a silencer, a
    cross-member and pipes through a heat shield.
- `kit_b`, `kit_c`, `build_kits`: **three car shapes from one body.** The
  parts that differ (wing, ducktail, fin, lamps) hang under the nodes
  `ShapeA`, `ShapeB` and `ShapeC`, and the game shows one per car.
- `lamp_spill`: thin sheets for the light the rear lamps throw onto the tail
  and the road. The game lights them when the car brakes.

### 4.5 Cabin and wheels (lines 2029–2430)
- `build_cabin`: the cage is built around the driver (`driver_7.glb` from
  `props.py`), at the eye point the game uses for its inside camera.
- `wheel_meshes`: tyre section → lathe (48 segments). Normals are set by hand
  (`set_turned_normals`). Ten crowned spokes. A dark barrel. **Three blur
  stand-ins** (`…TyreBlur`, `…RimBlur`, `Streak1–3`) that the game swaps in
  at speed.

### 4.6 The livery: UVs by projection, then painting in numpy (lines 2432–3300)
This is the cleverest part:
- `lay_uv(o, "body")` sorts each face by the way it faces (left side, right
  side, top, front, rear), then **projects it orthographically into its own
  rectangle** (`PANEL`) of one square texture, at a fixed pixels-per-metre
  (`S = 340·K`).
- `body_positions()` draws the body's triangles into the picture, so that
  **every texel knows its (x, y, z) position on the car in metres.**
- `paint_livery(P, masks, scheme)` paints with numpy masks over those
  positions, for example `band(z, 0.6, 0.7)` or `ge(x, …)`. The edges are soft
  over 3.5 mm. Colour blocks, then seams, number panels and decals. The livery
  is therefore designed **in the car's own metres**, not in UV space.
  `SCHEMES` holds 8 colour layouts.
- `render_masks()`: the lettering is drawn once with Blender's own font into
  white-on-clear masks, then stamped onto the livery. All brands are invented
  (Tessaro, Brevik, Ondrax…), with MIXAR on car 7 at the owner's request.
- `tyre_picture`, `weave_picture` (carbon), `wire_picture`, `core_picture`
  (the hot centre of a lamp): small textures made procedurally.

### 4.7 Look, then export (lines 3442–3809)
- `stage()`: a ground plane, plus the game's own HDRI sky, rotated so its sun
  comes from a chosen direction. `VIEW` lists 21 named cameras, which
  include the game's exact chase cameras (6.6 m back, 2.0 m up, 48° field of view).
- `export()`: glTF, one root `GTCar` with z up, turned to the game's y-up. The
  paint is white in the file, and the game multiplies it by each car's livery.
- `shadow_hull()`: a low-poly hull for cheap shadows.
- `main()` (line 3694) is the recipe in order: masks → materials → body →
  carve → aero → faces → cabin → wheels → UVs → kits → liveries → export →
  check renders.

---

## 5. Run it yourself

```sh
cd kit
sh build.sh                 # ~35 s, ~2.4 GB RAM -> kit/out/ (glb + 8 liveries) + kit/out/check/*.jpg
SIZE=2048 sh build.sh       # lighter liveries
GREY=1 sh build.sh          # clay: the shape only
```

You need Blender 5.x at `/Applications/Blender.app`, or set `BLENDER=/path`.

Useful flags when calling Blender directly (see the header of `gtcar.py`):

| Flag | What it does |
| --- | --- |
| `--views front34,rearclose` | render only these check views |
| `--shape B --paint blue` | look at another kit in another livery |
| `--steer 25 --bump 0.05` | check that the arches clear a turned wheel |
| `--blur` | show the wheels' blur stand-ins |
| `--only red` | write only these liveries |

`kit/` mirrors the repo's layout (`tools/`, `app/assets/props/driver_7.glb`,
`target/download/<sky>.hdr`), so `gtcar.py` runs without changes.

---

## 6. How to drive Claude through this (prompt templates)

The real prompts are in `prompts/`. Here they are condensed into a sequence
you can reuse for any hard-surface asset.

**Step 1: study before modelling**
> Look at these reference pictures (files…). Before writing any code, write
> `notes.md`. It should give the proportions in metres, the 10–12 things that
> make this read as a <GT race car> at a glance, and what the player's camera
> sees from <6.6 m back, 2 m up>. Then read <the game code that loads the
> model> and write down the contract: node names, axes, origin, wheel centres,
> material names.

**Step 2: build by script, in stages, looking each time**
> Write one Blender script, `gtcar.py`, run headless with
> `blender -b --python gtcar.py -- <out> --check <pics>`. Build the body as a
> control cage lofted from cross-sections under a subdivision surface, with
> arches in the grid and shut lines as grooves. Openings are cage cells pushed
> in or boolean cuts. Parts are placed on the body by ray casts. After each
> stage, render front34/rear34/side/chase beside the references, look at them,
> and write what is still wrong before going on.

**Step 3: judge it with a fresh agent (the real template is `prompts/judges/02-eye5-car-judge-brief.md`)**
> You are judging one part of a game's picture against <GT7, Forza, F1 24>.
> You did not make it and owe its maker nothing. Use only these files:
> <in-game shots at play distance, the same shots before the change,
> references>. Answer in this form and nothing else: `told apart: yes|no /
> first: <the one thing that most gives it away + file> / also: … / not given
> away by: … / can it reach the bar as made: yes|no, and what the model needs
> vs what the renderer needs / how sure:`.

**Step 4: rebuild one piece the new way (the real template is `prompts/helpers/02-eye5-brief-car-depth.md`)**
> The judge said <quote>. Remake ONLY <the tail panel and lamps>, depth
> first: recesses, things behind openings, bevels, hard parts from clean
> profiles. Look at every round in the game at 6–8 m first, then close up.
> Keep under <N triangles / M MB>. Report what you decided, and why.

**Step 5: parallel helpers once the method is proven**
> Give each helper one area (bodies/kits, wheels, tail face, cabin + front
> lamps, paint). All of them share `brief-common.md`: what to read and no
> more, where to put evidence, a budget, "decide, don't ask". Merge into one
> script.

What made these prompts work:
- They are **narrow**: one piece, and an explicit list of what to read "and no
  more".
- They **quote the judge word for word.**
- They set the **bar**: *"would a player tell it apart from GT7?"*
- They require **evidence files** (pictures) and not claims.

---

## 7. Pitfalls met on the way

- Sidewall lettering came out mirrored: the u axis of the tyre UVs was flipped.
- Ten thin spokes read as loose sticks close up. Seven forked spokes, later
  ten crowned ones, did not.
- Decals were cut where the side and top projections meet at the shoulder.
  Keep marks away from seams.
- The wing's wordmark on its upper face could not be read by the chase
  camera. It was moved to the flap's underside, which is what that camera sees.
- Scheme edges stair-stepped at 6 m. Soft edges (`E = 3.5 mm`) fixed it.
- The tail read all black from the chase camera, so it was made the car's
  colour again.
- The lamps stood 5–13 cm behind the body. The fix was one function for the
  tail face (`tail_y`) that every tail part is set from.
- A spinning part's rotation is overwritten by the game, so right-hand wheels
  can't be rotated copies of the left.
- The inside of the wheel barrel mirrored the sky (*"an empty bright bowl"*).
  The fix was to make it dark, matt and closed behind.
- Blender's renders flatter the model. The game's renderer (Bevy/WebGPU)
  needed its own fixes: reflection cubes, lamp bloom, darkness in recesses.
- One Blender at a time: `tools/blender1.sh` (lock, `nice`, memory check). The
  4096 liveries take 2.4 GB for a moment.
- Keep every version and its brief (`tools/keep.py`). That is why this pack
  could be reconstructed.

---

## 8. Practice exercises

1. Run `GREY=1 sh build.sh`, change one key in `ZCR` (the roof curve), run it
   again, and compare `side.jpg`.
2. Add a fourth livery layout to `SCHEMES` and render it with `--paint`.
3. Diff the first and last commit:
   `diff history/gtcar-by-commit/01_4cc3d1c.py kit/tools/gtcar.py | less`.
   Look at what 745 lines grew into.
4. Write your own `notes.md` for another vehicle (a rally car, a truck), then
   ask Claude for step 2.
