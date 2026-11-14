import os,sys,json
__file__='/tmp/claude-0/-home-claude/548f5c14-d2c6-572e-badc-45fe0548e2bf/scratchpad/mtg-engine/engine/oneoff_wakanda/wk_b2.py'
os.chdir(os.path.dirname(__file__)); sys.path.insert(0,os.path.dirname(__file__))
exec(open(__file__).read().split('t0 = time.time()')[0])
sys.path.insert(0,'../../tools'); import decklist as DL
U,i=DL.universe()
PL=json.load(open('/tmp/claude-0/-home-claude/548f5c14-d2c6-572e-badc-45fe0548e2bf/scratchpad/b2/pool.json')); free=PL['free']
J=json.load(open('/tmp/claude-0/-home-claude/548f5c14-d2c6-572e-badc-45fe0548e2bf/scratchpad/b2/wk_joint.json'))['joint_deck']
cand=[n for n in free if set(U[i[n.lower()]]['ci'])<=set('GW') and n not in J and not U[i[n.lower()]].get('gc') and 'Land' not in U[i[n.lower()]]['type']]
known=[c for c in cand if c in m.C or c in POOL]
print(len(cand),'free GW nonland; sim-known',len(known)); print(sorted(set(cand)-set(known))[:200])
import time
for c in cand: 
    try: inject(c)
    except Exception as e: pass
cand=[c for c in cand if c in m.C]
D=list(J); t0=time.time()
base=pod(D,3000,1111)
loo=[]
for c in dict.fromkeys(D):
    if c==cmd or m.land(c): continue
    d=list(D); d[d.index(c)]='BLANK'; loo.append((round(base-pod(d,3000,1111),1),c))
loo.sort(); print('LOO bottom',loo[:12],flush=True)
slot=loo[0][1]; sc=[]
for c in cand:
    d=list(D); d[d.index(slot)]=c; sc.append((pod(d,1500,1112),c))
d=list(D); b2=pod(d,1500,1112)
sc.sort(reverse=True); print('screen base',b2,'top',[(round(v-b2,1),c) for v,c in sc[:20]],flush=True)
top=[c for v,c in sc[:12]]
acc=[]; cur=list(D)
for s in [c for v,c in loo[:8]]:
    B=pod(cur,6000,1113); best=None
    for c in top:
        if c in cur: continue
        d=list(cur); d[d.index(s)]=c; v=pod(d,6000,1113)
        if best is None or v>best[0]: best=(v,c)
    if best and best[0]-B>=2.0:
        cur[cur.index(s)]=best[1]; acc.append((s,best[1],round(best[0]-B,1))); print('ACCEPT',acc[-1],flush=True)
    else: print('keep',s,round((best[0]-B) if best else 0,1),best and best[1],flush=True)
fin={k:dict(pod=P.cum(m.run(x,cmd,12000,seed=1114,mode='pod')[0],12),gold=gold(x,12000,1115)) for k,x in (('before',D),('after',cur))}
json.dump(dict(loo=loo,screen=sc[:40],accepted=acc,fin=fin,deck=cur),open('/tmp/claude-0/-home-claude/548f5c14-d2c6-572e-badc-45fe0548e2bf/scratchpad/b2/wk_pool.json','w'),indent=1)
print('FIN',fin,time.time()-t0)
