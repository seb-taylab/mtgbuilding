"""Compare versions of a deck against both tables on the same shuffles (diagnostic - a winner still needs fresh games and the gate).
python3 tools/variants.py <deck> <module> "cut+cut>add+add;cut>add;..." [games] [seed]
Prints the gain at each table (score = 100 x kill by turn 8 + 50 x pod win) with its 95% range, the change in pod wins, and the average."""
import sys, os, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(HERE, '..', 'engine')
def build(D, p):
    cuts, adds = [[c for c in x.split('+') if c] for x in p.split('>')]; d = list(D); assert len(cuts) == len(adds), p
    for c, a in zip(cuts, adds): d[d.index(c)] = a
    return d
def child(deck, modn, packs, n, seed):
    sys.path.insert(0, ENG); os.chdir(ENG); import core, fastrun, importlib
    m = importlib.import_module(modn); D, C = core.load('../decks/' + deck)
    b = fastrun.rows(m, D, C, seed, n); out = []
    for p in packs:
        r = fastrun.rows(m, build(D, p), C, seed, n)
        out.append((fastrun.ci([y[0] - x[0] for x, y in zip(b, r)]), sum(y[1] - x[1] for x, y in zip(b, r)) / n))
    print(json.dumps(out))
def both(deck, modn, packs, n, seed=4242, jobs=None):
    ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), '--child', deck, modn, json.dumps(packs), str(n), str(seed)], stdout=subprocess.PIPE, text=True,
          env=dict(os.environ, POD='1', PYTHONHASHSEED='0', SHERA=s, JOBS=str(jobs or max(1, (os.cpu_count() or 2) // 2)))) for s in ('0', '1')]
    return [json.loads(p.communicate()[0].strip().splitlines()[-1]) for p in ps]
if __name__ == '__main__':
    if sys.argv[1] == '--child': child(sys.argv[2], sys.argv[3], json.loads(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])); sys.exit()
    deck, modn, packs = sys.argv[1], sys.argv[2], sys.argv[3].split(';'); n = int(sys.argv[4]) if len(sys.argv) > 4 else 1500; seed = int(sys.argv[5]) if len(sys.argv) > 5 else 4242
    K, S = both(deck, modn, packs, n, seed)
    for avg, p, k, s in sorted([((k[0][0] + s[0][0]) / 2, p, k, s) for p, k, s in zip(packs, K, S)], reverse=True):
        print('%+5.2f  Krenko %+5.2f [%+5.2f, %+5.2f] win %+4.1f | She-Ra %+5.2f [%+5.2f, %+5.2f] win %+4.1f  %s' % (avg, *k[0], k[1], *s[0], s[1], p), flush=True)
