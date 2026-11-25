"""Which of v10's swaps fail when the table always focuses us? Undo one swap at a time (v10 minus that swap) in MODE=arch. DIAGNOSTIC."""
import math, core, sim_wakanda
A, C = core.load('../decks/wakanda_v10'); N = 2500
SW = [("Swordsman's Steel", 'Brightglass Gearhulk'), ("Bilbo's Ring", 'Generous Gift'), ('Nettlecyst', 'Dispatch'), ('Forest', 'Vanquish the Horde'), ('Forest', "Orim's Chant")]
def rows(d): R, _ = core.run(d, C, sim_wakanda.MOD, N, 60606, 'arch'); return [100.0 * (g[0] <= 8) + 50.0 * g[1] for g in R.games]
def ci(x): m = sum(x) / len(x); sd = math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1)); h = 1.96 * sd / math.sqrt(len(x)); return '%+5.2f [%+5.2f,%+5.2f]' % (m, m - h, m + h)
B = rows(A)
for new, old in SW:
    d = list(A); d[d.index(new)] = old
    print('undo %-20s -> %-22s value of the swap when focused: %s' % (new, old, ci([b - x for b, x in zip(B, rows(d))])), flush=True)
