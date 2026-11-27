#!/bin/bash
# bash cars.sh <tag> <port> [<more of the address>] [<which: all|grid|sun>]
# Pictures of the cars at the distances the game shows them (V12), into
# target/eye10/cars/<tag>/, and a sheet target/eye10/cars/<tag>.jpg.
# The grid: the player's car (red 7) stands fifth at world x 2.3, z -42,
# the road 3.7 m up there, in the grandstand's shadow; the cars face +z.
# A held camera moves only while the game runs: set, run a moment, pause, take.
# `put 960 0` sets the player's car alone where the sun is behind the camera.
# Last line "CARS-ENDED".
R=<repo>
cd $R || exit 1
tag=$1; AT=$2; more=$3; which=${4:-all}
O=games/racing/target/eye10/cars/$tag
mkdir -p $O
rm -f $O/log.txt
X=2.3; G=3.72; Z=-42
c() { # name, eye dx dy dz, target dx dy dz (from the car's middle on the ground)
  python3 -c "
import sys
n,ex,ey,ez,tx,ty,tz=sys.argv[1:8]
X,G,Z=$X,$G,$Z
f=lambda v:('%.2f'%v)
print(\"print:game.ask('look at \"+' '.join([f(X+float(ex)),f(G+float(ey)),f(Z+float(ez)),f(X+float(tx)),f(G+float(ty)),f(Z+float(tz))])+\"')\")" "$@"
}
RUN=("print:game.ask('pause 0')" wait:0.25 "print:game.ask('pause 1')" wait:0.5)
GRID=("until:game.screen==='title'" wait:1.5 shot:0-title key:Enter key:Enter wait:1.5 "until:game.state.phase!=='racing'||game.state.station<30")
WH="print:'where '+JSON.stringify(game.state.where)+' facing '+game.state.facing+' station '+game.state.station"
if [ "$which" != sun ]; then
SIZE=1920x1080 PAGE="http://127.0.0.1:$AT/?auto=1&clean&qualify=0$more" node games/racing/tools/look.mjs $O \
  "${GRID[@]}" "$WH" \
  "print:game.ask('view 0')" wait:1.0 "print:game.ask('pause 1')" wait:0.4 shot:1-grid-far \
  "print:game.ask('view 1')" "${RUN[@]}" shot:1-grid-near \
  "print:game.ask('view 3')" "${RUN[@]}" shot:1-grid-bumper \
  "$(c x 0.7 0.75 -4.6 0 0.55 0)" "${RUN[@]}" shot:2-held-low-behind \
  "$(c x 4.8 0.85 0.2 0 0.55 0)" "${RUN[@]}" shot:2-held-side \
  "$(c x 3.2 1.25 4.2 0 0.5 0.3)" "${RUN[@]}" shot:2-held-front34 \
  "$(c x 3.0 1.1 -4.0 0 0.5 -0.3)" "${RUN[@]}" shot:2-held-rear34 \
  "$(c x 2.6 0.55 1.9 0.9 0.33 1.35)" "${RUN[@]}" shot:2-held-wheel \
  "$(c x 2.9 1.15 0.9 0 0.95 0.1)" "${RUN[@]}" shot:2-held-cabin \
  "$(c x 0.2 1.3 -6.5 -4.5 0.5 8.0)" "${RUN[@]}" shot:2-held-neighbours \
  "print:game.ask('look')" "print:game.ask('view 0')" "print:game.ask('pause 0')" \
  "until:game.state.phase==='racing'&&game.state.station>40&&game.state.station<200&&game.state.brake>0.3" wait:0.25 \
  "print:game.ask('pause 1')" wait:0.5 shot:3-t1-braking-far \
  "print:game.ask('view 1')" "${RUN[@]}" shot:3-t1-braking-near \
  2>&1 | grep -v "^saved\|^undefined\|^1$" | cut -c1-400 >> $O/log.txt
fi
if [ "$which" != grid ]; then
SUN=("print:game.ask('put 960 0')" "print:game.ask('pause 0')" wait:0.4 "print:game.ask('pause 1')" wait:0.8)
SIZE=1920x1080 PAGE="http://127.0.0.1:$AT/?auto=1&clean&qualify=0$more" node games/racing/tools/look.mjs $O \
  "until:game.screen==='title'" key:Enter key:Enter wait:1.5 "until:game.state.phase==='racing'" wait:1 \
  "${SUN[@]}" "$WH" "print:game.ask('view 1')" "${RUN[@]}" shot:4-sun-near \
  "print:game.ask('view 0')" "${RUN[@]}" shot:4-sun-far \
  2>&1 | grep -v "^saved\|^undefined\|^1$" | cut -c1-400 >> $O/log.txt
fi
set -- $O/*.jpg
inputs=""; n=0
for f in "$@"; do inputs="$inputs -i $f"; n=$((n + 1)); done
cols=4; rows=$(( (n + cols - 1) / cols ))
ffmpeg -loglevel error -y $inputs -filter_complex "concat=n=$n:v=1:a=0,scale=640:360,tile=${cols}x${rows}" -frames:v 1 games/racing/target/eye10/cars/$tag.jpg
echo CARS-ENDED >> $O/log.txt
