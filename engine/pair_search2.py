"""Pair search v2 (owner, 27 Nov: 'check if the system can be advanced further'). Fixes the three weaknesses found in v1:
1. Synergy on the SAME games: base, a alone, b alone and a+b are all played on identical shuffles (same chunk seeds), and the
   synergy is measured per game:  syn = (a+b) - a - b + base, with its own 95% range. v1 subtracted results from different
   shuffles, so its synergy carried about +/-2 points of noise - bigger than any effect it was looking for.
2. Best cut per card: each candidate is tried against the NSLOT weakest slots and keeps its own best cut (a 0-mana flyer slot
   is not the same as a dud 6-drop slot). Pairs and triples use each card's best free slot.
3. Successive halving: every (card, slot) gets a short screen; only the top half of cards go on to more games, so the games
   are spent on the close calls, not the clear losers.
python3 pair_search2.py <deck> <module> "<c1|c2|...>" <out json> [screen games] [full games] [confirm games]
All candidates must be certified in the deck's context. Score per game: 100 x (kill by T8) + 50 x pod win.
The 14-situation adoption test (adopt.py) is still the final word."""
import sys, os, json, itertools, importlib
from collections import Counter
import core, cert, fastrun
deck, modname, cands, out = sys.argv[1:5]
N1 = int(sys.argv[5]) if len(sys.argv) > 5 else 500
N2 = int(sys.argv[6]) if len(sys.argv) > 6 else 1500
NC = int(sys.argv[7]) if len(sys.argv) > 7 else 3000
K = int(os.environ.get('PAIRK', '6')); NSLOT = int(os.environ.get('NSLOT', '4')); NCUT = int(os.environ.get('NCUT', '12'))
SEED, FRESH = 31, 9393
mod = importlib.import_module(modname); D, C = core.load(deck)
cert.require(deck, 'pair search incumbent')
CANDS = [c for c in cands.split('|') if c and c not in D]
bad = [c for c in CANDS if not cert.certified_in(deck, c)]
if bad: raise SystemExit('uncertified candidates %s - certify first' % bad)
st = json.load(open(out + '.state')) if os.path.exists(out + '.state') else {}
def save(): json.dump(st, open(out + '.state', 'w'), indent=1)
def put(cards, slots):
    d = list(D)
    for c, s in zip(cards, slots): d[d.index(s)] = c
    return d
def rows(d, n, seed=SEED): return [r[0] for r in fastrun.rows(mod, d, C, seed, n)]
def gain(d, n, seed=SEED):
    b, x = rows(D, n, seed), rows(d, n, seed); return list(fastrun.ci([y - z for y, z in zip(x, b)]))
# 1. weakest slots (blank test) - every card is cuttable
if 'cuts' not in st:
    sl = [(fastrun.gain(mod, D, put([core.BLANK], [c]), C, 11, int(os.environ.get('CUTG', '750')), early=False)[0], c)
          for c in dict.fromkeys(D) if c != C and 'Land' not in core.card(c)['type']]
    st['cuts'] = [c for _, c in sorted(sl, reverse=True)[:NCUT]]; save()
cuts = st['cuts']; slots = cuts[:NSLOT]
print('weakest slots:', slots, flush=True)
# 1b. pre-screen (big pools): every candidate in the single weakest slot, very short run; the top PREKEEP go on
PRE, PREKEEP = int(os.environ.get('PRE', '250')), int(os.environ.get('PREKEEP', '24'))
if len(CANDS) > PREKEEP:
    S0 = st.setdefault('pre', {})
    for c in CANDS:
        if c not in S0: S0[c] = gain(put([c], [slots[0]]), PRE); save(); print('PRE    %-34s %s' % (c, S0[c]), flush=True)
    CANDS = sorted(CANDS, key=lambda c: -S0[c][0])[:PREKEEP]
    print('pre-screen keeps:', CANDS, flush=True)
# 2. screen: every candidate in every slot, short run
S1 = st.setdefault('screen', {})
for c in CANDS:
    for s in slots:
        k = c + ' @ ' + s
        if k not in S1: S1[k] = gain(put([c], [s]), N1); save()
    best = max(slots, key=lambda s: S1[c + ' @ ' + s][0])
    print('SCREEN %-34s best cut %-28s %s' % (c, best, S1[c + ' @ ' + best]), flush=True)
def order(c): return sorted(slots, key=lambda s: -S1[c + ' @ ' + s][0])
# 3. successive halving: top half of cards, at their best cut, to the full count
half = sorted(CANDS, key=lambda c: -S1[c + ' @ ' + order(c)[0]][0])[:max(K, (len(CANDS) + 1) // 2)]
S2 = st.setdefault('full', {})
for c in half:
    k = c + ' @ ' + order(c)[0]
    if k not in S2: S2[k] = gain(put([c], [order(c)[0]]), N2); save()
    print('FULL   %-34s %-28s %s' % (c, order(c)[0], S2[k]), flush=True)
top = sorted(half, key=lambda c: -S2[c + ' @ ' + order(c)[0]][0])[:K]
# 4. pairs: same-games synergy
def assign(cs):
    """Each card its best slot not already taken (cards placed in order of their single gain)."""
    used, out_ = set(), []
    for c in cs:
        s = next(x for x in order(c) + cuts if x not in used); used.add(s); out_.append(s)   # past the screened slots: next weakest cut
    return out_
P = st.setdefault('pairs', {})
for a, b in itertools.combinations(top, 2):
    k = a + ' + ' + b
    if k in P: continue
    sa, sb = assign([a, b])
    B0, RA, RB, RAB = rows(D, N2), rows(put([a], [sa]), N2), rows(put([b], [sb]), N2), rows(put([a, b], [sa, sb]), N2)
    g = fastrun.ci([x - y for x, y in zip(RAB, B0)])
    syn = fastrun.ci([ab - x - y + z for ab, x, y, z in zip(RAB, RA, RB, B0)])
    P[k] = {'gain': list(g), 'syn': list(syn), 'cards': [a, b], 'slots': [sa, sb]}; save()
    print('PAIR %-58s gain %s  synergy %s%s' % (k, list(g), list(syn), '  <- REAL' if syn[1] > 0 else ''), flush=True)
# 5. triples from the best 3 pairs
T = st.setdefault('triples', {})
for k, v in sorted(P.items(), key=lambda kv: -kv[1]['gain'][0])[:3]:
    if v['gain'][0] <= 0: continue
    for c in top:
        if c in v['cards']: continue
        cs = v['cards'] + [c]; kk = ' + '.join(sorted(cs))
        if kk in T: continue
        ss = assign(cs); T[kk] = {'gain': gain(put(cs, ss), N2), 'cards': cs, 'slots': ss}; save()
        print('TRIPLE %-68s gain %s (pair %s)' % (kk, T[kk]['gain'], v['gain'][0]), flush=True)
# 6. confirm on fresh shuffles
sets = [(S2[c + ' @ ' + order(c)[0]][0], [c], [order(c)[0]]) for c in top[:3]] + \
       [(v['gain'][0], v['cards'], v['slots']) for v in P.values()] + [(v['gain'][0], v['cards'], v['slots']) for v in T.values()]
sets = [x for x in sorted(sets, key=lambda x: -x[0]) if x[0] > 0]
sets = sets[:6] + [x for x in sets[6:] if len(x[1]) == 1][:1]          # the best single is always confirmed: a bundle has to beat it on the same fresh games
CF = st.setdefault('confirm', {})
for _, cs, ss in sets:
    k = ' + '.join(cs)
    if k not in CF: CF[k] = {'gain': gain(put(cs, ss), NC, FRESH), 'cards': cs, 'slots': ss}; save()
    print('CONFIRM %-68s fresh %s' % (k, CF[k]['gain']), flush=True)
singles = [v['gain'][0] for v in CF.values() if len(v['cards']) == 1 and v['gain'][1] > 0]
bar = max(singles) if singles else 0.0
win = [(v['gain'][0], k) for k, v in CF.items() if v['gain'][1] > 0 and (len(v['cards']) == 1 or v['gain'][0] > bar)]
# ties: two different sets with the same fresh result play (almost) the same games - the cards that differ barely matter in the model
from collections import defaultdict
same = defaultdict(list)
for k, v in CF.items(): same[tuple(v['gain'])].append(k)
for gk, ks in same.items():
    if len(ks) > 1: print('TIE %s: %s - the cards that differ rarely change a game; tie broken by lower total mana value' % (list(gk), ' | '.join(ks)), flush=True)
mvsum = lambda k: sum(core.card(c)['mv'] for c in CF[k]['cards'])
if win:
    _, k = max(win, key=lambda x: (x[0], -mvsum(x[1]))); v = CF[k]; d = put(v['cards'], v['slots'])
    nd = deck.rstrip('/') + '_pair2'; os.makedirs(nd, exist_ok=True); cnt = Counter(d)
    open(os.path.join(nd, 'list.txt'), 'w').write('\n'.join(['# Commander', C, '# Deck'] + ['%d %s' % (q, n) for n, q in cnt.items() if n != C]))
    print('BEST', k, '- cuts', v['slots'], 'fresh gain', v['gain'], '| written to', nd, flush=True)
else: print('BEST none: no set holds on fresh shuffles', flush=True)
json.dump(st, open(out, 'w'), indent=1)
