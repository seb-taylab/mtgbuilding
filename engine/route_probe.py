"""Which candidates build a commander-independent route? Each candidate replaces Lotus Petal (worth about a Plains). DIAGNOSTIC."""
import sys, math, core, sim_wakanda
D, C = core.load('../decks/wakanda_v9'); N = int(sys.argv[1]) if len(sys.argv) > 1 else 600
W = sim_wakanda.Wakanda; om = W.main
def run(d, never):
    core.REPEAT = 0.5 if never else 0.0              # realistic denial: T'Challa answered with 50% chance each opponent round, recast as mana allows
    try: R, st = sim_wakanda.run(d, C, N, 13, 'mix')
    finally: core.REPEAT = 0.0
    return [100.0 * (g[0] <= 8) + 50.0 * g[1] for g in R.games]
def ci(x): m = sum(x) / len(x); sd = math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1)); h = 1.96 * sd / math.sqrt(len(x)); return '%+5.1f [%+5.1f,%+5.1f]' % (m, m - h, m + h)
B = {w: run(D, w) for w in (False, True)}
print('base score normal %.1f | removed 50%% of rounds %.1f' % (sum(B[False]) / N, sum(B[True]) / N), flush=True)
for c in ['Nettlecyst', 'Captain America, Liberator', 'Armored Skyhunter', "Swordsman's Steel", 'Shuri, the Black Panther', "Commander's Plate", 'Lightning Greaves', 'Mother of Runes', 'Giver of Runes', 'Clever Concealment', 'Reprieve', "Shuri's Fabricator"]:
    d = list(D); d[d.index('Lotus Petal')] = c
    r = {w: run(d, w) for w in (False, True)}
    print('%-28s normal %s   removed 50%% %s' % (c, ci([a - b for a, b in zip(r[False], B[False])]), ci([a - b for a, b in zip(r[True], B[True])])), flush=True)
