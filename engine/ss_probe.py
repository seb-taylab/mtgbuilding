import os, sys, json, subprocess, math
if os.environ.get('_C'):
    import core, sim_wakanda
    core.REPEAT = float(sys.argv[1]); D, C = core.load('../decks/wakanda_v10c_pkg'); R, st = sim_wakanda.run(D, C, 1500, 23, 'mix')
    print(json.dumps([100.0 * (g[0] <= 8) + 50.0 * g[1] for g in R.games] + [R.pw])); sys.exit()
def go(t, r): return json.loads(subprocess.run([sys.executable, __file__, str(r)], env=dict(os.environ, _C='1', SSTARGET=t, DIAG='1'), capture_output=True, text=True).stdout.strip().split('\n')[-1])
for r in (0.0, 0.5):
    a = go('carrier', r); b = go('other', r); pa, pb = a.pop(), b.pop()
    d = [y - x for x, y in zip(a, b)]; m = sum(d) / len(d); h = 1.96 * math.sqrt(sum((v - m) ** 2 for v in d) / (len(d) - 1) / len(d))
    print(f"removal {int(r*100)}%: Super State on T'Challa pod {pa:.1f} | on a second body pod {pb:.1f} | gain {m:+.2f} [{m-h:+.2f},{m+h:+.2f}]", flush=True)
