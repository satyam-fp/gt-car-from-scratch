#!/bin/bash
# bash cabin-sheet.sh <tag of the build before's close views> <tag of the new>: helper C's sheet for a judge,
# target/eye10/cars/cabin-judge.jpg: each row the build before, the new build, a reference of the same thing.
R=<repo>/games/racing/target
C=$R/eye10/cars; B=$C/$1; N=$C/$2
f="scale=640:360:force_original_aspect_ratio=increase,crop=640:360"
ffmpeg -loglevel error -y \
  -i $B/5-lamp.jpg -i $N/5-lamp.jpg -i $R/ref/r07.jpg \
  -i $B/5-screen.jpg -i $N/5-screen.jpg -i $R/ref/r18.jpg \
  -i $B/5-net.jpg -i $N/5-net.jpg -i $R/ref/car/c02.jpg \
  -i $B/2-held-wheel.jpg -i $N/2-held-wheel.jpg -i $R/ref/car/c03.jpg \
  -filter_complex "[0]crop=640:360:680:410[a0];[1]crop=640:360:680:410[a1];[2]crop=960:540:100:250,$f[a2];
   [3]crop=960:540:480:310,$f[b0];[4]crop=960:540:480:310,$f[b1];[5]crop=560:315:440:170,$f[b2];
   [6]crop=640:360:600:480[c0];[7]crop=640:360:600:480[c1];[8]crop=800:450:500:380,$f[c2];
   [9]crop=960:540:560:400,$f[d0];[10]crop=960:540:560:400,$f[d1];[11]crop=800:450:560:400,$f[d2];
   [a0][a1][a2]hstack=3[ra];[b0][b1][b2]hstack=3[rb];[c0][c1][c2]hstack=3[rc];[d0][d1][d2]hstack=3[rd];[ra][rb][rc][rd]vstack=4" \
  -frames:v 1 $C/cabin-judge.jpg && echo wrote $C/cabin-judge.jpg
