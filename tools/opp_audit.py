"""Audit: how much of each opponent list the pod model actually plays (29 Nov). A card counts as modelled if the pod gives it a role:
a threat score (KEY), mana (ROCK), an interaction entry (pod.CARDS), or a named mention in its opponent class / pod.py. Everything else is a
card the opponent draws and casts for no effect. python3 tools/opp_audit.py"""
import sys, os, re, inspect
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
import core, threats, pod
src = open('threats.py').read() + open('pod.py').read()
for cls, lst in ((threats.Krenko, 'B3_krenko_mob_boss'), (threats.Sephiroth, 'B3_sephiroth_fabled_soldier'), (threats.Yshtola, 'B3_yshtola_nights_blessed'), (threats.Shera, 'B3_shera_sample')):
    cards = [c for c in threats.deck_list(lst) if not threats.is_land(c)]
    key = set(cls.KEY); inter = {n.split('#')[0] for n in pod.CARDS}
    rows = []
    for c in dict.fromkeys(cards):
        why = 'KEY' if c in key else 'ROCK' if c in threats.ROCK else 'interaction' if c in inter else 'named' if c in src else ''
        rows.append((c, why))
    un = [c for c, w in rows if not w]
    print('%-12s nonland %3d | modelled %3d (%.0f%%) | does nothing: %d' % (cls.__name__, len(rows), len(rows) - len(un), 100 * (len(rows) - len(un)) / len(rows), len(un)))
    print('   ', ', '.join(un[:60]))
