"""How fast does the assumed She-Ra deck assemble its lock with no interaction from us? python3 tools/shera_solo.py [games]"""
import sys, os, random, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
os.environ['SHERA'] = '1'; os.environ['POD'] = '1'
import core, sim_landfall as M, pod
N = int(sys.argv[1]) if len(sys.argv) > 1 else 400
D, C = core.load('../decks/aesi_landfall_v12'); live = collections.Counter(); first = collections.Counter()
for i in range(N):
    g = core.Game(D, C, M.MOD, random.Random(i), 'pod'); g.hand = []; g.lib = []        # we do nothing: an empty seat
    o = g.pod.opp[0]
    for T in range(1, 12):
        g.T = T; g.pool_left = 0
        for k in range(3):
            if not g.pod.opp[k].dead: g.pod.cur_k = k; g.pod.opp[k].step()
        if o.live_lock(): first[T] += 1; break
cum = 0
for T in range(1, 12): cum += first[T]; print('T%-2d lock live by now: %5.1f%%' % (T, 100 * cum / N))
