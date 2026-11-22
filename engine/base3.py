import sys, importlib, core
for deck, mod in [a.split(':') for a in sys.argv[1:]]:
    M = importlib.import_module(mod); D, C = core.load(deck)
    K, ST = core.run(D, C, M.MOD, 3000, 77, 'pod')
    print(f"{deck:18s} T8 {core.cum(K,8):5.1f} T10 {core.cum(K,10):5.1f} T12 {core.cum(K,12):5.1f} pod {core.podwin(K):5.1f} prot {ST.get('protected',0):.2f} wiped {ST.get('wiped',0):.2f} sacresp {ST.get('sac_in_response',0):.2f}", flush=True)
