#!/bin/bash
# Paired Forge pilot test (27 Nov): same seeds/seats, our seat piloted by Forge's Default vs Reckless AI, pod's turn-6 rule on.
cd "$(dirname "$0")/.."
for P in Default Reckless; do
  RULE=1 OURAI=$P SEEDBASE=pilot1 KEEPLOG=1 timeout 3000 python3 tools/forge_bench.py run winota_v13 wakanda_v16 --games 12 --opp pod --clock 600
done
echo EXIT $?
