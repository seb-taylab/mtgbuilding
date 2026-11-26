"""Tuner (KEEPCTL=1 never cuts control; KEEPCTL=0 lets every card be cut - robust.py then has to pass in every situation): python3 tune_keep.py <deck> <module> "<in1|in2|...>" <out json> [games]
1. Leave-one-out on every nonland card that is not removal, a counter, a wipe or a lock -> the weakest slots.
2. Screen every candidate in the weakest slot. 3. Greedy: best candidate per weak slot, kept only if the paired 95% range is above zero.
4. Re-test the whole new list against the old one on fresh shuffles.
Guards (r21): a swap is kept only if the new card also beats an empty slot (core.BLANK, a dead card - not Wastes, which is a land) on fresh shuffles - otherwise the gain came from the cut, not the card
(Call the Gatewatch with no planeswalker left). ROUNDS=n repeats steps 1 and 3 on the new list until a round accepts nothing (default 3).
Progress is saved to <out json>.state after every stage and every slot: re-run the same command after a time-out and it carries on."""
import sys, importlib, math, json, re
import core
deck, modname, IN, out = sys.argv[1], sys.argv[2], sys.argv[3].split('|'), sys.argv[4]; N = int(sys.argv[5]) if len(sys.argv) > 5 else 3000
mod = importlib.import_module(modname); D, C = core.load(deck)
import os
if IN and IN[0].startswith('file:'): IN = open(IN[0][5:]).read().split('|') + IN[1:]
if IN and IN[0].startswith('edh:'):                     # most-played cards for the commander (EDHREC) plus any extras after it
    j = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'b2', 'edh', IN[0][4:] + '.json'))); pool = []
    for cl in j['container']['json_dict']['cardlists']:
        for cv in cl['cardviews']:
            if cv.get('num_decks', 0) / max(1, cv.get('potential_decks', 1)) >= float(os.environ.get('MININC', '0.12')): pool.append(cv['name'])
    IN = pool + IN[1:]
import cert                                   # v16 A0.0: the incumbent must be 100/100 certified; only candidates certified in this deck's context are scored
cert.require(deck, 'search incumbent')
_unc = [n for n in dict.fromkeys(IN) if n.lower() in core.IDX and not cert.certified_in(deck, n)]
if _unc: print('CERTIFICATION: %d uncertified candidates held in the research queue (not scored, not rejected)' % len(_unc), flush=True)
IN = [n for n in IN if n not in set(_unc)]
BAD = re.compile(r'monarch|initiative', re.I)
IN = [n for n in dict.fromkeys(IN) if n.lower() in core.IDX and core.offerable(n) and not BAD.search(core.card(n)['text'] or '')]
CTRL = re.compile(r'destroy (all|target|each|up to)|exile (all|target|each|up to)|counter target|return (all|target|each)[^.]*to (its|their) owner|can\'t cast|each opponent sacrifices', re.I)
def control(n):
    try: c = core.ctl(n); v = any((sum(x) if hasattr(x, '__len__') else x) for x in c)
    except Exception: v = False
    return v or bool(CTRL.search(core.card(n)['text'] or '')) or bool(core.Game.REMOVAL.search(core.card(n)['text'] or ''))
import fastrun                                         # cached chunks + early drop of clearly-worse challengers (resumes for free after a time-out)
def rows(d, seed, n=None):
    try: return fastrun.rows(mod, d, C, seed, n or N)
    except Exception as e:                               # one odd card must not stop a whole-pool search: it scores as a total miss
        print('SKIP (model error)', [c for c in d if c not in D], repr(e)[:80], flush=True); return [(0.0, 0.0)] * (n or N)
def ci(x): m = sum(x) / len(x); sd = math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1)); h = 1.96 * sd / math.sqrt(len(x)); return round(m, 2), round(m - h, 2), round(m + h, 2)
def gain(A, B, i=0): return ci([b[i] - a[i] for a, b in zip(A, B)])
def fgain(base, d, seed, n, early=True):
    """Paired gain of d over base on cached chunks; a clearly worse d stops early."""
    try: return fastrun.gain(mod, base, d, C, seed, n, early=early)[:3]
    except Exception as e:
        print('SKIP (model error)', [c for c in d if c not in base], repr(e)[:80], flush=True); return (-99.0, -99.0, -99.0)
gc = sum(1 for n in set(D) if core.card(n).get('gc'))
IN = [core.card(n)['name'] for n in IN if n.lower() in core.IDX and (core.card(n)['name'] not in D or 'Basic' in core.card(n)['type']) and not (gc >= 3 and core.card(n).get('gc')) and set(core.card(n)['ci']) <= set(core.card(C)['ci'])]
ST = out + '.state'; S = json.load(open(ST)) if os.path.exists(ST) else {}
def save(**k): S.update(k); json.dump(S, open(ST, 'w'))
if 'slots' in S: slots = [tuple(x) for x in S['slots']]; print('resumed: slots', flush=True)
else:
  slots = [tuple(x) for x in S.get('slots_part', [])]; seen = {c for _, c in slots}
  for c in dict.fromkeys(D):
    if c in seen or c == C or 'Land' in core.card(c)['type'] or (os.environ.get('KEEPCTL', '1') == '1' and control(c)): continue
    d = list(D); d[d.index(c)] = core.BLANK; slots.append((fgain(D, d, 11, N // 2)[0], c)); save(slots_part=slots)
  slots.sort(reverse=True); save(slots=slots)
print('weakest slots (gain from blanking the card):', slots[:10], flush=True)
weak = [c for _, c in slots[:7]]
if 'cut' in S: IN = S['cut']; print('resumed: first cut', flush=True)
elif len(IN) > 250:                                    # whole-pool search: a quick first cut, then the usual screen on the survivors
    NA = int(os.environ.get('NA', '200')); A0 = rows(D, 16, NA); first = [tuple(x) for x in S.get('first', [])]; seen = {c for _, c in first}
    for i, c in enumerate(IN):
        if c in seen: continue
        d = list(D); d[d.index(weak[0])] = c; first.append((gain(A0, rows(d, 16, NA))[0], c))
        if len(first) % 100 == 0: save(first=first)
    first.sort(reverse=True); keep = max(120, len(IN) // 8); print('first cut:', len(IN), 'cards ->', keep, '| best', first[:12], flush=True); IN = [c for _, c in first[:keep]]; save(cut=IN)
if 'sc' in S: sc = [tuple(x) for x in S['sc']]; print('resumed: screen', flush=True)
else:
    sc = [tuple(x) for x in S.get('sc_part', [])]; seen = {c for _, c in sc}
    for c in IN:
        if c in seen: continue
        d = list(D); d[d.index(weak[0])] = c; sc.append((fgain(D, d, 15, N // 3)[0], c))
        if len(sc) % 5 == 0: save(sc_part=sc)
    sc.sort(reverse=True); save(sc=sc)
print('screen in slot', weak[0], ':', sc[:25], flush=True)
top = [c for v, c in sc[:int(os.environ.get('TOP', '16'))] if v > 0]; cur = S.get('cur', list(D)); acc = S.get('acc', []); done = S.get('done', [])
for c in top:
    if core.gift(c): print('FLAG (drawback not in the sim):', c, '-', core.gift(c), flush=True)
def blank(d, s): x = list(d); x[x.index(s)] = core.BLANK; return x
rnd = S.get('rnd', 0); ROUNDS = int(os.environ.get('ROUNDS', '3'))
while rnd < ROUNDS:
    if rnd > 0 and 'weak%d' % rnd not in S:              # fresh leave-one-out on the improved list; cards already swapped in stay unless they test weakest too
        sl = []
        for c in dict.fromkeys(cur):
            if c == C or 'Land' in core.card(c)['type'] or (os.environ.get('KEEPCTL', '1') == '1' and control(c)): continue
            d = list(cur); d[d.index(c)] = core.BLANK; sl.append((fgain(cur, d, 11 + rnd * 100, N // 2)[0], c))
        sl.sort(reverse=True); save(**{'weak%d' % rnd: [c for _, c in sl[:7]]}); done = []
        print('round', rnd + 1, 'weakest slots:', sl[:8], flush=True)
    wk = weak if rnd == 0 else S['weak%d' % rnd]; got = 0
    for s in wk:
        if s in done or s not in cur: continue
        best = None
        for c in top:
            if c in cur and 'Basic' not in core.card(c)['type']: continue
            d = list(cur); d[d.index(s)] = c; g = fgain(cur, d, 12 + rnd * 100, N)
            if best is None or g[0] > best[0][0]: best = (g, c)
        if best and best[0][1] > 0:
            d = list(cur); d[d.index(s)] = best[1]; R0 = rows(cur, 13 + rnd * 100); R1 = rows(d, 13 + rnd * 100); g2 = gain(R0, R1)          # fresh shuffles
            gb = gain(rows(blank(cur, s), 13 + rnd * 100), R1) if 'Land' not in core.card(best[1])['type'] else (1, 1, 1)   # card vs empty slot
            if g2[1] > 0 and gb[1] > 0: cur = d; acc.append((s, best[1], g2)); got += 1; print('ACCEPT', s, '->', best[1], g2, 'vs empty slot', gb, flush=True)
            elif g2[1] > 0: print('ACTS AS A BLANK', s, '->', best[1], g2, 'vs empty slot', gb, '- the gain is the cut, not the card', flush=True)
            else: print('failed fresh re-test', s, '->', best[1], g2, flush=True)
        else: print('keep', s, best, flush=True)
        done.append(s); save(cur=cur, acc=acc, done=done)
    rnd += 1; save(rnd=rnd, done=[]); done = []
    if not got: print('round', rnd, 'accepted nothing: converged', flush=True); break
X, Y = rows(D, 14), rows(cur, 14)
print('WHOLE LIST on fresh shuffles: score', gain(X, Y), 'pod win', gain(X, Y, 1), flush=True)
json.dump(dict(accepted=acc, deck=cur, cmd=C, slots=slots, screen=sc), open(out, 'w'), indent=1)
