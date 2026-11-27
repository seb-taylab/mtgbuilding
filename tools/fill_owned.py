"""Build today's playable list from cards on hand (owner, 27 Nov: 'with my available cards, give me a Wakanda deck good for use today').
python3 tools/fill_owned.py <deck> <module> <candidates json> <out deck name> [screen games] [confirm games]
Cards not on hand (real or printed proxy, inventory/collection.csv) become empty slots; each round every candidate is played in one
empty slot on the same shuffles, the best one that holds on a fresh confirm run is kept; when no card beats a basic land, the rest
become basics. Only certified cards; candidates already used by another priority deck are left out by the caller."""
import sys, os, json, csv, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); sys.path.insert(0, HERE); os.chdir(os.path.join(HERE, '..', 'engine'))
import core, cert, fastrun, importlib, decklist as DL
deck, modn, cj, outn = sys.argv[1:5]; N1 = int(sys.argv[5]) if len(sys.argv) > 5 else 400; N2 = int(sys.argv[6]) if len(sys.argv) > 6 else 1500
mod = importlib.import_module(modn); D, C = core.load('../decks/' + deck)
col = {r['card']: r for r in csv.DictReader(open('../inventory/collection.csv'))}
have = lambda n: int(col[n].get('real') or 0) + int(col[n].get('proxy_printed') or 0) if n in col else 0
BASIC = {'Plains', 'Forest', 'Island', 'Swamp', 'Mountain', 'Wastes'}
need = collections.Counter(D); miss = [n for n in need if n not in BASIC and n != C and have(n) < need[n]]
U, idx = DL.universe()
land = lambda n: 'Land' in (U[idx[n.lower()]].get('type') or '')
cur = [c for c in D if c not in miss] ; nb = sum(need[n] for n in miss if not land(n)); nl = sum(need[n] for n in miss if land(n))
cur += ['Forest' if i % 2 else 'Plains' for i in range(nl)] + [core.BLANK] * nb
cands = [c for c in json.load(open(cj)) if c not in cur and cert.certified_in('../decks/' + deck, c)]
print('missing on hand: %d (%d spells -> empty slots, %d lands -> basics): %s' % (len(miss), nb, nl, ', '.join(miss)), flush=True)
rows = lambda d, n, s: [r[0] for r in fastrun.rows(mod, d, C, s, n)]
def put(d, c): d = list(d); d[d.index(core.BLANK)] = c; return d
log = []
while core.BLANK in cur and cands:
    b = rows(cur, N1, 31); sc = []
    for c in cands:
        x = rows(put(cur, c), N1, 31); sc.append((fastrun.ci([p - q for p, q in zip(x, b)]), c))
    basic = 'Plains' if sum(1 for c in cur if c == 'Plains') <= sum(1 for c in cur if c == 'Forest') else 'Forest'
    xb = rows(put(cur, basic), N1, 31); sb = fastrun.ci([p - q for p, q in zip(xb, b)])
    sc.sort(reverse=True); pick = None
    for (g, c) in sc[:3]:
        if g[0] <= sb[0]: break
        b2 = rows(cur, N2, 9393); x2 = rows(put(cur, c), N2, 9393); x3 = rows(put(cur, basic), N2, 9393)
        g2 = fastrun.ci([p - q for p, q in zip(x2, x3)])                  # against a basic land in the same slot, fresh shuffles
        print('  try %-34s screen %s  vs a %s on fresh shuffles %s' % (c, g, basic, g2), flush=True)
        if g2[0] > 0: pick = c; break
    if not pick:
        print('no card beats a basic land now: the %d remaining slots become basics' % cur.count(core.BLANK), flush=True)
        while core.BLANK in cur:
            basic = 'Plains' if sum(1 for c in cur if c == 'Plains') <= sum(1 for c in cur if c == 'Forest') else 'Forest'; cur = put(cur, basic)
        break
    cur = put(cur, pick); cands.remove(pick); log.append(pick); print('ADD %s (%d empty left)' % (pick, cur.count(core.BLANK)), flush=True)
os.makedirs('../decks/' + outn, exist_ok=True)
cnt = collections.Counter(cur)
with open('../decks/%s/list.txt' % outn, 'w') as f:
    f.write('# Commander\n%s\n# Deck\n' % C)
    for n, q in cnt.items():
        if n != C: f.write('%d %s\n' % (q, n))
print('WROTE', outn, 'added:', log)
