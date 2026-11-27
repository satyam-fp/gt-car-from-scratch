#!/bin/sh
# Blender without a window, one at a time on this machine:
#
#   tools/blender1.sh --python tools/tree.py -- --kind oak --out target/tree
#   tools/blender1.sh scene.blend --python look.py -- <the script's arguments>
#
# Everything given is passed to Blender after `-b -t 4` (no window, four
# threads; THREADS=8 changes that). A study that grows eight trees and a
# builder that makes a car each started their own Blender, and each
# takes one to several GB and every core it is given. This waits its
# turn behind any other Blender started through it (a lock folder with
# the holder's process number; a lock whose holder is gone is taken
# over; BLENDER_MOST=2 allows two), for at most thirty minutes, and
# then says who holds the lock. It does not wait for a Blender it did
# not start: a person may have one open all day.
#
# ADDONS=1 runs it with the add-ons fetched for the engine (Modular
# Tree 5.6.0, MPFB 2.0.18; `tools/kit.sh where` says where) and with a
# user folder of its own beside them, so the person's own Blender
# preferences and add-ons are neither seen nor changed. Both are
# enabled there already: `bpy.ops.mpfb.*`, `bl_ext.user_default.mpfb`,
# `bl_ext.user_default.modular_tree`. Without ADDONS=1 a script sees
# the person's preferences: never install or enable an add-on there.
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
if [ ! -x "$BLENDER" ]; then
    echo "blender1: no Blender at $BLENDER (set BLENDER to the program's path)" >&2
    exit 69
fi
if [ -n "$ADDONS" ]; then
    here=$(cd "$(dirname "$0")/.." && pwd)
    kit=${TACHYON_TOOLS:-$(dirname "$(dirname "$(git -C "$here" rev-parse --path-format=absolute --git-common-dir)")")/tachyon-tools}
    [ -d "$kit/blender-user" ] || { echo "blender1: no add-ons at $kit/blender-user (see $kit/README.md)" >&2; exit 69; }
    export BLENDER_USER_RESOURCES="$kit/blender-user"
fi
# A timing holds the machine (tools/frames.mjs and the like): wait for it, twenty minutes at most.
tw=0
while [ "$tw" -lt 1200 ]; do
    th=$(cat /tmp/tachyon-gpu/exclusive/pid 2>/dev/null)
    [ -n "$th" ] && kill -0 "$th" 2>/dev/null || break
    [ "$tw" -eq 0 ] && echo "$(basename "$0"): process $th holds the GPU ($(cat /tmp/tachyon-gpu/exclusive/what 2>/dev/null || echo timing frames)); waiting" >&2
    sleep 5; tw=$((tw + 5))
done
MOST=${BLENDER_MOST:-1}
waited=0
LOCK=
while [ -z "$LOCK" ]; do
    n=1
    while [ "$n" -le "$MOST" ]; do
        try=/tmp/tachyon-blender1.lock.$n
        holder=$(cat "$try/pid" 2>/dev/null)
        if [ -d "$try" ] && [ -n "$holder" ] && ! kill -0 "$holder" 2>/dev/null; then rm -rf "$try"; fi
        if mkdir "$try" 2>/dev/null; then LOCK=$try; break; fi
        n=$((n + 1))
    done
    [ -n "$LOCK" ] && break
    if [ "$waited" -ge 1800 ]; then
        echo "blender1: waited thirty minutes for one of $MOST places (held by $(cat /tmp/tachyon-blender1.lock.*/pid 2>/dev/null | tr '\n' ' ')); not running" >&2
        exit 75
    fi
    [ "$waited" -eq 0 ] && echo "blender1: $MOST Blender running; waiting for a place" >&2
    sleep 5
    waited=$((waited + 5))
done
echo $$ > "$LOCK/pid"
trap 'rm -rf "$LOCK"' EXIT INT TERM
# Short of memory (the system's pressure level 4, critical): wait, up to twenty minutes.
tight=0
while [ "$(sysctl -n kern.memorystatus_vm_pressure_level 2>/dev/null || echo 1)" -ge 4 ] && [ "$tight" -lt 1200 ]; do
    [ "$tight" -eq 0 ] && echo "blender1: the machine is short of memory; waiting" >&2
    sleep 10
    tight=$((tight + 10))
done
nice -n "${NICE:-10}" "$BLENDER" -b -t "${THREADS:-4}" "$@"
