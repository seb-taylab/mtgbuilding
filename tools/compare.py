"""Is deck B really better than deck A?  python3 tools/compare.py <deckA> <deckB> <sim module> [games=8000] [seed=4242]
Both decks play the SAME shuffles (paired seeds), so luck cancels and only the swapped cards differ.
Prints the change in win-by-T8, win-by-T12 and pod win with a 95% range, plus going-first vs going-last pod win.
Verdict per metric: REAL (range excludes 0), NOISE (range straddles 0). Rule of thumb from playtest maths: an unpaired
test needs ~2,700 games per deck to see a 3.8-point gap; pairing cuts that several-fold."""
import sys, os, math, importlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import core
def paired(A, B, cmd, mod, N=8000, seed=4242, mode='pod'):
    KA, SA = core.run(A, cmd, mod, N, seed, mode, trace=True); KB, SB = core.run(B, cmd, mod, N, seed, mode, trace=True)
    out = {}
    for name, f in (('T8', lambda g: 100.0 * (g[0] <= 8)), ('T12', lambda g: 100.0 * (g[0] <= 12)), ('podwin', lambda g: 100.0 * g[1])):
        a = [f(g) for g in KA.games]; b = [f(g) for g in KB.games]; d = [y - x for x, y in zip(a, b)]
        m = sum(d) / N; sd = math.sqrt(sum((x - m) ** 2 for x in d) / (N - 1)); se = sd / math.sqrt(N)
        ua = sum(a) / N; ub = sum(b) / N
        use = math.sqrt(ua * (100 - ua) / N + ub * (100 - ub) / N) if name != 'podwin' else None
        out[name] = dict(A=round(ua, 1), B=round(ub, 1), diff=round(m, 2), lo=round(m - 1.96 * se, 2), hi=round(m + 1.96 * se, 2),
                         verdict='REAL' if (m - 1.96 * se > 0 or m + 1.96 * se < 0) else 'NOISE', unpaired_se=use and round(use, 2), paired_se=round(se, 2))
    out['seat'] = dict(A_first=core.podwin(KA, seat='first'), A_last=core.podwin(KA, seat='last'), B_first=core.podwin(KB, seat='first'), B_last=core.podwin(KB, seat='last'))
    out['stats'] = {k: (round(SA.get(k, 0), 2), round(SB.get(k, 0), 2)) for k in ('mull', 'open_lands', 'answers', 'protected', 'wiped', 'cmd_removed')}
    return out
if __name__ == '__main__':
    a, b, modname = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 8000; seed = int(sys.argv[5]) if len(sys.argv) > 5 else 4242
    mod = importlib.import_module(modname); A, cmd = core.load(a); B, _ = core.load(b)
    mode = sys.argv[6] if len(sys.argv) > 6 else 'pod'
    r = paired(A, B, cmd, mod.MOD, N, seed, mode)
    print(a, '->', b, N, 'paired games', mode)
    for k in ('T8', 'T12', 'podwin'): print(' ', k, r[k])
    print('  seat', r['seat']); print('  stats (A, B)', r['stats'], flush=True)
