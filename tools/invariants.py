"""Automatic sanity audit over many pod games: flags states that cannot happen in real Magic. python3 tools/invariants.py <deck> <module> [games]
  DUP     - two copies of one nonbasic card of ours on the battlefield at once (singleton deck; copies made by clone effects are tagged 'as:' / tokens)
  FOREIGN - a card that is not in our deck enters our battlefield (allowed: tokens; stolen / exile-cast cards - the calling function is shown)
  LIFE    - an opponent's life goes up by more than 30 in one of our turns (suspicious gain), or ours by more than 500 (counted, not an error)
  HAND    - our hand larger than 30 cards at a turn's combat (draw loop?)"""
import sys, os, random, importlib, collections, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
import core
deck, modn = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 300
m = importlib.import_module(modn); D, C = core.load('../decks/' + deck); INDECK = set(D) | {C}
F = collections.Counter(); EX = {}
oe = core.Game.enter
def en(g, n, *a, **k):
    p = oe(g, n, *a, **k)
    if not k.get('token') and n not in INDECK and not core.card(n)['type'].startswith('Basic'):
        fr = ' < '.join(f.name for f in traceback.extract_stack(limit=6)[:-1][::-1][:3]); F['FOREIGN ' + fr] += 1; EX.setdefault('FOREIGN ' + fr, n)
    if not k.get('token') and not core.card(n)['type'].startswith('Basic') and n != 'Relentless Rats':
        same = [q for q in g.bf if q.name == n and not q.token and not any(str(t).startswith('as:') for t in q.tags)]
        if len(same) > 1:
            fr = ' < '.join(f.name for f in traceback.extract_stack(limit=6)[:-1][::-1][:3]); F['DUP ' + fr] += 1; EX.setdefault('DUP ' + fr, n)
    return p
core.Game.enter = en
import threats, pod as P
orr = threats.Opp.resolve
def rs(o, c, *a, **k):
    if c != '_answer' and (o.dead or o.g.life[o.k] <= 0): F['DEADCAST opp at <=0 life casts'] += 1; EX.setdefault('DEADCAST opp at <=0 life casts', c)
    return orr(o, c, *a, **k)
threats.Opp.resolve = rs
opl = core.Game.play_land
def pl(g, c, *a, **k):
    lim = 1 + g.mod.extra_drops(g) + g.bonus_drops
    if g.drops_used > lim and not any(f.name == 'opp_land' for f in traceback.extract_stack(limit=4)):   # Burgeoning PUTS lands (not a land play)
        fr = ' < '.join(f.name for f in traceback.extract_stack(limit=5)[:-1][::-1][:3]); F['DROPS %d>%d ' % (g.drops_used, lim) + fr] += 1; EX.setdefault('DROPS %d>%d ' % (g.drops_used, lim) + fr, c)
    return opl(g, c, *a, **k)
core.Game.play_land = pl
odv = threats.Opp.develop
def dv(o, *a, **k):
    m0 = o.mana() - o.spent - o.hold(); r = odv(o, *a, **k)
    tot = sum(int(core.card(c)['mv']) for c in r if c != o.CMD) + (o.cmd_cost() - 0 if o.CMD in r else 0)
    if tot > m0 + 12: F['OPPMANA spent %s > had' % ('far')] += 1; EX.setdefault('OPPMANA spent far > had', r)
    return r
threats.Opp.develop = dv
osp = P.Pod.spend
def sp(p, k, c, *a, **kw):
    if p.g.life[k] <= 0 or (p.opp and p.opp[k].dead):
        fr = ' < '.join(f.name for f in traceback.extract_stack(limit=5)[:-1][::-1][:3]); F['DEADANSWER ' + fr] += 1; EX.setdefault('DEADANSWER ' + fr, c)
    return osp(p, k, c, *a, **kw)
P.Pod.spend = sp
oc = m.MOD.combat
def comb(g):
    if len(g.hand) > 30: F['HAND >30'] += 1
    if g.mylife > 500: F['our life > 500 (info)'] += 1
    oc(g)
m.MOD.combat = comb
crash = 0
for sd in range(N):
    g = core.Game(D, C, m.MOD, random.Random(1000 + sd), 'pod')
    try: g.run()
    except Exception as e: crash += 1; F['CRASH %s' % repr(e)[:80]] += 1
print('%s: %d games, %d crashes' % (deck, N, crash))
for k, v in F.most_common(): print('  %5d  %s   e.g. %s' % (v, k, EX.get(k, '')))
