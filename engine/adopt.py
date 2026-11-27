"""One-command adoption check: python3 adopt.py <old deck> <new deck> <sim module> [games]
1. What changed (cuts / adds) and each new card's text.
2. Drawbacks the sim does not charge (core.gift) - each must be read and listed in OKFLAG="Card|Card" before adoption.
3. Answer count old vs new (removal, counters, removal bodies, locks) - fewer is allowed, but it is shown.
4. Legality, Game Changers and Spellbook combos (tools/check_all.py --combos).
5. The 15-situation test (robust.py).
Verdict: ADOPT only if 4 passes, 5 is ROBUST and every flag is read; otherwise REVIEW or REJECT with the reason."""
import sys, os, re, json, subprocess, collections
import core
old, new, m = sys.argv[1:4]; N = sys.argv[4] if len(sys.argv) > 4 else '4000'
HERE = os.path.dirname(os.path.abspath(__file__))
A, _ = core.load(old); B, C = core.load(new)
import cert                                   # v16 A0.0: both lists must be 100/100 certified before any competitive comparison (fail closed)
cert.require(old, 'adoption baseline'); cert.require(new, 'adoption challenger')
cuts = list((collections.Counter(A) - collections.Counter(B)).elements()); adds = list((collections.Counter(B) - collections.Counter(A)).elements())
print('CUT:', cuts); print('ADD:', adds)
for n in adds:
    c = core.card(n); print(f"  {c['name']} | {c.get('cost') or c.get('mana_cost')} | {c['type']} | {(c['text'] or '').replace(chr(10), ' / ')[:260]}")
ok = set(filter(None, os.environ.get('OKFLAG', '').split('|')))
flags = [(n, core.gift(n)) for n in dict.fromkeys(adds) if core.gift(n)]
for n, f in flags: print(f"FLAG {n}: '{f}' is not charged by the sim", '(read: OK)' if n in ok else '(NOT READ)')
def answer(n):
    t = core.card(n)['text'] or ''
    try: c = core.ctl(n); lock = any((sum(x) if hasattr(x, '__len__') else x) for x in c)
    except Exception: lock = False
    return bool(core.Game.REMOVAL.search(t)) or lock or bool(re.search(r'counter target', t, re.I))
na, nb = sum(map(answer, A)), sum(map(answer, B))
print(f'ANSWERS (removal, counters, locks): {na} -> {nb}' + ('   (fewer: the 15-situation test has to carry it)' if nb < na else ''))
import importlib
st = importlib.import_module(m).run(B, C, 1500, 5, 'mix')[1]           # does each new tutor find something? (Pattern Matcher, Call the Gatewatch)
dead = []
for n in dict.fromkeys(adds):
    hit, miss = st.get('tut:' + n, 0), st.get('miss:' + n, 0)
    if hit + miss: print(f'TUTOR {n}: finds a card {100 * hit / (hit + miss):.0f}% of casts'); dead += [n] if hit < miss else []
r = subprocess.run([sys.executable, os.path.join(HERE, '..', 'tools', 'check_all.py'), new, '--combos'], capture_output=True, text=True).stdout
legal = '"verdict": "PASS"' in r; print('LEGALITY / GC / COMBOS:', 'PASS' if legal else 'FAIL\n' + r[-1500:])
rob = subprocess.run([sys.executable, os.path.join(HERE, 'robust.py'), old, new, m, N], capture_output=True, text=True, cwd=HERE, env={k: v for k, v in os.environ.items() if k != 'WORLDS'}).stdout   # the gate always runs every situation
print(rob.rstrip()); robust = rob.strip().split('\n')[-1].startswith('ROBUST')
unread = [n for n, _ in flags if n not in ok]
v = 'REJECT: ' + ('fails legality/combo check' if not legal else 'gain not above zero in every situation') if not (legal and robust) else \
    ('REVIEW: tutors that usually find nothing: ' + ', '.join(dead)) if dead else \
    ('REVIEW: read the flagged cards, then re-run with OKFLAG="' + '|'.join(unread) + '"' if unread else 'ADOPT')
print('VERDICT:', v, old, '->', new)
