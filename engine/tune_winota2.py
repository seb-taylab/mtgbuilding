import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core, sim_winota as W
D, C = core.load('winota_v2')
CUTS = ['Own the Day', 'Black Widow, Agile Avenger', 'Thalia, Heretic Cathar', 'Imperial Recruiter', 'Recruiter of the Guard', 'Gingerbrute', 'Professional Face-Breaker', 'Boromir, Warden of the Tower', 'Archivist of Oghma']
CANDS = ['Flare of Fortitude', "Tibalt's Trickery", 'Boros Signet', 'Springleaf Drum', 'Goldhound', 'Phoenix Chick', 'Cathartic Reunion', 'Basalt Monolith']
def obj(d, N, s): K, _ = W.run(d, C, N, s, 'pod'); return core.cum(K, 8) + core.podwin(K) / 2
cur = list(D); acc = []
for cut in CUTS:
    if cut not in cur: continue
    B = obj(cur, 4000, 1703); best = None
    for c in CANDS:
        if c in cur: continue
        dd = list(cur); dd[dd.index(cut)] = c; v = obj(dd, 4000, 1703)
        if best is None or v > best[0]: best = (v, c)
    if best and best[0] - B >= 2.5: cur[cur.index(cut)] = best[1]; acc.append((cut, best[1], round(best[0] - B, 1))); print('ACCEPT', acc[-1], flush=True)
    else: print('keep', cut, best and (round(best[0] - B, 1), best[1]), flush=True)
fin = {}
for k, d in (('before', D), ('after', cur)):
    K, _ = W.run(d, C, 10000, 1909, 'pod'); G, _ = W.run(d, C, 10000, 1910, 'gold')
    fin[k] = dict(pod_T8=core.cum(K, 8), pod_T10=core.cum(K, 10), pod_T12=core.cum(K, 12), pod_win=core.podwin(K), gold_T8=core.cum(G, 8))
print('FIN', fin)
json.dump(dict(accepted=acc, fin=fin, deck=cur, cmd=C), open('../results/tune_winota2.json', 'w'), indent=1)
