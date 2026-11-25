"""Winota, Joiner of Forces model.
Each non-Human attacker triggers Winota: look at the top 6, put the best Human onto the battlefield attacking (indestructible).
Modelled: haste/0-drop non-Humans, Rabblemaster / Warboss / Howlsquad goblins, Loyal Apprentice thopters, Voice of Victory warriors
(created attacking, so no Winota trigger), Kira Nerys (+1/+1, enter attacking), Picard anthem, Signal Pest battle cry,
Blade Historian double strike, Angrath's Marauders double damage, Combat Celebrant / Raph & Leo extra combat,
Quicksilver starting on the battlefield, Ragavan dash. Grand Abolisher / Myrel stop the lethal-turn answer.
Not modelled: Aether Vial, hate pieces' effect on opponents, Mentor/first strike details."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
from core import card
from base import Base

HIT_RANK = ["Angrath's Marauders", 'Blade Historian', 'Combat Celebrant', 'Khan, Despot by Design', 'Captain Jean-Luc Picard',
            'Greymond, Avacyn\'s Stalwart', 'Myrel, Shield of Argive', 'Grand Abolisher', 'Thalia, Heretic Cathar', 'Professional Face-Breaker',
            'Yuffie, Materia Hunter', 'Imperial Recruiter', 'Recruiter of the Guard', 'Ranger-Captain of Eos', 'Black Widow, Agile Avenger',
            'Boromir, Warden of the Tower', 'Voice of Victory', 'Loyal Apprentice', 'Serra Ascendant', 'Thalia, Guardian of Thraben']
TOKEN_EACH_COMBAT = {'Goblin Rabblemaster': 'Goblin', 'Legion Warboss': 'Goblin', 'Howlsquad Heavy': 'Goblin', 'Loyal Apprentice': 'Thopter'}

def human(c): return 'Human' in card(c)['type']

class Winota(Base):
    KEY = ["Angrath's Marauders", 'Blade Historian', 'Combat Celebrant', 'Khan, Despot by Design', 'Captain Jean-Luc Picard', 'Goblin Rabblemaster', 'Legion Warboss']
    def setup(s, g):
        if 'Quicksilver, Brash Blur' in g.hand: g.hand.remove('Quicksilver, Brash Blur'); g.enter('Quicksilver, Brash Blur', sick=False)
    def priority(s, g, c):
        if c == g.cmd: return None
        u = card(c)
        if 'Creature' in u['type']:
            if not human(c): return 85 - u['mv']          # non-Humans first: they are Winota's triggers
            return 60 + u['mv']
        if c == 'Own the Day': return 40
        return super().priority(g, c)
    def cost(s, g, c):
        if c == 'Ragavan, Nimble Pilferer': return '{1}{R}', 0   # dash
        return super().cost(g, c)
    HOLD_LIFE = 2                   # before turn 6 leave 2+ life: Khan (put in by Winota) pings each opponent for 1
    def ping_cost(s, g, c): return 1 if c == 'Khan, Despot by Design' else 0
    def on_enter(s, g, p):
        if p.name in ('Ragavan, Nimble Pilferer', 'Gingerbrute', 'Legion Loyalist', 'Fíli and Kíli, Joyous', 'Rograkh, Son of Rohgahh' and None): p.sick = False
        if p.name == 'Khan, Despot by Design': g.drain(1)
    def winota_trigger(s, g, atk):
        top = g.lib[:6]; g.lib = g.lib[6:]
        hum = [c for c in top if 'Creature' in card(c)['type'] and human(c)]
        if not hum: g.lib += top; return None
        best = min(hum, key=lambda c: HIT_RANK.index(c) if c in HIT_RANK else 99)
        top.remove(best); g.rng.shuffle(top); g.lib += top
        p = g.enter(best, sick=False); p.tapped = True; p.tags.add('indestructible'); atk.append(p); g.stats['winota_hits'] += 1
        if g.on('Kira Nerys, Firebrand'): p.tmp += 1
        return p
    def power(s, g, atk):
        anthem = 1 if g.on('Captain Jean-Luc Picard') else 0
        pest = sum(1 for p in atk if p.name == 'Signal Pest')
        def pw(p):
            base = p.p + p.ctr + p.tmp + (anthem if p.name != 'Captain Jean-Luc Picard' else 0)
            return max(0, base + pest - (1 if p.name == 'Signal Pest' and pest else 0))
        return pw
    def one_combat(s, g, first=True):
        for n, kind in TOKEN_EACH_COMBAT.items():
            for p in [p for p in g.bf if p.name == n]:
                if n == 'Loyal Apprentice' and g.cmd_zone: continue
                t = g.enter(kind, token=True, p=1, t=1, tags=('creature', kind.lower()) + (('flying',) if kind == 'Thopter' else ()))
                t.sick = False
        atk = s.attackers(g)
        if not atk: return False
        for p in atk: p.tapped = True
        trig = [p for p in atk if p.token or not human(p.name)]
        if g.on('Voice of Victory') and any(p.name == 'Voice of Victory' for p in atk):
            for _ in range(2): w = g.enter('Warrior', token=True, p=1, t=1, tags=('creature', 'warrior')); w.sick = False; atk.append(w)
        if not g.cmd_zone and any(p.name == g.cmd for p in g.bf):
            for _ in trig: s.winota_trigger(g, atk)
        pw = s.power(g, atk)
        hit, dmg = s.swing(g, atk, pw)
        mult = (2 if g.on('Blade Historian') else 1) * (2 if g.on("Angrath's Marauders") else 1)
        cmd_part = sum(pw(p) for p in hit if p.name == g.cmd) * mult
        g.damage(cmd_part, cmd=True); g.damage(dmg * mult - cmd_part)
        extra = first and any(p.name in ('Combat Celebrant', 'Raph & Leo, Sibling Rivals') for p in atk)
        if extra:
            for p in g.bf:
                if p.name != 'Combat Celebrant': p.tapped = False
        return extra
    def combat(s, g):
        if s.one_combat(g, True) and not g.dead(): s.one_combat(g, False)
        for p in [p for p in g.bf if 'warrior' in p.tags]: g.leave(p)
    def upkeep(s, g):
        if g.on('Grand Abolisher') or g.on('Myrel, Shield of Argive'): g.stop_p = 0
        else: g.stop_p = g.prof['stop']
    def engine_target(s, g): return next((p for p in g.bf if p.name == g.cmd), None)
    def cmd_shield(s, g):
        """Mother / Giver of Runes and Skrelv give Winota protection each turn; Alseid does it once."""
        if any(p.name in ('Mother of Runes', 'Giver of Runes', 'Skrelv, Defector Mite') and not p.sick for p in g.bf) and g.rng.random() < .7: return True
        a = next((p for p in g.bf if p.name == "Alseid of Life's Bounty"), None)
        if a and g.rng.random() < .7: g.leave(a); return True
        return False

MOD = Winota()
def run(deck, cmd, N=4000, seed=1, mode='gold'): return core.run(deck, cmd, MOD, N, seed, mode)

if __name__ == '__main__':
    d, c = core.load(sys.argv[1] if len(sys.argv) > 1 else 'winota_v2')
    for mode in ('gold', 'disrupt', 'pod'):
        K, ST = run(d, c, 3000, 11, mode)
        print(mode, 'T6', core.cum(K, 6), 'T8', core.cum(K, 8), 'T10', core.cum(K, 10), 'T12', core.cum(K, 12), core.podwin(K) if mode == 'pod' else '', {k: round(v, 2) for k, v in ST.items()})
