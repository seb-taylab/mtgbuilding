import core, importlib, sys
for deck, mod in [('vivi_v4', 'sim_vivi'), ('winota_v5', 'sim_winota'), ('aesi_landfall_v5', 'sim_landfall')]:
    M = importlib.import_module(mod); D, C = core.load(deck)
    for mode in ('basic', 'smart'):
        core.KEEP_MODE = mode
        K, _ = core.run(D, C, M.MOD, 4000, 3131, 'pod')
        print(f"{deck:18s} {mode:6s} T8 {core.cum(K,8):5.1f} T12 {core.cum(K,12):5.1f} pod {core.podwin(K):5.1f}", flush=True)
core.KEEP_MODE = 'basic'
