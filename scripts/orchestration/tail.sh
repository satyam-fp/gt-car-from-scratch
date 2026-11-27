#!/bin/bash
# bash tail.sh <tag> <port> [<more of the address>]: the tails and rear lamps of the three shapes at the
# distances the game shows them (helper T of the eye's tenth builder): the grid far and near, low behind
# and three-quarter behind the player's car (shape A), white 4 (C) and black 55 (B), braking for Turn 1,
# the player's car alone in sun. Pictures into M/.../eye10/cars/<tag>/, a sheet of the cars' part of each
# into cars/<tag>.jpg. Run through one-browser.sh. Last line of the log TAIL-ENDED.
R=<repo>
cd $R || exit 1
tag=$1; AT=$2; more=$3
O=games/racing/target/eye10/cars/$tag
mkdir -p $O; rm -f $O/log.txt
at() { echo "print:game.ask('look at $*')"; }
RUN=("print:game.ask('pause 0')" wait:0.25 "print:game.ask('pause 1')" wait:0.5)
SIZE=1920x1080 PAGE="http://127.0.0.1:$AT/?auto=1&clean&qualify=0$more" node games/racing/tools/look.mjs $O \
  "until:game.screen==='title'" wait:1.5 key:Enter key:Enter wait:1.5 "until:game.state.phase!=='racing'||game.state.station<30" \
  "print:game.ask('view 0')" wait:1.0 "print:game.ask('pause 1')" wait:0.4 shot:a-grid-far \
  "print:game.ask('view 1')" "${RUN[@]}" shot:b-grid-near \
  "$(at 3.0 4.47 -46.6 2.3 4.27 -42)" "${RUN[@]}" shot:c-low-behind-A \
  "$(at 5.3 4.82 -46.0 2.3 4.22 -42.3)" "${RUN[@]}" shot:d-rear34-A \
  "$(at -1.5 4.47 -38.6 -2.2 4.27 -34)" "${RUN[@]}" shot:e-low-behind-C \
  "$(at -5.2 4.9 -38.5 -2.2 4.3 -33.6)" "${RUN[@]}" shot:f-rear34-C \
  "$(at -1.5 4.47 -54.6 -2.2 4.27 -50)" "${RUN[@]}" shot:g-low-behind-B \
  "$(at -5.2 4.9 -54.5 -2.2 4.3 -49.6)" "${RUN[@]}" shot:h-rear34-B \
  "print:game.ask('look')" "print:game.ask('view 0')" "print:game.ask('pause 0')" \
  "until:game.state.phase==='racing'&&game.state.station>40&&game.state.station<200&&game.state.brake>0.3" wait:0.25 \
  "print:game.ask('pause 1')" wait:0.5 shot:i-t1-braking-far \
  "print:game.ask('view 1')" "${RUN[@]}" shot:j-t1-braking-near \
  2>&1 | grep -v "^saved\|^undefined\|^1$" | cut -c1-300 >> $O/log.txt
SUN=("print:game.ask('put 960 0')" "print:game.ask('pause 0')" wait:0.4 "print:game.ask('pause 1')" wait:0.8)
SIZE=1920x1080 PAGE="http://127.0.0.1:$AT/?auto=1&clean&qualify=0$more" node games/racing/tools/look.mjs $O \
  "until:game.screen==='title'" key:Enter key:Enter wait:1.5 "until:game.state.phase==='racing'" wait:1 \
  "${SUN[@]}" "print:game.ask('view 1')" "${RUN[@]}" shot:k-sun-near \
  "print:game.ask('view 0')" "${RUN[@]}" shot:l-sun-far \
  2>&1 | grep -v "^saved\|^undefined\|^1$" | cut -c1-300 >> $O/log.txt
inputs=""; f=""; n=0
for p in a-grid-far b-grid-near c-low-behind-A d-rear34-A e-low-behind-C f-rear34-C g-low-behind-B h-rear34-B i-t1-braking-far j-t1-braking-near k-sun-near l-sun-far; do
  inputs="$inputs -i $O/$p.jpg"
  case $p in a-*|b-*|i-*|j-*|k-*|l-*) c="crop=1120:630:400:330";; *) c="crop=1280:720:320:230";; esac
  f="$f[$n]$c,scale=640:360[v$n];"; n=$((n + 1))
done
s=""; for k in $(seq 0 $((n - 1))); do s="$s[v$k]"; done
ffmpeg -loglevel error -y $inputs -filter_complex "$f${s}concat=n=$n:v=1:a=0,tile=4x3" -frames:v 1 games/racing/target/eye10/cars/$tag.jpg
echo TAIL-ENDED >> $O/log.txt
