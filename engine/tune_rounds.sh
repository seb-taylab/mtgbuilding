#!/bin/bash
# usage: tune_rounds.sh deck module slug basic tag Ns
cd "$(dirname "$0")"; R=../results
python3 tune2.py $1 $2 $3 $R/r1_$5.json $6 $4 > $R/r1_$5.log 2>&1
python3 tune2.py $R/r1_$5.json $2 $3 $R/r2_$5.json $6 $4 > $R/r2_$5.log 2>&1
