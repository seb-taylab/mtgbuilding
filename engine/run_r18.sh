#!/bin/bash
# Round 18 searches, one at a time. Safe to re-run after a time-out: finished decks are skipped, a cut-short one resumes.
cd "$(dirname "$0")"
for job in "vivi_v8 sim_vivi pool_vivi_v7 Island|Mountain" "winota_v7 sim_winota pool_winota_v7 Plains|Mountain" "wakanda_v7 sim_wakanda pool_wakanda_v6 Plains|Forest"; do
  set -- $job; out=../results/r18_$1.json
  [ -f "$out" ] && { echo "done already: $1"; continue; }
  echo "=== $1 $(date +%H:%M)"
  KEEPCTL=0 NA=150 python3 tune_keep.py $1 $2 "file:../results/$3.txt|$4" $out 2000 >> ../results/r18_$1.log 2>&1
  tail -3 ../results/r18_$1.log | cut -c1-200
done
