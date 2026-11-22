"""Korvold, Fae-Cursed King model.
Every sacrifice (Treasure/Clue/Food spent, fetchland cracked, token or creature sacrificed) with Korvold out = +1/+1 counter and a card.
Korvold sacrifices a permanent whenever he enters or attacks. Fodder makers, Academy Manufactor tripling, free sac outlets
(Ashnod's Altar, Viscera Seer, Goblin Bombardment, Warren Soultrader, Phyrexian Tower) and payoffs (Mayhem Devil, Blood Artist,
Zulaport, Bastion, Mirkwood Bats, Bombardment, Ziatora, Juri) are modelled. Kill: Korvold commander damage (flying),
drain/ping payoffs, Revel in Riches (10 Treasures at upkeep), Torment of Hailfire, and the 3-card loops
(Pitiless Plunderer + Ashnod's Altar + Reassembling Skeleton with a payoff; Mahadi + Revel + outlet).
Not modelled: opponents' creatures dying (Revel's own Treasures), life payments, Jeska's Will exact count (uses 4)."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
from core import card
from base import Base

OUTLET = {"Ashnod's Altar", 'Viscera Seer', 'Goblin Bombardment', 'Warren Soultrader', 'Phyrexian Altar', 'Carrion Feeder'}
RECUR = {'Reassembling Skeleton', 'Gravecrawler', 'Bloodsoaked Champion', 'Cult Conscript'}
# 3-card loops (Commander Spellbook-checked); each needs a payoff on the battlefield to win
LOOPS = [({'Pitiless Plunderer', "Ashnod's Altar", 'Reassembling Skeleton'}, 'any'),
         ({'Pitiless Plunderer', "Ashnod's Altar", 'Bloodsoaked Champion'}, 'any'),
         ({'Pitiless Plunderer', "Ashnod's Altar", 'Cult Conscript'}, 'any'),
         ({'Pitiless Plunderer', 'Phyrexian Altar', 'Reassembling Skeleton'}, 'any'),
         ({'Warren Soultrader', 'Gravecrawler'}, 'artist'),
         ({'Pitiless Plunderer', "Ashnod's Altar", 'Gravecrawler', 'Warren Soultrader'}, 'any'),
         ({'Pitiless Plunderer', 'Viscera Seer', 'Gravecrawler', 'Warren Soultrader'}, 'any'),
         ({'Pitiless Plunderer', 'Carrion Feeder', 'Gravecrawler', 'Warren Soultrader'}, 'any'),
         ({'Pitiless Plunderer', 'Goblin Bombardment', 'Gravecrawler', 'Warren Soultrader'}, 'self')]
PAYOFF = {'Mayhem Devil', 'Blood Artist', 'Zulaport Cutthroat', 'Goblin Bombardment', 'Mirkwood Bats', 'Falkenrath Noble'}
DRAIN_DIES = {'Blood Artist', 'Zulaport Cutthroat', 'Bastion of Remembrance', 'Falkenrath Noble'}
KORV = 'Korvold, Fae-Cursed King'

class Korvold(Base):
    KEY = ['Mayhem Devil', 'Pitiless Plunderer', 'Academy Manufactor', "Ashnod's Altar", 'Revel in Riches', 'Goblin Bombardment', 'Tireless Provisioner', 'Blood Artist']
    def setup(s, g): g.loop_done = False
    def make(s, g, kind, n=1):
        if g.on('Academy Manufactor') and kind in ('treasure', 'clue', 'food'):
            for k in ('treasure', 'clue', 'food'): s._mk(g, k, n)
        else: s._mk(g, kind, n)
    def _mk(s, g, kind, n):
        for _ in range(n):
            g.make(kind)
            if kind == 'treasure' and g.on('Xorn'): g.make('treasure')
            if g.on('Mirkwood Bats'): g.drain(1)
    def priority(s, g, c):
        u = card(c)
        if c == g.cmd: return None
        if c == 'Torment of Hailfire' and type(s) is not Korvold and s.__class__.__name__ == 'KorvoldX': return None
        if c == 'Torment of Hailfire':
            need = max([g.life[k] for k in g.alive()] or [0])
            return 150 if g.avail() - 2 >= (2 * need + 2) // 3 else None
        if c == 'Revel in Riches': return 65
        if c in ('Mayhem Devil', 'Pitiless Plunderer', 'Academy Manufactor', 'Tireless Provisioner') : return 88
        if c in OUTLET or c in DRAIN_DIES: return 80
        if c in ('Deadly Dispute', 'Big Score', 'Unexpected Windfall', 'Village Rites'):
            return 70 if (c in ('Big Score', 'Unexpected Windfall') or s.fodder(g, creature=c == 'Village Rites')) else None
        return super().priority(g, c)
    def cost(s, g, c):
        if c == 'Torment of Hailfire':
            return '{B}{B}', max(0, g.avail() - 2)
        return super().cost(g, c)
    def want_cmd(s, g): return True
    # -------- fodder & sacrifice --------
    def fodder(s, g, creature=False):
        rank = []
        for p in g.bf:
            if p.name == KORV: continue
            if creature and not g.is_cre_perm(p): continue
            if 'clue' in p.tags or 'food' in p.tags: r = 0
            elif p.token and g.is_cre_perm(p): r = 1
            elif 'treasure' in p.tags: r = 2
            elif p.name == 'Reassembling Skeleton': r = 1
            elif 'land' in p.tags and re.search('Search your library', g.text(p.name)): r = 1
            elif 'land' in p.tags: r = 6
            elif p.token: r = 3
            else: r = 5
            rank.append((r, id(p), p))
        rank.sort(key=lambda x: (x[0], x[1]))
        return rank[0][2] if rank else None
    def sac_one(s, g, creature=False):
        p = s.fodder(g, creature)
        if not p: return False
        if 'land' in p.tags and re.search('Search your library', g.text(p.name)):
            g.fetch_crack(p); return True
        g.sacrifice(p); return True
    def on_sac(s, g, p):
        if g.on(KORV):
            k = next(q for q in g.bf if q.name == KORV); k.ctr += 1; g.draw(1); g.stats['korvold_draws'] += 1
        devils = sum(1 for q in g.bf if q.name == 'Mayhem Devil')
        if devils: g.damage(devils)
        if g.is_cre_perm(p) or (not p.token and g.is_cre(p.name)):
            drains = sum(1 for q in g.bf if q.name in DRAIN_DIES)
            if drains: g.drain(drains)
            if g.on('Pitiless Plunderer'): s.make(g, 'treasure')
            if g.on('Skullclamp') and p.token: g.draw(2)
            if g.on('Juri, Master of the Revue') and not p.token: next(q for q in g.bf if q.name == 'Juri, Master of the Revue').ctr += 1
            g.died_this_turn = getattr(g, 'died_this_turn', 0) + 1
            if p.name == 'Reassembling Skeleton': g.gy.append('Reassembling Skeleton') if 'Reassembling Skeleton' not in g.gy else None
        if p.token and g.on('Mirkwood Bats'): g.drain(1)
        if 'clue' in p.tags: g.draw(1)
    def on_enter(s, g, p):
        n = p.name
        if n == KORV: s.sac_one(g)
        elif n == 'Gilded Goose': s.make(g, 'food', 2)
        elif n == 'Ruthless Technomancer':
            q = s.fodder(g, creature=True)
            if q: pw = max(1, q.p); g.sacrifice(q); s.make(g, 'treasure', pw)
        elif n == 'Springbloom Druid':
            l = next((q for q in g.bf if 'land' in q.tags and q.tapped), None)
            if l: g.sacrifice(l); g.put_lands(2, tapped=True)
        elif n == 'Sakura-Tribe Elder': g.sacrifice(p); g.put_lands(1, tapped=True)
        elif n == 'Eternal Witness':
            x = next((x for x in g.gy if not g.is_land(x)), None)
            if x: g.gy.remove(x); g.hand.append(x)
        elif n == 'Goldspan Dragon': p.sick = False
    def on_land(s, g, land):
        if g.on('Tireless Provisioner'): s.make(g, 'treasure')
        if g.on('Tireless Tracker'): s.make(g, 'clue')
    def resolve(s, g, c):
        if c in ('Entomb', 'Buried Alive'):
            n = 1 if c == 'Entomb' else 3
            for x in [x for x in ['Reassembling Skeleton', 'Gravecrawler', 'Bloodsoaked Champion', 'Cult Conscript'] if x in g.lib][:n]:
                g.lib.remove(x); g.gy.append(x)
            g.gy.append(c); return
        return s._resolve(g, c)
    def _resolve(s, g, c):
        if c == 'Deadly Dispute':
            s.sac_one(g); g.draw(2); s.make(g, 'treasure'); g.gy.append(c); return
        if c in ('Big Score', 'Unexpected Windfall'):
            if g.hand: g.gy.append(g.hand.pop(max(range(len(g.hand)), key=lambda k: g.is_land(g.hand[k]))))
            g.draw(2); s.make(g, 'treasure', 2); g.gy.append(c); return
        if c == 'Village Rites': s.sac_one(g, creature=True); g.draw(2); g.gy.append(c); return
        if c == 'Harrow':
            l = next((q for q in g.bf if 'land' in q.tags), None)
            if l: g.sacrifice(l)
            g.put_lands(2, tapped=False); g.gy.append(c); return
        if c == 'Torment of Hailfire':
            X = g.avail_spent if hasattr(g, 'avail_spent') else 0
            g.gy.append(c); return
        if c == "Jeska's Will":
            for _ in range(4): g.enter('Treasure', token=True, sick=False, tags=('artifact', 'treasure', 'temp'))
            g.draw(3); g.gy.append(c); return
        if c == 'Life from the Loam':
            for x in [x for x in g.gy if g.is_land(x)][:3]: g.gy.remove(x); g.hand.append(x)
            g.gy.append(c); return
        super().resolve(g, c)
    # Torment needs X: handle by overriding main cast via cost(); damage applied here
    def main(s, g, second=False):
        if not second: g.died_this_turn = 0
        super().main(g, second)
        s.loops(g)
        if g.on(KORV) and second:
            # crack clues with spare mana, then feed tokens to free outlets when a payoff is out
            for p in [p for p in g.bf if 'clue' in p.tags]:
                if g.can_pay('{2}'): g.pay('{2}'); g.sacrifice(p)
        if second and any(g.on(o) for o in OUTLET) and (g.on('Mayhem Devil') or any(g.on(d) for d in DRAIN_DIES) or g.on(KORV)):
            for p in [p for p in g.bf if p.token and g.is_cre_perm(p)]:
                g.sacrifice(p)
                if g.on('Goblin Bombardment'): g.damage(1)
    def have(s, g, n): return g.on(n) or (n in RECUR and n in g.gy)
    def loops(s, g):
        if g.loop_done: return
        for pieces, pay in LOOPS:
            if all(s.have(g, n) for n in pieces):
                ok = True if pay == 'self' else (g.on('Blood Artist') or g.on('Falkenrath Noble')) if pay == 'artist' else any(g.on(x) for x in PAYOFF)
                if pay == 'artist' and not ok and (g.on('Zulaport Cutthroat') or g.on('Mayhem Devil')):
                    ok = max([g.life[k] for k in g.alive()] or [0]) <= 34     # life-limited, still enough
                if ok:
                    g.loop_done = True; g.stats['loop_win'] += 1
                    for k in range(3): g.life[k] = 0
                    return
        if g.on('Mahadi, Emporium Master') and g.on('Revel in Riches') and any(g.on(o) for o in OUTLET):
            g.revel_armed = True
    def tutor_pick(s, g, kind, cond):
        # fetch the piece that completes the most-assembled loop, else the payoff, else default
        best = None
        for pieces, pay in LOOPS:
            missing = [n for n in pieces if not s.have(g, n) and n not in g.hand]
            pays = ['Blood Artist'] if pay == 'artist' else list(PAYOFF)
            if not any(g.on(x) or x in g.hand for x in pays): missing.append(next((x for x in pays if x in g.lib), None))
            missing = [m for m in missing if m]
            if missing and all(m in g.lib for m in missing) and (best is None or len(missing) < len(best)): best = missing
        if best:
            for m in best:
                if super().tutor_pick.__func__ and True:
                    u = card(m)['type']
                    if 'creature' in kind and 'Creature' not in u: continue
                    return m
        return super().tutor_pick(g, kind, cond)
    def upkeep(s, g):
        tr = sum(1 for p in g.bf if 'treasure' in p.tags)
        if g.on('Revel in Riches') and (tr >= 10 or getattr(g, 'revel_armed', False)):
            g.stats['revel_win'] += 1
            for k in range(3): g.life[k] = 0
        if g.on('Awakening Zone'): g.make((0, 1, ('Eldrazi Spawn',)))
        if g.on('Reassembling Skeleton') is False and 'Reassembling Skeleton' in g.gy and g.can_pay('{1}{B}'):
            g.pay('{1}{B}'); g.gy.remove('Reassembling Skeleton'); g.enter('Reassembling Skeleton')
    def end_step(s, g):
        for p in [p for p in g.bf if 'temp' in p.tags]: g.leave(p)
        if g.on('Mahadi, Emporium Master'): s.make(g, 'treasure', getattr(g, 'died_this_turn', 0))
        if g.on('Ziatora, the Incinerator'):
            q = s.fodder(g, creature=True)
            if q: pw = max(1, q.p + q.ctr); g.sacrifice(q); g.damage(pw); s.make(g, 'treasure', pw)
    # -------- combat --------
    EQUIP = {'Embercleave': (0, 1, True, False), 'Sword of Feast and Famine': ('{2}', 2, False, False), 'Grafted Exoskeleton': ('{2}', 2, False, True),
             'Sword of Fire and Ice': ('{2}', 2, False, False), 'Rancor': (0, 2, False, False)}
    def suit_up(s, g):
        k = next((p for p in g.bf if p.name == KORV), None)
        if not k: return
        g.korv_gear = getattr(g, 'korv_gear', set()) & {p.name for p in g.bf}
        for p in g.bf:
            if p.name in s.EQUIP and p.name not in g.korv_gear:
                cost = s.EQUIP[p.name][0]
                if cost == 0 or g.can_pay(cost):
                    if cost: g.pay(cost)
                    g.korv_gear.add(p.name)
    def combat(s, g):
        s.suit_up(g)
        atk = s.attackers(g)
        if not atk: return
        k = next((p for p in atk if p.name == KORV), None)
        if k: s.sac_one(g)
        gear = getattr(g, 'korv_gear', set()) if k else set()
        if k and 'Embercleave' in g.hand:
            red = max(0, 6 - len(atk))
            if g.can_pay('{R}{R}', max(0, red - 2)):
                g.pay('{R}{R}', max(0, red - 2)); g.hand.remove('Embercleave'); g.enter('Embercleave'); gear = gear | {'Embercleave'}; g.korv_gear = gear
        bonus = sum(s.EQUIP[e][1] for e in gear)
        dbl = 2 if any(s.EQUIP[e][2] for e in gear) else 1
        infect = any(s.EQUIP[e][3] for e in gear)
        pw = lambda p: p.p + p.ctr + p.tmp + (bonus if p is k else 0)
        hit, dmg = s.swing(g, atk, pw)
        if k and k in hit:
            kd = pw(k) * dbl; dmg -= pw(k)
            if infect and g.alive():
                g.poison = getattr(g, 'poison', [0, 0, 0])
                tgt = min(g.alive(), key=lambda j: 10 - g.poison[j])
                g.poison[tgt] += kd
                if g.poison[tgt] >= 10: g.life[tgt] = 0; g.stats['poison_kill'] += 1
            elif not infect: g.damage(kd, cmd=True)
        g.damage(dmg)
        if hit and g.on('Professional Face-Breaker'): s.make(g, 'treasure')
        if any(p.name == 'Goldspan Dragon' for p in atk): s.make(g, 'treasure')
    def before_wipe(s, g):
        """In response to a wrath: with a free sac outlet out, sacrifice every creature for Korvold cards / drain triggers."""
        if not any(g.on(o) for o in OUTLET): return
        for p in [p for p in g.bf if g.is_cre_perm(p) and 'indestructible' not in p.tags and p.name != KORV and p.name not in OUTLET]:
            g.sacrifice(p); g.stats['sac_in_response'] += 1
    def engine_target(s, g):
        for n in (KORV, 'Pitiless Plunderer', 'Mayhem Devil', 'Academy Manufactor'):
            p = next((p for p in g.bf if p.name == n), None)
            if p: return p

class KorvoldX(Korvold):
    """Torment of Hailfire: pay X with everything left, opponents lose 3 per repeat they can't pay for (goldfish: ~all)."""
    def resolve(s, g, c):
        if c == 'Torment of Hailfire':
            X = g.avail()   # remaining after BB were paid by cost(); cost() already tapped them -> use pre-tapped estimate
            g.gy.append(c); return
        super().resolve(g, c)
    def main(s, g, second=False):
        need = max([g.life[k] for k in g.alive()] or [0])
        if 'Torment of Hailfire' in g.hand and g.avail() - 2 >= (2 * need + 2) // 3:
            X = g.avail() - 2
            if X > 0 and g.can_pay('{B}{B}', X):
                g.pay('{B}{B}', X); g.hand.remove('Torment of Hailfire'); g.gy.append('Torment of Hailfire')
                g.drain(3 * X // 2)   # opponents sacrifice/discard about half the repeats away
                g.stats['torment'] += 1
        super().main(g, second)

MOD = KorvoldX()
def run(deck, cmd, N=4000, seed=1, mode='gold'): return core.run(deck, cmd, MOD, N, seed, mode)

if __name__ == '__main__':
    d, c = core.load(sys.argv[1] if len(sys.argv) > 1 else 'korvold')
    for mode in ('gold', 'disrupt', 'pod'):
        K, ST = run(d, c, 3000, 11, mode)
        print(mode, 'T6', core.cum(K, 6), 'T8', core.cum(K, 8), 'T10', core.cum(K, 10), 'T12', core.cum(K, 12), core.podwin(K) if mode == 'pod' else '', {k: round(v, 2) for k, v in ST.items()})
