"""How fast does a deck get its commander out, and what holds it back? python3 tools/mana_curve.py <deck> <module> [games]
Plays the real pilot against the pod with fixed seeds. For each turn: mana ready at the start of our main phase, and how often the commander
has been cast by then. For games where it is late, says why: too few lands, enough mana but not its colours, or it was held or answered."""
import sys, os, random, importlib, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
os.environ.setdefault('POD', '1')
import core
def measure(D, C, m, N, seed=5000):
    first = []; mana = collections.defaultdict(list); lands = collections.defaultdict(list); late = collections.Counter(); mull = 0; kills = []
    cost = core.card(C)['cost']; mv = int(core.card(C)['mv']); omain, oenter = m.MOD.main, core.Game.enter
    def main(g, second=False, *a, **k):
        if not second and g.T <= 8 and g.T not in g._seen:
            g._seen[g.T] = (g.avail(), g.n_lands())
        r = omain(g, second, *a, **k) if second else omain(g, *a, **k)
        if g._cmdT is None and g.on(C): g._cmdT = g.T
        if g._cmdT is None and g.T == 4 and not g._why:
            g._why = 'mana: under %d' % mv if g._seen[4][0] + (1 if g.n_lands() > g._seen[4][1] else 0) < mv else 'mana was there: colours, or spent on something else'
        return r
    m.MOD.main = main
    try:
        for sd in range(N):
            g = core.Game(D, C, m.MOD, random.Random(seed + sd), 'pod'); g._seen = {}; g._cmdT = None; g._why = ''
            kills.append(g.run()); first.append(g._cmdT or 99)
            for t, (a, l) in g._seen.items(): mana[t].append(a); lands[t].append(l)
            if (g._cmdT or 99) > 4: late[g._why or 'game over first'] += 1
    finally: m.MOD.main = omain
    return first, mana, lands, late, kills
if __name__ == '__main__':
    deck, modn = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 400
    m = importlib.import_module(modn); D, C = core.load('../decks/' + deck); first, mana, lands, late, kills = measure(D, C, m, N)
    print('%s: %s, %d games' % (deck, C, N))
    print('  out by turn     ', '  '.join('T%d %3.0f%%' % (t, 100 * sum(f <= t for f in first) / N) for t in range(2, 8)))
    print('  mana at start   ', '  '.join('T%d %4.1f' % (t, sum(mana[t]) / max(1, len(mana[t]))) for t in range(2, 8)))
    print('  lands at start  ', '  '.join('T%d %4.1f' % (t, sum(lands[t]) / max(1, len(lands[t]))) for t in range(2, 8)))
    print('  not out by T4   ', ', '.join('%s %.0f%%' % (k, 100 * v / N) for k, v in late.most_common()))
    print('  kills by turn   ', '  '.join('T%d %3.0f%%' % (t, 100 * sum(k <= t for k in kills) / N) for t in range(3, 10)))
