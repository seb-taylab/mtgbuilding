"""Wakanda pilot rule when T'Challa is off the table, in normal games and under repeated removal (REPEAT = chance per opponent round). DIAGNOSTIC."""
import os, sys, subprocess, json, math
if os.environ.get('_C'):
    import core, sim_wakanda
    D, C = core.load('../decks/wakanda_v9'); R, st = sim_wakanda.run(D, C, int(sys.argv[1]), 17, 'mix')
    sc = [100.0 * (g[0] <= 8) + 50.0 * g[1] for g in R.games]
    print(json.dumps({'sc': sc, 'T8': 100 * sum(g[0] <= 8 for g in R.games) / len(sc), 'pw': R.pw, 'casts': st.get('cmd_cast', 0), 'removed': st.get('cmd_removed', 0), 'vib': st.get('vibranium', 0)})); sys.exit()
N = sys.argv[1] if len(sys.argv) > 1 else '800'
def go(wait, rep):
    hs = '1' if wait == 'haste' else '0'
    out = subprocess.run([sys.executable, __file__, N], env=dict(os.environ, _C='1', WAIT='old', HASTE=hs, REPEAT=str(rep), DIAG='1'), capture_output=True, text=True).stdout.strip().split('\n')[-1]
    return json.loads(out)
def ci(a, b):
    d = [y - x for x, y in zip(a, b)]; m = sum(d) / len(d); sd = math.sqrt(sum((v - m) ** 2 for v in d) / (len(d) - 1)); h = 1.96 * sd / math.sqrt(len(d)); return '%+5.1f [%+5.1f,%+5.1f]' % (m, m - h, m + h)
for rep in (0, 0.5, 1.0):
    a = go('old', rep); b = go('haste', rep)
    print(f"removal each round {int(rep*100):3d}% | old rule: T8 {a['T8']:5.1f} pod {a['pw']:5.1f} casts {a['casts']:.2f} removed {a['removed']:.2f} vibranium {a['vib']:.1f} | new rule: T8 {b['T8']:5.1f} pod {b['pw']:5.1f} | gain {ci(a['sc'], b['sc'])}", flush=True)
