"""For every card the model handles by name: the card's text next to the code lines that mention it."""
import sys, re, core
from core import card
deck, modname = sys.argv[1], sys.argv[2]; D, C = core.load(deck)
files = {modname: open(modname + '.py').read().split('\n'), 'core': open('core.py').read().split('\n'), 'base': open('base.py').read().split('\n')}
for n in dict.fromkeys(D):
    if 'Basic' in card(n)['type']: continue
    hits = []
    for f, L in files.items():
        for i, l in enumerate(L):
            if n in l or n.replace("'", "\\'") in l:
                j = l.find(n.split("'")[0]); hits.append('%s:%d %s' % (f[:5], i + 1, l.strip()[max(0, j - 70):j + 150]))
    if hits:
        print('##', n, card(n)['cost'], '|', (card(n)['text'] or '').replace('\n', ' / ')[:260])
        for h in hits[:4]: print('     ', h[:235])
