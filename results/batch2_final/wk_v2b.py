import os,sys,json
__file__='/tmp/claude-0/-home-claude/548f5c14-d2c6-572e-badc-45fe0548e2bf/scratchpad/mtg-engine/engine/oneoff_wakanda/wk_b2.py'
os.chdir(os.path.dirname(__file__)); sys.path.insert(0,os.path.dirname(__file__))
exec(open(__file__).read().split('t0 = time.time()')[0])
for c in ['Sylvan Tutor',"Summoner's Pact"]: inject(c)
J=json.load(open('/tmp/claude-0/-home-claude/548f5c14-d2c6-572e-badc-45fe0548e2bf/scratchpad/b2/wk_joint.json'))['joint_deck']
A=list(J); A[A.index("Umezawa's Jitte")]='Sylvan Tutor'
B=list(A); B[B.index("Commander's Plate")]="Summoner's Pact"
out={}
for k,d in (('before',J),('+Sylvan Tutor',A),('+Sylvan Tutor +Summoner\'s Pact',B)):
    K,_=m.run(d,cmd,16000,seed=1201,mode='pod'); out[k]=dict(pod=P.cum(K,12),gold=gold(d,16000,1202),pod_win=round(P.podwin(K),1)); print(k,out[k],flush=True)
json.dump(dict(out=out,A=A,B=B),open('/tmp/claude-0/-home-claude/548f5c14-d2c6-572e-badc-45fe0548e2bf/scratchpad/b2/wk_v2b.json','w'),indent=1)
