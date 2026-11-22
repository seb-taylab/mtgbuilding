import core, sim_landfall as L
core.KEEP_MODE='smart'
D, C = core.load('aesi_landfall_v5')
d2 = list(D); d2[d2.index('Tatyova, Steward of Tides')] = 'Entish Restoration'
for name,d in (('v5',D),('Entish>Tatyova',d2)):
    r=[]
    for sd in (9101,9202):
        K,_=core.run(d,C,L.MOD,3000,sd,'pod'); r.append((core.cum(K,8),core.cum(K,12),core.podwin(K)))
    print(name,[round(sum(x[i] for x in r)/len(r),1) for i in range(3)],flush=True)
