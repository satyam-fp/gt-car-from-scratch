# GT car from scratch: the teaching pack

This pack shows how Claude built the Tachyon racing game's GT race car with a
script and no downloaded model, and holds every script that was needed.

Start with **`GUIDE.md`**: why it was built this way, the build-and-judge loop,
a tour of the code, prompt templates and pitfalls.

To build the car: `cd kit && sh build.sh`. It takes about 35 s with Blender 5.x
and writes a `.glb`, 8 liveries and check renders. Re-run on 2026-11-27, it
reproduced the shipped `gtcar.glb` (3,129,024 bytes) and the red and blue
liveries byte for byte.

## What's where

| Folder | What it holds |
| --- | --- |
| `GUIDE.md` | the teaching guide (read first) |
| `kit/` | runnable copy, laid out like `games/racing` so the script runs unchanged |
| `kit/build.sh` | one-command build + check renders |
| `kit/tools/gtcar.py` | **the car**: 3,809 lines of bpy/bmesh/numpy (final, commit 12d5494) |
| `kit/tools/props.py` | builds the drivers (`driver_*.glb`) from Blender Studio's CC0 Human Base Meshes |
| `kit/tools/compress.py` | makes the KTX2/BC GPU twins of the liveries for the game |
| `kit/tools/sky.py`, `fetch-assets.sh` | the game's sky and how assets are fetched |
| `kit/tools/blender1.sh` | runs one headless Blender at a time (lock, nice, memory wait) |
| `kit/tools/keep.py` | the asset library tool that kept every version (that is how this pack exists) |
| `kit/app/assets/props/driver_7.glb` | the driver the cabin is built around |
| `kit/target/download/*.hdr` | Poly Haven `evening_road_01` sky (CC0) for check renders |
| `scripts/first-pass/` | the first afternoon: `block_body.py`, `block_details.py`, `block_livery.py` were written as blocks and spliced into `gtcar.py` with `splice.py`; then `patch_*.py` edits; `info.py`/`glbinfo.py` inspect the glb; `beside.sh` puts renders next to references; `notes.md` is the study done before modelling |
| `scripts/orchestration/` | shell drivers from later rounds: `car.sh`/`tailcar.sh` (rebuild + install in the game), `cars.sh`/`tail.sh`/`cabin.sh`/`wheels.sh` (in-game screenshots at play distances), `judge.sh`/`cabin-sheet.sh` (sheets for judges), `cost.sh`, `merge-car.sh` |
| `history/gtcar-by-commit/` | `gtcar.py` at each of its 35 commits (`INDEX.txt`: date, line count, message); 745 lines → 3,809 |
| `history/versions/` | the asset library's `HOW.md` and v1–v15, each with `brief.md` (what was asked) and `COMMIT.txt` |
| `prompts/helpers/` | the real briefs given to builder agents (pass 2, rear, depth-first, the parallel helpers' common, bodies, tail, wheels, cabin and paint briefs) |
| `prompts/judges/` | the real briefs given to fresh judge agents, and the critic's (with `answer.md` where kept) |
| `judgements/SCORE-car-sections.md` | every judge's verdict on the car, word for word |
| `judgements/first-pass-notes.md` | the reference study plus the stage log a→h |
| `docs/` | `MAKING_ASSETS-race-car.md` (the method, with sources), the plan's decision to model the car, `BUILDING_A_GAME.md` (the procedure), `PITFALLS.md` |
| `pictures/progression-*.jpg` | contact sheets from blob to finished car (tile order in `progression-ORDER.txt`) |
| `pictures/01-first-pass-tries/` | every stage's check renders (a→h, t1–t5, final) |
| `pictures/02-versions/` | the pictures kept with v1–v15, many taken in the game |
| `shipped/` | the shipped files: `gtcar.glb` (v13), shadow hull, 8 liveries (red = v15) |
| `output/rebuilt-2026-11-27/` | this pack's own rebuild + check renders + `build.log` |

Reference screenshots from other racing games (GT7, Forza, F1 24) are
third-party images, so they are not in this repository. That includes the
`beside-*` pairs, the judges' `*-judge.jpg` sheets and `sheet-piece*.jpg`.
The notes and judge briefs still list them by name, so you can see what was
compared. Use your own references when you run the loop.

Local paths in logs and briefs are shortened to `<repo>` (the game's
repository), `<pack>` (this folder) and `~`.

The sponsor names on the car are invented. The driver is built from Blender
Studio's CC0 Human Base Meshes. The sky is Poly Haven's `evening_road_01` (CC0).
