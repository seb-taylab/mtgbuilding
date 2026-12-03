"""Speed + exactness benchmark: fixed seed, fixed hash seed; prints the numbers (must not change with a speed-up) and the time.
python3 tools/bench.py [games]"""
import sys, os, time, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(HERE, '..', 'engine')
N = sys.argv[1] if len(sys.argv) > 1 else '300'
code = "import sys;sys.path.insert(0,'.');import core,importlib;M=importlib.import_module(sys.argv[1]);D,C=core.load('../decks/'+sys.argv[2]);K,_=core.run(D,C,M.MOD,int(sys.argv[3]),60606,'pod');print(core.cum(K,8),K.pw)"
tot = 0
for mod, deck in [('sim_wakanda', 'wakanda_v16'), ('sim_winota', 'winota_v14'), ('sim_landfall', 'aesi_landfall_v12'), ('sim_arcum', 'arcum_v58')]:
    for t in ('0', '1'):
        t0 = time.time(); r = subprocess.run([sys.executable, '-c', code, mod, deck, N], cwd=ENG, env=dict(os.environ, POD='1', SHERA=t, PYTHONHASHSEED='0'), capture_output=True, text=True)
        dt = time.time() - t0; tot += dt; print('%-20s shera=%s  %-28s %5.1fs' % (deck, t, r.stdout.strip() or r.stderr[-200:], dt))
print('total %.1fs' % tot)
