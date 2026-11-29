"""Does deck B beat deck A whatever my assumptions are?  python3 robust.py <deckA> <deckB> <sim module> [games]
Re-runs the paired comparison in each 'world' (one assumption halved or doubled at a time) and prints the gain with its 95% range.
A swap set is ROBUST only if the gain is above zero in every world.
BENV="KEY=VAL,KEY2=VAL" (owner, 27 Nov): B is played with these pilot settings on top - so A and B can be the SAME list played two
ways (a piloting test). B's games run in their own process, because the sims read their pilot settings once, at import; the shuffles
are the same seeds as A's, so the comparison stays paired."""
import sys, os, subprocess, json
a, b, m = sys.argv[1:4]; N = sys.argv[4] if len(sys.argv) > 4 else '6000'
if not os.environ.get('_CHILD'):
    import cert; cert.require(a, 'robust baseline'); cert.require(b, 'robust challenger')     # v16 A0.0 fail closed
if os.environ.get('_CHILD'):
    import math, importlib, core
    mod = importlib.import_module(m); A, cmd = core.load(a); B, cmdB = core.load(b); n = int(N)   # 29 Nov: B plays with ITS commander (was A's - a commander swap compared A with itself)
    import fastrun                                         # cached chunks: the incumbent's games in each world are reused by every later challenger
    os.environ['JOBS'] = '1'; fastrun.JOBS = 1             # the worlds already run in parallel
    def g(d, c=None):
        r = fastrun.rows(mod, d, c or cmd, 60606, n); return [x[0] for x in r], (round(100 * sum(1 for x in r if x[0] >= 100) / len(r), 1), round(sum(x[1] for x in r) / len(r), 1))
    if os.environ.get('_ROWS'):                            # grandchild: B's rows under its pilot settings
        print(json.dumps(g(B, cmdB))); sys.exit()
    x, KA = g(A)
    if os.environ.get('BENV'):
        extra = dict(kv.split('=', 1) for kv in os.environ['BENV'].split(','))
        env = dict(os.environ, _ROWS='1', **extra); env.pop('BENV')
        y, KB = json.loads(subprocess.run([sys.executable, __file__, a, b, m, N], env=env, capture_output=True, text=True).stdout.strip().split('\n')[-1])
    else: y, KB = g(B, cmdB)
    n = min(len(x), len(y)); d = [q - p for p, q in zip(x, y)]; mu = sum(d) / n; se = math.sqrt(sum((v - mu) ** 2 for v in d) / (n - 1) / n)
    print(json.dumps(dict(gain=round(mu, 2), lo=round(mu - 1.96 * se, 2), hi=round(mu + 1.96 * se, 2), A=KA, B=KB))); sys.exit()
W = [('base', {}), ('answers worth less', {'IVAL': '0.2'}), ('answers worth more', {'IVAL': '0.6'}), ('locks worth less', {'LOCK': '0.25'}), ('locks worth more', {'LOCK': '1.0'}),
     ('few must-answer threats', {'MUSTP': '0.15'}), ('many must-answer threats', {'MUSTP': '0.6'}), ('no control value at all', {'IVAL': '0'}), ('pilot holds answer mana', {'HOLDMANA': '1'}),
     ('fast pod (they kill 1 turn sooner)', {'DSHIFT': '-1'}), ('slow pod (1 turn later)', {'DSHIFT': '1'}),
     ('table always focuses us', {'MODE': 'arch'}), ('table ignores us', {'MODE': 'pod'}),
     ('threat-heavy pod, answers matter', {'MUSTP': '0.6', 'IVAL': '0.6'})]
if os.environ.get('POD') == '1' and os.environ.get('POD2', '1') == '1':
    # pod model v2 (opponents' threat boards): the situations are the things we are actually unsure of in that model
    W = [('base', {}),
         ('Krenko answered early less often', {'KHANDI': '0.3'}), ('Krenko never answered early', {'KHANDI': '0'}),
         ('Sephiroth answered from turn 6', {'SEPHFREE': '6'}), ('open politics (all answer all)', {'POL': 'open'}),
         ('attacks come at us more', {'ATKUS': '0.8,0.7,0.4'}), ('attacks come at us less', {'ATKUS': '0.4,0.3,0.15'}),
         ('opponents never hit each other', {'XDMG': '0'}), ('removed pieces come back fast', {'IVAL': '0.2'}),
         ('fast pod (they develop a turn sooner)', {'DSHIFT': '-1'}), ('slow pod (a turn later)', {'DSHIFT': '1'}),
         ('table always focuses us', {'MODE': 'arch'}), ('table ignores us', {'MODE': 'pod'}),
         ('our answers fire freely', {'ANSTHR': '2'}),
         ('pod hits us 2.5x harder (Forge pressure)', {'DMGUS': '2.5'}),
         ('She-Ra in Krenko\'s seat (EDHREC combo sample)', {'SHERA': '1', 'SHERAGUAR': '0'}),             # owner, 29 Nov: the Krenko player's alternate deck
         ('She-Ra with a line in her opening hand', {'SHERA': '1', 'SHERAGUAR': '1'})]     # owner, 27 Nov: a change must also hold if Forge is right about the pressure
from concurrent.futures import ThreadPoolExecutor
def one(item):
    name, env = item
    return name, json.loads(subprocess.run([sys.executable, __file__, a, b, m, N], env=dict(os.environ, _CHILD='1', **env), capture_output=True, text=True).stdout.strip().split('\n')[-1])
ok = True
if os.environ.get('WORLDS'): W = [w for w in W if any(x in w[0] for x in os.environ['WORLDS'].split('|'))]   # a subset, for checks (the gate always runs all)
with ThreadPoolExecutor(int(os.environ.get('JOBS', os.cpu_count() or 2))) as ex:    # the worlds run in parallel, printed in order
    res = []
    for name, r in ex.map(one, W):
        res.append((name, r))
        ok &= r['lo'] > 0; print(f"{name:38s} gain {r['gain']:6.2f} [{r['lo']:6.2f},{r['hi']:6.2f}]  A T8/pw {r['A']}  B T8/pw {r['B']}", flush=True)
# Second opinion (29 Nov audit, reported only - adoption still needs the strict rule above): the 17 situations share seeds and decks, so 17
# separate 'clearly above zero' tests reject sound changes by chance (Winota v14: three runs, one borderline world each time). This reading
# asks instead: clearly positive in the base situation, positive in every situation, and clearly negative in none.
if res:
    base = res[0][1]; neg = [n for n, r in res if r['hi'] < 0]; low = [n for n, r in res if r['gain'] <= 0]
    so = base['lo'] > 0 and not neg and not low
    print('SECOND OPINION:', 'PASS' if so else 'FAIL', '(base %+.2f [%+.2f], worst %s %+.2f, clearly negative: %s)' % (
        base['gain'], base['lo'], min(res, key=lambda x: x[1]['gain'])[0].strip(), min(r['gain'] for _, r in res), ', '.join(neg) or 'none'))
print('ROBUST' if ok else 'NOT ROBUST in every world', a, '->', b, ('played with ' + os.environ['BENV']) if os.environ.get('BENV') else '')
