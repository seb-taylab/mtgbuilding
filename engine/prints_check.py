"""For one deck: every batch-2 printed card vs a basic land in its slot (paired seeds, pod mode). Prints value = drop in win-by-T12 and pod win."""
import sys, os, json, csv, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core, importlib
deck, modname, tab, basic, N = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
mod = importlib.import_module(modname)
d, c = core.load(deck)
alloc = list(csv.DictReader(open(os.path.join(os.path.dirname(__file__), '..', 'inventory', 'allocations.csv'))))
prints = sorted({r['card'] for r in alloc if r['deck'] == tab and r['source'] == 'batch 2 print'})
def score(dd):
    K, _ = mod.run(dd, c, N, 4242, 'pod'); return core.cum(K, 12), core.podwin(K)
base = score(d); out = {'base': base, 'cards': {}}
print(tab, 'base', base, flush=True)
INTER = re.compile(r'counter target|destroy target|exile target|return target|can\'t cast|protection', re.I)
for p in prints:
    if p not in d: continue
    dd = list(d); dd[dd.index(p)] = basic
    s = score(dd); out['cards'][p] = dict(t12=round(base[0] - s[0], 1), podwin=round(base[1] - s[1], 1), interaction=bool(INTER.search(core.card(p)['text'] or '')))
    print(p, out['cards'][p], flush=True)
json.dump(out, open(os.path.join(os.path.dirname(__file__), '..', 'results', f'prints_{deck}.json'), 'w'), indent=1)
print('done')
