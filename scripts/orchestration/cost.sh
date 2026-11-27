#!/bin/bash
# bash cost.sh <tag> <port> [<port of the build before>]: V17's tool into target/eye10/cost-<tag>.txt,
# with the machine's load, memory level and who else is at work beside it. ROUNDS and BARS pass through.
R=<repo>
cd $R || exit 1
O=games/racing/target/eye10/cost-$1.txt
rm -f $O $O.done
{
  date; uptime; echo "memory level $(sysctl -n kern.memorystatus_level)"; top -l 1 -n 0 | grep "CPU usage"
  echo "at work: $(pgrep -lx check cargo rustc Blender | tr '\n' ' ')"
  if [ -n "$3" ]; then node games/racing/tools/carcost.mjs http://127.0.0.1:$2/ http://127.0.0.1:$3/; else node games/racing/tools/carcost.mjs http://127.0.0.1:$2/; fi
  date; uptime; echo "memory level $(sysctl -n kern.memorystatus_level)"
  echo "at work: $(pgrep -lx check cargo rustc Blender | tr '\n' ' ')"
} > $O 2>&1
echo done > $O.done
