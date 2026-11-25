import sys, math; sys.path.insert(0,'.')
import core, sim_wakanda as mod
D,C=core.load('../decks/wakanda_v9'); N=1500
def rows(d):
    R,st=mod.run(d,C,N,33,'mix'); return [100.0*(g[0]<=8)+50.0*g[1] for g in R.games], R
def ci(x): m=sum(x)/len(x); sd=math.sqrt(sum((v-m)**2 for v in x)/(len(x)-1)); h=1.96*sd/math.sqrt(len(x)); return round(m,2),round(m-h,2),round(m+h,2)
B,_=rows(D)
for rep in [core.BLANK,'Plains','Aetherflux Reservoir','Arcane Signet']:
    d=list(D); d[d.index('Lotus Petal')]=rep; X,_=rows(d)
    print('Petal vs',rep, ci([a-b for a,b in zip(B,X)]), flush=True)
