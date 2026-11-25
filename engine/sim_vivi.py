"""Vivi Ornitier model (Izzet spellslinger).
Every noncreature spell with Vivi out = +1/+1 counter on Vivi and 1 damage to each opponent; Vivi's {0} ability adds mana equal
to her power once per turn (activated when the pilot runs out of mana). Curiosity / Ophidian Eye / Tandem Lookout on Vivi draw a card
per opponent hit. Harmonic Prodigy (Wizard triggers twice) and Veyran (instant/sorcery triggers twice) multiply triggers.
Payoffs: Guttersnipe, Electrostatic Field, Firebrand Archer, Coruscation Mage pings; Storm-Kiln Artist treasures; Archmage Emeritus
draws; Birgi mana; Young Pyromancer / Third Path tokens; Aetherflux Reservoir (life per spell, pay 50 = 50 damage); Grapeshot (storm);
Crackle with Power (5 per X). Commander damage: Vivi attacks when big; Rogue's Passage makes her unblockable for {4}.
Rituals, baubles, wheels, Past in Flames (recast cheap spells from the graveyard) are modelled. Swiftfoot Boots shields Vivi
(engine). Not modelled: opponents' hands/counters beyond the pod profile, Mystic Remora's tax (assumed 1 card a turn for 3 turns),
Lightning Bolt's target (cast as a cheap trigger spell)."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
from core import card
from base import Base

N = lambda n: card(n)['name']
VIVI = 'Vivi Ornitier'
EYES = {'Curiosity', 'Ophidian Eye'}
RITUAL = {'Rite of Flame': 2, 'Seething Song': 5, 'Pyretic Ritual': 3, 'Desperate Ritual': 3}
FREE_NET = {'Frantic Search', 'Snap'}
WHEEL = {'Windfall', 'Wheel of Fortune'}
PAYOFF = {'Niv-Mizzet, Visionary', 'Harmonic Prodigy', 'Veyran, Voice of Duality', 'Storm-Kiln Artist', 'Archmage Emeritus', 'Guttersnipe', 'Coruscation Mage',
          'Firebrand Archer', 'Electrostatic Field', 'Young Pyromancer', 'Third Path Iconoclast', 'Tandem Lookout', 'Aetherflux Reservoir'}
BIRGI = None
TRANSMUTE = {'Dizzy Spell': (1, ['Curiosity']), 'Muddle the Mixture': (2, ['Harmonic Prodigy', 'Gitaxian Probe'])}

class Vivi(Base):
    KEY = ['Curiosity', 'Ophidian Eye', 'Harmonic Prodigy', 'Niv-Mizzet, Visionary', 'Veyran, Voice of Duality', "Jeska's Will", 'Guttersnipe', 'Grapeshot']
    def setup(s, g):
        global BIRGI
        BIRGI = N('Birgi, God of Storytelling')
        g.storm = 0; g.vivi_used = -1; g.eye_on = None; g.flux = 40; g.remora = 0
    # ---------- helpers ----------
    def vivi(s, g): return next((p for p in g.bf if p.name == VIVI), None)
    def pw(s, p): return p.p + p.ctr + p.tmp
    def temp_mana(s, g, n):
        for _ in range(n): g.enter('Treasure', token=True, sick=False, tags=('artifact', 'treasure', 'temp'))
    def eyes(s, g):
        v = s.vivi(g)
        if v is None or g.eye_on is not v:          # aura fell off when Vivi left
            for p in [p for p in g.bf if p.name in EYES]: g.leave(p)
            g.eye_on = v if v else None
            return 0
        return sum(1 for p in g.bf if p.name in EYES) + (1 if g.on('Tandem Lookout') else 0)
    def draw_cap(s, g, n):
        n = max(0, min(n, 16 - len(g.hand), len(g.lib) - 2))
        if n: g.draw(n)
    # ---------- casting ----------
    def priority(s, g, c):
        if c == g.cmd: return None
        t = card(c)['type']; v = s.vivi(g)
        if c in TRANSMUTE:
            mv, tg = TRANSMUTE[c]
            return 91 if v and any(x in g.lib for x in tg) and not any(x in g.hand or g.on(x) for x in tg) else None
        if c in EYES: return 96 if v else None
        if c in ("Mishra's Bauble", "Urza's Bauble", 'Manamorphose', 'Gut Shot'): return 94
        if c in RITUAL: return 78 if v else None
        if c == 'Mana Geyser': return 77 if v and g.T >= 4 else None
        if c in PAYOFF or c == BIRGI: return 84
        if c == 'Grapeshot':
            live = [g.life[k] for k in g.alive()]
            return 160 if live and (g.storm + 1 >= min(live) or g.storm >= 6) else None
        if c == 'Crackle with Power':
            X = (g.avail() - 1) // 3
            return 150 if X >= 3 else None
        if c == "Jeska's Will": return 72
        if c == 'Past in Flames':
            return 66 if sum(1 for x in g.gy if card(x)['mv'] <= 2 and ('Instant' in card(x)['type'] or 'Sorcery' in card(x)['type'])) >= 4 else None
        if c in WHEEL: return 62 if len(g.hand) <= 3 else None
        if c == 'Cathartic Reunion': return 60 if len(g.hand) >= 3 else None
        if c == 'Mystic Remora': return 58
        if c in ('Swiftfoot Boots', 'Whispersilk Cloak', 'Key to the City'): return 70 if v else None
        if 'Creature' in t: return 55
        return super().priority(g, c)
    def cost(s, g, c):
        if c == 'Crackle with Power':
            X = (g.avail() - 1) // 3; return '{R}', 3 * X
        if c == 'Treasure Cruise': return '{U}', max(0, 7 - sum(1 for _ in g.gy))
        if c == 'Manamorphose': return '{R}', 1
        if c in TRANSMUTE: return '{1}{U}{U}', 0
        if c == 'Gut Shot': return '', 0
        return super().cost(g, c)
    def trig(s, g, c):
        """Cast triggers. Called once per spell cast."""
        g.storm += 1
        t = card(c)['type']; nonc = 'Creature' not in t; ins = 'Instant' in t or 'Sorcery' in t
        vey = 1 if ins and g.on('Veyran, Voice of Duality') else 0
        prod = sum(1 for p in g.bf if p.name == 'Harmonic Prodigy')
        if g.on(BIRGI): s.temp_mana(g, 1)
        if g.on('Aetherflux Reservoir'):
            g.flux += g.storm
            while g.flux > 55 and g.alive(): g.flux -= 50; g.damage(50); g.stats['flux'] += 1
        if not nonc: return
        v = s.vivi(g)
        if v:
            n = 1 + prod + vey
            v.ctr += n; s.ping(g, n); g.stats['vivi_pings'] += n
            e = s.eyes(g)
            if e: s.draw_cap(g, e * n * len(g.alive() or [0]))
        if g.on('Coruscation Mage'): s.ping(g, 1 + prod + vey)
        if g.on('Firebrand Archer'): s.ping(g, 1 + vey)
        if g.on('Third Path Iconoclast'): g.make((1, 1, ('Soldier',)))
        if ins:
            for p in list(g.bf):
                if p.name == 'Guttersnipe': s.ping(g, 2 * (1 + vey))
                elif p.name == 'Electrostatic Field': s.ping(g, 1 + vey)
                elif p.name == 'Storm-Kiln Artist':
                    for _ in range(1 + vey + prod): g.make('treasure')
                elif p.name == 'Archmage Emeritus': s.draw_cap(g, 1 + vey + prod)
                elif p.name == 'Young Pyromancer':
                    for _ in range(1 + vey + prod): g.make((1, 1, ('Elemental',)))
    HOLD_LIFE = 10                  # before turn 6 the pilot leaves every opponent 10+ life so spells (and their pings) keep flowing
    def ping_cost(s, g, c):
        t = card(c)['type']
        if 'Creature' in t: return 0
        ins = 'Instant' in t or 'Sorcery' in t
        vey = 1 if ins and g.on('Veyran, Voice of Duality') else 0
        prod = sum(1 for p in g.bf if p.name == 'Harmonic Prodigy'); n = 0
        if s.vivi(g): n += 1 + prod + vey
        if g.on('Coruscation Mage'): n += 1 + prod + vey
        if g.on('Firebrand Archer'): n += 1 + vey
        if ins: n += sum(2 * (1 + vey) if p.name == 'Guttersnipe' else (1 + vey) if p.name == 'Electrostatic Field' else 0 for p in g.bf)
        return n
    def ping(s, g, n):
        alive = len(g.alive()); g.drain(n)
        if g.on('Niv-Mizzet, Visionary') and alive: s.draw_cap(g, n * alive); g.stats['niv_draw'] += n * alive
    def resolve(s, g, c):
        if c in TRANSMUTE and getattr(g, 'transmuting', False) is not None and any(x in g.lib for x in TRANSMUTE[c][1]) and c not in getattr(g, 'pif_now', ()):   # transmute from hand: no cast trigger
            x = next(x for x in TRANSMUTE[c][1] if x in g.lib); g.lib.remove(x); g.hand.append(x); g.gy.append(c); g.stats['transmute'] += 1; return
        s.trig(g, c)
        if g.dead(): g.gy.append(c); return
        if c in RITUAL: s.temp_mana(g, RITUAL[c]); g.gy.append(c); return
        if c == 'Manamorphose': s.temp_mana(g, 2); g.draw(1); g.gy.append(c); return
        if c == 'Gut Shot': g.damage(1); g.gy.append(c); return
        if c == 'Mana Geyser': s.temp_mana(g, min(14, 2 * min(g.T, 7)))   # opponents' lands tapped on their last turn: about two in three; g.gy.append(c); return
        if c in ("Mishra's Bauble", "Urza's Bauble"): g.draw(1); g.gy.append(c); return        # sac now, draw next upkeep ≈ draw now
        if c in WHEEL:
            g.gy += g.hand; g.hand = []; s.draw_cap(g, 7); g.gy.append(c); return
        if c == 'Frantic Search':
            g.draw(2); s.discard(g, 2)
            for l in [p for p in g.bf if 'land' in p.tags and p.tapped][:3]: l.tapped = False
            g.gy.append(c); return
        if c == 'Faithless Looting': g.draw(2); s.discard(g, 2); g.gy.append(c); return
        if c == 'Snap':
            for l in [p for p in g.bf if 'land' in p.tags and p.tapped][:2]: l.tapped = False
            g.gy.append(c); return
        if c in ('Brainstorm', 'Ponder', 'Preordain', 'Opt', 'Consider', 'Gitaxian Probe', 'Serum Visions', 'Sleight of Hand'):
            g.draw(1); g.gy.append(c); return
        if c == 'Expressive Iteration': g.draw(2); g.gy.append(c); return
        if c == 'Cathartic Reunion': s.discard(g, 2); g.draw(3); g.gy.append(c); return
        if c == 'Big Score': s.discard(g, 1); g.draw(2); g.make('treasure'); g.make('treasure'); g.gy.append(c); return
        if c == 'Strike It Rich': g.make('treasure'); g.gy.append(c); return
        if c == 'Treasure Cruise': g.draw(3); g.gy.append(c); return
        if c == 'Gamble':
            s.do_tutor(g, c)
            if g.hand: x = g.rng.choice(g.hand); g.hand.remove(x); g.gy.append(x); g.stats['gamble_lost_key'] += x in s.KEY
            g.gy.append(c); return
        if c == "Jeska's Will":
            s.temp_mana(g, 4); g.draw(2); g.gy.append(c); return       # ~4 cards in an opponent's hand; impulse 3 ≈ 2 usable
        if c == 'Grapeshot': g.damage(g.storm); g.stats['grapeshot'] += 1; g.gy.append(c); return
        if c == 'Crackle with Power':
            X = max(1, (g.avail() + 3) // 3); g.damage(5 * X); g.gy.append(c); return
        if c == 'Past in Flames':
            g.gy.append(c)
            for x in sorted([x for x in g.gy if ('Instant' in card(x)['type'] or 'Sorcery' in card(x)['type']) and x != c
                             and not g.PROTECT.search(g.text(x)) and x not in ('Grapeshot',) and x not in TRANSMUTE], key=lambda x: card(x)['mv']):
                if not g.can_pay(card(x)['cost']): continue
                if g.early() and s.ping_cost(g, x) >= min((g.life[k] for k in g.alive()), default=99): break   # house rule: stop flashing back
                g.pay(card(x)['cost']); g.gy.remove(x); s.resolve(g, x)
                if x in g.gy: g.gy.remove(x)          # flashback exiles it
                g.stats['pif_recast'] += 1
                if g.dead(): return
            return
        if c in EYES:
            v = s.vivi(g); g.eye_on = v; g.enter(c); return
        if c == 'Mystic Remora': g.remora = 3; g.enter(c); return
        super().resolve(g, c)
    def discard(s, g, n):
        for _ in range(n):
            if not g.hand: return
            lands = [x for x in g.hand if g.is_land(x)]
            pick = lands[0] if len(lands) > 2 else max(g.hand, key=lambda x: card(x)['mv'])
            g.hand.remove(pick); g.gy.append(pick)
    # ---------- turn ----------
    def upkeep(s, g):
        g.storm = 0
        if g.remora > 0 and g.on('Mystic Remora'):
            g.draw(1); g.remora -= 1
            if g.remora == 0:
                p = next(p for p in g.bf if p.name == 'Mystic Remora'); g.leave(p)
    def main(s, g, second=False):
        super().main(g, second)
        v = s.vivi(g)
        if v and not g.dead() and g.vivi_used != g.T and s.pw(v) >= 1:
            g.vivi_used = g.T; s.temp_mana(g, s.pw(v)); g.stats['vivi_mana'] += s.pw(v)
            super().main(g, second)
    def end_step(s, g):
        for p in [p for p in g.bf if 'temp' in p.tags]: g.leave(p)
    def combat(s, g):
        v = s.vivi(g)
        atk = [p for p in s.attackers(g) if p.name != VIVI or s.pw(p) >= 4]
        if not atk: return
        if v in atk and (g.on('Whispersilk Cloak') or g.on('Key to the City') and g.can_pay('{1}') and (g.pay('{1}') or True)):
            v.tags.add('unblockable')
        elif v in atk and g.on("Rogue's Passage") and g.can_pay('{4}'):
            g.pay('{4}'); v.tags.add('unblockable'); g.stats['passage'] += 1
        hit, dmg = s.swing(g, atk, s.pw)
        v.tags.discard('unblockable') if v else None
        cmd_part = sum(s.pw(p) for p in hit if p.name == VIVI)
        g.damage(cmd_part, cmd=True); g.damage(dmg - cmd_part)
    def engine_target(s, g):
        for n in ('Curiosity', 'Ophidian Eye', 'Harmonic Prodigy', 'Veyran, Voice of Duality', 'Guttersnipe', 'Storm-Kiln Artist'):
            p = next((p for p in g.bf if p.name == n), None)
            if p: return p

MOD = Vivi()
def run(deck, cmd, N=4000, seed=1, mode='gold'): return core.run(deck, cmd, MOD, N, seed, mode)

if __name__ == '__main__':
    d, c = core.load(sys.argv[1] if len(sys.argv) > 1 else 'vivi_v1')
    for mode in ('gold', 'disrupt', 'pod'):
        K, ST = run(d, c, 3000, 11, mode)
        print(mode, 'T6', core.cum(K, 6), 'T8', core.cum(K, 8), 'T10', core.cum(K, 10), 'T12', core.cum(K, 12),
              'podwin', core.podwin(K) if mode == 'pod' else '', {k: round(v, 2) for k, v in ST.items()})
