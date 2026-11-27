"""Compare real logged games (games/game_log.csv) with the sim's pod model.
Log one row per game: my_deck (deck folder name), won (1/0), end_turn (turn the game ended, your turn count),
winner_deck, my_cmd_removed_turn (blank if never), wiped_turns (e.g. "5;8", blank if none), my_lethal_stopped (1 if an
opponent stopped your lethal swing). Run: python3 tools/calibrate.py
Output: per deck real vs sim win rate, and the pod's real disruption rates vs the sim profile, with suggested profile values."""
import csv, os, sys, collections, importlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'engine')); import core
SIM = {'winota_v5': 'sim_winota', 'aesi_landfall_v5': 'sim_landfall', 'korvold_v3': 'sim_korvold', 'vivi_v1': 'sim_vivi'}
rows = [r for r in csv.DictReader(open(os.path.join(ROOT, 'games', 'game_log.csv'))) if not r['my_deck'].startswith('EXAMPLE')]
if not rows: print('No real games logged yet. Add rows to games/game_log.csv (one per game).'); sys.exit()
by = collections.defaultdict(list)
for r in rows: by[r['my_deck'].strip()].append(r)
print(f'{len(rows)} games logged\n')
print(f"{'deck':20s} {'games':>5s} {'real win%':>9s} {'sim pod win%':>12s} {'real avg win turn':>17s}")
for d, rs in sorted(by.items()):
    w = [r for r in rs if r['won'].strip() == '1']
    avg = sum(int(r['end_turn']) for r in w) / len(w) if w else float('nan')
    sim = ''
    if d in SIM:
        D, C = core.load(d); M = importlib.import_module(SIM[d]); K, _ = core.run(D, C, M.MOD, 2000, 5, 'pod'); sim = f'{core.podwin(K):.1f}'
    print(f"{d:20s} {len(rs):5d} {100*len(w)/len(rs):9.1f} {sim:>12s} {avg:17.1f}")
n = len(rows)
cmd = sum(1 for r in rows if r['my_cmd_removed_turn'].strip()) / n
wipe = sum(1 for r in rows if r['wiped_turns'].strip()) / n
stop = sum(1 for r in rows if r['my_lethal_stopped'].strip() == '1') / n
P = core.PROF['pod']
print(f"\npod disruption   real   sim profile")
print(f"commander removed {cmd:5.2f}  {P['cmd']:.2f}")
print(f"board wiped       {wipe:5.2f}  {P['wipe']:.2f}")
print(f"lethal stopped    {stop:5.2f}  {P['stop']:.2f}")
if n >= 10: print('\nWith 10+ games, set core.PROF["pod"] to the real values above and re-run the tuners.')
else: print(f'\nOnly {n} games: log at least 10 before changing the sim profile (small samples swing a lot).')
