cd "$(dirname "$0")/../engine"; R=../results
python3 tune2.py korvold_v3 sim_korvold korvold-fae-cursed-king $R/r3_korvold.json 1200,1200,2500,6000 Swamp > $R/r3_korvold.log 2>&1 &
python3 tune2.py winota_v5 sim_winota winota-joiner-of-forces $R/r3_winota.json 1200,1200,2500,6000 Plains > $R/r3_winota.log 2>&1
python3 tune2.py aesi_landfall_v5 sim_landfall aesi-tyrant-of-gyre-strait $R/r3_landfall.json 1200,1200,2500,6000 Island > $R/r3_landfall.log 2>&1
wait
