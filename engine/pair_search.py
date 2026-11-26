"""Pair search: finds real synergy - two cards that are worth more together than apart (owner, 26 Nov: 'upgrade and improve').
python3 pair_search.py <deck> <module> "<c1|c2|...>" <out json> [screen games] [confirm games]

1. Cuts: the deck's weakest slots (gain from blanking each nonland card, paired shuffles). Every card is cuttable.
2. Singles: each candidate into cut slot 1 and into cut slot 2 (so a pair can be compared with its own parts on the same slots).
3. Pairs: every pair among the best K singles goes into slots 1+2 together.
   synergy(a, b) = gain(a+b) - max(gain(a in 1) + gain(b in 2), gain(b in 1) + gain(a in 2))   > 0: worth more together
4. Triples (multi-swap): each kept pair plus each other top single into slot 3.
5. Confirm: the best few sets (pairs / triples / singles) on fresh shuffles with more games; a set is kept only if the low end of its
   95% range is above zero and it beats the best confirmed single (a bundle has to earn its extra slots).
All candidates must be certified in the deck's context (cert gate). Score per game: 100 x (kill by T8) + 50 x pod win.
The 14-situation adoption test (adopt.py) is still the final word."""
import sys, os, json, itertools, importlib
import core, cert, fastrun
deck, modname, cands, out = sys.argv[1:5]
NS = int(sys.argv[5]) if len(sys.argv) > 5 else 1500; NC = int(sys.argv[6]) if len(sys.argv) > 6 else 3000
K = int(os.environ.get('PAIRK', '7')); NCUT = int(os.environ.get('NCUT', '12'))
mod = importlib.import_module(modname); D, C = core.load(deck)
cert.require(deck, 'pair search incumbent')
CANDS = [c for c in cands.split('|') if c and c not in D]
bad = [c for c in CANDS if not cert.certified_in(deck, c)]
if bad: raise SystemExit('uncertified candidates %s - certify first' % bad)
st = json.load(open(out + '.state')) if os.path.exists(out + '.state') else {}
def save(): json.dump(st, open(out + '.state', 'w'), indent=1)
def g(d, seed, n, early=True): return list(fastrun.gain(mod, D, d, C, seed, n, early=early)[:3])
def put(cards, slots):
    d = list(D)
    for c, s in zip(cards, slots): d[d.index(s)] = c
    return d
# 1. cuts
if 'cuts' not in st:
    sl = []
    for c in dict.fromkeys(D):
        if c == C or 'Land' in core.card(c)['type']: continue
        sl.append((g(put([core.BLANK], [c]), 11, NS // 2, early=False)[0], c))
    st['cuts'] = [c for _, c in sorted(sl, reverse=True)[:NCUT]]; save()
cuts = st['cuts']; s1, s2, s3 = cuts[0], cuts[1], cuts[2]
print('weakest slots:', cuts, flush=True)
# 2. singles in slot 1 and slot 2
S = st.setdefault('singles', {})
for c in CANDS:
    if c in S: continue
    S[c] = [g(put([c], [s1]), 21, NS), g(put([c], [s2]), 22, NS)]; save()
    print('SINGLE %-36s slot1 %s  slot2 %s' % (c, S[c][0], S[c][1]), flush=True)
top = sorted(CANDS, key=lambda c: -max(S[c][0][0], S[c][1][0]))[:K]
# 3. pairs
P = st.setdefault('pairs', {})
for a, b in itertools.combinations(top, 2):
    k = a + ' + ' + b
    if k in P: continue
    r = g(put([a, b], [s1, s2]), 23, NS)
    alone = max(S[a][0][0] + S[b][1][0], S[b][0][0] + S[a][1][0])
    P[k] = [r, round(r[0] - alone, 2), [a, b]]; save()
    print('PAIR %-60s gain %s  synergy %+.2f' % (k, r, r[0] - alone), flush=True)
# 4. triples from the best pairs
T = st.setdefault('triples', {})
best_pairs = sorted(P.items(), key=lambda kv: -kv[1][0][0])[:3]
for k, (r, syn, (a, b)) in best_pairs:
    if r[0] <= 0: continue
    for c in top:
        if c in (a, b): continue
        kk = ' + '.join(sorted([a, b, c]))
        if kk in T: continue
        r3 = g(put([a, b, c], [s1, s2, s3]), 24, NS)
        T[kk] = [r3, [a, b, c]]; save()
        print('TRIPLE %-70s gain %s (pair %s)' % (kk, r3, r[0]), flush=True)
# 5. confirm on fresh shuffles
CF = st.setdefault('confirm', {})
sets = [(max(S[c][0][0], S[c][1][0]), [c]) for c in top[:3]] + [(v[0][0], v[2]) for v in P.values()] + [(v[0][0], v[1]) for v in T.values()]
sets = [x for x in sorted(sets, key=lambda x: -x[0]) if x[0] > 0][:6]
for _, cs in sets:
    k = ' + '.join(cs)
    if k in CF: continue
    CF[k] = [g(put(cs, cuts[:len(cs)]), 9191, NC, early=False), cs, cuts[:len(cs)]]; save()
    print('CONFIRM %-70s fresh %s' % (k, CF[k][0]), flush=True)
singles_ok = [v[0][0] for k, v in CF.items() if len(v[1]) == 1 and v[0][1] > 0]
bar = max(singles_ok) if singles_ok else 0.0
win = [(v[0][0], k, v) for k, v in CF.items() if v[0][1] > 0 and (len(v[1]) == 1 or v[0][0] > bar)]
if win:
    gmax, k, (r, cs, cut) = max(win)
    d = put(cs, cut); nd = deck.rstrip('/') + '_pair'; os.makedirs(nd, exist_ok=True)
    from collections import Counter
    cnt = Counter(d); open(os.path.join(nd, 'list.txt'), 'w').write('\n'.join(['# Commander', C, '# Deck'] + ['%d %s' % (q, n) for n, q in cnt.items() if n != C]))
    print('BEST', k, '- cuts', cut, 'fresh gain', r, '| written to', nd, flush=True)
else: print('BEST none: no set holds on fresh shuffles', flush=True)
json.dump(st, open(out, 'w'), indent=1)
