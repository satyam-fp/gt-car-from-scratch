#!/bin/bash
# bash games/racing/target/tailcar.sh [page]: the car made again (gtcar.py), set in the page's assets with its
# compressed twins; with `page`, the page built too. Last line TAILCAR-ENDED.
W=<repo>
cd $W || exit 1
O=games/racing/target/gtout
rm -rf $O; mkdir -p $O
tools/blender1.sh --background --python games/racing/tools/gtcar.py -- $O 2>&1 | grep "gtcar \[\|Error\|Traceback\|line [0-9]\|waiting\|holds" | grep -v "picture\|livery" | tail -12
[ -f $O/gtcar.glb ] || { echo "no car written"; exit 1; }
cp $O/gtcar.glb $O/gtcar_shadow.glb $O/livery_*.jpg games/racing/app/assets/gt/
python3 games/racing/tools/compress.py --only gt/ 2>&1 | tail -4
[ "$1" = page ] && sh games/racing/target/build.sh 2>&1 | tail -8
echo TAILCAR-ENDED
