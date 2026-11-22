import sys, importlib, core
deck, mod = sys.argv[1], sys.argv[2]
M = importlib.import_module(mod); D, C = core.load(deck)
base = dict(core.PROF['pod'])
def go(tag, **kw):
    core.PROF['pod'] = dict(base, **kw)
    K, ST = core.run(D, C, M.MOD, 2000, 77, 'pod')
    print(f"{deck:18s} {tag:12s} T8 {core.cum(K,8):5.1f} T10 {core.cum(K,10):5.1f} pod {core.podwin(K):5.1f}", flush=True)
go('pod')
go('no_cmdrem', cmd=0); go('no_wipe', wipe=0); go('no_stop', stop=0); go('no_engine', engine=0); go('no_block', block=False)
core.PROF['pod']=base
K,_=core.run(D,C,M.MOD,2000,77,'gold'); print(f"{deck:18s} {'gold':12s} T8 {core.cum(K,8):5.1f} T10 {core.cum(K,10):5.1f}")
