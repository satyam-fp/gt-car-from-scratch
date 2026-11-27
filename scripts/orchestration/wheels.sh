#!/bin/sh
# Wheels as the trackside camera at Turn 1 sees them when the field comes by on lap 1 (a film of a second and stills).
#   sh wheels.sh <tag> [<extra query>]
ROOT=<repo>
OUT=$ROOT/games/racing/target/eye5/wheels/$1
mkdir -p "$OUT"
cd "$ROOT" || exit 1
ask() { echo "print:game.ask('$1'.replaceAll('_',String.fromCharCode(32)))"; }
SIZE=1920x1080 BROWSER_NEEDS_GB=6 node tools/look.mjs "http://127.0.0.1:7895/?auto=1&clean$2" "$OUT" \
  "until:game.screen==='title'" key:Enter key:Enter "until:game.state&&game.state.phase==='racing'" \
  $(ask look_beside) "until:game.state.station>=52" shot:a wait:0.5 shot:b wait:0.5 \
  "print:'s '+game.state.station+' v '+game.state.speed" shot:c wait:0.5 shot:d wait:0.5 shot:e wait:0.5 shot:f \
  > "$OUT.txt" 2>&1
echo done >> "$OUT.txt"
