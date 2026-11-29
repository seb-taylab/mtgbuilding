"""Mana-payment audit: every can_pay / pay decision is compared with an exact solver (max-flow of coloured pips onto sources, then the generic
remainder). 'false no' = the engine said it cannot pay when an assignment exists (the pilot passes up a play); 'false yes' would be an illegal
payment. python3 tools/mana_check.py <deck> <module> [games]"""
import sys, os, random, importlib, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
import core
deck, modn = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 150
m = importlib.import_module(modn); D, C = core.load('../decks/' + deck)
F = collections.Counter(); EX = {}
def exact(src, need, gen):
    cols = [(c, k) for c, k in need.items() if k > 0]
    tot_col = sum(k for _, k in cols)
    # max-flow: source -> pip colour (k) -> mana source (amount) -> sink
    n = 2 + len(cols) + len(src); S, T = 0, n - 1
    cap = collections.defaultdict(int); adj = collections.defaultdict(set)
    def add(u, v, c): cap[(u, v)] += c; adj[u].add(v); adj[v].add(u)
    for i, (c, k) in enumerate(cols):
        add(S, 1 + i, k)
        for j, (_, cs, a) in enumerate(src):
            if c in cs: add(1 + i, 1 + len(cols) + j, a)
    for j, (_, cs, a) in enumerate(src): add(1 + len(cols) + j, T, a)
    flow = 0
    while True:
        par = {S: None}; q = [S]
        while q and T not in par:
            u = q.pop(0)
            for v in adj[u]:
                if v not in par and cap[(u, v)] > 0: par[v] = u; q.append(v)
        if T not in par: break
        v, b = T, 10 ** 9
        while par[v] is not None: b = min(b, cap[(par[v], v)]); v = par[v]
        v = T
        while par[v] is not None: cap[(par[v], v)] -= b; cap[(v, par[v])] += b; v = par[v]
        flow += b
    if flow < tot_col: return False
    return sum(a for _, _, a in src) >= tot_col + gen
op = core.Game.pay
def pay(g, cost, extra_generic=0, dry=False):
    src = [list(x) for x in g.sources()]
    need = core.pips(cost); gen = need.pop('G#', 0) + extra_generic + need.pop('C', 0)
    if all(not p.token and 'land' not in p.tags and g.needs_mana(p.name) for p, _, _ in src) and src: src = []
    r = op(g, cost, extra_generic, dry)
    try: e = exact(src, need, gen)
    except Exception as ex: F['solver error ' + repr(ex)[:40]] += 1; return r
    if r and not e: F['FALSE YES (illegal payment)'] += 1; EX.setdefault('FALSE YES (illegal payment)', (cost, [(p.name, sorted(c), a) for p, c, a in src]))
    if e and not r: F['false no (missed play)'] += 1; EX.setdefault('false no (missed play)', (cost, [(p.name, sorted(c), a) for p, c, a in src]))
    F['checks'] += 1
    return r
core.Game.pay = pay
for sd in range(N):
    g = core.Game(D, C, m.MOD, random.Random(7000 + sd), 'pod'); g.run()
print(deck, N, 'games')
for k, v in F.most_common(): print('  %7d  %s' % (v, k)); 
for k, v in EX.items(): print('   e.g.', k, v)
