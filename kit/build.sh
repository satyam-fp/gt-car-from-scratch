#!/bin/sh
# Builds the GT car from nothing and renders check pictures.
#   sh build.sh                 -> out/ (glb + 8 liveries) and out/check/*.jpg
#   SIZE=2048 sh build.sh       -> lighter liveries (5 s, ~1.1 GB)
#   GREY=1 sh build.sh          -> clay shape only, no livery
# Needs Blender 5.x at /Applications/Blender.app (or BLENDER=/path/to/blender).
here=$(cd "$(dirname "$0")" && pwd)
out=${OUT:-$here/out}
mkdir -p "$out/check"
extra=""
[ -n "$SIZE" ] && extra="$extra --size $SIZE"
[ -n "$GREY" ] && extra="$extra --grey"
exec sh "$here/tools/blender1.sh" --python "$here/tools/gtcar.py" -- "$out" \
    --check "$out/check" --sky "$here/target/download/evening_road_01_puresky_4k.hdr" $extra
