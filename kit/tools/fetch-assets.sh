#!/bin/sh
# Fetches or makes what the racing game draws but does not keep in git:
# the car (built by script), the sky, the photographed surfaces, the
# scanned and scripted models, and the sounds.
# Everything here is CC0 (public domain) unless it says otherwise.
set -e
cd "$(dirname "$0")/../app"
# Every Blender run goes through tools/blender1.sh (one at a time on the machine, under nice);
# BLENDER names the program it runs when it is not /Applications/Blender.app.
BLENDER_RUN="$(cd ../../.. && pwd)/tools/blender1.sh"

# The asset pack (`pack.py`): what no script here can make again (the generated
# sounds, the trees, the garages' and the study's models, the reflections, the
# flame, the phone card's film). Unpacked first when it is there; without it
# the game runs with those parts missing, and the end of this script says which.
pack=${RACING_PACK:-../target/racing-pack.tar.gz}
if [ -s "$pack" ]; then
    if [ -s assets/.pack/MANIFEST.txt ] && python3 ../tools/pack.py check >/dev/null 2>&1; then
        echo "fetch-assets: the pack is unpacked already"
    else
        python3 ../tools/pack.py unpack "$pack"
    fi
else
    echo "fetch-assets: no asset pack at $pack (RACING_PACK names another); going on without it"
fi
mkdir -p assets/environment_maps
# A download is written under another name and renamed only when whole, so
# one cut off by a timeout is fetched again rather than kept half-made.
get() { [ -s "$1" ] || { curl -sfL -m 600 -o "$1.part" "$2" && mv "$1.part" "$1"; }; }
for f in pisa_diffuse_rgb9e5_zstd.ktx2 pisa_specular_rgb9e5_zstd.ktx2; do
    get assets/environment_maps/$f https://raw.githubusercontent.com/bevyengine/bevy/v0.20.1/assets/environment_maps/$f
done

# Sound: recordings from freesound.org, each given to the public domain
# (CC0) by the person who made it. Taken as freesound's own previews (MP3),
# then cut to the steady part and stored as plain WAV, which loops cleanly.
#   idle, 3000 rpm: "idle.wav" and "med.wav" by cr4sht3st, a Corvette with
#       an LS6 V8, https://freesound.org/people/cr4sht3st/sounds/157142/ and
#       .../157144/ ("revving at 3000 rpm"; its notes say 2,870).
#   tyres: "Chrysler LHS tire squeal 03" by audible-edge,
#       https://freesound.org/s/71738/, the squeal alone with the car's
#       rumble filtered out and its loudness evened.
mkdir -p assets/sound
sound() {   # name, freesound folder, id, uploader number, ffmpeg cut and filter
    [ -s "assets/sound/$1.wav" ] && return
    curl -sfL -m 120 -A "Mozilla/5.0" -o "/tmp/$3.mp3" "https://cdn.freesound.org/previews/$2/$3_$4-hq.mp3"
    ffmpeg -hide_banner -loglevel error -y -i "/tmp/$3.mp3" $5 -ac 1 -ar 44100 "assets/sound/$1.wav"
    rm -f "/tmp/$3.mp3"
}
sound engine_idle 157 157142 2739818 "-ss 0.10 -t 3.50"
sound engine_3000 157 157144 2739818 "-ss 0.10 -t 5.80"
sound tyres 71 71738 995351 "-ss 6.00 -t 3.40 -af highpass=f=500,dynaudnorm=f=150:g=5"
# The generated sounds come with the pack; the page's list of them
# (assets/sound/sounds.json) is written from what is there, with no key.
python3 ../../../tools/sounds.py games/racing --page

# The sky (V1, V2): "Evening Road 01 (Pure Sky)" from Poly Haven, by Sergej
# Majboroda with sky edits by Jarod Guest, CC0,
# https://polyhaven.com/a/evening_road_01_puresky. Turned into the six faces
# of a cube by `sky.py` in Blender, turned so its sun (14 degrees up) stands
# to the right of the pit straight and a little behind.
if [ ! -s assets/sky.png ]; then
    mkdir -p ../target/download
    get ../target/download/evening_road_01_puresky_4k.hdr https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/evening_road_01_puresky_4k.hdr
    "$BLENDER_RUN" --background \
        --python ../tools/sky.py -- ../target/download/evening_road_01_puresky_4k.hdr "$PWD/assets/sky.png" 1024 -99 | grep '^sky'
fi

# Photographed surfaces (T4, T6, T7, T8), all CC0:
#   asphalt_track (Poly Haven, https://polyhaven.com/a/asphalt_track)
#   gravel_floor_02 (Poly Haven, by Dimitrios Savva and Jenelle van Heerden)
#   brushed_concrete (Poly Haven, by Dimitrios Savva and Dario Barresi)
#   Grass004 and Grass005 (ambientCG, https://ambientcg.com/a/Grass004)
mkdir -p assets/ground
haven() {   # name, size, then the maps wanted
    name=$1 size=$2; shift 2
    for map in "$@"; do
        get assets/ground/${name}_$map.jpg https://dl.polyhaven.org/file/ph-assets/Textures/jpg/$size/$name/${name}_${map}_$size.jpg
    done
}
haven asphalt_track 2k diff nor_gl rough
haven gravel_floor_02 1k diff nor_gl
haven brushed_concrete 1k diff nor_gl
# Mixed with those by masks in the ground's own material (`app/src/ground.rs`,
# milestone 3), all CC0 from Poly Haven (https://polyhaven.com/a/<name>):
#   asphalt_04       weathered pale asphalt, the road off the racing line
#   grass_ground     dry turf, patches in the grass
#   brown_mud_dry    dry soil, where wheels have worn the verge
#   dry_river_pebbles  rounded stones, the coarse part of a gravel trap
#   gravelly_sand    sand and grit, where gravel thins out
haven asphalt_04 2k diff nor_gl
haven grass_ground 1k diff nor_gl
haven brown_mud_dry 1k diff nor_gl
haven dry_river_pebbles 1k diff nor_gl
haven gravelly_sand 1k diff nor_gl
for g in Grass004 Grass005; do
    if [ ! -s assets/ground/${g}_Color.jpg ]; then
        mkdir -p ../target/download/$g
        get ../target/download/$g.zip "https://ambientcg.com/get?file=${g}_1K-JPG.zip"
        unzip -oq ../target/download/$g.zip -d ../target/download/$g
        cp ../target/download/$g/${g}_1K-JPG_Color.jpg assets/ground/${g}_Color.jpg
        cp ../target/download/$g/${g}_1K-JPG_NormalGL.jpg assets/ground/${g}_NormalGL.jpg
    fi
done

# The trackside's buildings and furniture (T9), built by script
# (`props.py`): the first corner's boards, marshal posts, hoardings for
# invented brands, grandstand and cones; the pit straight's start gantry,
# garages, race control, timing tower and main grandstand; a barn, a house,
# a shed and a hospitality block for the land beyond. Any model missing is
# built; the others are kept.
# The people are shaped from "Human Base Meshes" v1.4.1 by Blender Studio
# (the realistic male and female bodies), CC0, listed under "Asset Bundles"
# at https://www.blender.org/download/demo-files/ (the zip is at
# https://download.blender.org/demo/asset-bundles/human-base-meshes/).
# Without it props.py fills the stands with blocks.
props_missing=""
for p in board_100 board_200 board_300 marshal hoarding_0 hoarding_1 hoarding_2 hoarding_3 hoarding_4 stand cones \
         gantry garage pit_building timing_tower main_stand barn house shed hospitality pit_upper pit_wall pit_perch pit_kit_0 pit_kit_1 pit_kit_2 driver_7 driver_12 driver_23 driver_31 driver_4 driver_55 driver_90 driver_61; do
    [ -s assets/props/$p.glb ] || props_missing="$props_missing $p"
done
if [ -n "$props_missing" ]; then
    mkdir -p assets/props ../target/download/human-base-meshes ../target/download/textures
    humans=../target/download/human-base-meshes/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend
    if [ ! -s "$humans" ]; then
        get ../target/download/human-base-meshes/bundle.zip https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip
        unzip -oq ../target/download/human-base-meshes/bundle.zip -d ../target/download/human-base-meshes
    fi
    # Photographed surfaces, all CC0 (public domain) from Poly Haven, each
    # at https://polyhaven.com/a/<name>: the 1k colour and normal (GL)
    # JPEGs, made smaller (256 to 512 pixels) by props.py.
    texture() { for map in diff nor_gl; do
        get ../target/download/textures/${1}_${map}_1k.jpg https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/$1/${1}_${map}_1k.jpg
    done; }
    texture blue_metal_plate            # by Rob Tuytel, CC0: the grain of weathered painted steel (boards, huts, steel, seats)
    texture painted_metal_shutter       # by Dario Barresi, Rico Cilliers and Charlotte Baglioni, CC0: roller doors
    texture exterior_wall_cladding_03   # by Charlotte Baglioni, CC0: cladding (garages, race control, stand, cabins)
    texture concrete_wall_008           # by Dario Barresi and Charlotte Baglioni, CC0: concrete (stand tiers, columns)
    texture concrete_wall_006           # by Dario Barresi and Charlotte Baglioni, CC0: dirty concrete (plinths, footings)
    texture hangar_concrete_floor       # by Dimitrios Savva, CC0: the garage floor
    texture metal_plate                 # by Rob Tuytel, CC0: tread plate (platforms, steps)
    texture corrugated_iron             # by Jenelle van Heerden and Dimitrios Savva, CC0: stand roofs, the marshal hut's roof
    texture worn_corrugated_iron        # by Jenelle van Heerden and Dimitrios Savva, CC0: the shed
    texture rusty_corrugated_iron       # by Charlotte Baglioni, CC0: the barn's roof
    texture weathered_planks            # by Dario Barresi and Dimitrios Savva, CC0: the barn's boards, shutters, a door
    texture white_rough_plaster         # by Rob Tuytel, CC0: the house's plaster
    texture roof_tiles_14               # by Rob Tuytel, CC0: the house's roof
    texture red_brick_plaster_patch_02  # by Rob Tuytel, CC0: the house's plinth and chimney
    texture wood_planks_grey            # by Rob Tuytel, CC0: decks (race control's terrace, hospitality)
    texture green_metal_rust            # by Rob Tuytel, CC0: painted steel doors (barn, shed)
    # Downloaded data: the .blend is only read for its meshes, never run.
    "$BLENDER_RUN" --background --disable-autoexec --python ../tools/props.py -- "$PWD/assets/props" "$PWD/$humans" $props_missing | grep '^props'
fi
# The car: an invented GT race car built from nothing by script
# (`gtcar.py`: body, aero, wheels and slicks, glass, cabin), with its two
# liveries (car 7 in red, car 12 in blue; invented sponsors) and a light
# hull for shadows. It needs the sky fetched above to light its check
# pictures only; `gtcar.py --check <dir>` draws them.
# The field's other six liveries (yellow 23, green 31, white 4, black 55,
# pink 90, teal 61) are made with them, 2048 square.
if [ ! -s assets/gt/gtcar.glb ] || [ ! -s assets/gt/gtcar_shadow.glb ] || [ ! -s assets/gt/livery_red.jpg ] || [ ! -s assets/gt/livery_blue.jpg ] || [ ! -s assets/gt/livery_teal.jpg ]; then
    mkdir -p assets/gt
    "$BLENDER_RUN" --background --python ../tools/gtcar.py -- "$PWD/assets/gt" | grep '^gtcar'
fi
# Lighter photographs for the page (V11): Poly Haven's JPEGs are saved
# near the top quality; at ffmpeg's quality 3 each is about a third the
# size with no difference to be seen at the distances the game draws
# them. Each is done once, written beside and renamed when whole, and
# noted in assets/ground/.light.
touch assets/ground/.light
for f in assets/ground/*.jpg; do
    grep -qx "$(basename "$f")" assets/ground/.light && continue
    ffmpeg -hide_banner -loglevel error -y -i "$f" -q:v 3 "$f.part.jpg" && mv "$f.part.jpg" "$f" && basename "$f" >> assets/ground/.light
done
# Scanned models from Poly Haven (milestones 3 and 4), each made light for
# the game by `haven.py` (its comment says how, and what the options do)
# into assets/haven/<name>.glb; a model already there is kept. All are CC0
# (public domain); each one's page and authors are named beside it. Poly
# Haven's glTF at 1k (2k where there is no 1k) and the pictures it names
# are listed by https://api.polyhaven.com/files/<id>; where leaves, blades
# or holes are cut out, the separate alpha picture is fetched too. The
# downloads (470 MB for the fir) stay in ../target/download/haven/<id>/.
mkdir -p assets/haven
havenmodel() {  # name, Poly Haven id, alpha maps (comma-separated, or -), then haven.py's arguments
    out=assets/haven/$1.glb dir=../target/download/haven/$2 maps=$3
    shift 3
    [ -s "$out" ] && return
    mkdir -p "$dir"
    get "$dir/files.json" "https://api.polyhaven.com/files/$(basename "$dir")"
    python3 -I -c '
import json, sys
files, maps = json.load(open(sys.argv[1])), sys.argv[2].split(",")
res = "1k" if "1k" in files["gltf"] else "2k"
gltf = files["gltf"][res]["gltf"]
print(gltf["url"].rsplit("/", 1)[1], gltf["url"])
for path, f in gltf["include"].items():
    print(path, f["url"])
for m in maps:
    if m != "-":
        url = files[m][res]["jpg"]["url"]
        print("textures/" + url.rsplit("/", 1)[1], url)
' "$dir/files.json" "$maps" | while read -r path url; do
        mkdir -p "$(dirname "$dir/$path")"
        get "$dir/$path" "$url"
    done
    gltf=$(ls "$dir"/*_1k.gltf "$dir"/*_2k.gltf 2>/dev/null | head -n 1)
    "$BLENDER_RUN" --background --python ../tools/haven.py -- "$gltf" "$PWD/$out" "$@" | grep '^haven '
}
# Trees (T10, T11, V12, V16, X2): grown by `tools/tree.py`, kept in the
# asset library (`tree/broadleaf_grown` v5: sprays photographed from
# Poly Haven's jacaranda_tree by Rob Tuytel and Rico Cilliers, CC0,
# https://polyhaven.com/a/jacaranda_tree; bark ambientCG Bark004, CC0),
# and made ready for the page by `tools/trees.sh` (its top says what it
# makes). Until 2026-11-20 the trees were that scan and a fir made light
# by haven.py, and the woods a strip of their pictures (`impostor.py`):
# git has those lines.
if [ ! -s assets/trees/far.png ] || [ ! -s assets/trees/oak_a.glb ]; then
    # From the pack (above), or made by trees.sh where the grown trees are (the
    # owner's library, or TREES=<folder>); else the page has no near trees.
    (cd ../../.. && sh games/racing/tools/trees.sh) || echo "fetch-assets: no trees (not in the pack, and trees.sh found no grown trees); going on"
fi
# Smoke and dust (V12): a film of one puff of simulated smoke, drawn lit
# from six sides, in two sheets of 8 by 8 pictures the page plays on its
# cards (`app/src/effects.rs`, `smoke.wesl`). Made here by `smoke.py`
# (its head says how: Blender's own gas solver and Cycles; nothing is
# fetched). About a quarter of an hour; the simulation and the pictures
# it draws stay in ../target/smoke/work, to lay the sheets again without
# them (`skip=sim,draw`); `cell=128` lays a sheet of a third the weight,
# which looked the same in the one view it was compared in.
if [ ! -s assets/smoke/smoke_a.png ] || [ ! -s assets/smoke/smoke_b.png ]; then
    mkdir -p assets/smoke ../target/smoke/smoke
    "$BLENDER_RUN" --background -t 4 --factory-startup --python ../tools/smoke.py -- \
        "$PWD/../target/smoke/smoke/smoke" "$PWD/../target/smoke/smoke/work" | grep '^smoke'
    cp ../target/smoke/smoke/smoke_a.png ../target/smoke/smoke/smoke_b.png assets/smoke/
fi
# Plants. Poly Haven's grass and weeds come as small tufts; a clump is a
# few of them laid on a disc (--scatter).
#   https://polyhaven.com/a/shrub_02, shrub_03, shrub_04, by Rico Cilliers, CC0
havenmodel shrub_a shrub_02 Alpha 2500 512 --pick shrub_02_a --keep-ground --alpha shrub_02=textures/shrub_02_alpha_1k.jpg
havenmodel shrub_b shrub_03 Alpha 2500 512 --scatter 4,0.14,6 --alpha shrub_03=textures/shrub_03_alpha_1k.jpg
havenmodel shrub_c shrub_04 Alpha 2500 512 --keep-ground --alpha shrub_04=textures/shrub_04_alpha_1k.jpg
#   https://polyhaven.com/a/fern_02, by Rob Tuytel and Rico Cilliers, CC0
havenmodel fern fern_02 Alpha 1500 512 --pick fern_02_b --keep-ground --alpha fern_02=textures/fern_02_alpha_1k.jpg
#   https://polyhaven.com/a/weed_plant_02 and .../nettle_plant, by Rob Tuytel and Rico Cilliers, CC0
havenmodel weed_a weed_plant_02 Alpha 1500 512 --scatter 5,0.25,1 --alpha weed_plant_02=textures/weed_plant_02_alpha_1k.jpg
havenmodel weed_b nettle_plant Alpha 1500 512 --scatter 6,0.25,2 --alpha nettle_plant=textures/nettle_plant_alpha_1k.jpg
#   https://polyhaven.com/a/grass_medium_01 (by Rob Tuytel and Rico Cilliers),
#   .../grass_medium_02 and .../grass_bermuda_01 (by Rico Cilliers), CC0
havenmodel grass_a grass_medium_01 Alpha 1500 512 --pick grass_medium_01_large,grass_medium_01_mid,grass_medium_01_tall \
    --scatter 10,0.28,3 --alpha grass_medium_01=textures/grass_medium_01_alpha_1k.jpg
havenmodel grass_b grass_medium_02 Alpha 1500 512 --scatter 9,0.28,4 --alpha grass_medium_02=textures/grass_medium_02_alpha_1k.jpg
havenmodel grass_c grass_bermuda_01 Alpha 1500 512 --pick grass_bermuda_01_medium,grass_bermuda_01_seedling,grass_bermuda_01_single \
    --scatter 60,0.32,5 --alpha grass_bermuda_01=textures/grass_bermuda_01_alpha_1k.jpg
# Rocks, CC0: https://polyhaven.com/a/rock_07 and .../rock_09 (by Jenelle van
# Heerden), .../namaqualand_boulder_02 (by Greg Zaal and Rico Cilliers),
# .../stone_01 (by Dario Barresi and Rico Cilliers)
havenmodel rock_a rock_07 - 800 512
havenmodel rock_b rock_09 - 800 512
havenmodel rock_c namaqualand_boulder_02 - 800 512 --keep-ground
havenmodel rock_d stone_01 - 800 512
# Things by the track, all CC0.
#   https://polyhaven.com/a/old_tyre, by MP: laid flat, for walls of stacked tyres
havenmodel tyre old_tyre - 300 512 --rotate 90,0,0
#   https://polyhaven.com/a/concrete_road_barrier_02, by Amal Kumar
havenmodel barrier_concrete concrete_road_barrier_02 - 1500 512
#   https://polyhaven.com/a/modular_electricity_poles, by James Ray Cock: one pole with its cross-arms
havenmodel pole modular_electricity_poles - 1500 512 --pick preset_02_
#   https://polyhaven.com/a/covered_car, by MP: a car under a cover
havenmodel covered_car covered_car - 2500 512
#   https://polyhaven.com/a/utility_box_02, by James Ray Cock
havenmodel utility_box utility_box_02 - 400 512
#   https://polyhaven.com/a/barrel_03, by Serhii Khromov
havenmodel barrel barrel_03 - 400 256
#   https://polyhaven.com/a/plastic_crate_02, by Fabi_G: its holes cut out
havenmodel crate plastic_crate_02 opacity 300 256 --leaves none --alpha plastic_crate_02=textures/plastic_crate_02_opacity_1k.jpg
#   https://polyhaven.com/a/portable_generator, by James Ray Cock: its model number painted out (X1)
havenmodel generator portable_generator - 1500 512 --blank portable_generator:0.376,0.962,0.527,0.996 \
    --blank portable_generator:0.305,0.861,0.342,0.876 --blank portable_generator:0.693,0.535,0.752,0.592
#   https://polyhaven.com/a/korean_fire_extinguisher_01, by UM JOORIN: its paper
#   tag left off and its lettering and label painted out (X1)
havenmodel extinguisher korean_fire_extinguisher_01 - 300 256 --drop-material paper \
    --blank korean_fire_extinguisher_01_body:0.02,0.03,0.32,0.11 \
    --blank korean_fire_extinguisher_01_body:0.19,0.585,0.425,0.675 --blank korean_fire_extinguisher_01_body:0.93,0.09,0.97,0.16
#   https://polyhaven.com/a/flood_lights, by James Ray Cock: one standing pair of the set
havenmodel floodlight flood_lights - 1500 512 --pick flood_lights_standing_double_a_
#   https://polyhaven.com/a/street_lamp_01, by Josh Dean
havenmodel street_lamp street_lamp_01 - 1000 512
# The engine study's tree and person (V12, `?study=1`, `app/src/study.rs`),
# from the asset library beside the repository, where their scripts and
# pictures are (`tree/broadleaf_grown` v2, by `tools/tree.py` from ambientCG's
# LeafSet005 and Bark004, CC0; `person/trackside_mechanic` v1, by
# `tools/person.py` from MakeHuman's system assets, CC0).
# They come with the pack (above); nothing here makes them.
# The main grandstands' crowd (V12, `app/src/crowd.rs`; `?off=crowd3d` for the
# cards): thirty people sitting and six standing, by `tools/stand_cast.py`
# (who they are), `tools/person.py` and `tools/crowd.py --kind cast` (the
# repository's own tools) from MakeHuman's data files, all CC0
# (`tools/makehuman.sh` fetches them, 478 MB, and names each address). The
# file as made is also in the asset library, `person/racing-stand-cast`.
if [ ! -s assets/props/crowd_cast.glb ]; then
    bash ../../../tools/makehuman.sh ../target/download/makehuman
    python3 ../tools/stand_cast.py > ../tools/stand_cast.json
    "$BLENDER_RUN" -b -t 4 --python ../../../tools/person.py -- --assets ../target/download/makehuman \
        --cast ../tools/stand_cast.json --out ../target/download/stand_cast --triangles 12000,3600,900,300 \
        --ceiling 0.93 --mute 0.03 | grep "^person.*bytes"
    "$BLENDER_RUN" -b -t 4 --python ../../../tools/crowd.py -- --people ../target/download/stand_cast \
        --out assets/props/crowd_cast.glb --kind cast --lod lod2,lod3 --cell 256 --lap 0.4 | grep "^crowd"
    rm -f assets/props/crowd_cast.json
fi
# The pit garages of bays 9 to 11 (V12, `app/src/garagekit.rs`; `?off=garagekit`
# for the old ones): the engine's kit of scanned parts as its pictured stretch
# with two crew, made by `tools/garage.py` (its head says how: Poly Haven scans
# made light and ambientCG photographs, all CC0) and kept in the asset library
# as `building/pit_garage` v1. Copied as made, 8.9 MB.
# It comes with the pack (above); nothing here makes it.
# Every picture above in the form a desktop GPU reads as it is (V14,
# `app/src/pictures.rs`): twins under assets/bc, made last, from all of the
# above, with `tools/kit.sh ktx` (a program a person approved; without it
# the page draws from the pictures as they are, and holds 1.4 GB more).
# (From the app folder: `$0` may be relative to wherever the script was started.)
if ../../../tools/kit.sh ktx --version >/dev/null 2>&1; then
    python3 ../tools/compress.py | tail -1
else
    echo "fetch-assets: no ktx in the kit (tools/kit.sh); assets/bc is not made"
fi
echo "fetch-assets: $(find assets -type f -not -path 'assets/bc/*' -not -path 'assets/.pack/*' | wc -l | tr -d ' ') files in app/assets, $(du -sh assets | cut -f1)"
python3 ../tools/pack.py check || echo "fetch-assets: the above come only with the asset pack (games/racing/SETUP.md); the game runs without them, with less"
