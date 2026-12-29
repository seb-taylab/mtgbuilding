"""P0 integrity fixtures: Mana Vault (owner-reported incident) and the turn-6 elimination policy.
Expected outcomes are written from the Oracle text and the house rule, not read off the engine.
Every fixture must PASS on the real engine, and each mutation (a deliberately broken engine) must make at least one fixture FAIL.
python3 p0_tests.py"""
import random, re, importlib
import core, sim_winota

def fresh(T=1):
    D, C = core.load('../decks/winota_v9')
    g = core.Game(D, C, sim_winota.MOD, random.Random(1), 'pod')
    g.bf = []; g.T = T; g.life = [40, 40, 40]; g.cdmg = [0, 0, 0]; g.stats.clear(); g.ready_T = 99
    return g

def vault_fixtures():
    out = []
    g = fresh(); v = g.enter('Mana Vault', sick=False)
    out.append(('Vault: untapped, tap for {C}{C}{C}', g.avail() == 3))
    out.append(('Vault: only Vault mana cannot pay {W}', not g.can_pay('{W}')))
    out.append(('Vault: pays a {3} cost', g.pay('{3}')))
    out.append(('Vault: tapped, no more mana this turn', g.avail() == 0))
    g.untap_step()
    out.append(('Vault: next untap step, still no mana', g.avail() == 0))
    g = fresh(); g.enter('Mana Vault', sick=False); made = 0
    for t in range(1, 9):
        g.T = t; g.untap_step(); a = g.avail()
        if a and g.pay('{%d}' % a): made += a
    out.append(('Vault: 8 turns, used turn 1, gross mana exactly 3 (not 24)', made == 3))
    g = fresh(); g.enter('Sol Ring', sick=False); made = 0
    for t in range(1, 9):
        g.T = t; g.untap_step(); a = g.avail()
        if a and g.pay('{%d}' % a): made += a
    out.append(('Control: Sol Ring untaps normally, 8 turns = 16', made == 16))
    return out

def policy_fixtures():
    """The current rule (29 Dec 2026: no turn limit), then the turn-6 rule it replaced, which stays available as FLOOR=6."""
    out = []; keep = core.FLOOR
    try:
        g = fresh(T=1); g.seat = 1; g.damage(500); out.append(('No limit: T1, first seat, lethal damage eliminates everyone', g.dead()))
        g = fresh(T=4); g.life = [3, 40, 40]; g.drain(3); out.append(('No limit: a lethal drain on T4 is an ordinary kill', g.life[0] <= 0 and g.stats['early_elim'] == 0))
        core.FLOOR = 6; core._PW.clear(); return out + old_policy_fixtures()
    finally: core.FLOOR = keep; core._PW.clear()

def old_policy_fixtures():
    out = []
    g = fresh(T=3); g.damage(500)
    out.append(('T3: 500 damage, nobody eliminated (held back)', len(g.alive()) == 3 and g.stats['held_dmg'] > 0))
    out.append(('T3: readiness recorded as turn 3, not a win', g.ready_T == 3))
    g = fresh(T=5); g.damage(500, cmd=True)
    out.append(('T5: commander damage stops at 20', max(g.cdmg) <= 20 and len(g.alive()) == 3))
    # owner rule of 26 Nov (cert/owner_policy.json, t6_boundary): on turn 6 only the last seat may kill; earlier seats wait for turn 7
    g = fresh(T=6); g.seat = 4; g.damage(500)
    out.append(('T6, last seat: lethal damage eliminates everyone', g.dead()))
    g = fresh(T=6); g.seat = 1; g.damage(500)
    out.append(('T6, first seat: held back, nobody eliminated', len(g.alive()) == 3))
    g = fresh(T=7); g.seat = 1; g.damage(500)
    out.append(('T7, first seat: lethal damage eliminates everyone', g.dead()))
    g = fresh(T=4); g.life = [3, 40, 40]; g.drain(3)
    out.append(('T4: mandatory lethal drain is NOT suppressed, flagged as a violation', g.life[0] <= 0 and g.stats['early_elim'] == 1))
    g = fresh(T=4); g.life = [1, 1, 1]
    def early_win(): g.drain(1); return 4
    g._run = early_win
    out.append(('T4: a win built on an early elimination scores as no win (policy failure)', g.run() == 99 and g.stats['policy_fail'] == 1))
    core._PW.clear(); p = core._pwin(6)
    out.append(('Opponents follow the rule: our turn-6 kill is never beaten by an opponent', p == 1.0))
    return out

def run_all():
    rows = vault_fixtures() + policy_fixtures()
    return rows, all(ok for _, ok in rows)

def mutate(name):
    """Return (label, undo) after breaking the engine in one specific way."""
    if name == 'vault untaps every turn':
        old = core.NOUNTAP; core.NOUNTAP = re.compile(r'(?!x)x'); return lambda: setattr(core, 'NOUNTAP', old)
    if name == 'no elimination policy':
        old = core.POLICY; core.POLICY = False; core._PW.clear(); return lambda: (setattr(core, 'POLICY', old), core._PW.clear())
    if name == 'old rule: floor ignored':
        old = core.Game.early; core.Game.early = lambda s: False; return lambda: setattr(core.Game, 'early', old)
    if name == 'turn limit still on':
        old = core.FLOOR; core.FLOOR = 6; core._PW.clear(); return lambda: (setattr(core, 'FLOOR', old), core._PW.clear())
    if name == 'colourless is wild':
        old = core.Game.can_pay; core.Game.can_pay = lambda s, cost, extra=0: s.avail() >= sum(core.pips(cost).values()) + extra
        return lambda: setattr(core.Game, 'can_pay', old)

if __name__ == '__main__':
    rows, ok = run_all()
    for n, r in rows: print(('PASS ' if r else 'FAIL ') + n)
    print('REAL ENGINE:', 'ALL PASS' if ok else 'FAILURES'); bad = not ok
    for m in ['vault untaps every turn', 'no elimination policy', 'old rule: floor ignored', 'turn limit still on', 'colourless is wild']:
        undo = mutate(m); r2, ok2 = run_all(); undo()
        caught = [n for n, r in r2 if not r]
        print(f"MUTATION {m:26s} {'caught by: ' + '; '.join(caught) if caught else 'NOT CAUGHT - fixtures too weak'}")
        bad |= ok2
    raise SystemExit(1 if bad else 0)
