import json, core, sim_korvold as K
D, C = core.load('korvold'); D[D.index('Savage Lands')] = 'Luxury Suite'
cuts = ['Bastion of Remembrance', 'Juri, Master of the Revue', 'Awakening Zone', 'Black Market Connections']
P = {'Exoskeleton': ['Grafted Exoskeleton'], 'Embercleave+Exoskeleton': ['Embercleave', 'Grafted Exoskeleton'],
     'Embercleave+Exo+SoFF': ['Embercleave', 'Grafted Exoskeleton', 'Sword of Feast and Famine'], 'Embercleave+Exo+SoFF+SoFI': ['Embercleave', 'Grafted Exoskeleton', 'Sword of Feast and Famine', 'Sword of Fire and Ice']}
out = {}
for k, adds in P.items():
    d = list(D)
    for c, a in zip(cuts, adds): d[d.index(c)] = a
    Kp, _ = K.run(d, C, 5000, 4141, 'pod'); G, _ = K.run(d, C, 5000, 4142, 'gold')
    out[k] = dict(pod_T8=core.cum(Kp, 8), pod_T10=core.cum(Kp, 10), pod_T12=core.cum(Kp, 12), pod_win=core.podwin(Kp), gold_T8=core.cum(G, 8)); print(k, out[k], flush=True)
json.dump(out, open('../results/korv_pkg.json', 'w'), indent=1)
