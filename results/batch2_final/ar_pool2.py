import json, time
exec(open('ar_b2.py').read().split("t0 = time.time()")[0])
V = json.load(open('../b2/ar_joint.json'))['decks']['drop 5 weakest']
for c in ['Blightsteel Colossus','Thopter Spy Network','Everflowing Chalice','Sai, Master Thopterist','Helm of the Host','Mycosynth Lattice','Darksteel Forge']: ensure(c)
def full(d): return dict(disrupt_T12=round(wr(d, 12000, 704), 1), no_synth=round(ns(d, 12000, 705), 1), gold_T10=round(wr(d, 12000, 706, 'gold', 10), 1))
A1 = list(V); A1[A1.index("Agatha's Soul Cauldron")] = 'Blightsteel Colossus'; A1[A1.index('Citanul Flute')] = 'Thopter Spy Network'
A2 = list(A1); A2[A2.index('Skateboard')] = 'Everflowing Chalice'
A3 = list(A2); A3[A3.index('Clock of Omens')] = 'Sai, Master Thopterist'
A4 = list(A3); A4[A4.index('Crashing Drawbridge')] = 'Helm of the Host'
out = {}
for k, d in (('v5.1', V), ('+Blightsteel +Thopter Spy Network', A1), ('+ Everflowing Chalice', A2), ('+ Sai', A3), ('+ Helm of the Host', A4)):
    out[k] = full(d); print(k, out[k], flush=True)
json.dump(dict(out=out, decks=dict(A1=A1, A2=A2, A3=A3, A4=A4)), open('../b2/ar_pool2.json', 'w'), indent=1)
