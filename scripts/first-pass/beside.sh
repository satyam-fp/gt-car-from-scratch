#!/bin/sh
# beside.sh <pictures dir>: each final picture beside a reference
cd <repo> || exit 1
D=games/racing/target/gtcar/$1
R=games/racing/target/ref
for pair in front34:r07.jpg rear34:r13.jpg side:r16.jpg chase:r02.jpg rearclose:r14.jpg wheel:r24.jpg cabin:r07.jpg top:r02.jpg front34_blue:r07.jpg chase_blue:r02.jpg; do
  v=${pair%%:*}; r=${pair##*:}
  [ -f $D/$v.jpg ] && node tools/beside.mjs $D/beside-$v.jpg $R/$r $D/$v.jpg | tail -1
done
node tools/beside.mjs $D/beside-chase-now.jpg games/racing/target/next/car-now.jpg $D/chase.jpg | tail -1
