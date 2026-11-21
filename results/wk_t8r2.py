import os,sys,json,re,time
S='/tmp/claude-0/-home-claude/548f5c14-d2c6-572e-badc-45fe0548e2bf/scratchpad/'
__file__=S+'mtg-engine/engine/oneoff_wakanda/wk_b2.py'
os.chdir(os.path.dirname(__file__)); sys.path.insert(0,os.path.dirname(__file__))
exec(open(__file__).read().split('t0 = time.time()')[0])
sys.path.insert(0,'../../tools'); import decklist as DL
U,i=DL.universe()
import csv,collections
own=collections.Counter(); used=collections.Counter()
for r in csv.DictReader(open(S+'mtg-engine/inventory/collection.csv')):
    if r['card'].lower() in i: own[U[i[r['card'].lower()]]['name']]+=int(r['real'] or 0)+int(r['proxy_printed'] or 0)
for r in csv.DictReader(open(S+'mtg-engine/inventory/allocations.csv')):
    if r['source']=='have' and r['card'].lower() in i: used[U[i[r['card'].lower()]]['name']]+=int(r['qty'])
free={n:1 for n in own if own[n]>used[n]}
ej=json.load(open(S+'b2/edh/tchalla-the-black-panther.json'))
for cl in ej['container']['json_dict']['cardlists']:
    for cv in cl['cardviews']:
        if cv.get('num_decks',0)/max(1,cv.get('potential_decks',1))>=0.12 and cv['name'].lower() in i: free.setdefault(U[i[cv['name'].lower()]]['name'],0)
D=json.load(open(S+'b2/wk_t8.json'))['deck']
for c in ['Eladamri\'s Call','Leyline Axe']: inject(c)
for c in ['Sylvan Tutor',"Summoner's Pact"]: inject(c)
bad=lambda n: re.search(r'monarch|initiative',(U[i[n.lower()]]['text'] or '').lower())
cand=[n for n in free if set(U[i[n.lower()]]['ci'])<=set('GW') and n not in D and not U[i[n.lower()]].get('gc') and 'Land' not in U[i[n.lower()]]['type'] and not bad(n)]
for c in cand:
    try: inject(c)
    except Exception: pass
cand=[c for c in cand if c in m.C]+['Plains','Forest']
def pod(d,N,s):
    K,_=m.run(d,cmd,N,seed=s,mode='pod'); return P.cum(K,8)+P.podwin(K)/2
t0=time.time(); base=pod(D,3000,1301); loo=[]
for c in dict.fromkeys(D):
    if c==cmd or m.land(c): continue
    d=list(D); d[d.index(c)]='BLANK'; loo.append((round(base-pod(d,3000,1301),1),c))
loo.sort(); print('LOO bottom',loo[:10],flush=True)
slot=loo[0][1]; b0=pod(D,1500,1302); sc=[]
for c in cand:
    d=list(D); d[d.index(slot)]=c; sc.append((pod(d,1500,1302),c))
sc.sort(reverse=True); print('screen',[(round(v-b0,1),c) for v,c in sc[:15]],flush=True)
top=[c for v,c in sc[:8]]; cur=list(D); acc=[]
for s in [c for v,c in loo[:6]]:
    B=pod(cur,5000,1303); best=None
    for c in top:
        if c in cur and c not in ('Plains','Forest'): continue
        d=list(cur); d[d.index(s)]=c; v=pod(d,5000,1303)
        if best is None or v>best[0]: best=(v,c)
    if best and best[0]-B>=2.5: cur[cur.index(s)]=best[1]; acc.append((s,best[1],round(best[0]-B,1))); print('ACCEPT',acc[-1],flush=True)
    else: print('keep',s,best and (round(best[0]-B,1),best[1]),flush=True)
fin={}
for k,x in (('v4',D),('v5',cur)):
    K,_=m.run(x,cmd,12000,seed=1404,mode='pod'); G,_=m.run(x,cmd,12000,seed=1405,mode='gold'); fin[k]=dict(pod_T8=P.cum(K,8),pod_T10=P.cum(K,10),pod_T12=P.cum(K,12),pod_win=round(P.podwin(K),1),gold_T8=P.cum(G,8))
json.dump(dict(loo=loo,screen=[(round(v-b0,1),c) for v,c in sc[:40]],accepted=acc,fin=fin,deck=cur),open(S+'b2/wk_t8r2.json','w'),indent=1)
print('FIN',fin,round(time.time()-t0))
