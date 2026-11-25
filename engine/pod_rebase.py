import sys, math, core, sim_wakanda
N = 2000; base = None
def rows(d, C): R, st = sim_wakanda.run(d, C, N, 31, 'mix'); return [100.0 * (g[0] <= 8) + 50.0 * g[1] for g in R.games], R, st
for v in ['wakanda_v9', 'wakanda_v10c', 'wakanda_v11', 'wakanda_v12', 'wakanda_v12_pkg']:
    D, C = core.load('../decks/' + v); x, R, st = rows(D, C); t = [g[0] for g in R.games]
    s = ''
    if base:
        d = [b - a for a, b in zip(base, x)]; m = sum(d) / N; h = 1.96 * math.sqrt(sum((q - m) ** 2 for q in d) / (N - 1) / N); s = 'vs v9 %+.1f [%+.1f,%+.1f]' % (m, m - h, m + h)
    else: base = x
    print('%-16s T8 %5.1f  pod %5.1f  T\'Challa removed %.1f/game  edicts %.1f  %s' % (v, 100 * sum(q <= 8 for q in t) / N, R.pw, st.get('cmd_removed', 0), st.get('pod_edict', 0), s), flush=True)
