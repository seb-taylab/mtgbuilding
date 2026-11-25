import sys, os, importlib, subprocess, json
if os.environ.get('_C'):
    import core
    deck, m = sys.argv[1:3]; mod = importlib.import_module(m); D, C = core.load('../decks/' + deck)
    R, st = mod.run(D, C, int(sys.argv[3]), 7, 'mix'); t = [g[0] for g in R.games]; n = len(t)
    print(json.dumps({'T8': round(100*sum(x <= 8 for x in t)/n, 1), 'pw': R.pw, 'fail': st.get('policy_fail', 0), 'early_elim': st.get('early_elim', 0), 'held': round(100*sum(1 for x in t if x < 99)/n,1)})); raise SystemExit
N = sys.argv[1] if len(sys.argv) > 1 else '1000'
for deck, m in [('wakanda_v9','sim_wakanda'),('winota_v9','sim_winota'),('vivi_v9','sim_vivi'),('aesi_landfall_v9','sim_landfall')]:
    r = {pol: json.loads(subprocess.run([sys.executable, __file__, deck, m, N], env=dict(os.environ, _C='1', POLICY=pol), capture_output=True, text=True).stdout.strip().split('\n')[-1]) for pol in '01'}
    print(f"{deck:18s} legacy T8 {r['0']['T8']:5.1f} pw {r['0']['pw']:5.1f} | policy T8 {r['1']['T8']:5.1f} pw {r['1']['pw']:5.1f} | early eliminations {r['1']['early_elim']} policy fails {r['1']['fail']}", flush=True)
