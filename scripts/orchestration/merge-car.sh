#!/bin/sh
# The car helper's branch merged, its model and liveries cloned in, the page built.
set -e
B=<repo>
C=<repo>
git -C $B merge --no-edit eye-car 2>&1 | tail -8
cp -c $C/games/racing/app/assets/gt/* $B/games/racing/app/assets/gt/
ls -la $B/games/racing/app/assets/gt | cut -c24- | head -14
du -sh $C/games/racing/app/target 2>/dev/null || echo "its build folder is gone"
sh $B/games/racing/target/build.sh 2>&1 | tail -2
git -C $B log --oneline -2 | cut -c1-120
git -C $B diff HEAD~1 --stat -- games/racing/app/src | tail -4
