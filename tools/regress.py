"""Number drift check (29 Nov audit). Plays every adopted deck against both tables (Krenko, She-Ra) with fixed seeds and compares kill-by-T8 and
pod win with results/baseline_numbers.json. A move bigger than TOL points means an engine change shifted the decks - look before trusting it.
python3 tools/regress.py           compare (exit 1 on drift)
python3 tools/regress.py --update  accept the current numbers as the new baseline"""
import sys, os, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
DECKS = [('sim_wakanda', 'wakanda_v16'), ('sim_winota', 'winota_v14'), ('sim_landfall', 'aesi_landfall_v10'), ('sim_arcum', 'arcum_v58')]
TABLES = {'krenko': {'SHERA': '0'}, 'shera': {'SHERA': '1'}}
N = 1000; TOL = 3.0
code = r'''
import sys, json, importlib; sys.path.insert(0, '.')
import core
M = importlib.import_module(sys.argv[1]).MOD; D, C = core.load('../decks/' + sys.argv[2])
K, ST = core.run(D, C, M, int(sys.argv[3]), 60606, 'pod'); print(json.dumps([round(core.cum(K, 8), 1), round(K.pw, 1)]))
'''
def run():
    out = {}
    for tname, env in TABLES.items():
        for mod, deck in DECKS:
            e = dict(os.environ, POD='1', PYTHONHASHSEED='0', **env)       # results must not depend on set order (29 Nov audit: She-Ra's set iteration did)
            r = subprocess.run([sys.executable, '-c', code, mod, deck, str(N)], cwd=os.path.join(ROOT, 'engine'), env=e, capture_output=True, text=True)
            out['%s/%s' % (tname, deck)] = json.loads(r.stdout.strip().splitlines()[-1])
    return out
if __name__ == '__main__':
    path = os.path.join(ROOT, 'results', 'baseline_numbers.json')
    now = run()
    if '--update' in sys.argv or not os.path.exists(path):
        json.dump(now, open(path, 'w'), indent=1); print('baseline written'); [print(' ', k, v) for k, v in now.items()]; sys.exit(0)
    base = json.load(open(path)); bad = 0
    for k, v in now.items():
        b = base.get(k); d = [round(x - y, 1) for x, y in zip(v, b)] if b else None
        flag = d and max(abs(x) for x in d) > TOL; bad += bool(flag)
        print('%-34s T8 %5.1f  pod win %5.1f   change %s %s' % (k, v[0], v[1], d, 'DRIFT' if flag else ''))
    sys.exit(1 if bad else 0)
