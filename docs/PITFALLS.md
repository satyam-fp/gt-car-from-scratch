# Pitfalls

Things that cost a builder here an hour or more, written down so the next
one does not pay again. Each says what happens, how it shows, and what to
do. Add to it when something costs you that much; say where you found it.

## Bevy in the browser (WebGPU)

- **A feature can fail with no message.** Look at a picture after turning
  any rendering feature on. Found so far:
  - The clear coat of a car's paint, under light from an environment map,
    draws as a flat grey film. Leave the coat off. (racing, milestone 3)
    **Why, and the mend** (racing, 2026-11-20): with a pass of normals
    drawn first (SSAO asks for one) and no MSAA, `pbr_fragment.wesl`
    reads the normal from that pass and never sets the coat's own, which
    stays zero, so the coat mirrors everything at full strength. Add the
    line to the shader's source (`games/racing/app/src/probes.rs::coat`).
  - A reflection probe (`LightProbe` with an `EnvironmentMapLight`) draws
    nothing in a browser: it needs arrays of textures. Only a view's own
    environment map works there; change that one's cube instead (racing's
    `probes.rs`, 2026-11-20).
- **Mend one of Bevy's own shaders in the copy Bevy holds, at the first
  frame.** Asked for by its path (`assets.load("embedded://bevy_pbr/...")`),
  a second copy arrives later (a minute later on the first visit after a
  new build), takes the first's place, and every pipeline already made is
  made again: the scene stood half drawn at 100 ms a frame, on first
  visits only. Find it in `Assets<Shader>` by a line of its source in a
  system in `First`. (racing, 2026-11-20)
  - Light taken from the sky had to be made from a copy of the sky's
    picture. (racing, milestone 3)
- **Shadow pictures ignore `VisibilityRange`.** Every shadow caster is
  drawn into every shadow cascade at any distance, so a detailed model
  meant only for close range still costs its full triangles in each
  shadow pass. Let only a light copy cast shadows (`NotShadowCaster` on
  the detailed one). This took a frame from 17 to 43 ms. (racing,
  milestone 3)
  **Not so in Bevy 0.20.1** (racing, 2026-11-20, looked at): a shadow
  picture leaves out whatever is outside its `VisibilityRange` from the
  camera, so a light copy made the only caster casts nothing while the
  near copy is the one drawn. Let each copy cast while it is drawn.
- **Light through a leaf is not shadowed unless asked.** With
  `diffuse_transmission` the light that comes through a surface ignores
  shadows unless the part has `TransmittedShadowReceiver`: a whole crown
  glows against the sun. And it comes through in the surface's own
  colour; a yellower light through a leaf needs a shader of one's own
  (racing's `app/src/study.wesl`). (racing, 2026-11-20)
- **A pipeline is built the first time something is drawn,** and that
  frame can take 100 to 300 ms: smoke at the first slide, marks at the
  first skid. Draw each kind of thing once, tiny or hidden from view, in
  the first frames. (racing, milestone 3)
  **Behind the loading screen, by frames, and before the game says it
  is ready** (racing, 2026-11-20; the person: "initially game is lagging
  a little"). Racing carried its camera round the lap to do this, but
  behind the title and for four seconds by the clock: a player who
  began a race inside the four seconds ended it (nine pipelines in one
  frame of 400 ms on the grid), a slow frame skipped a hundred metres
  of it, and "the first frames" came before a first visit's pictures
  had. The making is the program's own work on the page's thread (the
  shader put together for that kind of thing: about 15 ms each), not
  the GPU's, so it shows in a profile of the page. Things hidden until
  wanted are not drawn by any lap: a line drawn on the road when
  racing, a ghost that comes a lap later, lumps thrown by a wheel on
  gravel; hold one of each before the eye until ready. And `.after(Set)`
  orders nothing against systems that are `.before(Set)` when the set
  holds no system of its own: put what must have the last word on a
  camera or on what is seen in `PostUpdate`, before
  `TransformSystems::Propagate` and
  `VisibilitySystems::VisibilityPropagate` (racing's `app/src/first.rs`).
  `games/racing/tools/firstload.mjs` lists every pipeline made after the
  title came, with the shape of its vertices and how it blends, which
  says what it draws.
- **TAA smears thin bright things in motion** (a steel rail seen from a
  moving car). SMAA does not (`Smaa`, with the `smaa_luts` and
  `zstd_rust` features); it leaves fine wire a little more aliased.
  (racing, milestone 3)
- **A tint is lost on a dark photograph.** Vertex colours multiplying a
  dark asphalt photograph (a racing line 30 to 60 % darker) could not be
  seen by any judge: dark times dark stays dark after tone mapping. To
  find what a rule lays, switch the photograph off and give the material
  the photograph's mean colour; to show it, brighten the base and lay a
  dark decal over it. (racing, milestone 3)
- **The glTF loader puts a file's materials back** when more parts of the
  same file are loaded later, undoing changes made to them once. Change
  them every frame, or make the material your own copy
  (`standard_material_from_gltf_material`). It made every timing of the
  meadow study wrong for a day. (meadow)
- **Assets made for a path tracer are too heavy for real time**: trees of
  230,000 to 320,000 triangles. Make light copies (35,000 and 10,000)
  drawn by distance. (racing, milestone 3)
- **A material of one's own may add pictures but not samplers.** WebGPU
  allows 16 samplers to a shader stage, and Bevy's standard material
  with its view (shadows, light from the sky, SSAO) already binds 15. An
  extended material with its own samplers made every pipeline invalid;
  the picture stayed black behind the menus and the program quit, said
  only in the console ("The number of samplers (19) in the Fragment
  stage exceeds the maximum per-stage limit (16)"). Bind the extra
  pictures without samplers and read them with the standard material's
  own (`pbr_bindings::base_color_sampler`); see `CONSOLE=1` in
  `tools/look.mjs`. (racing, milestone 3)
- **A ground of many pictures costs most far away.** The racing ground
  read nine pictures a pixel, each filtered sixteen ways at a slant: 4 %
  of a race's frames went over 30 ms where the plain ground had 0.1 %.
  Filtering four ways (eight for the road) and reading the extra
  pictures only within 28 m of the camera (with `textureSampleGrad`,
  derivatives taken before the branch) brought it to about 0.4 %. Most
  of a view's ground is far off, and far is where a slanted read is
  dearest. Compare builds by serving the old one beside the new
  (racing's journal says how). (racing, milestone 3)
- **Emissive colours are not scaled by the camera's exposure.** Bevy's
  `StandardMaterial::emissive_exposure_weight` is 0 by default, so an
  emissive value is added on screen as it is: about 1 is white, whatever
  the exposure. Brake lamps set to 450 when off and 90,000 when braking
  (nits, as for a light) both burnt to the same pink-white, and four
  panels and two reviews said the lamps never changed. Measure a lamp in
  the frame; 0.35 off and 5 on read plainly. (racing, milestone 3)
- **Bevy makes no smaller sizes of a PNG or JPEG**, loaded alone or
  inside a glTF file: every such picture has one mip level, and is drawn
  from full size at any distance. Far off, ground photographs turn to
  noise ("white flecks"), leaves glitter, a fence's mesh vanishes, and
  sampling costs more. Three racing milestones tuned the look of the
  ground without anyone knowing; a comment said the sizes were made.
  Make them on load (racing's `app/src/mips.rs`), a few pictures a frame
  so the loading screen keeps moving, and keep a cut-out picture as
  solid at every size. (racing, milestone 4)
- **Bevy's motion blur is refused by the browser** (0.20.1). Its shader
  calls `textureSample` inside a loop that leaves early; WebGPU's
  checker forbids that (native builds do not check), the pipeline is
  invalid, and the program quits on its loading screen, saying why only
  in the console. Load the shader by its embedded path
  (`embedded://bevy_post_process/motion_blur/motion_blur.wesl`), change
  its source to `textureSampleLevel(..., 0.0)` in `Assets<Shader>`, and
  give the camera `MotionBlur` only after that (racing's
  `main.rs::blur`). The same will hold for any Bevy shader the browser
  refuses and native accepts. (racing, 2026-11-19)
- **What the program drops, the browser keeps until its collector
  comes.** wgpu in a browser never destroys a texture or buffer; it lets
  go of the handle, and the GPU process holds the memory until the
  page's garbage collector finds it, which a WebAssembly program gives
  it little reason to do. So anything made anew every frame piles up
  (racing: 2,000 buffers a second, half a gigabyte and more between
  collections, read as "the page grows while racing"). Found making
  things every frame in Bevy 0.20: its GPU clustering of lights (each
  view's lists at their first sizes, 274 KB a frame, used or not: set
  `GlobalClusterSettings::gpu_clustering = None` at startup and
  `ClusterConfig::Single` on the camera when the sun is the only
  light); `GeneratedEnvironmentMapLight` (filters its cube again every
  frame: take the component off once `EnvironmentMapLight` has been
  made and filled, if the sky does not change); and any material got
  with `get_mut` every frame, changed or not (compare first).
  And its buffers of drawn meshes' data, which it makes again at
  exactly the new size whenever a frame draws more meshes than any
  before: driving a first lap that was a megabyte-sized buffer several
  times a second (give it half as much again before Bevy sizes it:
  racing's `app/src/room.rs`).
  `node games/racing/tools/gpuwatch.mjs` counts what a page asks WebGPU
  for, what is alive, what is made every frame and, on a build with
  names kept, which system made it. (racing, 2026-11-20)
- **A material is not bound again when its picture changes.** Change an
  `Image` after a material has drawn with it and the material goes on
  reading the first copy on the GPU; the changed copy sits beside it,
  read by nothing, and both are held. Racing made each picture's
  smaller sizes a few frames after it loaded: 486 pictures were drawn
  without them for two days (leaves and far ground glittering, which
  every judge saw) and 0.55 GB was held twice. A picture must be
  changed before it first reaches the GPU: read `AssetEvent<Image>` in
  a system ordered `.after(bevy::asset::AssetEventSystems)` in
  `PostUpdate` (before it, the event is seen a frame late, after the
  first copy has gone), and keep the picture from the GPU
  (`asset_usage = MAIN_WORLD`) until it is ready. `gpuwatch.mjs` says
  which pictures alive have their levels and which a bind group reads.
  (racing, 2026-11-20)
- **A shader module costs the browser's GPU process about 2 MB for as
  long as the page holds it**: its parsed program, fifty times its
  source. Bevy keeps every module it ever made (172 in a racing race:
  340 MB, a seventh of that process). A pipeline keeps what it needs
  without it, so give WebGPU a stand-in that keeps the source and makes
  the real module only while a pipeline is made from it (racing's
  `app/src/shaders.rs`, a script put under `GPUDevice.prototype` before
  the app starts). What is let go is freed only when the collector
  comes: asking for 144 MB of `ArrayBuffer`, untouched, and dropping it
  calls it. To find what a process's heap is made of, make one kind of
  thing twice and measure (`games/racing/tools/inside.mjs`, `DUP=`).
  (racing, 2026-11-20)
- **Pictures compressed for the GPU: BC blocks in KTX2, made outside.**
  Bevy 0.20 in WebAssembly reads a KTX2 file of BC7 or BC5 blocks with
  Zstandard over it (features `ktx2`, `zstd_rust`), alone or inside a
  glTF file (the picture's `mimeType` set to `image/ktx2`; the reader
  does not check it). It cannot read UASTC or ETC1S there: turning those
  into blocks needs a C++ library. Every desktop adapter has BC
  (`texture-compression-bc`); ask it and keep the PNG for the rest. One
  byte a pixel instead of four, nothing decoded, no sizes to make:
  racing's pictures 709 MB to 219 on the GPU and its heap's most 916 MB
  to 434, for 45 MB more to fetch. With KTX-Software (`tools/kit.sh
  ktx`): `ktx create --encode uastc` then `ktx transcode --target bc7`.
  Three things it does silently: a normal map given as two channels
  comes out of `--target bc5` with a constant second channel (give four
  channels with `--input-swizzle rrrg`; check a block's bytes, do not
  trust the picture extracted from the middle step); it refuses some
  JPEGs (decode with ffmpeg first); its own smaller sizes are not the
  page's (make them yourself and pass `--levels`). The picture's
  `is_srgb` setting, not the file, says how Bevy reads it. A picture
  whose sides are not multiples of four stays as it is.
  (`games/racing/tools/compress.py`, 2026-11-20)
- **A picture waiting to be changed is held whole**, and a WebAssembly
  heap never shrinks: racing's loader decoded pictures faster than the
  page made their smaller sizes, a megapixel a frame, so all of them
  waited at once and the heap's most was three times what it used.
  Bound what waits, not only what a frame does. (racing, 2026-11-20)
- **Lights and shadow pictures are bound for the fragment stage only.**
  A material's vertex shader that reads them makes the pipeline invalid
  and the program quits, said only in the console. Light a card in its
  fragment shader. (racing's smoke, 2026-11-20)
- **A shader of one's own that does not compile leaves the page waiting,
  silently.** The title comes, a race never begins, and a tool that waits
  for `phase==='racing'` waits its five minutes. Take the first picture
  after any change to a `.wesl` file with `CONSOLE=1` (`tools/look.mjs`).
  Two that cost a run each: `from` is a reserved word in WESL (so are
  most words of other languages: `in`, `out`, `mod`, `ref`); the passes
  before the picture import `bevy_pbr::prepass::io`, not
  `bevy_pbr::render::prepass_io`. (racing's trees, 2026-11-20)
- **A card that faces the eye casts a shadow that faces the sun.** In a
  shadow's own pass the `view` a vertex shader reads is the light's, so
  a card turned "to the eye" there stands square to the sun and casts
  the whole outline of its picture: trees drawn as cards shade the
  ground under a wood for the cost of their two triangles. That pass
  has depth and texture coordinates only: no normal reaches its vertex
  shader, so keep there nothing the card's place and size need.
  (racing's `trees_far_prepass.wesl`)
- **The glTF loader reads every picture in a file**, whatever part of
  the file was asked for. A tree's file with five pictures inside,
  asked for one mesh, hands all five to the GPU. Write the meshes to a
  file of their own and load each picture once
  (`games/racing/tools/treeslim.py`; a mesh is asked for as
  `GltfAssetLabel::Primitive { mesh, primitive }`).
- **A crown drawn by a shadow picture speckles; move the leaf, not the
  shadow.** Cards shading cards is noise at every crown's lit edge.
  Look the shadow up from a place moved toward the sun by a lobe's
  radius (`pbr_input.world_position`, about a metre): a crown then
  shades its own far side and the next tree, not itself leaf by leaf.
  `pbr_input.diffuse_occlusion` above 1 is more of the sky's light on
  one material, and `pbr_input.material.diffuse_transmission` may be
  set for each pixel. (racing's `trees.wesl`)
- `Time<Virtual>` clamps a frame's time at 250 ms, so a game that steps
  by the clock falls behind the wall clock after a stall. (meadow)
- **A second camera is paid for by every sun, on every layer.** Bevy
  0.20.1 works out a sun's shadow pictures for every active camera
  (`bevy_light::build_directional_light_cascades`) and then looks
  through every thing in the scene for what falls in each, whether or
  not the sun lights that camera's `RenderLayers`: the pictures are
  never drawn, the looking is done. Racing's camera for what the cars
  mirror (256 pixels, a few thousand things on its layer) took the
  share of frames on time through a start from 85 % to between 28 and
  51 % in one sitting on a loaded machine; with the cameras taken out
  as below, 59 % beside 81 % in a second such sitting and 100 % beside
  99.9 % in a third, calmer one. Take each camera
  out of `Cascades::cascades` of the suns that do not light it, after
  `SimulationLightSystems::UpdateDirectionalLightCascades` and before
  `UpdateLightFrusta` (racing's `app/src/mirror.rs::apart`). And a
  camera with nothing on its layer still costs: `check_visibility` goes
  through every thing for every camera. (racing, 2026-11-20)
- **A second `Camera3d` is found by every query that meant the one.**
  `Query<_, With<Camera3d>>` with `.single()` stops working silently,
  and one that loops gives the new camera the game's blur, sky and
  place. Give the new camera a marker and add `Without<Marker>` to each
  (racing: nine places in `first.rs`, `effects.rs`, `main.rs`,
  `game.rs`; `first.rs` waited for ever for the new camera's blur).
  (racing, 2026-11-20)
- **A line put after a statement under `@if` parts it from its `@else`.**
  In Bevy's WESL sources `@if(X)` governs the one statement after it and
  `@else` the one after that. Racing's mend of the clear coat added a
  line between them: views with X compiled, and the first view without
  it (a camera with no pass of normals) was refused by the browser,
  "expected attribute ... @else", with every pipeline of that view
  invalid. Put the two lines in braces. And `smooth` is a reserved word
  in WGSL, as `from` is. (racing's `probes.rs::coat`, 2026-11-20)

## The page

- **CSS `backdrop-filter` held the first race start for two seconds**
  (2,054 ms against 114 ms without). Avoid it over a WebGPU canvas.
  (racing, milestone 1)
- **A page test's default address may be someone else's page.** Several
  builders serve racing pages on this machine; racing's `page.mjs`
  defaults to port 7880, where another builder's page answered, and a
  check passed lines on it. Always set PAGE to your own server.
  (racing, milestone 4)
- **The title can come before the game is whole.** "No file for 2.5 s"
  is not "loaded": on a busy machine the car's pictures were still being
  made and a judge met unpainted shells, once no cars at all. Have the
  game say when what the player first sees is ready. (racing, milestone 4)
- **A browser keeps old copies** of a list the page fetches (which sounds
  exist). After a new build the page plays nothing new. Ask afresh every
  visit (`cache: 'no-store'`). (racing, milestone 1)
- **A hidden tab's clock stops,** and a save written on unload can race a
  test that reads it. Bring the tab to the front, and wait for the save.
  (rpg, milestone 1)
- **A picture read one frame early** shows the screen before the change.
  Wait for the page to say it has drawn. (rpg, milestone 1)

## Weight

- **A local server that does not compress overstates a page's weight**
  threefold for its program: every real host compresses. Serve with
  `python3 tools/serve.py <folder>` and weigh with `tools/weight.mjs`.
- **A Bevy program for the browser is 67 MB as built for working,** 37 MB
  optimised whole and for size, 9.8 MB of that compressed, with no
  measured cost in frame time (racing, 2026-11-18). The size build takes
  five minutes, so keep it to a separate profile (racing's `ship`).
  `wasm-opt` is not installed on this machine.
- **Assets made for a path tracer weigh as much as the program:** one rock
  of 42 MB, trees of 31 and 46 MB. A light copy is needed for the page as
  much as for the frame time.

- **What a page holds is found from inside first.** Leaving parts out
  by the address and measuring the browser (nine runs) did not find that
  two thirds of racing's meshes were loose stones and blades of grass,
  one mesh a place, or that a picture of 4,096 was loaded and never
  drawn; the program counting its own pictures and meshes by size
  (`games/racing/app/src/account.rs`) found both in one run. Anything
  scattered (blades, stones, debris) is a few kinds of tile drawn many
  times, never a mesh of its own for every place: 490 MB became 41 with
  the same picture. Two runs of one page differ by 200 MB in the GPU
  process: run a comparison in one sitting, and trust no difference
  under 300. (racing, 2026-11-20)
- **A page's canvas is drawn pixel for pixel of the screen, and every
  measure here was at one pixel a point.** winit sizes a canvas by the
  browser's `device-pixel-content-box`: a laptop whose screen is 2,880
  by 1,800 draws 5 million pixels where the tests' headless window draws
  2. Players with integrated GPUs said the frame rate was poor; no test
  could see why. A game needs a most for the pixels it draws. What does
  not work: a false `window.devicePixelRatio` (winit does not read it
  for the size), and Bevy's `set_scale_factor_override` with
  `fit_canvas_to_parent` (winit lays the canvas out again by it and the
  two fight). What does: lay the canvas's parent out smaller (a share
  of the window) and scale it up with a CSS `transform`; the program
  draws the smaller size and nothing in it knows (racing's `game.js`,
  "Detail"). (racing, V19, 2026-11-21)
- **A CDN does not compress a large file for you.** CloudFront's own
  compression stops at 10 MB, GitHub Pages gives gzip only: a Bevy
  program of 30 MB goes out as it is or as gzip. Make the Brotli body
  beforehand and store it as the object, with `Content-Encoding: br`
  (every browser with WebGPU takes it). And a file kept "for a year"
  needs its content's hash in its name, with one small list the page
  asks afresh (racing's `tools/release.py`; `tools/cdn.py` serves the
  result as the CDN would, on a line of a given speed).
- **`tools/serve.py` is not a host for a second visit.** Its compressed
  answers carry nothing a browser can check them by, so every visit
  fetches the program and the models again (racing: 73.8 MB on a
  second visit). Measure second visits through `tools/cdn.py`.
- **winit and wasm-bindgen make `performance.mark`s of their own by the
  hundred** (`c1f`, `t40000001`): a page's own marks are found by name
  (`tools/firstvisit.mjs` leaves the others out).
- **`wasm32-unknown-unknown` aborts on a panic already**; `panic =
  "abort"` in a profile gains nothing there.
- **A film of the game holds the GPU's mark for its whole run, and
  behind it nothing of a performance builder's can run**: not a
  browser, and not `tools/cargo1.sh` either, which waits twenty minutes
  for a mark it has no need of (a compile draws nothing). Racing's
  performance builder (2026-11-21) had one ship build and no frame time
  in a session: the film took its takes back to back. Give a builder
  whose item is frame times the GPU by turns agreed beforehand (a take,
  then a measure), start its first build before the film begins, and
  have every measure written as a script that waits (`games/racing/tools/perf.sh`)
  so that the next free quarter of an hour is not spent typing.
- **A browser tool refuses to start with under 10 GB of disk free**, and
  a ship build folder (2.2 GB), a release (0.6 GB, twice with its gzip
  bodies) and another builder's build can cross that line in a quarter
  of an hour. A queue of measures died in a second, each with one line
  in its own log. Look at `df -g /` before a queue, keep one build
  folder, and have the queue wait for room, not fail.
- **The shell here is zsh: `set -- $v` does not part a string at its
  spaces.** A loop over "address name" pairs ran with both in `$1`.
  Write loops that part words as a `sh` script in a file.
- **A page script's top-level `const` cannot be used above its line**:
  a block put near the top of `game.js` that named `game` (made a
  hundred lines down) stopped the whole page, with the loading screen
  up and one line in the console. After any change to the page's
  scripts open the page once (`node games/racing/tools/whole.mjs
  <address>` says the title came, or the error). And `import('car.js')`
  is refused ("Failed to resolve module specifier"): a script asked for
  by `import()` needs `./` or a whole address.

## Driving by program

- **A line relaxed like a string is the shortest way round, not the
  racing line.** Pulling each point toward the middle of its neighbours
  hugs the inside of every bend; a racing line is the least bent path
  (outside, apex, outside): relax toward the point that makes the
  second differences smallest, over long reaches first. Racing drew
  the wrong one on its road for two milestones; the right one is 6 s a
  lap faster. And steering at a spot up the road cuts every corner by a
  metre or two; a Stanley law (the line's own turn, the angle to it, a
  pull back by the distance off it) keeps to it. (racing, milestone 5)

## Tuning a game's numbers

- **A car's numbers are in more places than the car.** Racing's
  drivers planned at 0.9 g and 0.8 g, written as literals in forty
  places (the autopilot, the key driver, staged tests, the page's line
  and boards), and the levels, the laps alone and the reference lap were
  all fitted to the old car. Changing the car is: the car
  (`Spec::car_concept`), `drive::CORNER`/`BRAKING` (now constants),
  `--bin reference`, build the check, `tools/fit_levels.py | paste_levels.py`.
  Find a stuck lap with `cargo run --release --example reftrace` before
  guessing. (racing, the GT car, 2026-11-21)
- **A driver that plans at one grip at every speed underuses a car with a
  wing**: braking 25 m late into a fast corner gained time (D14). Plan
  with the downforce (`drive::corner_speed`, `braking_from`).
- **More power on the same short first gear spins the wheels for good
  with the aids off**: on slicks at 416 kW the autopilot's standing start
  turned the car round (the combined slip leaves no side force). Look at
  the launch (`--example launch`) before tuning grip; the cure was the
  gearing a race car has. (racing, 2026-11-21)
- **A staged car given a speed must have its wheels given it too.** Set
  at twice the speed with its wheels at the old one, the car was braked
  by its own slicks; and a touch in a race's first half second is never
  told (`touches` waits half a second), so a staged ram must land later.
  (racing, R15, 2026-11-21)

- **Tuning a table of numbers by hand goes round in circles** when each
  number moves several lines at once: an hour of edits in the RPG's
  fight table made one line pass by failing another. Print every line a
  change touches in one run (`games/rpg`'s `play tune`), guess a change
  of structure from what fails, and score a dozen variants side by side
  (`games/rpg/tools/batch.py`; `search.py` beside it searches blindly,
  and is slower than thinking). (rpg, milestone 2)
- **A rule that names another rule's effect breaks silently** when that
  effect changes: the RPG's slag could be settled "only while put off",
  and when hits on a weakness stopped putting enemies off, no player
  could settle it without the bell. Search the rules for the word you
  change. (rpg, milestone 2)
- **A bar set on weak test players can forbid a taste line.** The RPG's
  novices had to win 95 fights in 100 and lose at most two fifths of
  the party, which capped what any fight could cost the best play; two
  builders tuned to it for most of a milestone and three taste panels
  said the fights did not push back. Before tuning to such a bar, work
  out what it leaves the best player. Where the damage comes from sets
  the gap: a blow shown a round ahead is answered by the best player and
  not by a careless one (five or six times the health lost); damage
  every player takes each round narrows it to about two; two heavy blows
  landing together on one target, each under a weak player's "guard
  now" threshold, crush the weak player. (rpg, milestone 2)
- **A count of drives that pass moves with the last bit of a number.**
  Racing's fifty excursions (a driver making one mistake at a corner and
  coming back) are each a chaotic drive: writing one sum in another
  order, which changes nothing a person could see, made it 39 of 58
  that passed where it had been 25 of 51. Tuning until "all fifty pass"
  fits the numbers to the noise. Keep on-road drives bit for bit when
  adding a number that is not yet used (branch on it), tune to where
  the middle of the costs sits and what the worst are, and treat the
  count as a reading with ten either way. (racing, D6)

## Test players
- **A staged mistake is measured in every race it is staged in, before
  the clause on what it costs is read.** Racing's one-mistake player
  braked 30 m late for the Hairpin: 3.8 s alone, but in a race of eight
  nothing at all in 5 races of 24 (following a car, its pace is held to
  that car's, so braking late changes nothing) and 5 to 11 s in others
  (from the lead into the Hairpin's gravel and round it at 33 km/h); the
  clause "a mistake of about 4 s costs 2 to 4 places" read 0 and 7 and
  was taken for how the pack races. `MEET_PLAYER=1` prints the player and
  the gaps behind it, every half second through the mistake; a lift (the
  apex speed held for so many metres) costs its time whoever is ahead.
  (racing, the twentieth builder, 2026-11-21)
- **A decision that changes how a quantity is read can make a second
  clause impossible as well as the one it names.** Reading the qualifying
  lap's level by its time withdrew `careless-level`, and also made
  `careless-grid` (a ragged lap stands fifth or lower) fail 0 of 24 in
  every setting: a lap read by its time stands where any lap stands in its
  own field. Before applying such a decision, list every clause whose
  bound was written under the old reading and rescore the last run's
  table under the new bounds (`games/racing/studies/format-run/rescore.py`): it takes seconds.

- **A search cut short reads as "no way", and "no way" reads as a fault
  in the game.** The platformer's searcher, bounded at 20,000 states,
  gave two rooms a timing window of one tick; at 150,000 one of them had
  twelve. Its "nobody is ever stuck" line failed four times for the
  searcher's sake and never for a room's. Print the bound beside every
  result a search gives, doubt a result at the bound before changing the
  game, and give the search its own tests and a way to replay one
  failing state and see its best try. (platformer, milestone 1; the RPG
  found the same of its planner)
- **A searcher's route is a speedrunner's.** Routes found by greedy
  search cleared the platformer's first rooms under a player who presses
  late 2 times in 40; routes written as a person plays ("right held,
  jump every 18 ticks") cleared them 40 in 40. Where a route stands for
  how a person would play (for film, for how forgiving a level is),
  write it in a person's rhythm, or give the searcher a person's habits.
  (platformer, milestone 1)

- **Something that never happens among many: stage it between two
  first.** Two builders tuned a field of eight for overtaking and three
  judges twice saw a queue. The cause was in two cars, not eight: off
  the racing line a car was planned at 85 % of its grip and a follower
  was capped, so near-equal cars could not pass at all. Before a rule
  for the many, write the smallest staged test in which the thing must
  happen (one car a little quicker behind another, one corner) and
  make it pass. (racing, the field that meets the player)
- **A value that might be wrong: read it from the environment in the
  native test, and try a dozen in a minute.** Racing's racecraft
  (`TRY_CRAFT`, like `TRY_SURFACES`) was tried at twenty settings of
  five numbers, forty staged races each, nine seconds a setting, with a
  one-line sum of each (`target/a10/try.sh`, `sum.py`). Keep the
  default bit for bit when the value is unset.
- **An event can be dated later than what it tells of.** Racing's touch
  that is the player's fault is announced five seconds after (its cost
  is measured first): a log that printed the cars as they stood at the
  event showed them 16 m apart, and read as a touch with nothing.
- **A change that makes cars fight shows first as touches somewhere
  else.** Late braking for every car broke the line about a pile-up
  (three cars wide into a hairpin, a blind test driver in the middle).
  Give a new move only to cars in the state the design already names
  for it (an attack), and run the lines about touches before the line
  the move was made for.
- **A distance along the middle of the road is not the distance
  between two cars in a bend.** Round the inside of a 17 m hairpin two
  cars whose stations are 6 m apart are 4 m apart, and a car is
  straight where the road is bent, so its corner reaches further
  still. Racing's cars planned in car's lengths by the middle's metres
  and "believed themselves clear" of a car they were touching; the
  ruling of fault used the same measure and blamed the wrong car.
  Scale a gap by the bend and by where the cars are across the road
  before comparing it with a length. (racing, the attack staged against
  the key driver)
- **A staged test of "never at fault" tests the ruling as much as the
  cars.** Of seven touches it found, four were the ruling's own errors
  (a car rammed from behind blamed for moving; two cars side by side
  taken for nose to tail). Print, at every touch, where both cars were
  a second before, and read each one before changing a car. And run
  the line whose rule you change: a tidy rule ("no fault if they came
  no nearer") failed the older test of a car driven into another's
  side.
- **A test driver that sees no car finds what a careful one never
  does.** The key driver who races the cars round it had no touch in
  twenty-four staged races; the blind one, in the same twenty-four,
  found all seven faults. Stage both.
- **A clause that says "no nearer than now" is a ratchet** when the car
  strays a little each step: the plan follows the car outward and
  never brings it back. Racing's sent a car off the inside of the
  Hairpin. Name the state it is for (the other car truly off the
  road) and nothing wider.
- **Say in the plan's head which checks need no browser.** Racing's
  four test players could be raced natively in two minutes
  (`players.rs`), and the plan read as if each race needed a page and
  a headless Chrome; a builder found it by reading the code. Beside
  every check the head names, say how it is run and how long it takes.
- **A rule a later pass undoes holds only by luck.** Racing's plan of a
  car's path set the room it owes a third car, and the next pass (which
  moves the path over early, and keeps it out of the strip of the car
  it races) wrote over it: three abreast, the car in the middle was
  walked across the car inside it. It had passed 48 staged races until
  a racing line changed. Where a path or a table is made in passes,
  every pass that may move a value takes every bound on it, and two
  bounds that cannot both hold are met in the middle, not by whichever
  was written last. (racing, O4)
- **The plan's head names the failing drives of the final binary.** A
  head said "the first of the four touches is this race"; the levels
  were fitted again after it was written, and on the binary handed
  over that race had none and two others had the four. Run the failing
  line last, and copy its "alone:" command from that run.
- **After a change to how cars race, run the test players' races on the
  old binary and the new, kept side by side** (a copy of the built
  check under another name before the edit). Racing's twelve MEET races
  showed three touches a car's fault after a mend and none before;
  only a binary of the walls alone and one of the ruling alone said
  which change it was, and a line printed where the new rule bit
  (`CRAFT_WALLS=1`) said the touches were not at it.
- **A judge's brief is not kept in a folder the brief forbids.** Two
  briefs sat in `target/a12` and told the judge to read nothing there.
  The brief goes beside the takes' folder under a name of its own
  (`target/brief-panel-13.md`).
- **Give each judge its folder's name; do not let it choose.** Two
  judges of one panel both chose `kestrel` (a third panel's judge had
  too), and the second wrote beside the first's pictures of its own
  drive. Name the folder in what starts the judge (`judge-1`,
  `judge-2`), and keep the brief's words otherwise the same.
- **"In every race" is a harder clause the more seeds are run.** A
  thing that holds in nine races of ten passes "in each of six" half the
  time and "in each of twelve" one time in four. Racing's `MEET` at
  twelve seeds passed such clauses in 2 settings of 61, by chance, and a
  table of verdicts gave 118 "pairs that never pass together". Print
  the races that hold of those run (`[k/n]`) beside every verdict,
  compare settings by that share, and run one setting on two sets of
  seeds first: a share moved by 2 races in 12 between two runs of the
  same setting, so a smaller difference between two settings says
  nothing. (racing, the format's run, 2026-11-21)
- **Group a run's settings by what the choice changes before reading
  clause by clause.** Racing's swing between "alone" and "a procession"
  showed in one table: 61 settings grouped by the test player's mean
  place on the grid, the share of races with company rising and the
  share won falling down the rows. One key at a time, no effect stood
  out of the noise. (racing, `studies/format-run.md`)
- **A run of many short native checks is one heavy job, not one a
  setting.** `tools/heavy.sh` waits at each start while frames are
  timed, twenty minutes at most; behind two builders timing back to
  back a run that called it once a setting stood twenty minutes a
  setting (a night for forty settings). Start the whole run under one
  `heavy.sh` (racing's `studies/format-run/run.py` with `ONCE=1`).
- **A check copied to a name of its own is not seen by `pgrep -x
  check`**, which is how a timing's quiet loop looks for one. Name the
  copy so a pattern can find it (`check-...`) and say so to whoever
  times frames; racing's copies are `target/a*/check-*`.

- **Work out whether a staged test's premise can give its bound before
  tuning to it.** Racing's `two-passed` asks a car 0.7 s a lap quicker to
  pass from 1.0 s behind within 75 s; at that pace it reaches 0.3 s behind
  only at 73 s, so no braking gain can pass it in time, and two builders
  tried tow windows and holds against it. Divide the gap by the pace
  difference first. And a train in a test player's race is read with the
  player's own racecraft (`MEET_TRACE="a b"` with `MEET_LOG=1`), not only
  the rivals': the key driver was attacking at every braking zone.
  (racing, the twenty-third builder)

## Studying a kind of game

- **Some sites refuse to be fetched**, and seven studies each found that
  out separately: YouTube, GDC Vault, Reddit, GameSpot, Medium and
  Fandom. What answered with real numbers was source code: a game's
  published source or an open port of it (Celeste's `Player.cs`, the C
  port of Celeste Classic), then developers' own write-ups and wikis
  kept by players. Look for source first. (platformer)
- **A test driver that cannot back away from a barrier says nothing of
  the game.** Racing's key driver, nose against a rail, held the
  throttle for 84 s and the test printed "never back": a person would
  have reversed in two. Give a test driver the habits of a person
  (`drive::Unstick`), and then what is still stuck is the game's.
  (racing, D6)

## Timing

- **A frame time on a shared machine means little** unless nothing else
  used the GPU. One builder's 99 % on time became 56 to 63 % while
  another agent's tests ran. Time frames with `tools/frames.mjs`, or with
  `launch({ exclusive: true })` from `tools/browser.mjs` in a test: it
  waits until no other browser from these tools is running and holds new
  ones back. (racing, milestone 3)
- **A page test that times anything says little on a loaded machine.**
  At a load average of 8 to 12 the platformer's title took 2.7 s and
  then 11.5 s to draw against 0.1 s alone, and a tap test failed because
  it read the tick in one round trip to the browser and sent the keys in
  another. Do the press and the read in one turn of the page
  (`page.read` of one expression), print the load (`os.loadavg()`)
  beside any time, and run a failed timing again alone before believing
  it. (platformer, milestone 1)
- **On battery, every frame took 33 ms**, with everything switched off as
  with everything on: the laptop at 15 % and below slows its GPU. Check
  `pmset -g batt` (and that it says 'AC Power') beside every timing.
  (racing, milestone 4)
- **A page tool that hangs holds the GPU.** Until 2026-11-19 a command to
  the browser had no time limit: a judge's `look.mjs` waited two and a
  half hours on a page that never answered, and any timing that wanted
  the GPU alone would have waited behind it for ever. Commands now fail
  after five minutes (`tools/browser.mjs`; `read(expression, seconds)`
  for one meant to take longer). If a timing says it waits for other
  browsers for more than a few minutes, look at the processes it names.
- **A native window is paced by its screen,** and a second screen made the
  same work six to seventeen times slower. Time native drawing off
  screen. (meadow)
- **A frame that drew nothing is very fast.** Save and look at the
  picture beside every timing. (meadow)
- **The first seconds are their own measure.** `tools/frames.mjs` and a
  line that excuses "the first five seconds" time a page that has
  settled; what a person meets first is a first visit's first seconds.
  `games/racing/tools/firstload.mjs` times every frame from the page's
  first in a browser with an empty profile, and beside each slow frame
  says what was first done in it (pipelines, shader modules, textures,
  sounds decoded, the page's own work, the simulation's); `--profile`
  has the browser sample the page's thread and prints where the longest
  stretch of work went. Found that way in racing (2026-11-20): making a
  race made the circuit again (130 ms of `Track::with_hills` in a frame
  of 270); `new AudioContext()` at the first key held the page 70 to
  130 ms (340 on a loaded machine); the collector, called five seconds
  after the last pipeline, was a frame of 50 to 67 ms.
- **A profile of the page as shipped names the program's functions by
  number.** Build the page once with its names kept (racing:
  `target/eye2/build-names.sh`) and read the numbers' names from that
  file (`python3 games/racing/tools/wasmnames.py <file.wasm> 866 1812`):
  the two builds number most functions alike, and the large ones were
  right (check that a name is plausible before believing it). A profile
  taken of the build with names is too large an answer to come back.
- **An answer of many megabytes from the browser never arrives**
  (`tools/browser.mjs`'s `read`, `Profiler.stop`): the command waits its
  five minutes and fails. Ask for a long list in pieces
  (`list.slice(i, i + 4000)`), and keep a profile short (three seconds
  of a build without names).
- **A frame's time under 16.7 ms is read with the browser free of the
  display's rate.** At sixty a second a frame takes 16.7 ms or twice
  that, so a part that costs 2 ms shows nowhere until it tips frames
  over. `launch({ free: true })` in `tools/browser.mjs` starts Chrome
  with `--disable-frame-rate-limit --disable-gpu-vsync`; racing's
  `tools/carcost.mjs` and `groundcost.mjs` with `FREE=1` then print each
  view's mean time a frame (9.5 to 13.8 ms at racing's ground views, a
  load of 7). The shares "on time" mean nothing in such a run. (racing,
  V18, 2026-11-21)
- **The page's own work a frame says what frames on time hide, and it
  too moves with the machine.** `firstload.mjs` keeps every frame's
  work in its record's third column (`games/racing/target/eye11/work.py`
  and `digest.py` read it). Racing's cars remade read 99.95 % of frames
  on time beside the build before's 99.95 %, and 15.2 ms of work a
  frame beside 12.2: no room left, so on a loaded machine the same build
  dropped 26 frames where the old one dropped 1. But one build's work
  read 12.1 and 14.0 ms in two rounds an hour apart: compare builds
  within a round, in turn, never across rounds. (racing, 2026-11-21)
- **"Wait until the machine is quiet" must have an end, and must see a
  check under another name.** The other track's native check ran as
  `check-format` (a copy, as this file advises), which `pgrep -x check`
  does not see; and with three builders and the owner's Blender jobs no
  three undisturbed rounds came in an hour. Look for busy processes by
  share (`ps -Ao pcpu,comm | awk '$1 > 60'`), wait two minutes at most,
  write beside each run who was busy, and take rounds in turn so that
  what disturbs one page disturbs the next.
  (`games/racing/target/eye11/first3.sh`)

## The machine and the tools

- `cargo` may not be on the shell's path: `~/.cargo/bin/cargo`. A build
  command run without it fails quietly inside a script, and the page
  then serves the old program. Check the program's time after a build.
  (rpg, milestone 2)
- **Files change under a scripted edit.** Nothing in this repository
  reformats on save; `cargo fmt`, which this repository asks for before
  every commit, reflows the code you just read. Re-read a file after
  formatting and before a scripted edit.
- The shell's guard can refuse `cd` upward out of the repository, long
  chained heredocs, and `git` inside a compound command in a worktree.
  Write a script to a file and run it; run `git` commands one at a time.
  In a worktree a `cd` followed by a heredoc (`cat > file <<EOF`,
  `python3 - <<EOF`) is refused about half the time; a script file run
  with the folder as its argument always works.
- **A worktree's fetched assets are not in git.** Removing a worktree
  removes them, and `git status` does not list ignored files. Fetch and
  make every asset with a script in the repository (racing:
  `tools/fetch-assets.sh`), so any checkout can remake it. (2026-11-18:
  two worktrees were removed and their assets remade this way.)
- **A download cut off by a timeout is kept half-made** if it is written
  straight to its name, and a script that skips files that exist then
  feeds it on (Blender failed on a sky 14.5 of 18.7 MB long). Download to
  `<name>.part` and rename when whole. (racing, 2026-11-18)
- **A worktree may not start where you were told.** Two builders found
  theirs on an older commit. Check `git log -1` against the branch you
  were given before reading anything.
- **Waiting on an agent you started:** `sleep` is refused, and a command
  in the foreground is moved to the background after two to three
  minutes. Start the agent in the background and do other work; its
  report arrives by itself. If there is nothing else to do, wait in short
  checks of the agent's files rather than one long wait. (rpg, milestone 2)
- **Browsers left behind fill the machine.** A racing page holds 5 to
  7 GB in a headless Chrome. On 2026-11-19 seven of them, left by tools
  whose agents a usage limit had cut off, with three judges looking at
  once, filled 24 GB and 27 GB of swap; the load average reached 43 and
  the person could not use the machine. `tools/browser.mjs` now stops a
  browser when the tool that started it is gone (or after three hours),
  and lets one tool hold a browser at a time on the machine
  (`BROWSERS_MOST`); the others wait their turn. So: run judges and
  reviewers that look at a heavy page one after another, not side by
  side; never start Chrome any other way; and look at `top -l 1 -n 0`
  (PhysMem) before a long run of pictures.
- **A helper can hang, and its report then never comes.** A racing
  builder waited over two hours for a judge whose picture-taking had
  stalled. When a helper is late by twice what its work should take,
  look at what it is doing (its files, its processes); if it is stuck,
  go on without it and start another. Never wait without a limit.
  (racing, milestone 4)
- **Evidence in a temporary folder is lost:** the machine empties
  `/private/tmp`. Keep pictures and film under the game's `target/`.
  (rpg, milestone 2; the meadow study lost a day's files the same way)
- A whole racing check takes about ten minutes. Run one milestone's lines
  with `python3 tools/design.py games/<name> --milestone N`.

## Room on the machine, and usage

- **`top`'s "unused" is not the memory that can be had.** On macOS it
  counts pages holding nothing and reads 60 MB on a machine with 13 GB
  to give. A rule "start no browser until 2 GB is unused" (the driver's,
  2026-11-19) kept a judge waiting 26 minutes and ended a panel with the
  machine half empty. `room()` in `tools/browser.mjs` gives the kernel's
  own figure (`sysctl kern.memorystatus_level`, a percentage of memory,
  and `kern.memorystatus_vm_pressure_level`: 1 normal, 2 warned, 4
  critical); `launch` waits on it by itself, so no agent need look.
- **One cargo at a time**: `tools/cargo1.sh <cargo's arguments>`. Two
  agents each building a Bevy program at once made the machine unusable.
- **What stops a run is the allowance, and the builder spends most of
  it by waiting.** `python3 tools/prompts.py --usage` shows it: what
  each agent holds is written again in full on the first turn after
  five minutes' wait. Hold little, wait once, hand over at a
  milestone's end (step 7, rule 12).
- **A check that compares two builds must build both, or say how old
  each is.** Racing's native-against-WebAssembly line failed for an
  afternoon because the WebAssembly side was yesterday's file.
- **One folder makes a game's assets; everything else copies from it.**
  Three copies and a publish script that copied a scratch copy over the
  page's lost a sound list and failed seven lines.
- **Print the changes of state, not the states.** A rival that never
  once tried to pass was found in twenty lines of where its intent
  changed, after a day of reading 1,700 lines of where it was.
- **A test over thousands of random drives names its first failure and
  how to run that one alone** (racing: `D9_ONLY=2554 D9_FROM=2.9`). "1
  of 10,000 flung away" cost a builder its cause; the named drive gave
  it in minutes (a car in the air tripped by a rigid board).
- **A count over many chaotic drives is not a number to tune to.** Fifty
  excursions off a road moved from 25 passing to 39 when one sum was
  reordered. Tune to the middle and the worst of what is measured.
- **A test driver that cannot do what a player can blames the game.**
  Racing's drivers could not reverse, so "never comes back from the
  barrier" was partly the driver's.
- **Two branches that add the same field merge without a conflict and
  without an error**, and the second assignment undoes the first
  (racing's `still` in `game.rs`, added by two helpers). After merging
  two agents' work in one file, read the merged hunks.
- **`cargo fmt` over a whole crate reformats files you did not touch**
  (racing's `game.rs`, which another builder is changing: a merge
  conflict made of nothing). Format the files you changed:
  `~/.cargo/bin/rustfmt --edition 2021 <files>`.
- **`node tools/memory.mjs --runs 3`** when comparing two pages: one run
  differs from the next by about 200 MB.
- **A check that has a measured reference compiled in must be built
  again after the reference is made again**, or say that it is stale.
  Racing's reference lap is compiled into `check`: after `--bin
  reference` an unbuilt check prints nonsense, and a try of new
  surface values through an environment variable lies the same way.
- **The plan's head lists every line that fails of itself**, not only
  the ones the session worked on. I5 had failed through three builders
  with no head saying so.
- **On this machine there is no** PIL, no `drawtext` in ffmpeg, no texture
  or mesh compressor, and Blender 5.1 has no tree generator (Sapling left
  with 4.2). MakeHuman's and ambientCG's CC0 data files can be fetched
  without an account (`docs/MAKING_ASSETS.md` has the addresses).
- **A reference set must hold the thing at the distance it will be
  judged.** Racing's references show no tree nearer than 60 m, no person
  nearer than 100 m and no pit equipment close up; near-range judgments
  rested on what the judge remembered of those games. When a part is to
  be proved, add references of that part at a player's distances first.
- **A piece is judged in its setting.** A lone tree on a bare plain was
  marked down for the plain; judge a stand of varied trees on ground,
  with haze, as the game would show it.
- **The disk fills before the memory does.** When memory is short the
  system swaps onto the disk (15 GB of swap became 24 in an hour with
  seven agents at work), every worktree that builds holds 3 to 7 GB,
  and browser profiles of tools that were cut off stay behind (9 GB of
  them one night). `tools/browser.mjs` now removes dead tools' profiles
  and will not start with under 10 GB free; `tools/cargo1.sh` will not
  build. A helper that builds in a worktree of its own removes that
  worktree's `app/target` when its work is merged. Before starting
  another agent, look: `node -e "import('./tools/browser.mjs').then(m =>
  console.log(m.disk(), m.room()))"`.
- **What the program hands the GPU must be counted, not assumed.**
  Racing drew 486 pictures without their smaller sizes for two days
  (a system that made them ran a frame late and the material was never
  bound again); seven panels judged that picture, and "trees are
  speckled green static" was partly it. `games/racing/tools/gpuwatch.mjs`
  counts textures, buffers and bind groups under WebGPU; a game that
  draws through WebGPU wants the same before its first panel.
- **The shell guard, in the form an agent in a worktree meets it:** it
  refuses heredocs and long chained commands, and compound commands
  that name git. Write every multi-step action and every edit script as
  a new file (bash or python) and run it; never edit a script that is
  queued to run.
- **`pgrep -f X` in a wait loop matches the loop's own command line**
  and never ends. Wait on a process number with `kill -0`.
- **Blender 5.1, headless:** the Sky Texture's `Vector` input is hidden
  and must be linked by index; the glTF exporter writes a picture's
  file, not its scaled pixels, and does not write
  `KHR_materials_diffuse_transmission`; coincident front and back faces
  lose triangles in Cycles. A path tracer shadows sky light inside a
  crown and a game does not: colours tuned in Cycles are too dark in a
  page unless the page's vertex darkening is counted.
- **Plan a study's room from the start**: have the first judge's answer
  by 250 thousand tokens. Two asset studies each spent half their room
  before a first working render.
- **`pass` is a reserved word in WESL** (and a shader that does not
  compile leaves the page waiting with no message): a variable named
  `pass` cost a ground helper its first build. And in racing
  `track.across(i, side, 0.0)` is the road's height line, 2 cm under
  its drawn surface: the edge paint lies at `ROAD + 0.004`, so a skin
  laid on the road needs `ROAD + 0.007` or it is under it. (racing,
  the verge, 2026-11-21)
- **Racing's stations are 2 m apart, not metres** (1,174 a lap of
  2,348 m): `put <station> <metres left>`, `game.state.station` and
  `game.circuit.corners` all count stations. A picture script written
  from the track's lengths in metres put the car on the wrong corner
  every time; print `JSON.stringify(game.circuit.corners)` first. `look
  by <ahead> <left> <up>` gives a camera beside the car wherever it is
  put (`games/racing/target/eye11/ground.sh` has twenty-eight such views
  of the ground).
- **Stop a process by its number, never by a pattern that another
  worktree's process also matches.** `pkill -f '^target/release/check$'`
  from one builder stops the other builder's check too.
- **A foreground command is sent to the background after two to three
  minutes** (two has been seen). Wait in loops of under 110 s that end when the thing
  waited for is there (a commit, a file, a process number gone).
- **Building changes the page under a page test that is running**, and
  frame times taken while another builder loads the machine mean
  nothing (a race of eight read 90 % of frames on time under load and
  99.96 % on a quiet machine). Freeze a copy to test, and time frames
  only with `launch({ exclusive: true })` on a quiet machine.
- **Labels in a plan that look like line ids** ("B1.", "B2.") are read by
  `tools/design.py` as lines the design does not have.
- **Pictures for a judge: `node tools/beside.mjs --rows` at 1600 wide.**
  Side by side makes a picture 3,200 wide that a judge sees shrunk, and
  judges twice said they could not be sure of fine detail.
- **Before saying "no free source has it", look inside the models
  already fetched.** Four rounds of a tree were grown from single
  scanned leaves because "no CC0 photograph of a twig" was found, while
  Poly Haven's CC0 tree models in the asset library carry twig pictures
  with alpha on their leaf cards.
- **Every picture you look at stays in what you hold.** A picture read
  at full size costs about five thousand tokens, and `prompts.py
  --usage` counts it in "holds". A study that looked at each stand it
  rendered held 259 thousand before its first judge. Look at a sheet
  of small pictures (`tools/beside.mjs --rows`) to choose, and at full
  size only the one you must judge. (tree study, fifth try)
- **In an agent's worktree the guard refuses a chain that has `git` in
  it**, and the whole chain with it, the render you meant to start
  included. `git add` and `git commit` are each a call of their own.
- **The system's Python has no numpy.** Blender's has (and no scipy):
  `/Applications/Blender.app/Contents/Resources/5.1/python/bin/python3.13`.
- **Blender through `tools/blender1.sh`, always.** A study and a
  builder each ran their own; each made a lock of its own that the
  other did not know.
- **A filter over a sheet of views bleeds one view into the next.**
  `tree.py`'s `soften` blurred its 2 x 2 sheet of far pictures with
  `np.roll`, so each view's edge carried its neighbour's. Filter each
  cell alone.
- **`look.mjs` films every step after a `film:` step**: one film a
  run, and put it last. A picture wanted after the film is a run of
  its own.
- **A wait for a place on a lap names both ends.** "Until past station
  900" is true on the grid of a circuit whose grid stands at the
  lap's end. Wait for `station > a && station < b`. (racing, three
  page runs lost)
- **To read where a design's lines stand, `tools/design.py <game>
  --no-run`.** Without it the whole check runs, most of an hour.
- **A helper begins near 100 thousand tokens** (the repository's
  instructions and its brief) and each picture it reads costs several
  thousand. Three helpers of one builder were stopped by what they
  held, not by their work. Give a helper one piece, name the few
  files it reads, and have it look at sheets, not single pictures.
- **Installing a Blender extension from the command line writes to the
  person's preferences**, even with `BLENDER_USER_EXTENSIONS` set to
  another folder: it enables the add-on and saves `userpref.blend`,
  and the add-on may write its own folder in the profile (MPFB did).
  Set `BLENDER_USER_RESOURCES`, which moves the whole user folder
  (`ADDONS=1 tools/blender1.sh` does). (the driver, 2026-11-20; undone
  by removing the two entries and the folder)
- **Homebrew on this machine is broken** (its own checkout holds
  conflict markers): `brew` fails on every command. It is the
  person's to mend. Programs for the engine are in `tools/kit.sh`.
- **A tool that tests a page says at once when nothing serves it.**
  Racing's `page.mjs` defaulted to a port nothing served and a builder
  found the right address by reading the code. A page tool asks for
  its address first, and on no answer says which address it tried and
  the command that serves the page. The plan's head names the
  address beside each check.
- **A measure that does not move with the cause you were handed: the
  cause is not it.** "Cars cannot pass because off the line they are
  planned at 85 % of grip" was true and changing it passed nobody;
  near-equal cars differ by six metres in the longest braking zone,
  and what passed was a driver who brakes later when attacking. Try
  the handed cause first and cheaply (a value set from the
  environment, forty races summed in a line), and say what did not
  work beside what did. (racing, the staged pass)
- **A native check takes every core; run it through `tools/heavy.sh`.**
  Bare, it held the machine's load at 10 to 150 for a session: a
  builder timing a first visit could claim counts but no frame
  shares, V10 "said nothing" twice, and a film of the game lost a
  third of its frames. A timing is taken with a tool that launches
  its browser as `exclusive` (`tools/frames.mjs`), which `heavy.sh`,
  `cargo1.sh` and `blender1.sh` wait for; say the machine's load
  beside every frame time.
- **A helper working in the builder's own tree builds the builder's
  half-made edits.** Its build takes whatever the builder has changed
  and not finished, and its test then tests that. Commit before a
  helper builds, and give it a binary of its own (a copy of the built
  check under another name, or `CARGO_TARGET_DIR`), or a worktree.
- **When one change mends what the judges named and breaks a line
  that passed, the hand-over's first words say so.** Racing's twelfth
  builder ended with the crawl cured and O4 broken, and said it
  first; the next builder's first item is then the regression, before
  any panel sees the build.
- **A timing run "with the machine quiet" needs more than a lock.**
  `launch({ exclusive: true })` holds back other browsers, and
  `heavy.sh`, `cargo1.sh` and `blender1.sh` wait for it, but only while
  the browser is up: between two runs of one tool the lock is let go
  for a second, and the other builder's waiting check starts and runs
  through the next two runs (racing, 2026-11-20: three first visits,
  the second and third at 60 to 89 % of frames on time). Run one visit
  at a time; begin each only when `pgrep -x check`, `cargo`, `rustc`
  and `Blender` find nothing; and have a side loop look for them every
  two seconds while it runs, so a run can be called disturbed by a
  rule that does not look at its frames (`games/racing/target/eye8/quiet2.sh`
  is such a loop). And the person's own programs (an editor's helpers
  at a whole processor each, the system's indexers) take a share no
  tool here can wait out: print the processors' idle share
  (`top -l 1 -n 0`) beside the load, and claim counts, not shares.
- **A frame that is late with the page's own work short is the GPU's.**
  `firstload.mjs` prints both: racing's grid and first five seconds
  had 20 to 95 frames a run of 33 ms with 9 to 14 ms of work in them,
  before and after a change that could not have touched them.
- **`PORT` is `tools/look.mjs`'s own**: it names a Chrome already
  running with remote debugging. A script that keeps the page's port in
  `PORT` and exports it has `look.mjs` fail with "no Chrome answered on
  port ..." (twice in racing's track B: name it `AT`).
- **A film's log is printed before the film is written.** A wait for
  the log line returns two or three minutes before `run.mp4` is whole
  ("moov atom not found"): wait for the script's own last line.
- **Sound made behind the loading screen must be held still.** An
  `AudioContext` made before a key waits suspended in a browser as
  shipped, but a test browser may let it run: call `suspend()` on
  making it and `resume()` at the first key, or music plays behind
  the title in one and not the other.
- **The shell guard refuses a heredoc even to write a file**: write the
  file with the Write tool, then run it.
  (`cat > file <<'EOF'` as the first and only command of a call has
  been let through, 2026-11-20; a heredoc after `cd ... &&` too. What
  is refused is a chain with `git` in it.)
- **A wait loop that ends on a word must look for a word the output
  cannot hold early.** A loop that waited for "ALLDONE" for 100 s gave
  up while the job still ran, and the old result file beside it was
  read as the new one. Remove the old file before starting the job,
  and print whether the loop ended on the word or on the clock.
- **Assets after a merge: bring what the merged code loads, not all the
  other track has.** Track B's folder held 112 MB of compressed twins
  for code not yet merged; `rsync --exclude` them, and say in the plan
  which were left.

- **A test that prints numbers and no verdict hides a broken clause.**
  Racing's test players' races (MEET) printed every count and no pass
  or fail; a mend to another line broke one clause of it and the run
  looked like every run before. It was seen only because an old binary
  had been kept to run beside the new. Every clause of a measured line
  prints its own pass or fail with the bound beside the number, and
  the run ends with the names of the clauses that failed.
- **A grid in the order of pace, with honest pace, is a procession by
  construction.** Racing's seven stood fastest first and none depended
  on the player: every gap opened from the lights, and three judges saw
  "settled in eleven seconds and then freezes" whatever the racecraft
  did. With slower cars ahead of the player and quicker ones behind
  (set before the lights, never moved), a car was within a second for
  80 to 100 % of laps 2 and 3 where it had been 10 % and none. Before
  tuning how cars pass, ask who starts where. (racing, O11)
- **A reference's number in km/h does not carry to another straight.**
  A tow worth 8 to 11 km/h at 323 km/h is 2.5 to 3.4 % of the speed
  alone; racing's back straight is 387 m and ends at 207. Carry a
  share. And try a stronger value against the staged tests before
  keeping it: a fifth more tow put two staged cars off the road (24 of
  28 passes where there were 27). (racing, D12)
- **"Much slower than it would go" judged by one car's pace fires in
  every braking zone.** Racing's rule that a crawling car is gone round
  first compared the car ahead's speed with the follower's own pace where
  the car ahead was: a car braking earlier than the follower would is
  "crawling" there, so cars pulled out under braking and `PASSING`'s
  cars 1 s a lap quicker were by in 12 % of stagings, not 75 %. Judge it
  by the least of both cars' own paces at that place, and try the share
  at two values against both staged tests before keeping one (0.7 broke
  `PASSING`; 0.5 kept it and passed the lifted car 5 times in 6).
  And a staged car's lap count and lap time are not set (a test
  player's are 0 throughout): a guard "not off the grid" is the race's
  clock, not the car's lap. (racing, `PACK=1`, the twenty-second builder)
- **`cargo fmt -- <files>` with `--manifest-path` still formats the whole
  crate.** Undo with `git checkout` of the files you did not touch, and
  for your own files apply only your hunks (diff the formatted HEAD
  against yours, `patch` onto HEAD). Format nothing in `games/racing/sim`.
- **A staged pair is not a pack: stage the pack with the race's own
  settings.** Racing's `PASSING` (two cars, neither wary, neither
  pushing) passed where races of eight queued. Staged as three to five
  cars run by the race's own meet (`Race::as_in_a_race`: wary, pushing
  from a reserve, form changing), passes came at 0.7 s a lap; staged as
  `PASSING` runs them, none at all; and the second car behind a lifted
  car was held by a rule only a field has (a car it is not racing, held
  to its speed less 0.5 m/s, while it raced the car beside it). Stage
  what fails in a race with the race's settings, and say which in the
  test. And a state that flickers step by step may be what makes the
  thing happen: hold it, and run the staged test, before calling the
  flicker the fault. (racing, `PACK=1`, the twenty-first builder)
- **A test player's mistake, measured alone, is another thing in a
  pack.** Racing's one-mistake player brakes 30 m late for the Hairpin:
  3.8 s lost alone; nose to tail it runs into the car ahead, takes its
  place and is fined, so "a mistake costs 2 to 4 places" read 0, 0, 0.
  A staged mistake for a race needs a form that costs time whoever is
  ahead (a wide exit, a lift), or the clause is of the player.
- **Twelve chaotic races against twenty clauses do not tune.** Five
  settings of a field's spread gave 9 to 12 failing clauses with no
  trend, one clause passing as its neighbour failed. Change structure
  (who starts where, what is read when), keep the setting whose first
  clause the judges named, write the rest open with its numbers.
- **A job started with `( ... ) &` inside one shell call is reported
  "completed" at once and goes on unseen.** Start it as a script under
  `nohup`, have it remove its result files first and write a `.done`
  file last, and wait on that file.
- **A change of a few lines in the other track's file is made by the
  track that needs it**, in its own branch, and named in its hand-over
  ("in track A's files: ..."). Left as a request it waits: four small
  edits for the lag at a race's start were asked of the other track and
  sat through a whole builder. Only a change to how the other track's
  part works is asked for, and then the driver gives it to that track's
  next builder as its item.
- **A judge's first look is a file of its own.** "Write what you see
  before reading on" in one brief is read whole at once. Give the first
  look as one file and the questions as a second, named only in the
  first's last line.
- **In zsh a pattern that matches nothing stops the whole line.**
  `rm -rf out/x*; start-the-run` started nothing, and the wait after it
  waited for a run that was not there. Remove by name, or test first.
- **Whoever holds the GPU's mark says what for** (`/tmp/tachyon-gpu/exclusive/what`;
  `tools/browser.mjs` writes it, and the waiting tools print it). A wait
  of twelve minutes behind "process 123 is timing frames" could not be
  told from a hang.
- **A film of the game being played is driven by the game's own
  driver, not by a new one.** A trailer of racing's v0 was asked for;
  three rounds and two hours went into a script that pressed keys like
  a person (off the road, then clean and last), written by an agent
  that could not run the browser. The page already had `?auto=clean`
  (the game's test player in the keys' place): with it every shot
  passed in a quarter of an hour. Before writing anything that plays
  the game, ask what in the game already does (a test player, a demo,
  a replay) and film that; say in the film's note who drove. And when
  a helper cannot run what it writes, each round costs a quarter of an
  hour: after the second, stop and look for the way that needs no
  round. The film's scripts are kept as `film/racing-v0-trailer`.
- **A file you had to read whole before you could change it gets a map
  at its head, from you.** Racing's `craft.rs` plans a car's path in
  passes; its fourteenth builder spent about 110 thousand tokens
  reading it before any work, as the thirteenth had, and neither left
  the map. Ten lines at the file's head (the passes in order, what
  each may undo, where to print what it did) are part of the item.
- **What you hold: `echo <a word of your own>` as one shell call, then
  `python3 tools/prompts.py --mine <that word>` as the next.** A
  builder hands over near 400 thousand tokens and could only count by
  hand; this reads it from your own transcript (found by the command
  you ran, which is not written there until it has run).
- **A reading that is "wrong" may be holding a line up.** Racing's
  sighting lap read every driver 0.6 levels low, and the quick player's
  race (a car within a second for 57 to 90 % of it) existed because of
  it: corrected, the field sat at the top of the scale with no pace
  left to attack with, and the race froze again. Before mending a
  measure, run the lines that are built on it with the mend switched on
  from the environment (four runs of 25 s said it). (racing, O11)
- **A page served from the folder it is built into is broken between
  the script's edit and the program's build.** Racing's `app/web` is
  what the owner's port serves; a new `game.js` with the old program
  stood there for fifteen minutes while the build waited for another
  builder's timing. Edit the script last, when the build is about to
  run, or build into a folder beside and rename. (racing, 7901)
- **A page test that begins its race with "Enter, Enter" tests the menu's
  order.** Seventeen of racing's did; a new first row on the race
  screen (qualifying) would have broken all of them. Pick a row by its
  name, or open the page with what the test is not about switched off
  (`?qualify=0`) and give the new thing a test of its own
  (`page.mjs FIRST`).
- **`tools/design.py` is run from the repository's top** (`python3
  tools/design.py games/racing`); from the game's folder it says the
  design does not exist.
- **A page build writes beside and renames.** `app/web` is both what
  the build writes and what the person's port serves: a new `game.js`
  stood with the old program for fifteen minutes while a build waited
  for the GPU, and the person's page was broken for that long. Build
  into a folder beside it and swap the two when the build is whole.
- **What you hold: `python3 tools/prompts.py --mine <a word of your
  own>`.** A builder hands over near 400 thousand tokens and could
  only count by hand; this reads it from your own transcript.
- **A sheet of small pictures, drawn small, is drawn from a smaller size
  of the sheet in which each picture has run into its neighbours.**
  Racing's flame (a 4 by 4 sheet of 128 pixels, the fire a lump in a
  corner of each) drew nothing at all at a card of 0.16 m and plainly at
  2.5 m, with no message: the page makes every picture's smaller sizes
  (`mips.rs`) and at the fourth the fire is averaged away under the
  shader's threshold. Read such a sheet with `textureSampleLevel(...,
  0.0)`, or keep the fire filling its picture. To find a thing that
  draws nothing, draw it fifteen times too large once. (racing, the
  flame, 2026-11-20)
- **A fresh worktree cannot build racing's page until
  `target/tools/bin` is there**: `games/racing/tools/build.sh` runs
  `../../../target/tools/bin/wasm-bindgen`, which is only in the main
  checkout. `ln -s <repo>/target/tools/bin
  <worktree>/target/tools/bin`. And the build's own lines hide a failure:
  its `grep` passes compile errors but the script goes on and copies the
  old program; look for `^error` in what it printed.
- **A part of a glTF model stands at its model's origin, in the
  modelling program's axes.** The car's pipes are a mesh whose node has
  no place of its own (its points are in the car's coordinates, Blender's
  Z up, under a turned node): its `GlobalTransform` is the car's, and its
  `Aabb` says where it is. And both are the title screen's until the race
  is made: a place printed when the part was found is not where it is on
  the grid. Ask the page each frame (`window.flame.mouth`, `back`).
- **A value the page says only when it changes is stale in a debug
  print.** `window.flame` was said on a change of state, and a count
  added to it read 0 for two builds because it had last been said before
  the cars loaded. Say a debug value every frame (`?flamelog=1`).
- **A fresh worktree has no `app/assets`, and racing's `build.sh` says
  only `cp: assets: No such file or directory` and exits 0.** The page
  then never leaves "loading" and a page test waits 120 s to say so.
  The main checkout's `app/assets` are its own branch's (on
  `racing-slice` the page asks for `trees/oak_a.glb` and stays at
  "loading" without it; `CONSOLE=1` on `look.mjs` shows "Path not
  found"). Clone them from a sibling worktree of the same branch that
  has run the page: `cp -Rc <that>/games/racing/app/assets app/assets`,
  then `cp -Rc assets web/assets`. (2026-11-22)
- **The assets copied into a worktree may lack what the other track is
  making**: this one's page asks for `haven/tree_*_near.glb`,
  `haven/tree_*_far.glb` and `woods/woods_normal.png` and says "Path not
  found" in the console (`CONSOLE=1`); it draws without them. Say in the
  hand-over which were missing.
- **`cp -R` of the assets into `web/` takes their size again; `cp -Rc`
  takes none** (a clone, on this disk). A frozen copy of a page for a
  judge likewise. (racing's `build.sh`, 2026-11-20)
- **Stage a test at the gap the judges named.** Racing's staged passes
  began 8 m behind; the judges said "half a second behind". From half a
  second (12 to 27 m) the car ahead had time to move to defend and the
  car behind to move in behind it: each then moved away from the other,
  step by step, and both left the road on the inside of the Hairpin at
  137 km/h, in 8 of 48 stagings of the build three judges had seen. No
  test from 8 m could show it. (racing, `PASSING=1`)
- **New tests on the build the judges saw: its simulation in a folder
  beside, under today's tests.** Copy the crate (`src`, `Cargo.toml`,
  `Cargo.lock`, and any file a source includes: racing's
  `reference.lap`), put the judged commit's simulation sources over it
  (`git show <commit>:<path>`), build with a `CARGO_TARGET_DIR` of its
  own (three minutes), keep the binary beside the new one
  (`games/racing/target/a16/judged.sh`). A kept old binary cannot run a
  test written after it.
- **A helper's whole answer is taken from its transcript by a script,
  not typed again.** A study of five thousand words to be kept "whole"
  costs eight thousand tokens to write out; ten lines of Python read
  the last report from the agent's output file into the game's folder
  (`games/racing/target/a16/py/study.py`).
- **A page test nobody has run lately may have been failing all along.**
  Racing's `X2` failed on 85 of 133 files (the compressed twins another
  track added) when it was next run, for a change of three lines. Run
  the part you are about to touch before touching it, so the old
  failure is not read as yours.

- **There is no `timeout` on this machine** (macOS). To stop a command
  after a time: `perl -e 'alarm shift; exec @ARGV' 60 <command>`.
- **A brief's last step must not assume a tool that is not there.** A
  builder told to show judges "a race on keys passing elsewhere" found
  at the end that the takes' script could not make it. Whoever writes
  the step that needs a new take writes making the take into it.

- **A staged test's premise is measured in the test, not written in a
  comment.** Racing's key driver "laps as the tenth level does" stood in
  two files for two builders; it laps as level 9.4. "The player a second
  a lap quicker never gets by" was an equal car, and a builder tuned
  racecraft against it. A staged test prints, first, what each of its
  drivers does alone. (racing, `PASSING=1`, 2026-11-21)
- **Two cars' places across the road, read at two stations, are not the
  room between them.** Where the racing line sweeps across the road a
  car 6 m behind on the same line is 2.4 m "to the side". Compare each
  car's place beside the line (racing's `craft.rs`, `apart`).
- **A rule that holds a follower to the leader's speed at each place is
  a queue by construction**: it reads as safe following, and it forbids
  gaining in a braking zone from any distance. Ask of every cap on a
  car behind: could a quicker car ever close under it?
- **One staging read with the trace of the car that is failing** found
  in an hour what tuning had not: print the changes of intent of the
  test driver itself, not only of the car it races
  (`VERSUS_LOG=1` now prints "THE PLAYER ...").
- **A name the page and the simulation both parse means two things.**
  `auto pace8` is "the car driven as the field's are" to racing's page
  and became "the key driver at the eighth level's grip" to its test
  players; in the page the second is `auto keys8`.
- **A wait on a `.done` file started before the job has removed the old
  one returns at once.** Remove the file in the same call that starts
  the job, before starting it.
- **What a builder reads before working is a third of what it may
  hold.** This file whole, a line's cut of design, plan and score, a
  study and one source file came to 110 thousand tokens before the
  first measurement; two long traces took 25 more. Read traces through
  a filter that prints one line in twenty, and ask a summary script for
  clause names, not lines.
- **A native run or a build can stand for twenty minutes saying only
  "holds the GPU; waiting", again and again.** `heavy.sh` and
  `cargo1.sh` wait for whoever holds `/tmp/tachyon-gpu/exclusive`, and
  another builder's timing tool run back to back (racing's
  `carcost.mjs`, an hour of it) holds it nearly all the time. Start
  every run as a `nohup` script and go on with something else; and a
  run queued behind a timing starts whatever binary is at that path
  when its wait ends, so copy the built check to a name of its own
  before the next edit and queue that. (racing, 2026-11-21)
- **One staged race that no longer shows a touch says nothing.** Three
  values of one number each cleared the single race O4 failed on (the
  race went another way from its first second) and the line still had
  its one touch at each. A trial of a mend is the whole line and
  `PASSING`, never the one race the fault was read in; the one race is
  for reading it. (racing, O4, 2026-11-21)
- **The takes are one seed; the native clauses are six.** A fault three
  judges named from the takes ("nine mistakes is third") was not there
  in six native seeds of the same build (the careless player last or
  seventh in all six), and a clause written for it passed on the judged
  build. Say beside such a clause that it does not measure the fault,
  and look for what does (there: the level a ragged lap set). (racing,
  O12)
- **New clauses on the judged build need its simulation to have the new
  calls.** Give the judged copy each call the tests use as that build
  then behaved (the grid not by time, no laps shown): a few lines
  patched in by the script that makes the copy
  (`games/racing/target/a18/judged.py`). Write the tests so that such a
  stand-in makes the clause fail, not the build.
- **A filter on what a lap reads moves the clean reading too.** A window
  that leaves a careless lap's slips out also left out a clean lap's
  two slowest corners (8.87 became 9.23), and the field's level with
  it. Print the clean player's reading beside every trial of it.
  (racing, O9)

- **A jet on a pipe that points at the camera is a ball.** Racing's
  chase cameras look along the exhaust pipes from 15 to 17 degrees
  above: a flame 0.5 m long on the pipe's line shows as 0.15 m, less
  than twice its width, and three looks and a build went before the
  arithmetic was done (two "blue lamps"). Bent upward so that a tongue
  stands up from the mouth, its judge said "climbs up the panel ...
  instead of streaming rearward". Before making a film or a card for
  anything long and thin, work out its length and width in pixels from
  the camera the game is played from; if the two views a judge will see
  (close beside, far behind) want different shapes, that is the design's
  question (its length, where it points), not the shader's. (racing,
  the flame's second builder, 2026-11-20)
- **A card stood by the shader from cross products can face away, and
  is then not drawn, with no message.** The flame's ribbon (`cross(back,
  toward)` for its width) drew nothing from the side for one build:
  Bevy culls back faces. Work the normal out (`cross(along, across)`
  must point at the eye) or look from both sides at once.
- **A glow card about a small bright thing reads as a lamp from far
  off.** At 4.7 m the flame's halo (0.5 m wide, a tenth of its strength)
  was "bigger and brighter than the flame's own shape, so the eye reads
  a steady lamp"; a patch of its colour on the road read as "neon
  underglow". A judge who asks for "light given off" is asking for the
  thing's own brightness and a tint within a hand's width, not a disc.
- **After `racing-slice` of 2026-11-20 a first visit opens on
  qualifying**: a script that presses Enter twice and waits for
  `game.state.phase==='lights'` waits its 60 s and stops. Open the page
  with `?qualify=0` (the flame's `film.sh`, `grid.sh`, `laps.sh` do).
- **A wait for a `.done` file that the job itself removes first can see
  the old one** when the wait begins in the same call as the job: remove
  it before starting the job. And another builder's frame timing
  (`/tmp/tachyon-gpu/exclusive/what`) holds every build and browser for
  five to ten minutes at a time: start the wait in the background and
  write documents meanwhile.
- **In racing's page a glTF material that blends is drawn as a cut-out.**
  `app/src/scenery.rs` makes every material that is not opaque a
  `Mask(0.4)` with a leaf's sheen (it was written for leaves and cards,
  and it sees the cars' materials too). A soft see-through picture on a
  car (a wheel's spokes at speed) drew as a dark dish for two builders
  and as hard-edged petals for a third before the cause was found: the
  material's name must be excepted there (`Streak*` is), or the page
  must set its mode itself (`Glass`, `LampLens`). Look at a blended
  part close in the page before judging what its picture does.
- **A waiting tool's one line is lost in the filter you put after it.**
  `tools/blender1.sh` and `tools/cargo1.sh` wait behind whoever times
  frames (the GPU's mark) and say so once, on the error stream; a build
  script that pipes them through `grep` for its own lines stood nine
  minutes printing nothing. Let lines with "waiting" or "holds" through
  the filter, and when a build is silent look at
  `/tmp/tachyon-gpu/exclusive/what` before anything else.
- **Before judging a shape in pictures, ask the mesh whether it has the
  shape.** Racing's tail was built from a function that only its parts
  obeyed (docs/MAKING_ASSETS.md, "The tail's face"): a table of rays
  against the function costs one Blender run of ten seconds.
- **`tools/blender1.sh` waits, saying nothing into a filtered log, while
  anyone times frames** (up to twenty minutes behind the GPU's mark; a
  `carcost` run of two pages holds it for ten). A helper whose round of
  a model is ten seconds of Blender waited four and a half minutes for
  one and thought its script hung. Look at `/tmp/tachyon-gpu/exclusive/what`
  before suspecting your own script, keep the wrapper's own lines in
  your log (they go to stderr), and when several helpers each owe a cost
  run, put every change you can foresee into one run of the model.
  (racing, the eye's tenth builder)
- **In `gtcar.py`, `new_object` turns every face outward unless given
  `keep=True`**, and a part made of faces that stand alone has no
  outside: its faces come out culled at random in the page. See
  MAKING_ASSETS, "The front lamps, the cabin and the small parts".
- **With a pass of normals drawn first (SSAO's) and no MSAA, glass is
  shaded with the normal of what stands behind it.** Bevy 0.20.1 reads
  every surface's normal from that pass (`LOAD_PREPASS_NORMALS`,
  `pbr_fragment.wesl`), and what blends is not in the pass: a
  windscreen mirrored by the cabin floor's normal and was shaded by the
  cabin's creases, so it "carried no sky" for two rounds of judges
  whatever its numbers were. Only what transmits is excepted by Bevy.
  Racing mends it in the shader's source (`app/src/probes.rs::coat`:
  its own normal and no SSAO for what blends; `?off=glassfix`). The
  same place adds the normal's change across a pixel to the roughness,
  which is what lets a clear coat be sharp without white specks on far
  cars. Before tuning a see-through material's numbers, ask which
  normal it is drawn with. (racing, V12)
- **Under a clear coat the colour wants no mirror of its own.** Bevy
  gives the layer under `clearcoat` the same Fresnel as one in air; at
  a slant it mirrors a blur of the sky whole, over the coat's sharp
  picture, and paint goes grey in shade and chalky in sun. `metallic`
  0 and `reflectance` 0 on the colour, and the gloss lies on it. Check
  the cube first with balls at the coat's roughness
  (`?mirrorball=1&ball0=0.05`): if the place has edges there, the
  fault is the material's. (racing, V12)
- **Three helpers share one browser, and other tracks' browsers stand
  in the same queue.** Racing's tenth builder of the eye's track ran
  three building helpers at once, each taking its pictures and costs
  through one lock: a turn of sixteen pictures or of the cost tool cost
  each of them 5 to 25 minutes of waiting, two never got a cost run at
  all, and one's later list was not begun for it. Builds and Blender
  overlap well; looking does not. Give each helper a small picture
  script of its own (four views, a minute), keep the cost tool for the
  builder's merged build, and count the looking, not the building,
  when deciding how many helpers to run.
- **An answer is put into `SCORE.md` by a script, not typed again.** A
  judge's or critic's whole answer comes back into the builder's own
  context once; typing it into a file costs it twice more.
  `python3 tools/lastwords.py <the agent's task output file> <a phrase
  its answer holds> <out file>` writes the agent's last message that
  holds the phrase, whole. Ask a judge for its first look as a file in
  its folder and for the answers alone as its last message.
- **A design line's test is read against its row before it is used.**
  V17's tool went out with bars that were not the row's (a heap bar of
  450 where the row said 455, entities no run had read) and counted
  every frame of 33.3 ms as "over 33": its reviewer found all three in
  four minutes, after the bars had been written "before building".
  Have the line read (a fresh reviewer, the row, the tool, the runs)
  before the first helper is started, not while they build.
- **A system that takes over a car part's material waits for the last
  one that sets it.** A part's first material is the glTF file's own;
  racing's `repaint` gives a car its paint a frame later and lets the
  file's livery go, `tile` and `paint.rs::dress` set numbers after
  that. A material copied at first sight was a white car with no
  livery (damage's first build). Wait for the marker the earlier
  systems leave (`Tiled`) and for the value the last one sets, and say
  in the module's head which systems those are. (racing, D13)
- **A number for each car without a material for each car: `MeshTag`.**
  Bevy 0.20 gives every mesh entity a `u32` the shader reads with
  `mesh_functions::get_tag(in.instance_index)`. Racing's damage keeps
  all eight cars' marks in each shared material and a part says which
  car it is of, so carbon and fixings that were one material for eight
  cars stay one. (racing, D13)
- **Nothing that reads a picture may be called inside a branch on a
  uniform or a varying.** `pbr_input_from_standard_material` called a
  second time under an `if` was refused by the browser ("'dpdx' must
  only be called from uniform control flow"), and the program quit on
  its loading screen; only `CONSOLE=1` said why. Take what you need
  from it once, before any branch. (racing's `damage.wesl`)
- **Before choosing what a mark is drawn on, ask the model what lies
  where it will land.** A blow on a GT car's tail lands on lamps, wire
  mesh and a carbon frame; a mark drawn on "Paint" alone showed a few
  chips at one corner. `python3 games/racing/target/dmg/glbinfo.py
  <the .glb> 3` lists every part with its material and its box (kept
  in the library with `shader/car-damage-marks`). (racing, D13)
- **A picture taken after the flag is a picture of the result screen.**
  A test player's three laps at `fast 6` are over in 44 s; a script
  that waited 45 photographed "RESULT" seven times. Print
  `game.state.phase` before the first picture and read it before
  looking. (racing, D13)
- **`add_plugins` takes a tuple of fifteen at most**: the sixteenth
  gives "the trait bound `(_, ... _): Plugins<_>` is not satisfied" and
  names no plugin. Racing's `main.rs` has a second tuple for that.
- **A mark judged at a standstill in the sun is not the mark a player
  sees.** Driving, a car's tail is in its own shade for much of a lap
  and the chase views show a strip of paint above and below lamps and
  mesh: a scuff that read plainly at station 960 was a dark smudge at
  speed. What carries from the far chase view is an outline that has
  changed (a wing askew), a lamp that is out, and what trails (steam).
  Take the driving cameras' pictures of the car moving
  (`games/racing/target/dmg2/drive.sh`) before tuning a mark's paint.
  (racing, D13)
- **Stage a hit where the race's own hits land.** A "rear corner" hit
  given by hand at 0.8 m right of the middle lands on the lamp and the
  wire mesh, where a light mark draws next to nothing; the race's own
  corner hits are at 0.94 right, 2.07 behind (print `game.state.hits`
  after a careless race first). And `?damagelog=1` says each hit's
  hardest quarter second, which the page's view does not carry: one car
  into another's tail in a careless race is 4,900 to 6,200 N s, and
  none is the simulation's `heavy`. (racing, D13)
- **A test player's race in the page, run `fast 6`, is a different race
  each time**, and a wait in seconds can pass the flag: four runs of
  one address gave the player's car four different sets of hits, and
  `wait:45` took pictures of the result screen. Print
  `game.state.phase` and the hits with the pictures, wait less than the
  race (37 s at `fast 6` is its third lap), and choose the run to show
  by what it holds. (racing, D13)
- **A picture taken straight after `look by` is of where the camera was
  going from.** The trackside camera eases to its place: with the game
  let run for 0.3 s between `look by` and the shot, each picture showed
  the view asked for one step earlier (which is why a judge found
  `4-front-right.jpg` showing the left flank). Let it run twice as long
  or more, and look at the first such picture before trusting the
  names. (racing, D13; inferred from the pictures, the longer wait not
  tried)
- **Start the costs first.** A cost run needs the GPU to itself and can
  stand twenty minutes behind another builder's; left to the end it ate
  a builder's whole last item and timed nothing. Queue it (a `nohup`
  script) as soon as there is a build to measure, and work beside it.
- **`sysctl -n kern.memorystatus_level && run` holds nothing back**
  (the command succeeds whatever it prints). To wait for room:
  `until [ "$(sysctl -n kern.memorystatus_level)" -ge 25 ]; do sleep 20; done`.
- **A builder does not wait on a long run; it hands the run over.**
  Racing's nineteenth builder started a search of 38 settings and woke
  eight times after waits longer than the cache keeps, each waking
  writing all it held anew: 2.3 million new tokens in three hours,
  four times what the two builders beside it used together, and the
  account's five-hour allowance went with all three mid-item. A run of
  more than a few minutes is started as a `nohup` script that writes
  its own table and a `.done` file; the builder commits, writes in the
  plan's head the command, where the table is and how to read it, and
  hands over. The next builder begins from the finished table.
- **A cost run against the page in `app/web` pins its builder for the
  run's length.** `carcost.mjs` on the page as built against the build
  before, plain and with `?marks=16`, is 40 to 50 minutes and may stand
  20 more behind another track; all that time nothing may be built over
  `app/web`, and `tools/cargo1.sh` itself waits while a timing tool
  holds the GPU, so not even a compile runs. With two ports there is no
  way round it (the page, the build before, and the page being worked
  on are three). Ask for three ports and freeze the page to be measured
  (`cp -Rc app/web target/<name>`); or queue the costs first and spend
  the wait on what needs no build (the reading, the design's entry and
  its reviewer, the code written but not built). (racing, D13)
- **`carcost.mjs` given two addresses loses the whole run when one
  visit stalls.** A frame timing that the browser did not answer in
  60 s (the build before's page, under a load of 10 from other tracks)
  ended the tool 26 minutes in with no verdict printed; the rounds
  already taken are in its output and nowhere else. Run the two builds
  as `ROUNDS=1` runs in turn when the machine is busy: each prints its
  own verdicts in five minutes. (racing, D13; the tool is not mended)
- **One film a visit.** A second `film:` step in one `look.mjs` run
  stops it ("Page.startScreencast: Screencast is already active"), and
  the first film takes every step after it: for a far and a near film
  of one state, visit twice (`games/racing/target/dmg3/judge5.sh`).
  And `CONSOLE=1` prints the page's `mirror:` line hundreds of times:
  filter `console log: INFO` but for the module you want before the
  log is read. (racing, D13)
- **A layer over the whole car is looked at whole first.** Dust that
  read well at a half made the car sand all over, its lamps dead, when
  whole, and a dark scuff could not be found on a red tail in its own
  shade. Stage the most a car can hold before tuning the middle
  (`wear <car> 1 1` with `?marks=16`), and choose a mark's tone against
  the paint in shade, not in sun. (racing, D13)
- **A shape moved in a material's vertex stage must be moved in its
  prepass vertex stage too, normal and all.** Bevy 0.20.1 draws the
  depth pass, the normal pass (SSAO's) and the sun's shadow pictures
  with the material's `prepass_vertex_shader`, and with no MSAA the main
  pass reads its normal from the normal pass, not from its own vertex
  stage. A corner pushed in only in the main pass is drawn behind its
  own unmoved depth, casts the unmoved shadow and is lit as unmoved.
  Racing's damage keeps the block both stages share as one text in two
  files (`damage.wesl`, `damage_prepass.wesl`, the second written by
  `games/racing/tools/damage_prepass.py`) and `damage.rs` refuses to
  build if they differ. A part that glows and is not the material's
  (a brake lamp) stays where it was and stands out of the crushed
  corner: move it by the same rule. (racing, D13)
- **A shell pushed in shows whatever stays behind it.** Racing's car has
  a dark inner shell (`Underbody`, 11,000 triangles) inside the paint;
  only the paint and its trim had the damage material, so a corner
  pushed in left the inner shell standing where the corner had been:
  the "shapeless dark lump" of two judges, after the tyre had been
  ruled out. `damageshow 2` showed it as the one patch not in the flat
  colour. Before moving a shape, list every material within the push's
  depth (`glbinfo.py`) and move them all, marked or not (racing's
  `KINDS`, kind 3). And a shape moved in the vertex stage stretches
  whatever the fragment stage lays by position: pass the unmoved
  position to the fragment stage (racing's `damage.wesl`, `Pushed`).
  (racing, D13, the sixth builder)
- **A crushed corner seen from behind may be the tyre.** Racing's
  wheels are not the body's material and do not move with a dent: a
  rear corner pushed in and across went behind the rear tyre, and the
  black tyre in its place was what two judges called "a soft dark
  smudge"; a darker or lighter colour for the crushed place changed
  nothing seen, because the place was not seen. Before tuning a moved
  shape's colour, draw what moved in one flat unlit colour and look at
  which pixels are it (racing's page: `damageshow 2`;
  `games/racing/target/dmg5/outline.py` measures the outline, the
  shading and the shadow from such a pair in one paused frame). And a
  colour test is worth one look: `damageshow 1` showed the place lit
  where it was thought black. (racing, D13, the fifth builder)
- **A `const fn` that searches an `include_str!` of a shader byte by
  byte stops the build** ("constant evaluation is taking a long time")
  once the file passes about 20 KB with an inner loop per byte: read
  the markers' common prefix once and stop at the first byte that
  differs. (racing, D13)
- **A hit given by hand early in a race is looked at from the chase
  views, not from `look by`.** On the grid and in the first seconds the
  field stands round the player's car, and `look by` pictures showed
  other cars' flanks filling the frame; and pictures at 800 pixels
  showed no damage that a crop of 1600 showed plainly. Mark 14 s into
  the race (the field spread), take `view 1` and `view 0` at 1600 or
  more, and crop the struck corner. (racing, D13)
- **Two builds timed one after the other favour the second when the
  load is falling.** A damage builder timed its build first and the old
  build second in every pair; the machine's load fell between them, and
  its build read 20 to 60 % of frames on time against the old one's
  100 %. Run the builds interleaved, the order turned each round, and
  write the load beside each visit.
- **"Wait for a load under 8" cannot be met here in the afternoon**
  (the person's own Chrome, screen recorder and other builders' checks:
  load 8 to 48 for hours). Wait two minutes at most, then measure with
  the load beside the number, builds interleaved as above; a verdict
  needs the same build to read the same under two different loads.
- **A picture written again in place (Bevy 0.20: `images.get_mut(..)`,
  new `data`) has only its largest size written; its smaller sizes stay
  as they were.** A player's name drawn into a picture that began clear
  stayed blank from both chase views, which read a smaller size, with
  no error anywhere. Make a new picture (`images.add`) and give the
  material the new handle. Two more on the way there: `materials.get_mut`
  alone marks nothing changed (write a field), and `damageshow 2` and
  above already paint the whole car one flat colour, so a debug colour
  switched by that number is never seen: use a value under 0.5. (racing,
  `name.rs`)
- **A brief's reading list is weighed before it is sent.** Three
  builders in one day held 130 to 150 thousand tokens before their
  first change because the brief's `read.py` call carried six `--pit`
  words (75 thousand bytes) and named whole studies. A brief names the
  plan's one section, one study part, and at most two `--pit` words;
  and says "print digests of runs, never their whole text". The driver
  runs the brief's `read.py` line itself first and reads its first
  line (it says how many thousand tokens).

## A frame's cost (racing's second performance builder, 2026-11-21)
- **One asset changed in a frame has Bevy look through every part of
  the scene.** `Assets<Mesh>` or `Assets<StandardMaterial>` written
  (`get_mut`) or added to, for a thing drawn or not, and that frame
  `AssetChanged` asks every entity with a `Mesh3d` or that material
  type whether it is the one, finds bounds again and specializes again:
  racing's line on the road (its mesh's colours written each frame) and
  its wheel streaks and brake lamps (a material's alpha or glow) cost 3
  to 4 ms of a moving frame's 15 on an M4 Pro, and nothing while the
  race was held, so a held frame hid it. Put what changes every frame
  on the entity (a `MeshTag`, read in the shader) or hand the entity
  another, fixed material; never write an asset in a steady state. A
  material type of your own is looked through only among its own users.
- **A system that looks for a few named parts each frame looks at all
  of them.** `Query<&GltfMaterialName>` over a circuit is tens of
  thousands of parts; four such systems (one with a `Vec::contains` a
  part) were 1.3 ms a frame. Mark what is not yours once and leave it
  out (`Without<Scenery>`).
- **In a browser `RenderDevice::limits()` is forty calls into the
  page**, and Bevy 0.20.1 asks it for every draw (`SetMeshBindGroup`):
  1.5 ms a frame at 3,100 draws. Found by sampling the page's thread
  with names (`tools/framecost.mjs --profile`, a copy of the program
  with names kept and `games/racing/tools/wasmstrip.py`).
- **A pass's time from timestamp queries is not its cost**: on Apple's
  GPU passes overlap (seven passes over the screen read 3 ms each, 84 ms
  in a frame of 13). `tools/framecost.mjs` gives each pass the time from
  the end of the one before; to know a pass's cost switch it off.
- **Count frames by what was drawn, not by `requestAnimationFrame`.**
  winit's loop in a browser also runs between animation frames, and on
  the first page a browser opened racing drew on four turns in five: a
  frame of 16.8 ms read 13.4 with 9.8 of work. And the page's work is
  the browser's own account of its thread (`Performance.getMetrics`),
  not the time inside the callbacks.
- **A timing run holds every build for its whole length** (the GPU's
  mark; and a compile beside it spoils it): an hour of interleaved
  rounds is an hour with no compiler. Take the profile first (one visit,
  four minutes), build the changes it asks for, and run the long rounds
  once, on the build that has them. This builder wrote five changes it
  could not compile before its allowance ended (they are on a branch).
- **What a builder reads first is most of what it may hold.** The
  reading asked for (`tools/read.py` with six `--pit` words) was 75
  thousand bytes and whole tool outputs followed: 390 thousand tokens
  held at the first measured table. Ask `read.py` for one pitfall word
  at a time, and print digests of a run (a Python line over its JSON),
  never its text.
- **A profile of the shipped program read with the names of the copy
  before `wasm-opt` is nonsense that looks like a profile** (`PngDecoder`
  and `glow` under the render schedule of a WebGPU page): `wasm-opt`
  renumbers every function. Profile a page whose program is the names
  copy less its names (`games/racing/tools/wasmstrip.py`), served
  beside, and read it with that copy. Cost: a profile run.
- **Auto changed the canvas in the middle of a timing.** A frames run
  without `?quality=` or `?scale=` is measured by the page's Auto too:
  in one round in three a moving view drew 1,387 by 780, then 1,002 by
  564. `frames.sh` now adds `scale=1`; read the canvas column of any
  older run before believing its moving rows.
- **A builder that stops leaves its jobs running.** One builder's
  cost-lines job (the wrong two pages, a failed V10 because another
  browser was open, V16 "game is not defined") held the GPU's mark,
  and with it every compile, after the builder was gone. Before
  starting, `ps -ax | grep <worktree>` and stop what is yours and
  stale; read a cost job's digest for the pages it names.
- **`look by` follows the first car of the order, not the player's.**
  After the start it framed car 12 in one page and car 7 in the other:
  pictures of the player's car by `look by` are taken on the grid.
- **The mean frame can stand far from the middle**: on 2026-11-21
  evening both builds read a middle of 10 to 12.5 ms and a mean of 17
  with a 95th of 28 (one frame in four or five took two of the
  browser's turns), where the same tool that afternoon gave a mean
  equal to its middle. Compare the middle and the page's thread, which
  `framedigest.py` prints, not the mean.
- **Every racing tool that begins a race with Enter, Enter broke when a
  first visit began to offer qualifying (O9) and ask the player's name**:
  V10 and V16 waited for a grid that never came, on any build, and read
  as fails of the build. `firstload.mjs` and `treecost.mjs` add
  `qualify=0` now; past the name question on a first visit
  `firstload.mjs` still does not reach the grid (mend: a name in the
  address the page keeps, or a third key). Run a cost line once on the
  build before before reading a fail as the change's.
- **A first visit's new question breaks every tool that presses Enter,
  Enter to reach the grid.** Qualifying, then the driver's name, were
  each added to the first visit by one builder; `firstload.mjs`,
  `treecost.mjs` and a film's capture each waited for a grid that never
  came, and their fails read as the change's. Whoever adds a step to
  the first visit adds its skip to the address (`qualify=0`, `name=`)
  and to every tool that walks in (`grep -ln "Enter" tools games/*/tools`),
  in the same commit.

## The download (racing's fourth performance builder, 2026-11-21)
- **Editing a shell script while `sh` runs it changes what it runs
  next**: `sh` reads a script as it goes, by offset. A timing job
  (`run-d.sh`) was running `frames.sh` when a builder rewrote a line of
  it; the edit was undone within a minute. Change a tool a job is using
  only after the job's `.done`.
- **`look.mjs` stops at an `until:` that names `game` before the page's
  script has run** ("game is not defined"; on a fast page the same steps
  passed). Write `until:typeof game!=='undefined'&&...`. And `game.ask`
  takes one command: `put 30 4;run 1;look` as one ask does nothing, and
  the picture is the grid again.
- **A compressed twin can be five times its source on the wire.** BC7 is
  a byte a texel and Zstandard finds little in it; a JPEG is a tenth of
  that: the garage kit's 4.3 MB of JPEG pictures were 16.6 MB as BC. Size
  a picture by how it is drawn (`games/racing/tools/drawnsize.py`), not
  by the cap a whole folder is given.
- **Bevy 0.20.1 reads neither `KHR_mesh_quantization` nor
  `EXT_meshopt_compression`** (`bevy_gltf/src/lib.rs` says so): what
  `gltfpack` makes by default would load as nothing, silently.
- **A tool call over three minutes is moved to the background**: wait for
  a long job with one background `until [ -e <done> ]` and its
  notification, not a loop of foreground waits.
- **A release is checked from a browser on the page's own origin, not
  with `curl`.** Racing's v2 update broke the live game twice in one
  go: eight models were never uploaded (the release script wrote one
  upload line a kind of file, and those eight lay in the other folder),
  and the CDN's edge gave the program without its
  `Access-Control-Allow-Origin` header (it had kept the answer to a
  request that carried no `Origin`). `curl` said 200 with the header
  both times. After an upload: every name the page's list holds is in
  the bucket; then a browser on the page's origin fetches the program
  and one file of each kind (`Network.loadingFailed` says why when it
  does not); then the page is driven into a race. And a check made with
  `curl` sends `Origin`, or it plants the very answer that breaks the
  page.
- **A step that failed must stop the script that follows it.** A
  CloudFront policy was refused, its id file was empty, and the next
  lines put the empty id on the distribution: no CORS policy at all for
  some minutes. `set -e`, or test the id before using it.
- **A change to the car is driven on keys in the page, hard, before it
  is called built.** Racing's car was given 2.15 g of grip; its builder
  timed the launch, a stop and the test drivers' laps, and reported it
  on the owner's port. The owner turned at speed and the car flew, on
  the plain road. The test drivers never over-drive: a person on keys
  holds full lock at 200 km/h. After any change to grip, mass, the
  centre of mass, suspension or steering: a sweep of full lock held at
  every speed, both ways, on the flat and over each crest, natively
  (roll, wheels off the ground), and the same by keys in the page; a
  car that tips before it slides (grip in g over half the track width
  divided by the centre's height) is not a car to hand anyone.

## Starting the downloads at once (racing's fifth performance builder, 2026-11-22)
- **A preload of everything queues what the program asks for itself
  behind it.** Ninety-two files preloaded as the program came in held
  racing's synchronous request for its picture list (`pictures.rs`,
  `XMLHttpRequest(..., false)`) behind 91 MB on six connections: one
  long task of 22 s, the title at 39.5 s instead of 23.9. Preload the
  bulk at `fetchpriority=low`, ask at once (high) for whatever the
  program reads before its first frame, and look for a long task in
  `tools/firstvisit.mjs` after any change to what is asked when. A
  synchronous request never takes up a preload: it is answered from
  the browser's keep only once the preload has ended.
- **A preload at time 0 shares the line with the program.** On HTTP/3
  a CDN may interleave a hundred answers rather than send the urgent
  first; the program (the one file whose arrival starts all the work)
  then comes last. Racing asks for the bulk when the program's last
  byte has come (`index.html`, `first-asked`): the line is the
  program's until then, so nothing is lost.
- **`tools/cdn.py` is HTTP/1.1 (six connections), the CDN HTTP/3.**
  Queueing faults show far worse here than there; a fault that shows
  here is still a fault there under a slower line.

## A car that goes over (racing, 2026-11-22)

- **When a car's grip is raised, work out where it tips.** A car rolls
  before it slides when its grip in g passes half its track over the
  height of its centre of mass. Racing's car was given 2.15 g of grip on
  a centre 0.45 m up and a 1.95 m track (2.17 g): every line about speed
  passed, and a person holding a steering key at 120 km/h put it on its
  roof. No test turned the car hard on keys on a flat road; the kerb
  test's "77 degrees" was read as the kerb's fault. `car_sim::tip` and
  `examples/flip` sweep it now, and `check D5` holds it.
- **What strikes a wall must be level with the centre of mass.** The
  car's collision box was left 14 cm above a lowered centre of mass: a
  blow on the car's side rolled it and it went over the barrier (D9:
  outside the barriers in 31 of 10,000 drives, flung in 41; 0 and 0 with
  the box about the centre). Move the two together (`Spec::pan`).
- **A tyre held still by its brake is a spring to the road as stiff as
  its grip.** Raising grip by 1.6 made every stopped car swing at 0.05
  m/s, read by D9 as 1,234 cars "not at rest" (`HELD_GRIP`).
- **A test that compares two drives station by station reads their
  difference of line as its subject.** D5 compared a drive on the kerb
  with one a metre away; at 2 g the body rolls 1.5 degrees each way and
  the two turn in at different stations: 2.7 degrees "from the kerb" in
  a chicane. Compare what each reached, piece by piece.
- **Wait on a file, not on `pgrep -f`.** `until ! pgrep -f 'examples/flip'`
  typed into a shell matches the shell that runs it (its own command
  line holds the words) and never ends; four such waits held a later job
  back. Have the job write `<name>.done` and wait for that.
- **Another builder's frame timings hold every build and native run.**
  `cargo1.sh` and `heavy.sh` wait, silently, while a timing tool holds
  the GPU (`/tmp/tachyon-gpu/exclusive`): a six-second build waited
  eleven minutes and a two-minute sweep sixteen. Look at
  `cat /tmp/tachyon-gpu/exclusive/what` before reading a silent log as a
  slow job, and chain the next job behind the first rather than waiting
  by hand.

## A wall hit that rolls the car (racing, 2026-11-22)

- **A crash line that counts where a car ends says nothing of which way
  up it is.** D9 drove a car into things ten thousand times and counted
  cars outside the barriers, under the ground, flung and not at rest. A
  car on its roof inside the barrier is none of those: the release went
  live, the driver rolled it in the first race, and it was taken back.
  Count how the car lies (`car_sim::wall`: leant past 60 degrees after
  the touch, and at the end) in any line that says "nothing breaks".
- **Random drives of one car alone never meet another car.** The roll
  needed a rival's touch first. D9's ten thousand drives are one car;
  the thirty minutes of eight cars beside them drive themselves and do
  not turn into each other. Drive the thing a person does in a field:
  the throttle held from the lights and a steering key (`wall::starts`).
- **Two bodies with round edges at the same height ride over each
  other.** A collision box 0.26 m deep with edges 0.12 m round is a half
  circle in section. Two of them a few centimetres apart in height push
  each other up and down as well as apart; against a flat wall the same
  edge pushes level, so every test against a wall passed. When a box is
  made shallow (here, to bring its middle to the centre of mass), look
  at how much flat face is left: 0.16 m of it held, 0.12 m did not.
- **Read a film of a crash from the first thing that goes wrong.** The
  sheet showed the car riding up the tyres; the car had been thrown a
  second earlier and arrived leaning 24 degrees, 0.8 m in the air. The
  wall's shape, the first suspect, was not the cause: 330 square hits on
  those tyres from the ground rolled none.

## Cars near one another (racing, 2026-11-22)

- **`MEET=clean,14` alone runs seed 14 only with `MEET_SEEDS=14`.**
  Without it the seeds are 1 to 6 and the command prints one line and no
  race: it reads as a run that found nothing.
- **A count of touches is not a count of incidents.** A touch that goes
  on is counted again every half second (`Race::touches`): 12 of racing's
  25 touches at a rival's fault were one car pushing a spun player for
  three seconds, in one seed, under two test players that start alike.
  Read the list of races before choosing what to mend.
- **A touch can be after the flag.** Four of the 25 were cars queueing to
  rest past the line. Print the time against the laps' sum.
- **Mending cars so that they stop for a car that stands can stop the
  race.** The cars past the flag stood on the racing line; once the cars
  behind stopped for them instead of striking them, the queue reached
  back over the line and the last car never finished (`all-finish` 92 of
  96, only in the slowest fields). Run every seed and every player after
  a mend to how cars follow, not only the races that failed.
- **A staged line outside the list you were given can turn.** O4 (48
  staged races against the key driver) went from 0 touches at the
  rival's fault to 5 under a mend that took MEET's from 25 to 5. Run the
  lines that race cars (`O4 O5 O6 O9 O10 R15`) with MEET, PASSING and
  PACK, each time.

## A release played before it stays (racing's driver, 2026-11-22)

- **A change to a car's collision boxes is driven into other cars before it is
  called built, and a release is crashed on purpose when it is played.** The
  quicker car's roll-over was mended by lowering its centre of mass and moving
  the floor pan's box; every gate held (full lock at every speed, kerbs, walls
  alone, 96 races finishing) and the release went live. The driver's first
  crash in the pack on the live page put the car on its roof: two round-edged
  pans a few centimetres apart in height push each other up. No gate had two
  cars meet at speed with the player turning. It was live six minutes; the
  page pair kept beforehand went back in 80 seconds. A deploy order with "play
  it, crashes among cars included; the old pair back at once if anything looks
  wrong, then find out why" is what caught it; a release check that only
  reaches the lights would not have.
- **A helper script's `--help` may do the work.** `release.py --help` made a
  whole release in the default folder (it reads no `--help`). Read a tool's
  head, not its help.
- **zsh does not split `$m` into words** (`set -- $m` gives one argument); a
  batch written that way passed the speed and the key as one string and every
  run failed in the page with a syntax error. Call a function with the
  arguments written out.


## A frame's time does not say how much room it had (racing's Auto detail, 2026-11-22)

- **The browser holds frames to the screen's beat.** At 60 Hz every
  frame that is in time takes 16.7 ms between `requestAnimationFrame`
  calls, whether its work took 4 ms or 16. A rule "the mean frame under
  14 ms means there is room" never fires on a 60 Hz screen (Auto's first
  climb rule did not climb once in a 40 s calm stretch). Room cannot be
  read from frame times; try the larger setting and judge the next
  windows, and back off for longer each time it fails.
- **The same beat hides a step that helped.** A slowing made in a test
  (a busy loop of 14 ms a frame at full pixels, less with fewer) left the
  mean at 23.5 to 24 ms before and after a step of pixels: frames over
  one beat land on the next beats unevenly. Auto's "the step did nothing"
  judged the page's thread to blame and gave up stepping for that visit.
  A test of stepping needs a slowing well over a beat (30 ms at full
  pixels moved the mean 40.6, 35, 29, 26.5 ms over three steps).
- **Waiting for a browser can cost five minutes** on a loaded day
  (`chrome-auto waits: 2 other tools hold a browser`): put every case of
  a test into one browser run, one after another, not one run each.
## A weak machine stood in for (racing's performance day 4, 2026-11-22)
- **`--cpu N` slows the page from its first byte**, not only the frames
  timed: at 4 a racing page takes two to three minutes to its title (the
  warm-up lap is frame-bound), at 6 longer. Allow for it in a run's
  length; the tools' 600 s wait for the title is enough at 6.
- **Bevy's `add_plugins` takes a tuple of fifteen at most.** A sixteenth
  plugin added to racing's first tuple in `main.rs` is a compile error
  about a trait not implemented for the tuple, which does not say why:
  put it in the second tuple.
- **A Detail level's thread is half Bevy's world and half its passes, and
  the browser's own share is nothing.** At Low with the thread four times
  slower the grid's 35 ms were 16 in `Main`, 18 in the render schedule, 1
  in the view handed to the page (its JavaScript 0.5) and under 0.5 the
  browser's own (`game.state.split`, `app/src/split.rs`): the page's
  display is not where a weak machine's time goes.
- **A census of draws hides parts that share one mesh.** Racing's tyre walls were 22,380
  parts of one mesh and one material: 2 draws, so no list of draws showed them, yet they
  were 58 % of the parts Bevy tests for every view each frame. Count parts in sight too.
- **A mesh made with `RENDER_WORLD` usage is gone from `Assets<Mesh>` after the frame it was
  made** (extracted, then dropped from the main world): merge or read it in that frame
  (`still.rs` runs in `PostUpdate` after transforms on `Added<Still>`), and a loaded mesh
  only once it has loaded (`TyreStacks`: a reserved handle filled later).
- **Merging must keep what other systems decided per part**: racing's live mirror cube puts
  a part on layer 1 by its size (`mirror.rs`, `tag`, once a part); a merged mesh is large,
  so `still.rs` keys the merge by each part's own answer and marks the merged mesh `Tagged`.

- **A profile's names read from another build name the wrong functions.** `framecost.mjs
  --names <names build>.wasm` on the shipped racing page put `parley` and gizmo functions at the
  root of a 40 ms frame: the two builds' functions are not numbered alike. Serve the names build
  (`games/racing/tools/build-names.sh`, into `target/web-names`) and profile that page.
- **A copy of the page without `config.js` never reaches its title** (it says where the program
  and its files are): a hand-made copy waited 600 s three times. Copy every `web/*.js`.
- **A census taken before the title misses what comes after it.** Racing's crowd is seated after
  the title; round two's census had none of its people in sight, and with them off High's `Main`
  at x4 fell by half (20 ms to 10). Measure a part by switching it off in the race.
- **Bevy's GPU culling is off in the browser.** `NoCpuCulling` hands a part to the GPU's culling,
  which needs push constants (`Features::IMMEDIATES`) that WebGPU lacks: Bevy falls back to
  `PreprocessingOnly`, and such a part is drawn in every view.
- **Medians of three still differ by 3 to 6 ms at x4 at High** (racing, the Hairpin, one page
  twice): read a smaller difference as none.

## The phone card (racing, 2026-11-22)

- **A new block in `index.html` takes on the menu's class rules.** The card's
  first button was given the class `main`; the menu's `.main` (a grid, and
  under `max-aspect-ratio:5/4` a row of `11em`) made it a white slab a third
  of a phone's height. Give a new block's parts ids or classes the page does
  not use (`grep -n '\.name\b' index.html` first), and look at the picture.
- **A `until ls dir/*.jpg` loop in zsh prints "no matches found" every turn**
  (zsh fails a glob with no match rather than passing it through). Test a
  file that will exist (`[ -s dir/log.txt ]`) instead.
- **A video on a phone needs byte ranges.** Safari on iOS will not play an
  MP4 from a server that does not answer `Range` with 206; S3 and CloudFront
  do, `tools/cdn.py` and `python3 -m http.server` do not, so a local test of
  the card's film is Chrome's word only.
- **Many small copies of one mesh are cheap to draw and dear to look at** (racing, the crowd,
  round four): Bevy batches 3,000 copies into a few hundred draws, but its sight tests still go
  over every copy for every view each frame, and a `VisibilityRange` adds a table look-up to each.
  Put them in blocks under parents and hide a block's parents yourself (its distance for which copy,
  the cameras' frusta for neither): a hidden parent makes Bevy pass its children at the first
  question. 7 ms of `Main` at x4. Merging the far copies into one mesh a block was as fast but
  cost 49 MB of meshes and, made in one frame after the title, a frame of 83 ms.
- **A merged mesh of large size enters the mirror** (`mirror.rs`, `tag`, puts anything over 3 m
  across in the live cube): mark it `mirror::Tagged` if its parts were not in the cube.
- **`look.mjs`'s `until:` stops on an error**: `until:game.screen===...` before the page has made
  `game` ends the run ("game is not defined"); write `until:window.game&&...`.
- **A shadow hull darkens its own car**: the cars' one-box shadow hull (`?hull=1`) puts the sunlit
  wheels and sills in shadow from close (`games/racing/target/perf7/hull/a2-wheel.jpg`); it is not
  the same picture at High.

## A release's files are brotli at rest (racing's online builder, 2026-11-23)

- **The CDN's files are stored brotli-compressed** and served with `content-encoding: br`
  (`tools/release.py`). Fetched with Python's `urllib` (or curl without brotli, which this
  machine's has not) they arrive still compressed: a `.glb` begins with no `glTF`, and the page
  loads to "Setting out the circuit" and stays there for ever, because Bevy fails every model
  ("invalid glTF file: expected value at line 1 column 1", in the page's console only) and the
  cars are never ready. Decode each file (`node -e` with `zlib.brotliDecompressSync`; the
  pictures that are already compressed come plain) and look at the first bytes before trusting a
  fetched asset. Most of an hour went to wrong guesses first (memory, the build, the change).
- **The shared checkout may be switched under you**: another session checked out `main` in
  the repository's top while this builder worked on `task/racing-multiplayer`. Work in a worktree
  of your own (`git worktree add ../<name> <branch>`; `cp -Rc` the build folders across, which
  costs no room on this disk) and check `git branch --show-current` before each commit.

## Racing online, milestone 12's last lines (racing's online builder, 2026-11-24)

- **A loopback socket on this Mac never makes a slow reader.** The receive buffer grows to
  326 kB, so a reader on 127.0.0.1 that reads slowly never blocks the server's writes, and a
  test of "messages to a page that is behind" passes with or without the fix. Test the server's
  side over a fake stream that takes a few bytes a call (`server/src/lib.rs`, its tests), and
  measure what a page sees on the lag rig, which models the link's rate itself.
- **The browser's `predictMs` reads 50 to 150 times too high beside another tool's browsers.**
  N29 in the browser read 6 to 19 ms a frame three times (load 22 to 220) with two other
  browsers open, and 0.09 to 0.14 ms with none, on the same code. A page's own clock in a frame
  counts time the process was not running. Read a browser timing only with no other browser
  open (`ps aux | grep -c "Chrome Helper (Aperitif Renderer)"`), and say so beside it.
- **A name declared twice in a rig `.mjs` stops it before its first line.** `node` reports the
  SyntaxError only on stderr and the rig's output file stays empty. Run `node --check` on a rig
  after editing it.
## A start that is minutes long on Windows only (racing, 2026-11-23)

Chrome's WebGPU on Windows compiles every pipeline's shaders with Direct3D's compiler, in its GPU
process. A pipeline that Metal makes in milliseconds takes seconds there, and frames stand still
while it does. A Mac never shows this: the racing game reached its title in 10 s on a Mac and in
206 s on a Windows machine with a T4, with the same 224 pipelines. The browser's on-disk cache
does not save a second visit either. Its budget is about 6 MiB (gpuweb issue 11052), and 15 MB
of WGSL does not fit.
- **Count, do not time, on a Mac.** Wrap `GPUDevice.prototype.createRenderPipeline` and
  `createShaderModule` before the page's scripts. Then count pipelines and their WGSL bytes by
  stage: `games/racing/target/start/census.mjs` in the start's builder's worktree; the method is
  in PLAN.md.
- **What a Windows machine spends** can only be reported by it. `games/racing/tools/probe.js`
  times each pipeline in the GPU process by asking `queue.onSubmittedWorkDone()` after it.
- **Bevy makes a material's pipelines again for every change of the view's key.** An environment
  map that lands after the first frames made 47 large pipelines twice. A second camera without
  SSAO made 20 more. Give a view everything that keys its pipelines from its first frame.
- **A directional light's far shadow picture holds what is beside the camera.** Bevy's cascade box
  reaches to the sun and is as wide as its slice's sphere, so racing's far picture (67 to 320 m)
  drew the grid's cars and the pit buildings at the camera's feet: 5,712 parts, though no pixel
  nearer than 50 m reads it. `game.ask('census')` prints each picture's parts (`SHADES`);
  `app/src/shade.rs` cuts them exactly. And a per-entity table kept sorted by inserting, in a
  system over thousands of parts a frame, costs milliseconds of `Main`: compute again instead.
- **Two visits of one build differ more than many a change**: the cars stand differently, so a
  whole-frame PSNR of 25 to 45 dB between two visits is normal; judge a change by a difference
  picture made in RGB (`target/perf8/diff.sh`; ffmpeg's `blend` in YUV gives a flat green) and
  by crops of the same car, beside two visits without it.

- **A camera without its environment map in its first frames makes every PBR pipeline twice.**
  `GeneratedEnvironmentMapLight` gives the camera its `EnvironmentMapLight` only once the source
  cube has loaded, and the view key's `ENVIRONMENT_MAP` (also in prepass keys) flips then. Give the
  camera the generator's two target cubes when it is made (the generator skips a camera that has
  them and fills them), and keep the camera inactive for two frames: an image added at Startup is
  not a `GpuImage` when that frame's light probes are gathered (racing: 223 pipelines to 166).
- **On Windows every called function is compiled once for each call.** Direct3D's compiler
  inlines everything, so a branch taken at run time but never in this game (Bevy's spot-light
  loop, point-light shadows, PCSS) still costs compiling in every PBR shader; the contact shadows'
  ray march was in each three times. Cut them with a shader def (`LEAN_LIGHTS` in the `bevy_pbr`
  patch), not with run-time settings.
- **Chrome on the Mac keeps compiled shaders across visits**: the probe's GPU seconds on the Mac
  read 5 s for shaders seen before and 24 s for a new set. Compare counts and kilobytes here, and
  seconds only on the Windows box.

## Two crates sharing one target folder collide (2026-11-23)

Building a copy of `games/racing/sim` from another folder (to take a
"before" of a check) with `CARGO_TARGET_DIR` pointed at the real
`sim/target` gives both the same output names: cargo hashes a path
package by its place in its own workspace, not by its folder. The second
build then linked against the first's `libcar_sim.rlib` and failed with
"could not find `proof` in `car_sim`" (or worse, would have run the old
rules). Give a copy a target of its own, or `cargo clean -p car-sim`
after it. And a new crate beside the sim (`games/racing/verify`) resolves
its own dependencies afresh unless it is given the sim's `Cargo.lock`:
copy it, or the verifier is built on other versions than the page.

## cargo1.sh can wait an hour behind a long timing (2026-11-23)

`tools/cargo1.sh` and `heavy.sh` wait while `/tmp/tachyon-gpu/exclusive`
is held; a frame timing of another builder's held it for over an hour
and a build waited 45 minutes. Start the first build of a tree at once,
before reading code.

## Safari refuses the engine's own material shaders (racing, 2026-11-24)

bevy_pbr 0.20.1 holds a texture in a `let` (`let texture =
pbr_bindings::base_color_texture;`), which Chrome compiles and WebKit
refuses: "'texture_2d<f32>' cannot be used as the type of a 'let'". In
the racing game that is 60 of 171 shader modules, everything drawn with
a standard material. Headless Chrome never shows it. The players' counter
did (`race_title`'s `gpu_error` on Safari 26; Safari 27 never reached the
title). The page rewrites each shader as it is handed to the GPU, for
WebKit only (`raceShaderFix` in `games/racing/app/web/index.html`;
`?shaderfix=1` forces it in Chrome). Seen working in Safari 26.2.

## Safari: a car's paint lost in patches, far from the start (racing, 2026-11-24)

The cars are drawn depth first and then colour by two shaders of the
game's own (`damage_prepass.wesl`, `damage.wesl`), the colour kept where
its depth equals the first pass's. Safari works the same position out a
hair differently in the two, more the farther from the world's middle:
whole on the start straight, in hard patches like camouflage by the
first corner. It is not the marks, the dirt or the dent (each was
switched off and it stayed). `@invariant` on `@builtin(position)` in both
passes ends it; the page adds it for WebKit as the shaders are handed
over (`index.html`), and the two `.wesl` files should carry it at the
next build of the program. Any material with a prepass shader of its own
needs the same.

## Testing in a real Safari (2026-11-24)

The owner allowed Safari's Remote Automation on this Mac. `safaridriver`
opens the page in its own window, but its script and screenshot calls
never return on the game's page (each waits five minutes), so the page
tests itself: `games/racing/tools/safari/serve.py` serves a release's
page with `test.js` put in its head, which drives the menus with
made keys, sets dirt and marks by hand or lets a test player race, and
posts pictures of its own canvas back (taken inside the game's frame: a
WebGPU canvas is blank outside it). `sh run.sh <name> '<query>'` is one
run; `steps=auto2&mode=race` is the race that showed the patches. A
`patch.js` beside it is put in first, to try a change to a shader
without building.

## Safari keeps the graphics memory of closed test windows (2026-11-24)

About twenty runs of the Safari test page in two hours left Safari's GPU
process holding 29 GB: the swap filled (31.9 of 32 GB) and the disk fell
from 12 GB free to 2. Quitting Safari gave it all back. `run.sh` ends a
run by stopping `safaridriver`, which leaves the window's graphics
memory with Safari. Until that is mended: watch `top -o mem` for
`com.apple.WebKit.GPU` between runs, and ask the owner to quit Safari
after a batch (it is their app; do not quit it). Not known: whether one
tab of the game grows like this for a player over a long race. Nobody
has measured a Safari tab's memory.
