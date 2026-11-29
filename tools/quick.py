import sys, os, time, importlib
sys.path.insert(0, os.getcwd())
import core
mod, deck, N = sys.argv[1], sys.argv[2], int(sys.argv[3])
M = importlib.import_module(mod).MOD
D, C = core.load('../decks/' + deck); t = time.time()
K, ST = core.run(D, C, M, N, 60606, 'pod')
print('%-22s T8 %5.1f  podwin %5.1f  cmd_removed %.2f  killed_by_pod %.2f  (%ds)' % (deck, core.cum(K, 8), K.pw, ST.get('cmd_removed', 0), ST.get('killed_by_pod', 0), time.time() - t))
