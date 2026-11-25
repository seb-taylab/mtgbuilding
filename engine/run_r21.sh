#!/bin/bash
# Round 21 searches (empty-slot guard, up to 3 rounds to convergence). Usage: run_r21.sh A|B. Re-run after a time-out: finished decks skip, a cut-short one resumes.
cd "$(dirname "$0")"
case $1 in
  A) JOBS=("wakanda_v8 sim_wakanda pool_wakanda_v6 Plains|Forest" "vivi_v9 sim_vivi pool_vivi_v7 Island|Mountain");;
  B) [ -n "$SKIPCHECK" ] || for x in "aesi_landfall_v9 sim_landfall" "winota_v8 sim_winota"; do set -- $x; python3 deckcheck.py ../decks/$1 $2 600 > ../results/check_$1.log 2>&1; done; JOBS=("winota_v8 sim_winota pool_winota_v7 Plains|Mountain" "aesi_landfall_v9 sim_landfall pool_aesi_landfall_v8 Island|Forest");;
esac
for job in "${JOBS[@]}"; do
  set -- $job; out=../results/r21_$1.json
  [ -f "$out" ] && { echo "done already: $1"; continue; }
  echo "=== $1 $(date +%H:%M)"
  KEEPCTL=0 NA=150 ROUNDS=3 python3 tune_keep.py $1 $2 "file:../results/$3.txt|$4" $out 2000 >> ../results/r21_$1.log 2>&1
  grep -E "ACCEPT|BLANK|converged|WHOLE" ../results/r21_$1.log | cut -c1-200
done
