import core, sim_vivi as V, sys
for d in sys.argv[1:]:
    D, C = core.load(d)
    K, ST = core.run(D, C, V.MOD, 6000, 9191, 'pod'); G, _ = core.run(D, C, V.MOD, 4000, 9192, 'gold')
    print(f"{d}: pod T8 {core.cum(K,8)} T10 {core.cum(K,10)} T12 {core.cum(K,12)} podwin {core.podwin(K)} gold T8 {core.cum(G,8)} | transmute {ST.get('transmute',0):.2f} tutored {ST.get('tutored',0):.2f} flux {ST.get('flux',0):.2f} pings {ST.get('vivi_pings',0):.1f}", flush=True)
