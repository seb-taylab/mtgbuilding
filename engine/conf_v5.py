import core, sim_vivi as V
D,C=core.load('vivi_v4')
def sw(d,a,b): d=list(d); d[d.index(a)]=b; return d
A=sw(D,'Counterspell','Borne Upon a Wind'); B=sw(D,'Rapid Hybridization','Thought Vessel'); AB=sw(A,'Rapid Hybridization','Thought Vessel')
for name,d in (('v4',D),('+Borne',A),('+Vessel',B),('both',AB)):
    r=[]
    for sd in (5151,6262):
        K,ST=core.run(d,C,V.MOD,3000,sd,'pod'); r.append((core.cum(K,8),core.cum(K,12),core.podwin(K),ST.get('protected',0)))
    print(name,[round(sum(x[i] for x in r)/len(r),2) for i in range(4)],flush=True)
