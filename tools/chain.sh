#!/bin/sh
# Play a test disc from power-on to the first battle: story1 -> story2 -> battle1 plans, each from the previous
# run's save state (states made on that disc). Usage: sh tools/chain.sh test_X/CWZ_X.cue captures/X
cue=$1; out=$2
export YM_REDUX_ARGS="-interpreter"
P="python -X utf8 -I tools/redux.py"
$P tools/redux/plans/story1.lua $out/story1 --disc $cue --bios us > /dev/null &&
$P tools/redux/plans/story2.lua $out/story2 --disc $cue --bios us --state $out/story1/story1_end.sstate > /dev/null &&
$P tools/redux/plans/battle1.lua $out/battle1 --disc $cue --bios us --state $out/story2/story2_end.sstate > /dev/null
echo chain done $?
