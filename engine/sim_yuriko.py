"""Yuriko, the Tiger's Shadow model.
Cheap evasive creatures attack; unblocked ones are swapped for Ninjas (ninjutsu) - Yuriko first, from the command zone (no tax).
Each Ninja that deals combat damage: Yuriko reveals the top card -> each opponent loses its mana value, card to hand.
Modelled: Silver-Fur Master (-1 ninjutsu, Ninjas +1/+1), Satoru (any creature card in hand has ninjutsu {2}{U}{B}; dig 3 once a turn),
Ingenious Infiltrator / Ninja of the Deep Hours / Moon-Circuit Hacker draws, Thousand-Faced Shadow copy, Tetsuko (small creatures unblockable),
top-of-library setup (Brainstorm, Ponder, Lim-Dul's Vault, Mystical Tutor, Sensei's Top, Faerie Seer, Preordain, Opt, Consider),
delve / Cloak and Phaser / Emrakul cost reductions, Gul Dukat doubling life loss at end step.
Not modelled: Biting-Palm / Fallen Shinobi / Prosperous Thief / Throat Slitter riders, Kaito, counterspell targets (held as protection)."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
from core import card
from base import Base

TOPSET = {'Brainstorm': 99, "Lim-Dûl's Vault": 15, 'Ponder': 3, 'Preordain': 2, 'Opt': 1, 'Consider': 1}

def ninjutsu(c):
    m = re.search(r'(?:Commander n|N)injutsu (\{[^ ]+\}(?:\{[^ ]+\})*)', card(c)['text'] or '')
    return m.group(1) if m else None
def is_ninja(c):
    try: return 'Ninja' in card(c)['type']
    except KeyError: return False

class Yuriko(Base):
    def setup(s, g): g.top_known = False
    def want_cmd(s, g):
        # Yuriko comes in through ninjutsu; hard-cast only if there is no evasive body to swap from turn 4 on
        return g.T >= 4 and not any(s.evasive(g, p) for p in g.bf if g.is_cre_perm(p))
    def main(s, g, second=False):
        if second: return super().main(g, True)
        s.land_drops(g)
        need = 0
        if any(g.is_cre_perm(p) and not p.sick for p in g.bf) and (g.cmd_zone or any(is_ninja(c) and ninjutsu(c) for c in g.hand)):
            need = 2
        for _ in range(20):
            opts = sorted([(s.priority(g, c), c) for c in g.hand if not g.is_land(c) and s.priority(g, c) is not None], reverse=True)
            cast = False
            for pr, c in opts:
                cost, extra = s.cost(g, c)
                mv = max(0, int(card(c)['mv']) + extra)
                if g.avail() - mv >= need and g.can_pay(cost, extra):
                    g.pay(cost, extra); g.hand.remove(c); s.resolve(g, c); cast = True; break
            if not cast: break
    def mvv(s, c): return int(card(c)['mv'])
    def set_top(s, g, depth, from_hand=0):
        pool = g.lib[:depth] + ([] if not from_hand else [])
        if not pool: return
        best = max(pool, key=s.mvv); g.lib.remove(best); g.lib.insert(0, best)
    def evasive(s, g, p):
        if p.token: return False
        t = g.text(p.name); kw = card(p.name).get('kw') or []
        if g.on('Tetsuko Umezawa, Fugitive') and (p.p + p.ctr <= 1 or p.t <= 1): return True
        return 'Flying' in kw or "can't be blocked" in t or 'Menace' in kw or 'Shadow' in kw or p.ctr < 0
    def priority(s, g, c):
        u = card(c)
        if c == g.cmd: return None
        if c == 'Mystical Tutor' or c in TOPSET: return 75 if g.on(g.cmd) or c != 'Mystical Tutor' else 40
        if 'Creature' in u['type']:
            if is_ninja(c) and ninjutsu(c): return None                   # kept for ninjutsu
            if s.evasive_card(g, c) and u['mv'] <= 2: return 92 - u['mv']
            return 55 + u['mv']
        if c == 'Sensei\'s Divining Top': return 85
        return super().priority(g, c)
    def evasive_card(s, g, c):
        t = card(c)['text'] or ''; kw = card(c).get('kw') or []
        return 'Flying' in kw or "can't be blocked" in t or 'Menace' in kw or 'Shadow' in kw
    def cost(s, g, c):
        t = g.text(c); gen = 0
        if 'Delve' in (card(c).get('kw') or []) or 'Delve' in t:
            return card(c)['cost'], -min(len(g.gy), core.pips(card(c)['cost']).get('G#', 0))
        if c == 'Cloak and Phaser': return card(c)['cost'], -min(8, len({p.name for p in g.bf if 'land' in p.tags}))
        if c.startswith('Emrakul'): return card(c)['cost'], -min(10, len({card(x)['type'].split(' — ')[0].split()[-1] for x in g.gy}))
        return card(c)['cost'], 0
    def resolve(s, g, c):
        if c == 'Brainstorm':
            g.draw(3)
            for _ in range(2):
                if g.hand:
                    best = max(g.hand, key=lambda x: (not g.is_land(x), s.mvv(x)) if g.on(g.cmd) else (g.is_land(x), 0))
                    g.hand.remove(best); g.lib.insert(0, best)
            g.gy.append(c); return
        if c in TOPSET:
            s.set_top(g, TOPSET[c]); g.draw(1 if c in ('Ponder', 'Preordain', 'Opt', 'Consider') else 0)
            if c in ('Ponder', 'Preordain', 'Opt', 'Consider'): s.set_top(g, 2)
            g.gy.append(c); return
        if c == 'Mystical Tutor':
            best = max([x for x in g.lib if 'Instant' in card(x)['type'] or 'Sorcery' in card(x)['type']], key=s.mvv, default=None)
            if best: g.lib.remove(best); g.lib.insert(0, best)
            g.gy.append(c); return
        if c == 'Cloak and Phaser':
            for _ in range(2): g.enter('Romulan', token=True, p=2, t=2, tags=('creature',))
            g.draw(2); g.gy.append(g.hand.pop()) if g.hand else None; g.gy.append(c); return
        super().resolve(g, c)
    def on_enter(s, g, p):
        if p.name in ('Baleful Strix',): g.draw(1)
        if p.name == 'Faerie Seer': s.set_top(g, 2)
        if p.name == 'Gingerbrute': p.sick = False
    def upkeep(s, g):
        if g.on("Sensei's Divining Top") and g.avail() >= 1: s.set_top(g, 3)
    # -------- combat --------
    def combat(s, g):
        atk = s.attackers(g)
        if not atk: return
        silver = g.on('Silver-Fur Master')
        hit, _ = s.swing(g, atk, lambda p: p.p)
        unblocked = [p for p in hit]
        swapped = 0
        satoru_dug = False
        for a in sorted(unblocked, key=lambda p: (not p.token and is_ninja(p.name), p.p)):
            choice = None
            if g.cmd_zone:
                choice = (g.cmd, '{U}{B}')
            else:
                ninjas = [c for c in g.hand if is_ninja(c) and ninjutsu(c)]
                if g.on('Satoru Umezawa'):
                    ninjas += [c for c in g.hand if 'Creature' in card(c)['type'] and not ninjutsu(c) and card(c)['mv'] >= 5]
                ninjas.sort(key=lambda c: (c == 'Ingenious Infiltrator', c == 'Silver-Fur Master', c == 'Satoru Umezawa', card(c)['mv']), reverse=True)
                for c in ninjas:
                    cost = ninjutsu(c) or '{2}{U}{B}'
                    if g.can_pay(cost, -1 if silver else 0): choice = (c, cost); break
            if not choice: continue
            c, cost = choice
            if not g.can_pay(cost, -1 if silver else 0): continue
            g.pay(cost, -1 if silver else 0)
            if c == g.cmd: g.cmd_zone = False
            else: g.hand.remove(c)
            hit.remove(a); g.leave(a); g.hand.append(a.name) if not a.token else None
            n = g.enter(c, sick=False); n.tapped = True; hit.append(n); swapped += 1; g.stats['ninjutsu'] += 1
            if g.on('Satoru Umezawa') and not satoru_dug and g.lib:
                satoru_dug = True; top = g.lib[:3]; best = max(top, key=s.mvv); g.lib.remove(best); g.hand.append(best)
            if c == 'Thousand-Faced Shadow':
                other = max([p for p in hit if p is not n], key=lambda p: p.p, default=None)
                if other: cp = g.enter(other.name, token=True, p=other.p, t=other.t, tags=('creature',)); cp.tapped = True; hit.append(cp)
            silver = g.on('Silver-Fur Master')
        dmg = 0; ninja_hits = 0
        for p in hit:
            pw = p.p + p.ctr + (1 if silver and not p.token and is_ninja(p.name) and p.name != 'Silver-Fur Master' else 0)
            if p.name == 'Signal Pest' or any(q.name == 'Signal Pest' for q in hit if q is not p): pw += 0
            dmg += max(0, pw)
            if not p.token and is_ninja(p.name): ninja_hits += 1
        cmd_part = next((p.p for p in hit if p.name == g.cmd), 0)
        g.damage(cmd_part, cmd=True); g.damage(dmg - cmd_part)
        for _ in range(ninja_hits):
            if g.on(g.cmd) and g.lib:
                top = g.lib.pop(0); g.hand.append(top); mv = s.mvv(top)
                g.drain(mv); g.stats['yuriko_reveal_mv'] += mv; g.stats['yuriko_triggers'] += 1
            if g.on('Ingenious Infiltrator'): g.draw(1)
        for p in hit:
            if p.name in ('Ninja of the Deep Hours', 'Moon-Circuit Hacker', 'Prosperous Thief' and None): g.draw(1)
    def end_step(s, g):
        if g.on('Gul Dukat, Colonial Prefect'):
            for k in g.alive():
                l = g.lost_turn[k]; g.life[k] -= l
    def engine_target(s, g): return next((p for p in g.bf if p.name == g.cmd), None)

MOD = Yuriko()
def run(deck, cmd, N=4000, seed=1, mode='gold'): return core.run(deck, cmd, MOD, N, seed, mode)

if __name__ == '__main__':
    d, c = core.load(sys.argv[1] if len(sys.argv) > 1 else 'yuriko_v2')
    for mode in ('gold', 'disrupt', 'pod'):
        K, ST = run(d, c, 3000, 11, mode)
        print(mode, 'T6', core.cum(K, 6), 'T8', core.cum(K, 8), 'T10', core.cum(K, 10), 'T12', core.cum(K, 12), core.podwin(K) if mode == 'pod' else '', {k: round(v, 2) for k, v in ST.items()})
