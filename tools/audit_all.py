"""One-command engine audit (29 Nov). For every adopted deck: rules fixtures + certification, the invariant checker, the summoning-sickness
checker, the turn-6 house-rule checker (both tables), hash-seed determinism, then the number-drift check. Prints only what needs a look.
python3 tools/audit_all.py [games per check]"""
import sys, os, subprocess, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); ENG = os.path.join(ROOT, 'engine')
sys.path.insert(0, HERE); from regress import DECKS
N = sys.argv[1] if len(sys.argv) > 1 else '200'
def run(args, env=None, tool=True):
    e = dict(os.environ, POD='1', **(env or {}))
    return subprocess.run([sys.executable] + ([os.path.join(HERE, args[0])] + args[1:] if tool else args), cwd=ENG, env=e, capture_output=True, text=True).stdout
LEGAL = ('FOREIGN', 'life > 500', 'HAND >30', 'DUP on_enter', 'DUP resolve', 'DUP saga', 'DUP ragavan', 'winota_trigger', 'Mishra', 'Nexus', 'pay < main',
         'Repurposing Bay', 'Dryad Arbor', 'engine < main < _run | Arcum', 'engine < resolve < main | Arcum', 'Lightning Greaves', 'Silver Myr', 'Encroaching Mycosynth', 'Tezzeret', 'Myr Convert')   # explained in the audit commits: steals, tapped-and-attacking, payment bookkeeping, lands returned tapped, Hall of the Bandit Lord haste
issues = 0
for mod, deck in DECKS:
    print('==', deck)
    c = run(['cert.py', '../decks/' + deck], tool=False); print('  ' + c.splitlines()[0])
    if 'GATE: BLOCKED' in c or re.search(r'fixtures (\d+)/(\d+)', c) and len(set(re.search(r'fixtures (\d+)/(\d+)', c).groups())) > 1: issues += 1
    for t in ('0', '1'):
        for tool in ('invariants.py', 'sick_check.py', 'turn6_check.py', 'mana_check.py'):
            out = run([tool, deck, mod, N], {'SHERA': t})
            bad = [l for l in out.splitlines()[1:] if l.strip() and not any(x in l for x in LEGAL) and ('BEFORE' in l if tool == 'turn6_check.py' else True) and 'turn 6+' not in l
                   and not (tool == 'mana_check.py' and (' checks' in l or 'e.g.' in l))]
            for l in bad: print('  [%s %s] %s' % ('shera' if t == '1' else 'krenko', tool, l.strip())); issues += 1
    a = run([sys.executable, '-c', "import sys;sys.path.insert(0,'.');import core,importlib;M=importlib.import_module('%s');D,C=core.load('../decks/%s');K,_=core.run(D,C,M.MOD,150,1,'pod');print(core.cum(K,8),K.pw)" % (mod, deck)], {'PYTHONHASHSEED': '0'}, tool=False)
    b = run([sys.executable, '-c', "import sys;sys.path.insert(0,'.');import core,importlib;M=importlib.import_module('%s');D,C=core.load('../decks/%s');K,_=core.run(D,C,M.MOD,150,1,'pod');print(core.cum(K,8),K.pw)" % (mod, deck)], {'PYTHONHASHSEED': '9'}, tool=False)
    if a != b: print('  NOT DETERMINISTIC across hash seeds:', a.strip(), '|', b.strip()); issues += 1
r = subprocess.run([sys.executable, os.path.join(HERE, 'regress.py')], cwd=ENG, capture_output=True, text=True); print(r.stdout.rstrip())
if r.returncode: issues += 1
print('\nAUDIT:', 'CLEAN' if not issues else '%d item(s) to look at' % issues)
