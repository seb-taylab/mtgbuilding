"""Automatic certification for simple cards (owner, 27 Nov: 'advance the system further').
Hand certification is the bottleneck: the search can only see cards someone wrote handling and fixtures for. Many cards are made
only of pieces the engine already handles generically. A card is AUTO-certified only if EVERY Oracle clause matches one of the
generic handlers below - one unmatched clause and it is not (fail-closed). Each auto card gets its own generated fixture that
plays the clause in a real game state and checks the result, so 'auto' never means 'unchecked'.

Handlers (Wakanda engine):
  kw       a keyword line made only of keywords the engine plays: Flying, Vigilance, First strike, Double strike, Trample, Reach,
           Indestructible (kws) - fixture: the creature has each keyword
  toktrig  'At the beginning of your upkeep / your end step / combat on your turn, create N P/T ... creature token(s) [with kws]',
           'Whenever this creature / equipped creature attacks, create ...' (sim_wakanda.tok_triggers) - fixture: the trigger makes
           exactly those tokens at that moment, with those keywords
  eqstat   'Equipped creature gets +X/+Y.' (eqinfo) - fixture: the carrier's power rises by X
  equip    'Equip {N}' (eqinfo cost) - fixture: eqinfo reads cost N
  eqkw     'Equipped creature has first strike / vigilance.' (kws) - fixture: the carrier has it only once equipped
Front faces only: a double-faced card's back face is not certified (the engine never transforms), so DFCs with a back face are refused."""
import re
import core, cert
from core import card
KW = {'Flying': 'flying', 'Vigilance': 'vigilance', 'First strike': 'first strike', 'Double strike': 'double strike', 'Trample': 'trample',
      'Reach': 'reach', 'Indestructible': 'indestructible'}
def _tokre():
    import sim_wakanda; return sim_wakanda.Wakanda.TOKTRIG
def classify(name):
    """[(clause, handler)] if every clause is generic, else None."""
    c = card(name)
    if c.get('layout') not in ('normal',) or '//' in name: return None
    out = []
    for cl in cert.clauses(c['text'] or ''):
        k = [x.strip().capitalize() for x in cl.split(',')]
        if all(x in KW for x in k): out.append((cl, 'kw')); continue
        if re.fullmatch(r'Equipped creature has (first strike|vigilance)\.', cl) and 'Equipment' in c['type']: out.append((cl, 'eqkw')); continue
        if _tokre().fullmatch(cl): out.append((cl, 'toktrig')); continue
        if re.fullmatch(r'Equipped creature gets \+(\d+)/\+(\d+)\.', cl) and 'Equipment' in c['type']: out.append((cl, 'eqstat')); continue
        if re.fullmatch(r'Equip \{(\d+)\}', cl) and 'Equipment' in c['type']: out.append((cl, 'equip')); continue
        return None
    return out or None
def fixture(name):
    """A fixture that plays each auto clause of `name` and checks it."""
    cls = classify(name)
    def f():
        from cert_fixtures import PV, M, tchalla
        import sim_wakanda
        for cl, h in cls:
            g = PV(T=5)
            if h == 'kw':
                p = g.enter(name, sick=False)
                if not all(KW[x.strip().capitalize()] in M().kws(g, p) for x in cl.split(',')): return False
            elif h == 'eqkw':
                w = re.fullmatch(r'Equipped creature has (first strike|vigilance)\.', cl).group(1)
                t = tchalla(g); e = g.enter(name, sick=False)
                if w in M().kws(g, t): return False                          # not before it is attached
                M().attach(g, e, t)
                if w not in M().kws(g, t): return False
            elif h == 'toktrig':
                m = sim_wakanda.Wakanda.TOKTRIG.fullmatch(cl); n = core.NUM.get(m.group(4)) or int(m.group(4))
                kws = set(re.split(r', and |, | and ', m.group(9))) if m.group(9) else set()
                p = g.enter(name, sick=False)
                w = {'your upkeep': 'upkeep', 'your end step': 'end', 'combat on your turn': 'combat'}.get(m.group(2)) or 'attack'
                atk = ()
                if w == 'attack':
                    if m.group(3) == 'equipped creature': t = tchalla(g); M().attach(g, p, t); atk = (t,)
                    else: atk = (p,)
                before = sum(1 for q in g.bf if q.token)                        # counted after setup (T'Challa's ETB makes a Vibranium token)
                if w == 'attack':
                    M().tok_triggers(g, 'upkeep', atk)                      # wrong moment: nothing
                    if sum(1 for q in g.bf if q.token) != before: return False
                else:
                    M().tok_triggers(g, 'attack', (p,))                      # wrong moment: nothing
                    if sum(1 for q in g.bf if q.token) != before: return False
                M().tok_triggers(g, w, atk)
                new = [q for q in g.bf if q.token][before:]
                if len(new) != n or any((q.p, q.t) != (int(m.group(5)), int(m.group(6))) or not g.is_cre_perm(q) for q in new): return False
                if not all(k in q.tags for q in new for k in kws): return False
            elif h == 'eqstat':
                x = int(re.fullmatch(r'Equipped creature gets \+(\d+)/\+(\d+)\.', cl).group(1))
                t = tchalla(g); p0 = M().power(g, t); e = g.enter(name, sick=False); M().attach(g, e, t)
                if M().power(g, t) != p0 + x: return False
            elif h == 'equip':
                if sim_wakanda.eqinfo(name)['cost'] != int(re.fullmatch(r'Equip \{(\d+)\}', cl).group(1)): return False
        return True
    return f
def clauses_for_ledger(name):
    """Ledger clauses (H entries) for an auto card - every one cites the card's generated fixture."""
    from cert_ledger_wakanda import H
    where = {'eqkw': 'kws (Equipment that has first strike / vigilance)', 'kw': 'kws (generic keywords)', 'toktrig': 'sim_wakanda.tok_triggers (generic)', 'eqstat': 'eqinfo (generic +X/+Y)', 'equip': 'eqinfo (equip cost)'}
    return [H('AUTO ' + where[h], ['AUTO-' + name]) for _, h in classify(name)]
