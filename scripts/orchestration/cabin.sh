#!/bin/bash
# bash cabin.sh <tag> <port>: helper C's own close views on the grid (front lamp, windscreen,
# the cabin through the net, the driver's eye), into target/eye10/cars/<tag>/5-*.jpg. Like cars.sh.
R=<repo>
cd $R || exit 1
tag=$1; AT=$2
O=games/racing/target/eye10/cars/$tag
mkdir -p $O
X=2.3; G=3.72; Z=-42
c() {
  python3 -c "
import sys
ex,ey,ez,tx,ty,tz=sys.argv[1:7]
X,G,Z=$X,$G,$Z
f=lambda v:('%.2f'%v)
print(\"print:game.ask('look at \"+' '.join([f(X+float(ex)),f(G+float(ey)),f(Z+float(ez)),f(X+float(tx)),f(G+float(ty)),f(Z+float(tz))])+\"')\")" "$@"
}
RUN=("print:game.ask('pause 0')" wait:0.25 "print:game.ask('pause 1')" wait:0.5)
SIZE=1920x1080 PAGE="http://127.0.0.1:$AT/?auto=1&clean&qualify=0" node games/racing/tools/look.mjs $O \
  "until:game.screen==='title'" wait:1.5 key:Enter key:Enter wait:1.5 "until:game.state.phase!=='racing'||game.state.station<30" \
  "print:game.ask('view 1')" wait:1.0 "print:game.ask('pause 1')" wait:0.4 \
  "$(c 1.9 0.95 3.9 0.75 0.62 2.05)" "${RUN[@]}" shot:5-lamp \
  "$(c 1.1 1.45 3.3 0 1.0 0.9)" "${RUN[@]}" shot:5-screen \
  "$(c 2.3 1.15 0.25 0 1.0 0.05)" "${RUN[@]}" shot:5-net \
  "$(c -2.3 1.15 0.6 0 1.0 0.3)" "${RUN[@]}" shot:5-right \
  "$(c 0.5 1.9 -3.2 0 1.0 0)" "${RUN[@]}" shot:5-roof \
  "print:game.ask('look')" "print:game.ask('view 2')" "${RUN[@]}" shot:5-eye \
  2>&1 | grep -v "^saved\|^undefined\|^1$" | cut -c1-300 > $O/log5.txt
ffmpeg -loglevel error -y -i $O/5-lamp.jpg -i $O/5-screen.jpg -i $O/5-net.jpg -i $O/5-right.jpg -i $O/5-roof.jpg -i $O/5-eye.jpg \
  -filter_complex "concat=n=6:v=1:a=0,scale=960:540,tile=3x2" -frames:v 1 games/racing/target/eye10/cars/$tag-close.jpg
echo CABIN-ENDED >> $O/log5.txt
