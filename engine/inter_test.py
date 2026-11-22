import core, importlib, sys
core.KEEP_MODE='smart'
N=int(sys.argv[1]) if len(sys.argv)>1 else 1500
for deck, mod in [('winota_v5','sim_winota'),('vivi_v4','sim_vivi'),('aesi_landfall_v5','sim_landfall')]:
    M=importlib.import_module(mod); D,C=core.load(deck)
    for iv in (0.0,0.4):
        core.IVAL=iv; K,ST=core.run(D,C,M.MOD,N,4242,'pod')
        print(f"{deck:18s} IVAL {iv} T8 {core.cum(K,8):5.1f} pod {core.podwin(K):5.1f} old-pod {core.podwin(K,shift=0) if False else ''} answers {ST.get('answers',0):.2f}",flush=True)
