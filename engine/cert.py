"""Full-deck certification gate (v16 charter A0.0) — fail closed.

Every one of the 100 slots must map to a card certificate for this deck context before the deck may be scored
competitively (baseline, leave-one-out, search, robust test, adoption). A card certificate passes only when all four
dimensions pass:
  1 RULES        Oracle text unchanged since adjudication (sha256), colour identity legal, not banned; Game Changer count checked per deck
  2 EXECUTION    every Oracle clause is HANDLED (code reference + passing fixtures) or INAPPLICABLE (written reason); no GAP
  3 USAGE        roles and the pilot rule are written down, with at least one passing fixture
  4 INTERACTIONS each listed interaction has a status and passing fixtures (an empty list must be stated as 'none reachable')
Ledger:   ../cert/ledger_<deck>.json   (written by hand after adjudication; never generated from the engine's own reading)
Fixtures: cert_fixtures.py             (expected outcomes written from Oracle text before looking at the handler)
Limitation recorded in every report: the adjudicator (Claude) also wrote the engine - this is not an independent review.

python3 cert.py <deck_dir> [--skeleton]   report (or create a skeleton ledger with every clause marked GAP)
"""
import os, sys, re, json, hashlib, importlib
import core
from core import card

HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, '..', 'cert')
ENGINE_FILES = ['core.py', 'base.py']

def clauses(text):
    t = re.sub(r'\([^)]*\)', '', text or '')
    return [x.strip() for x in t.split('\n') if x.strip()]

def ohash(name):
    c = card(name)
    return hashlib.sha256(json.dumps([c['name'], c['type'], c['cost'], c['text'], c['p'], c['t']], sort_keys=True).encode()).hexdigest()[:16]

def ledger_path(deck):
    """A deck's own ledger, else its commander family's (wakanda_v10 uses ledger_wakanda_v9: same commander, same engine context; fixtures re-run every check)."""
    b = os.path.basename(deck.rstrip('/')); own = os.path.join(CERT, 'ledger_%s.json' % b)
    if os.path.exists(own): return own
    fam = b.rsplit('_v', 1)[0]
    cands = sorted(f for f in os.listdir(CERT) if f.startswith('ledger_%s_v' % fam)) if os.path.isdir(CERT) else []
    return os.path.join(CERT, cands[-1]) if cands else own
def load_ledger(deck):
    p = ledger_path(deck)
    return json.load(open(p)) if os.path.exists(p) else {}

_FX = None
def fixtures():
    """Run every fixture once per process. Returns {id: (passed, detail)}."""
    global _FX
    if _FX is None:
        import cert_fixtures
        _FX = cert_fixtures.run_all()
    return _FX

def card_status(name, entry, ci, fx):
    """Returns (status, [problems]) for one card certificate."""
    p = []
    if not entry: return 'MISSING', ['no certificate']
    c = card(name)
    # 1 RULES
    if entry.get('oracle_hash') != ohash(name): p.append('RULES: Oracle text changed since adjudication (stale)')
    if not set(c['ci']) <= ci: p.append('RULES: outside colour identity')
    # 2 EXECUTION
    want = clauses(c['text']); got = [x.get('text') for x in entry.get('clauses', [])]
    if want != got: p.append('EXECUTION: clause list does not match the Oracle text (%d vs %d)' % (len(want), len(got)))
    for i, cl in enumerate(entry.get('clauses', [])):
        st = cl.get('status')
        if st == 'HANDLED':
            if not cl.get('where'): p.append('EXECUTION: clause %d has no code reference' % (i + 1))
            if not cl.get('fixtures'): p.append('EXECUTION: clause %d has no fixture' % (i + 1))
        elif st == 'INAPPLICABLE':
            if not cl.get('note'): p.append('EXECUTION: clause %d marked inapplicable without a reason' % (i + 1))
        elif st == 'MODEL_LIMIT':                                                        # the card is executed, but the abstract opponent model has nothing it acts on
            if not cl.get('note'): p.append('EXECUTION: clause %d MODEL_LIMIT without a written limitation' % (i + 1))
            if not any(x.startswith('LIM-') for x in cl.get('fixtures', [])): p.append('EXECUTION: clause %d MODEL_LIMIT has no LIM- probe proving the written limit is still true of the engine' % (i + 1))   # owner, 27 Nov: a limit is a claim about the engine - it must be checked
        else: p.append('EXECUTION: clause %d is a GAP: %s' % (i + 1, (cl.get('text') or '')[:70]))
        for f in cl.get('fixtures', []):
            if f not in fx: p.append('EXECUTION: fixture %s does not exist' % f)
            elif not fx[f][0]: p.append('EXECUTION: fixture %s FAILS' % f)
    # basic/plain body with no text: the inherent rules (mana ability of a basic, summoning sickness) are the clauses
    if not want and not entry.get('inherent'): p.append('EXECUTION: textless card needs its inherent-rules entry')
    for f in entry.get('inherent', {}).get('fixtures', []):
        if f not in fx or not fx[f][0]: p.append('EXECUTION: inherent fixture %s missing or failing' % f)
    # 3 USAGE
    u = entry.get('usage') or {}
    if not u.get('roles') or not u.get('pilot'): p.append('USAGE: roles / pilot rule not written')
    if not u.get('fixtures'): p.append('USAGE: no fixture shows the pilot using it as intended')
    for f in u.get('fixtures', []):
        if f not in fx or not fx[f][0]: p.append('USAGE: fixture %s missing or failing' % f)
    # 4 INTERACTIONS
    ia = entry.get('interactions')
    if ia is None: p.append('INTERACTIONS: not assessed')
    else:
        for x in ia:
            if x.get('status') != 'HANDLED': p.append('INTERACTIONS: %s is %s' % (x.get('with'), x.get('status', 'unassessed')))
            for f in x.get('fixtures', []):
                if f not in fx or not fx[f][0]: p.append('INTERACTIONS: fixture %s missing or failing' % f)
    return ('CERTIFIED' if not p else 'BLOCKED'), p

def model_limits(deck):
    led = load_ledger(deck)
    return [(n, cl['text'], cl['note']) for n, e in led.items() for cl in e.get('clauses', []) if cl.get('status') == 'MODEL_LIMIT']
def owner_policy():
    p = os.path.join(CERT, 'owner_policy.json')
    return json.load(open(p)) if os.path.exists(p) else {'accept_model_limits': False}
def check(deck, quiet=True):
    """Full-deck gate. Returns (ok, report_lines, per_card)."""
    D, C = core.load(deck); led = load_ledger(deck); ci = set(card(C)['ci']); fx = fixtures()
    per = {}
    for n in dict.fromkeys([C] + D): per[n] = card_status(n, led.get(n), ci, fx)
    slots = [C] + [d for d in D if d != C]
    ok_slots = sum(1 for s in slots if per[s][0] == 'CERTIFIED')
    gc = sum(1 for n in dict.fromkeys(slots) if card(n).get('gc'))
    fast = sum(1 for n in dict.fromkeys(slots) if card(n).get('gc_cat') == 'Permanent Fast Mana')   # 14 Dec 2026 brackets update: none allowed in Bracket 3
    lines = ['%s: %d/%d slots certified, %d/%d distinct cards; Game Changers %d/3 (fast mana %d/0); fixtures %d/%d passing' % (
        os.path.basename(deck.rstrip('/')), ok_slots, len(slots), sum(1 for v in per.values() if v[0] == 'CERTIFIED'), len(per), gc, fast,
        sum(1 for v in fx.values() if v[0]), len(fx))]
    import subprocess
    r = subprocess.run([sys.executable, os.path.join(HERE, '..', 'tools', 'check_all.py'), deck, '--combos'], capture_output=True, text=True).stdout
    legal = '"verdict": "PASS"' in r
    lines.append('deck rules (legality, bans, colour identity, Game Changers, 2-card combos): ' + ('PASS' if legal else 'FAIL'))
    if gc > 3: lines.append('RULES: more than 3 Game Changers')
    pol = owner_policy(); ml = model_limits(deck)
    acc = pol.get('accept_model_limits', False) or any(os.path.basename(deck.rstrip('/')).startswith(x.rsplit('_v', 1)[0]) for x in pol.get('accept_model_limits_for', []))
    if ml: lines.append('OPPONENT-MODEL FITNESS: %d clause(s) the abstract opponent model cannot act on - %s' % (len(ml), 'accepted by owner policy' if acc else 'BLOCKS competitive runs until the owner accepts them or the model is extended'))
    ok = ok_slots == len(slots) == 100 and gc <= 3 and legal and (not ml or acc)
    return ok, lines, per

class Blocked(SystemExit): pass
def require(deck, what='competitive run'):
    """Fail closed: stop a competitive run on a deck that is not 100/100 certified. DIAG=1 lets a labelled diagnostic run continue."""
    ok, lines, per = check(deck)
    if ok: return True
    bad = [n for n, (s, _) in per.items() if s != 'CERTIFIED']
    msg = 'CERTIFICATION BLOCKED (%s): %s\n  uncertified: %s%s' % (what, lines[0], ', '.join(bad[:12]), ' ...' if len(bad) > 12 else '')
    if os.environ.get('DIAG') == '1':
        print('DIAGNOSTIC ONLY - NOT COMPETITIVE EVIDENCE. ' + msg, file=sys.stderr); return False
    raise Blocked(msg)

def certified_in(deck, name):
    """Is this card certified for this deck context (used to admit search candidates)."""
    D, C = core.load(deck)
    return card_status(name, load_ledger(deck).get(name), set(card(C)['ci']), fixtures())[0] == 'CERTIFIED'

def skeleton(deck):
    D, C = core.load(deck); p = ledger_path(deck); led = load_ledger(deck)
    for n in dict.fromkeys([C] + D):
        if n in led: continue
        led[n] = {'oracle_hash': ohash(n), 'clauses': [{'text': x, 'status': 'GAP'} for x in clauses(card(n)['text'])],
                  'usage': {}, 'interactions': None}
    os.makedirs(CERT, exist_ok=True); json.dump(led, open(p, 'w'), indent=1, ensure_ascii=False); return p

if __name__ == '__main__':
    deck = sys.argv[1]
    if '--skeleton' in sys.argv: print('wrote', skeleton(deck))
    ok, lines, per = check(deck)
    for l in lines: print(l)
    for n, (s, probs) in per.items():
        if s != 'CERTIFIED' and '-v' in sys.argv: print('  %-32s %s: %s' % (n[:32], s, ' | '.join(probs[:3])))
    print('GATE:', 'PASS' if ok else 'BLOCKED')
    print('Limitation: adjudicated and coded by the same author (Claude) - not an independent review.')
