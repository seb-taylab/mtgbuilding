"""Landfall (Aesi, Tyrant of Gyre Strait) model.
Engine: extra land drops (Aesi, Exploration, Azusa, Dryad, Oracle, Burgeoning) + fetchlands (2 landfalls each) + land recursion
(Ramunap / Crucible / Conduit replay fetches; Lumra, Splendid Reclamation, World Shaper return lands).
Payoffs modelled: Aesi / Tatyova Benthic Druid draws, Lotus Cobra mana, Tireless Provisioner treasure,
Scute Swarm (copies at 6+ lands), Avenger plants, Rampaging Baloths, Field of the Dead, Tatyova Steward land creatures,
Craterhoof (cast only when it kills or the board is wide). Tutors (Natural Order, GSZ, Finale) fetch Craterhoof or Avenger.
Not modelled: Retreat to Coralhelm scry/untap, opponents' life gain, our own life total."""
DECK_GUARD = int(__import__('os').environ.get('DECK_GUARD', '10'))   # Aesi's optional draws stop with this many cards left
TATY_GUARD = int(__import__('os').environ.get('TATY_GUARD', '15'))  # with Tatyova (mandatory draw per land) out and this few cards left, no optional land entries
PUTS_LAND = __import__('re').compile(r'land cards?[^.]*onto the battlefield|onto the battlefield[^.]*\bland\b', __import__('re').I)
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
from core import card
from base import Base

TUTOR = {'Natural Order', "Green Sun's Zenith", 'Finale of Devastation', 'Eldritch Evolution'}
RECUR = {'Ramunap Excavator', 'Crucible of Worlds', 'Conduit of Worlds'}
FETCH = re.compile(r'Sacrifice [^:]*: Search your library for', re.I)

class Landfall(Base):
    POD_READY = True               # 29 Nov: certified 100/100 - plays against the pod model v2 (its real lists, answers, counters, attacks)
    KEY = ['Craterhoof Behemoth', 'Avenger of Zendikar', 'Scute Swarm', 'Exploration', 'Azusa, Lost but Seeking', 'Tatyova, Steward of Tides']
    HOLD = {'Craterhoof Behemoth'}
    def extra_drops(s, g):
        e = 0
        for p in g.bf:
            e += {'Aesi, Tyrant of Gyre Strait': 1, 'Exploration': 1, 'Azusa, Lost but Seeking': 2, 'Dryad of the Ilysian Grove': 1,
                  'Oracle of Mul Daya': 1, 'Mina and Denn, Wildborn': 1, 'Tatyova, Benthic Druid': 0}.get(p.name, 0)
        return e
    def low(s, g):
        """29 Nov audit: decking now loses. Tatyova's draw is mandatory - near the bottom of the library the pilot stops optional land entries."""
        return g.on('Tatyova, Benthic Druid') and len(g.lib) <= TATY_GUARD
    def land_drops(s, g):
        if s.low(g): g.stats['deck_guard_drop'] += 1; return
        allowed = 1 + s.extra_drops(g) + g.bonus_drops
        while g.drops_used < allowed:
            if any(p.name in ('Oracle of Mul Daya', 'Augur of Autumn') for p in g.bf) and g.lib and g.is_land(g.lib[0]):
                g.hand.insert(0, g.lib.pop(0))
            lands = [c for c in g.hand if g.is_land(c) and not g.hold_land(c)]
            if lands:
                lands.sort(key=lambda c: ('Channel —' in g.text(c), not FETCH.search(g.text(c)), bool(re.search('enters tapped', g.text(c)))))
                g.drops_used += 1; g.play_land(lands[0]); continue
            fet = [c for c in g.gy if g.is_land(c) and FETCH.search(g.text(c))]
            if fet and any(p.name in RECUR for p in g.bf):
                c = fet[0]; g.gy.remove(c); g.hand.append(c); g.drops_used += 1; g.play_land(c); continue
            break
    def hoof_lethal(s, g, extra_creatures=0):
        cre = [p for p in g.bf if g.is_cre_perm(p)]
        X = len(cre) + 1 + extra_creatures
        atk = [p for p in cre if not p.sick]
        dmg = sum(max(0, s.pw(p)) + X for p in atk) + 5 + X
        need = sum(g.life[k] for k in g.alive())
        k = g.blockers()   # blockers die to trample; lose only their toughness (~2 each)
        return dmg - 2 * k >= need, X
    def worst_in_hand(s, g):
        """The card we would put back: an extra land once we have six or more lands, else our lowest-priority spell."""
        if not g.hand: return None
        ls = [c for c in g.hand if g.is_land(c)]
        if ls and (g.n_lands() >= 6 or len(ls) >= 3): return ls[0]
        sp = [c for c in g.hand if not g.is_land(c)]
        return min(sp, key=lambda c: s.priority(g, c) or 0) if sp else ls[0]
    def colour(s, g, p):
        """A permanent's colours: a token's from its tags (Plants, Insects, Beasts are green), a card's from its identity."""
        if p.token: return {'G'} if p.tags & {'plant', 'scute', 'Insect', 'Beast'} else set()      # Plants, Insects, Scute copies, Beasts are green; Zombies black
        return set(card(p.name).get('colors') or card(p.name)['ci'])
    LANDSIZE = ('Lumra, Bellow of the Woods', 'Ashaya, Soul of the Wild')
    def pw(s, p):
        if 'plant' in p.tags: return p.p + p.ctr + p.tmp
        return p.p + p.ctr + p.tmp
    def refresh(s, g):
        """Lumra / Ashaya: power and toughness each equal to the number of lands we control (28 Nov: Lumra's was fixed at entry, Ashaya's printed 0)."""
        n = g.n_lands()
        for p in g.bf:
            if p.name in s.LANDSIZE and not p.token: p.p = p.t = n
    def kws(s, g, p):
        """Keywords our permanents have (pod.swing_us blocking, vigilance on attack): printed keywords, token tags."""
        if p.token: return {k for k in ('flying', 'reach', 'vigilance', 'trample', 'haste') if k in p.tags}
        k = {x.lower() for x in (card(p.name).get('kw') or [])}
        if g.on('Craterhoof Behemoth') and getattr(g, 'hoof_T', -1) == g.T and g.is_cre_perm(p): k.add('trample')
        return k
    def priority(s, g, c):
        if s.low(g) and PUTS_LAND.search(g.text(c)): return None           # a ramp spell would draw us out (Tatyova)
        t = g.text(c); taty = sum(1 for p in g.bf if p.name == 'Tatyova, Benthic Druid')
        if taty and re.search(r'land cards? from your graveyard (on)?to the battlefield', t, re.I):     # mass land return: one mandatory draw per land per Tatyova
            if len(g.lib) <= taty * sum(1 for x in g.gy if g.is_land(x)) + DECK_GUARD: g.stats['deck_guard_recur'] += 1; return None
        if re.search(r'(^|\n|\. )Draw (two|three|a) cards?', t) and len(g.lib) <= DECK_GUARD + 3 * max(1, taty): return None   # no draw spell into an empty library
        if taty:                                                           # other land entries that draw through Tatyova
            lgy = sum(1 for x in g.gy if g.is_land(x))
            if c == 'Lumra, Bellow of the Woods' and len(g.lib) <= 4 + taty * (lgy + 2) + DECK_GUARD: return None
            if c == 'Genesis Wave' and len(g.lib) <= 2 * g.avail() + DECK_GUARD: return None
            if g.on('Ashaya, Soul of the Wild') and 'Creature' in card(c)['type'] and len(g.lib) <= taty + DECK_GUARD: return None
        if c == 'Craterhoof Behemoth':
            ok, X = s.hoof_lethal(g)
            return 200 if ok or X >= 8 else None
        if c == 'Natural Order' and not any(g.is_cre_perm(p) and 'G' in s.colour(g, p) for p in g.bf): return None   # its additional cost: a green creature to sacrifice
        if c == 'Genesis Wave' and g.avail() < 7: return None                   # X of 4 or more
        if c in TUTOR:
            ok, X = s.hoof_lethal(g)
            if 'Craterhoof Behemoth' in g.lib and (ok or X >= 8): return 190
            if 'Avenger of Zendikar' in g.lib and g.n_lands() >= 6: return 70
            return None
        if c in ('Exploration', 'Burgeoning', 'Azusa, Lost but Seeking', 'Dryad of the Ilysian Grove', 'Oracle of Mul Daya', 'Lotus Cobra'): return 95
        if c in ('Scute Swarm', 'Avenger of Zendikar', 'Rampaging Baloths', 'Tireless Provisioner', 'Tatyova, Steward of Tides', 'Tatyova, Benthic Druid'): return 75
        if c in ('Splendid Reclamation', 'World Shaper', 'Lumra, Bellow of the Woods', 'Six'):
            return 72 if sum(1 for x in g.gy if g.is_land(x)) >= 3 else 30
        return super().priority(g, c)
    def cost(s, g, c):
        if c in ('Green Sun\'s Zenith', 'Finale of Devastation'):
            return card(c)['cost'], 8 if 'Craterhoof Behemoth' in g.lib and s.hoof_lethal(g)[0] else 7
        if c == 'Inspired Idea':                                                 # cleave for {3}{U}{U} when we can, unless hand size does not matter (Reliquary Tower)
            g.cleave_now = g.avail() >= 5 and not g.on('Reliquary Tower')
            return ('{3}{U}{U}', 0) if g.cleave_now else (card(c)['cost'], 0)
        if c == 'Genesis Wave':                                                  # {X}{G}{G}{G}: X is paid (28 Nov: X was taken from mana left over, unpaid)
            g.gw_X = max(0, g.avail() - 3); return card(c)['cost'], g.gw_X
        return super().cost(g, c)
    def resolve(s, g, c):
        if c in TUTOR:
            tgt = 'Craterhoof Behemoth' if 'Craterhoof Behemoth' in g.lib and s.hoof_lethal(g)[0] or 'Avenger of Zendikar' not in g.lib else 'Avenger of Zendikar'
            if c == 'Eldritch Evolution':
                fod = next((p for p in g.bf if p.token and g.is_cre_perm(p)), None)
                if fod: g.sacrifice(fod)
            if c == 'Natural Order':                                             # additional cost: sacrifice a green creature (28 Nov: was free) - the least useful one
                fod = min((p for p in g.bf if g.is_cre_perm(p) and 'G' in s.colour(g, p)), key=lambda p: (not p.token, p.name == g.cmd, s.pw(p)), default=None)
                if fod: g.sacrifice(fod); g.stats['natural_order_sac'] += 1
            if tgt in g.lib: g.lib.remove(tgt); g.enter(tgt)
            if c == "Green Sun's Zenith": g.lib.insert(int(g.rng.random() * (len(g.lib) + 1)), c); return   # 30 Nov review: shuffled into the library (was put in the graveyard)
            g.gy.append(c); return
        if c == 'Growth Spiral': g.draw(1); g.put_lands(1, tapped=False, from_hand=True); g.gy.append(c); return
        if c == 'See Beyond':                                              # draw two, then shuffle a card from hand into the library (28 Nov: counted as +2)
            g.draw(2); x = s.worst_in_hand(g)
            if x: g.hand.remove(x); g.lib.insert(int(g.rng.random() * (len(g.lib) + 1)), x)
            g.gy.append(c); return
        if c == 'Predict':                                                 # name the top card if we can see it (Oracle of Mul Daya / Augur), target ourselves: draw 2; else draw 1 (28 Nov: always 2)
            see = any(p.name in ('Oracle of Mul Daya', 'Augur of Autumn') for p in g.bf)
            if g.lib: g.gy.append(g.lib.pop(0))
            g.draw(2 if see else 1); g.stats['predict_hit' if see else 'predict_miss'] += 1; g.gy.append(c); return
        if c == 'Inspired Idea':                                           # cleaved (5 mana): no hand-size penalty
            if getattr(g, 'cleave_now', False): g.cleaved = getattr(g, 'cleaved', 0) + 1; g.stats['cleaved'] += 1
            g.cleave_now = False; g.draw(3); g.gy.append(c); return
        if c == 'Three Visits': g.put_lands(1, tapped=False, types=('Forest',)); g.gy.append(c); return   # a Forest card only (28 Nov: took any basic)
        if c == 'Splendid Reclamation' or c == 'World Shaper' and False:
            for x in [x for x in g.gy if g.is_land(x)]:
                g.gy.remove(x); p = g.enter(x, sick=False, tags=('land',)); p.tapped = True; g.landfall(p)
            g.gy.append(c); return
        if c == 'Genesis Wave':
            for _ in range(getattr(g, 'gw_X', 0)):
                if not g.lib: break
                x = g.lib.pop(0)
                if g.is_land(x): p = g.enter(x, sick=False, tags=('land',)); g.landfall(p)
                elif card(x)['mv'] <= g.gw_X and 'Instant' not in card(x)['type'] and 'Sorcery' not in card(x)['type']: g.enter(x)
                else: g.gy.append(x)
            g.gy.append(c); return
        super().resolve(g, c)
    # -------- triggers --------
    def on_enter(s, g, p):
        n = p.name
        if n == 'Ashaya, Soul of the Wild':          # nontoken creatures become Forest lands (they tap for G once unsick)
            for q in g.bf:
                if not q.token and g.is_cre(q.name): q.tags |= {'land'}
        elif g.on('Ashaya, Soul of the Wild') and not p.token and g.is_cre(n):
            p.tags |= {'land'}; g.stats['ashaya_landfall'] += 1; g.landfall(p)
        if n == 'Avenger of Zendikar':
            for _ in range(g.n_lands()): g.enter('Plant', token=True, p=0, t=1, tags=('creature', 'plant'))
        elif n == 'Craterhoof Behemoth':
            X = sum(1 for q in g.bf if g.is_cre_perm(q))
            for q in g.bf:
                if g.is_cre_perm(q): q.tmp += X
            p.sick = False; g.hoof_T = g.T; g.stats['hoof'] += 1
        elif n == 'Sakura-Tribe Elder':
            g.sacrifice(p); g.put_lands(1, tapped=True)
        elif n == 'Lumra, Bellow of the Woods':
            for _ in range(4):
                if g.lib: g.gy.append(g.lib.pop(0))
            for x in [x for x in g.gy if g.is_land(x)]:
                g.gy.remove(x); q = g.enter(x, sick=False, tags=('land',)); q.tapped = True; g.landfall(q)
        elif n == 'Uro, Titan of Nature\'s Wrath':
            s.uro_trigger(g)
            if getattr(g, 'uro_escaping', False): g.uro_escaping = False; g.stats['uro_escaped'] += 1   # escaped: it stays (30 Nov card audit)
            else: g.sacrifice(p)
        elif n == 'Wood Elves': g.put_lands(1, tapped=False)
        elif n == 'Tireless Tracker': pass
        elif n == 'Scourge of Fleets' and g.pod and g.pod.v2 and g.pod.opp:   # bounce every opponent creature with toughness X or less, X = Islands we control (28 Nov: did nothing)
            X = sum(1 for q in g.bf if 'land' in q.tags and not q.token and 'Island' in g.ltype(q))
            from threats import is_cre
            for o in g.pod.opp:
                if o.dead or X < 1: continue
                if o.tok: g.stats['scourge_tokens'] += o.tok; o.tok = 0; o.fly_tok = 0; o.sick_tok = 0      # their tokens (1/1 Goblins, Wizards, Birds) cease to exist
                for c in [c for c in list(o.bf) if o.bf[c] > 0 and is_cre(c) and str(card(c)['t']).isdigit() and int(card(c)['t']) <= X]:
                    o.hand += [c] * o.bf[c]; g.stats['scourge_bounced'] += o.bf[c]; o.bf[c] = 0
                if o.cmd_on and str(card(o.CMD)['t']).isdigit() and int(card(o.CMD)['t']) <= X: o.cmd_on = False; g.stats['scourge_cmd'] += 1   # to hand: recast at the same cost
        elif not p.token and g.pod and g.pod.v2 and re.search(r'When this creature enters, you may (destroy|exile) target', g.text(n)): g.control_shot(n)   # Manglehorn: its ETB removal at their board (28 Nov: never fired)
        elif n == 'Eternal Witness': g.draw(1)
        elif n == 'Coiling Oracle' and g.lib:                                    # reveal the top card: a land goes onto the battlefield (landfall), anything else to hand (28 Nov: was a plain draw)
            x = g.lib.pop(0)
            if g.is_land(x): tp = g.enters_tapped(x); q = g.enter(x, sick=False, tags=('land',)); q.tapped = tp; g.land_etb(q); g.landfall(q); g.stats['oracle_land'] += 1
            else: g.hand.append(x)
        s.refresh(g)
    def on_land(s, g, land):
        s.refresh(g)
        names = [p.name for p in list(g.bf)]
        nl = g.n_lands()
        if 'Aesi, Tyrant of Gyre Strait' in names and len(g.lib) > DECK_GUARD: g.draw(1)       # 'you may draw': not into an empty library (29 Nov audit)
        if 'Tatyova, Benthic Druid' in names: g.gain_life(1); g.draw(1)
        if 'Tireless Tracker' in names: g.make('clue')
        if g.T != getattr(g, 'lf_T', -1): g.lf_T = g.T; g.lf_n = 0
        g.lf_n += 1
        for p in list(g.bf):
            if p.name == 'Nissa, Resurgent Animist':
                g.enter('Treasure', token=True, sick=False, tags=('artifact', 'treasure', 'temp'))
                if g.lf_n == 2:                                                  # only the second resolution this turn: reveal until an Elf or Elemental, to hand, rest on the bottom (28 Nov: drew on the 1st and 2nd)
                    i = next((i for i, x in enumerate(g.lib) if re.search(r'\b(Elf|Elemental)\b', card(x)['type'])), None)
                    if i is not None: x = g.lib.pop(i); rest = g.lib[:i]; del g.lib[:i]; g.lib.extend(rest); g.hand.append(x); g.stats['nissa_hit'] += 1
            elif p.name == 'Stone-Seeder Hierophant' and not p.sick and g.lf_n <= 3:
                g.enter('Treasure', token=True, sick=False, tags=('artifact', 'treasure', 'temp'))
        nsc = sum(1 for q in g.bf if q.name == 'Scute Swarm' or 'scute' in q.tags)   # running count (was recounted per Scute: quadratic)
        for p in list(g.bf):
            if p.name == 'Lotus Cobra': g.enter('Treasure', token=True, sick=False, tags=('artifact', 'treasure', 'temp'))
            elif p.name == 'Tireless Provisioner': g.make('treasure')
            elif p.name == 'Rampaging Baloths': g.make((4, 4, ('Beast',)))
            elif p.name == 'Field of the Dead' and len({q.name for q in g.bf if 'land' in q.tags}) >= 7: g.make((2, 2, ('Zombie',)))
            elif p.name == 'Tatyova, Steward of Tides' and nl >= 7:
                l = next((q for q in g.bf if 'land' in q.tags and 'animated' not in q.tags), None)
                if l: l.tags |= {'animated', 'flying'}; l.p = 3; l.t = 3; l.sick = False
            elif p.name == 'Scute Swarm' or ('scute' in p.tags):
                if nsc > 400: continue
                if nl >= 6: g.enter('Scute Swarm', token=True, p=1, t=1, tags=('creature', 'scute')); nsc += 1
                else: g.make((1, 1, ('Insect',)))
        for p in g.bf:
            if 'plant' in p.tags and 'Avenger of Zendikar' in names: p.ctr += 1
        if 'Tatyova, Steward of Tides' in names:
            for q in g.bf:
                if 'animated' in q.tags: q.tags.add('flying')
    def reclaim(s, g):
        """Elvish Reclaimer: {2}, T, sacrifice a land: any land from the library, tapped. One extra landfall a turn."""
        r = next((p for p in g.bf if p.name == 'Elvish Reclaimer' and not p.sick and not p.tapped), None)
        if not r or g.n_lands() < 4 or not g.can_pay('{2}'): return
        land = next((p for p in g.bf if 'land' in p.tags and not p.token and 'Basic' in card(p.name)['type'] and p.tapped), None) or next((p for p in g.bf if 'land' in p.tags and not p.token and 'Basic' in card(p.name)['type']), None)
        if not land: return
        g.pay('{2}'); r.tapped = True; g.sacrifice(land); g.put_lands(1, tapped=True); g.stats['reclaimer'] += 1
    def upkeep(s, g):
        if g.on('Sylvan Library') and g.T <= 8 and g.mylife > 20: g.draw(1); g.lose_life(4, 'library'); g.stats['library'] += 1   # pay 4 life for one extra card while life is high (28 Nov: was free)
    def on_token(s, g, p): pass
    def end_step(s, g):
        for p in [p for p in g.bf if 'temp' in p.tags]: g.leave(p)       # Lotus Cobra / Nissa mana: unspent mana empties at end of turn
        if g.on('Burgeoning') and not (g.pod and g.pod.v2):                # no opponent model: assume each opponent plays a land a turn (old behaviour)
            for _ in range(3):
                l = next((c for c in g.hand if g.is_land(c)), None)
                if not l: break
                g.play_land(l)
    def opp_land(s, g, k):
        """Burgeoning: 'Whenever an opponent plays a land, you may put a land card from your hand onto the battlefield.' (on their turn)"""
        for _ in range(sum(1 for p in g.bf if p.name == 'Burgeoning' and not p.token)):
            l = next((c for c in sorted(g.hand, key=lambda c: (not FETCH.search(g.text(c)), bool(re.search('enters tapped', g.text(c))))) if g.is_land(c)), None)
            if not l: break
            g.play_land(l); g.stats['burgeoning'] += 1
    def opp_end(s, g, k):
        for p in [p for p in g.bf if 'temp' in p.tags]: g.leave(p)       # mana made on an opponent's turn (Cobra off a Burgeoning land) is not ours to keep
    # -------- combat --------
    def combat(s, g):
        s.reclaim(g); s.refresh(g)
        atk = [p for p in s.attackers(g) if (p.name != 'Aesi, Tyrant of Gyre Strait' or g.T >= 9) and (p.name != "Uro, Titan of Nature's Wrath" or len(g.lib) > 1)]   # Uro's attack draws: not into an empty library
        atk += [p for p in g.bf if 'animated' in p.tags and not p.tapped and p not in atk]
        if not atk: return
        hit, dmg = s.swing(g, atk, s.pw)
        hoof = any(p.name == 'Craterhoof Behemoth' for p in g.bf)
        if hoof:   # trample: blocked creatures still push damage past ~2 toughness
            blocked = [p for p in atk if p not in hit]
            dmg += sum(max(0, s.pw(p) - 2) for p in blocked)
        cmd_part = sum(s.pw(p) for p in hit if p.name == g.cmd)
        g.damage(cmd_part, cmd=True); g.damage(dmg - cmd_part)
        for p in atk:                                                    # attacking taps (28 Nov: attackers stayed untapped and blocked on their turns too) - not with vigilance
            if 'vigilance' not in s.kws(g, p): p.tapped = True
            if p.name == "Uro, Titan of Nature's Wrath": s.uro_trigger(g); g.stats['uro_attack'] += 1   # 'enters or attacks'
    def uro_trigger(s, g):
        g.gain_life(3)
        g.draw(1)                                                          # mandatory (attacking with Uro is the optional part - see combat)
        g.put_lands(1, tapped=False, from_hand=True)
    def uro_escape(s, g):
        """30 Nov card audit: Escape - {G}{G}{U}{U}, exile five other cards from our graveyard: Uro is cast from the graveyard and stays.
        Nonland cards are exiled first (lands in the graveyard feed Ramunap / Splendid Reclamation / Lumra)."""
        u = "Uro, Titan of Nature's Wrath"
        if u not in g.gy or g.dead() or s.low(g) or len(g.lib) <= DECK_GUARD: return
        others = [x for x in g.gy if x != u]
        if len(others) < 5 or not g.can_pay('{G}{G}{U}{U}'): return
        g.pay('{G}{G}{U}{U}'); g.gy.remove(u)
        for x in sorted(others, key=lambda x: (g.is_land(x), card(x)['mv']))[:5]: g.gy.remove(x)
        g.uro_escaping = True; g.enter(u)
    def main(s, g, second=False):
        super().main(g, second)
        s.uro_escape(g)
        if second: s.woodland(g)
    def woodland(s, g):
        """Blighted Woodland - {3}{G}, {T}, sacrifice: two basic lands onto the battlefield tapped (two landfalls). Used with mana left over after the turn's spells (4 Dec)."""
        p = next((p for p in g.bf if p.name == 'Blighted Woodland' and not p.tapped), None)
        if p is None or s.low(g) or len(g.lib) <= DECK_GUARD or sum(1 for c in g.lib if 'Basic' in card(c)['type']) < 2: return
        p.tapped = True
        if not g.can_pay('{3}{G}'): p.tapped = False; return
        g.pay('{3}{G}'); g.sacrifice(p); g.put_lands(2, tapped=True, types=('Basic',)); g.stats['woodland'] += 1
    def after_wipe(s, g): pass
    def engine_target(s, g):
        for n in ('Aesi, Tyrant of Gyre Strait', 'Avenger of Zendikar', 'Scute Swarm', 'Exploration', 'Azusa, Lost but Seeking'):
            p = next((p for p in g.bf if p.name == n and not p.token), None)
            if p: return p

MOD = Landfall()
def run(deck, cmd, N=4000, seed=1, mode='gold'): return core.run(deck, cmd, MOD, N, seed, mode)

if __name__ == '__main__':
    d, c = core.load(sys.argv[1] if len(sys.argv) > 1 else 'aesi_landfall_v3')
    for mode in ('gold', 'disrupt', 'pod'):
        K, ST = run(d, c, 3000, 11, mode)
        print(mode, 'T8', core.cum(K, 8), 'T10', core.cum(K, 10), 'T12', core.cum(K, 12), 'podwin' if mode == 'pod' else '', core.podwin(K) if mode == 'pod' else '',
              {k: round(v, 2) for k, v in ST.items()})
