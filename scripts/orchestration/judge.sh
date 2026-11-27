#!/bin/bash
# bash judge.sh <tag>: a sheet for a judge of the tail and the rear lamps: the references (r02, c03, c04 for the
# tail's form; r10, r11, c01 for the lamps), under them the build before, under those the tag's pictures (tail.sh).
E=<repo>/games/racing/target
C=$E/eye10/cars; R=$E/ref; t=$1
fit="scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2"
near="crop=1120:630:400:330,scale=640:360"; held="crop=1280:720:320:230,scale=640:360"; heldb="crop=1280:720:320:250,scale=640:360"
ffmpeg -loglevel error -y -i $R/r02.jpg -i $R/car/c03.jpg -i $R/car/c04.jpg -i $R/r10.jpg -i $R/r11.jpg -i $R/car/c01.jpg \
  -i $C/before/1-grid-near.jpg -i $C/before/4-sun-near.jpg -i $C/before/2-held-low-behind.jpg -i $C/before/3-t1-braking-near.jpg -i $C/body3/f-low-behind-6th.jpg -i $C/body3/d-low-behind-4th.jpg \
  -i $C/$t/b-grid-near.jpg -i $C/$t/k-sun-near.jpg -i $C/$t/c-low-behind-A.jpg -i $C/$t/j-t1-braking-near.jpg -i $C/$t/g-low-behind-B.jpg -i $C/$t/e-low-behind-C.jpg \
  -filter_complex "[0]$fit[a0];[1]$fit[a1];[2]$fit[a2];[3]$fit[a3];[4]$fit[a4];[5]$fit[a5];[6]$near[b0];[7]$near[b1];[8]$heldb[b2];[9]$near[b3];[10]$held[b4];[11]$held[b5];[12]$near[c0];[13]$near[c1];[14]$held[c2];[15]$near[c3];[16]$held[c4];[17]$held[c5];[a0][a1][a2][a3][a4][a5][b0][b1][b2][b3][b4][b5][c0][c1][c2][c3][c4][c5]xstack=inputs=18:layout=0_0|640_0|1280_0|1920_0|2560_0|3200_0|0_360|640_360|1280_360|1920_360|2560_360|3200_360|0_720|640_720|1280_720|1920_720|2560_720|3200_720" \
  $C/tail-judge.jpg && echo $C/tail-judge.jpg
