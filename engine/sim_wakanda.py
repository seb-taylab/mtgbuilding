"""T'Challa, the Black Panther - green-white equipment voltron ("fast Vibranium"), on the shared engine.
Modelled: Vibranium tokens (enter tapped, mana for artifact spells and abilities only), T'Challa's +2 counters per artifact spell of MV 4+,
equipment with printed or parsed power, double strike, trample, flying, infect, indestructible; equip costs incl. Puresteel metalcraft, Hammer of Nazahn
free attach, Blackblade's legendary cost; living-weapon Germs; Genji Glove extra combat; Storm / Bast pumps; Akroma's Will on a lethal turn;
Stoneforge, Steelshaper's Gift, Open the Armory, Gearhulk, Tezzeret, Urza's Saga, Forgemaster, creature tutors; One Ring / Sylvan Library /
Sram / Puresteel / Gauntlets / Omnitool / Chimil card flow; Rogue's Passage, The Great Mound; Mother / Giver of Runes shielding the commander.
A carrier kills one opponent per combat (trample does not spill over), so three opponents need three connecting combats.
Lifelink (Shadowspear, Batterskull) feeds Aetherflux Reservoir's 50-life shot; our life drops 3 a turn from turn 4 (estimate).
Not modelled: opponents' edicts and artifact wipes, Vanquish the Horde (held)."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
from core import card
from base import Base, WORD

CMDR = "T'Challa, the Black Panther"
EQP = {'Colossus Hammer': 10, 'Kaldra Compleat': 5, 'Batterskull': 4, 'Vibranium Strike Gauntlets': 3, 'Hammer of Nazahn': 2, 'Grafted Exoskeleton': 2,
       "Conqueror's Flail": 2, 'Shadowspear': 1, 'Leyline Axe': 1, 'Genji Glove': 0, 'Blackblade Reforged': 0, 'Adaptive Omnitool': 0, 'Swiftfoot Boots': 0, 'Lightning Greaves': 0}
DORKS = ('Birds of Paradise', 'Mother of Runes', 'Giver of Runes', 'Llanowar Elves', 'Elvish Mystic', "Avacyn's Pilgrim", 'Stoneforge Mystic')
CRE_TUT = ['Stoneforge Mystic', 'Puresteel Paladin', 'Sram, Senior Edificer', 'Storm, Queen of Wakanda', 'Brightglass Gearhulk', 'Bast, Panther Goddess', 'Kuldotha Forgemaster']
_EQ = {}
GENJI_FIRST = os.environ.get('GENJI', '1') == '1'
def eqinfo(n):
    """power, per-thing scaling, keywords, equip cost, auto-attach - printed table first, parsed from the text otherwise."""
    if n in _EQ: return _EQ[n]
    t = card(n)['text'] or ''; L = t.lower()
    m = re.search(r'equipped creature gets \+(\d+)/[+-](\d+)', L); pw = EQP.get(n, int(m.group(1)) if m else 0)
    sc = None; m = re.search(r'equipped creature gets \+(\d+)/\+\d+ for each ([a-z ]+?)(?: you control| attached|\.)', L)
    if m:
        k = m.group(2); sc = (int(m.group(1)), 'artifact' if 'artifact' in k else 'land' if 'land' in k else 'equipment' if 'equipment' in k else 'creature' if 'creature' in k else 'color' if 'color' in k else None)
        if sc[1] and n not in EQP: pw = 0
        if n == "Conqueror's Flail": sc = None
    body = ' '.join(x for x in re.split(r'\.|\n', L.split('equip {')[0]) if 'equipped creature' in x)       # only what the Equipment gives its wearer
    kw = {k for k in ('double strike', 'trample', 'flying', 'infect', 'indestructible', 'hexproof', 'shroud', 'haste') if re.search(r'(has|have|and|,) [^.]*' + k, body)}
    if re.search(r"equipped creature[^.]*can't be blocked", L): kw.add('unblockable')
    if 'loses flying' in L: kw.discard('flying')
    ec = [int(x) for x in re.findall(r'equip \{(\d+)\}', L)]
    auto = bool(re.search(r'when (this equipment|' + re.escape(n.lower()) + r') enters[^.]*attach it to target (legendary )?creature you control', L))
    _EQ[n] = dict(p=pw, sc=sc, kw=kw, cost=(min(ec) if ec else 2), leg=(3 if n == 'Blackblade Reforged' else None), auto=auto, germ='living weapon' in L)
    return _EQ[n]
def is_eq(c): return 'Equipment' in card(c)['type']
def is_art(c): return 'Artifact' in card(c)['type']

class Wakanda(Base):
    HOLD = {'Vanquish the Horde', "Akroma's Will", "Orim's Chant"}
    HALF_SILENCE = ("Orim's Chant",)
    KEY = ['Leyline Axe', 'Shadowspear', 'Vibranium Strike Gauntlets', 'Genji Glove', 'Blackblade Reforged', 'Hammer of Nazahn', 'Kaldra Compleat', 'Colossus Hammer']
    # ---------------- state ----------------
    def setup(s, g):
        g.att = {}; g.poison = [0, 0, 0]; g.ring = 0; g.saga = {}; g.snap = None; g.stops_seen = 0; g.tez = False
        g.mylife = 40
        if 'Leyline Axe' in g.hand: g.hand.remove('Leyline Axe'); g.enter('Leyline Axe')
    def vib(s, g, n=1):
        for _ in range(n):
            p = g.enter('Vibranium', token=True, sick=False, tags=('artifact', 'src', 'vib', 'indestructible')); p.tapped = True
        g.stats['vibranium'] += n
    def n_art(s, g): return sum(1 for p in g.bf if 'artifact' in p.tags or (not p.token and is_art(p.name)))
    def equips(s, g): return [p for p in g.bf if not p.token and is_eq(p.name)]
    def on_carrier(s, g, car): return [e for e in s.equips(g) if g.att.get(id(e)) is car and car in g.bf]
    def carrier(s, g):
        c = next((p for p in g.bf if p.name == g.cmd), None)
        if c: return c
        if g.tax < 4 and g.T < 9: return None                       # the commander is coming back: wait for him
        bodies = [p for p in g.bf if g.is_cre_perm(p) and p.name not in DORKS]
        return max(bodies, key=lambda p: (p.name == 'Storm, Queen of Wakanda', s.power(g, p))) if bodies else None
    def kws(s, g, p):
        k = set()
        for e in s.on_carrier(g, p): k |= eqinfo(e.name)['kw']
        if not p.token:
            kw = card(p.name).get('kw') or []
            for a, b in (('Flying', 'flying'), ('Trample', 'trample'), ('Double strike', 'double strike'), ('Indestructible', 'indestructible')):
                if a in kw: k.add(b)
        if any(e.name == 'Colossus Hammer' for e in s.on_carrier(g, p)): k.discard('flying')
        return k | (p.tags & {'flying', 'unblockable', 'double strike'})
    def power(s, g, p):
        v = p.p + p.ctr + p.tmp
        for e in s.on_carrier(g, p):
            i = eqinfo(e.name); v += i['p']
            if i['sc'] and i['sc'][1]:
                n = {'artifact': s.n_art(g), 'land': g.n_lands(), 'equipment': len(s.on_carrier(g, p)), 'creature': g.count(g.is_cre_perm), 'color': 2}[i['sc'][1]]
                v += i['sc'][0] * n
        return max(0, v)
    def attach(s, g, e, car):
        old = g.att.get(id(e)); g.att[id(e)] = car
        if old is not None and old is not car and old in g.bf and 'germ' in old.tags: g.bf.remove(old)     # a bare 0/0 Germ dies
        if 'indestructible' in eqinfo(e.name)['kw']: car.tags.add('indestructible')
        if 'haste' in eqinfo(e.name)['kw']: car.sick = False
    def free_equip(s, g): return g.on('Puresteel Paladin') and s.n_art(g) >= 3 or g.on('Ardenn, Intrepid Archaeologist')
    def equip_cost(s, g, e, car):
        if s.free_equip(g): return 0
        i = eqinfo(e.name); off = 1 if g.on('Auriok Steelshaper') else 0
        if i['leg'] and not car.token and 'Legendary' in card(car.name)['type']: return max(0, i['leg'] - off)
        if e.name == 'Blackblade Reforged': return 7 - off
        return max(0, i['cost'] - off)
    # ---------------- mana: Vibranium pays for artifacts and abilities only ----------------
    def _lock(s, g): v = [p for p in g.bf if 'vib' in p.tags and not p.tapped]; [setattr(p, 'tapped', True) for p in v]; return v
    def can(s, g, cost, extra=0, art=True):
        v = [] if art else s._lock(g); r = g.can_pay(cost, extra); [setattr(p, 'tapped', False) for p in v]; return r
    def spend(s, g, cost, extra=0, art=True):
        v = [] if art else s._lock(g); r = g.pay(cost, extra); [setattr(p, 'tapped', False) for p in v]; return r
    def gen(s, n): return '{%d}' % n if n else ''
    # ---------------- casting ----------------
    def priority(s, g, c):
        if c in s.HOLD: return None
        u = card(c); t = u['type']
        if c in ('Inscription of Abundance',): return None           # used at combat
        if c == 'Summoner\'s Pact' and g.n_lands() < 5: return None
        if c in ("Steelshaper's Gift", 'Open the Armory', 'Enlightened Tutor', 'Stoneforge Mystic', 'Puresteel Paladin', 'Sram, Senior Edificer'): return 80 - u['mv']
        if c == 'Genji Glove': return 79                              # the extra combat comes down before any other equipment
        if is_eq(c):
            i = eqinfo(c); return 70 + (4 if i['kw'] & {'double strike', 'trample', 'flying', 'unblockable'} else 0) + min(6, i['p']) - u['mv']
        if c in ('Mother of Runes', 'Giver of Runes'): return 66
        if c in ("Nature's Lore", 'Three Visits', 'Farseek', 'Rampant Growth', 'Skyshroud Claim', 'Utopia Sprawl', 'Wild Growth'): return 90 - u['mv']
        return super().priority(g, c)
    def main(s, g, second=False):
        if g.stats['lethal_stopped'] > g.stops_seen and g.snap:       # the table answered the kill: undo commander damage and poison too
            g.stops_seen = g.stats['lethal_stopped']; g.cdmg, g.poison = list(g.snap[0]), list(g.snap[1])
        s.land_drops(g)
        for _ in range(30):
            if g.dead(): return
            if g.one_spell and g.casts >= 1: break
            if g.cmd_zone and g.T >= 2 and s.can(g, card(g.cmd)['cost'], g.tax, art=False):
                s.spend(g, card(g.cmd)['cost'], g.tax, art=False); g.cmd_zone = False; g.casts += 1; g.enter(g.cmd); g.stats['cmd_cast'] += 1
                s.land_drops(g); continue
            opts = sorted([(s.priority(g, c), c) for c in g.hand if not g.is_land(c) and s.priority(g, c) is not None], reverse=True)
            rsv = g.reserve(); cast = False
            for pr, c in opts:
                u = card(c); a = is_art(c); cost = u['cost']; extra = 0
                if c == "Nature's Rhythm" or c == 'Chord of Calling': extra = 2
                if rsv and g.avail() - u['mv'] - extra < rsv: continue
                if s.can(g, cost, extra, art=a):
                    s.spend(g, cost, extra, art=a); g.hand.remove(c); g.casts += 1
                    if a and u['mv'] >= 4:
                        t = next((p for p in g.bf if p.name == CMDR), None)
                        if t: t.ctr += 2; g.stats['tchalla_counters'] += 2
                    if is_eq(c) and g.on('Sram, Senior Edificer'): g.draw(1)
                    s.resolve(g, c); cast = True; break
            if not cast: break
            s.land_drops(g)
        s.abilities(g); s.equip_pass(g); s.spare(g)
    def eq_pick(s, g, limit=99, pool=None):
        pool = g.lib if pool is None else pool; car = s.carrier(g); have = {e.name for e in s.equips(g)} | set(g.hand)
        if GENJI_FIRST and 'Genji Glove' in pool and limit >= 5 and 'Genji Glove' not in have: return 'Genji Glove'   # the only extra-combat card: every tutor gets it first
        haveinfo = [eqinfo(n) for n in have if n.lower() in core.IDX and is_eq(n)]
        ev = any(i['kw'] & {'trample', 'flying', 'unblockable'} for i in haveinfo); ds = any('double strike' in i['kw'] for i in haveinfo)
        cheap = g.on('Puresteel Paladin') or g.on('Hammer of Nazahn') or 'Puresteel Paladin' in g.hand or g.on('Stoneforge Mystic')
        def score(n):
            i = eqinfo(n); mv = card(n)['mv']; pw = i['p'] + (6 if i['sc'] else 0)
            v = pw / (1.0 + mv + (0 if cheap or i['auto'] or i['germ'] else (i['leg'] or i['cost'])))
            if not ev and i['kw'] & {'trample', 'flying', 'unblockable'}: v += 3
            if not ds and 'double strike' in i['kw']: v += 2.5
            if n == 'Colossus Hammer' and cheap: v += 4
            if n == 'Kaldra Compleat' and g.on('Stoneforge Mystic'): v += 5
            return v
        c = [n for n in pool if is_eq(n) and card(n)['mv'] <= limit]
        return max(c, key=score) if c else None
    def small_pick(s, g, art_only=True):
        """Best artifact / creature of mana value 1 or less still in the library (Gearhulk, Tezzeret, Urza's Saga)."""
        wide = [] if art_only else ["Sigarda's Aid", 'Mother of Runes', 'Giver of Runes', 'Birds of Paradise', 'Utopia Sprawl']
        for n in (['Colossus Hammer'] if (g.on('Puresteel Paladin') or g.on('Hammer of Nazahn') or g.on("Sigarda's Aid")) else []) + wide[:1] + ['Shadowspear', 'Sol Ring', 'Colossus Hammer'] + wide[1:] + ['Mox Opal', 'Mox Amber', 'Chrome Mox', 'Lotus Petal']:
            if n in g.lib: return n
        return next((n for n in g.lib if card(n)['mv'] <= 1 and is_art(n) and not g.is_land(n)), None)
    def cre_pick(s, g, limit=99, green=False):
        ok = lambda n: not green or 'G' in card(n)['ci']
        for n in CRE_TUT:
            if n in g.lib and card(n)['mv'] <= limit and not g.on(n) and n not in g.hand and ok(n): return n
        pool = [n for n in g.lib if g.is_cre(n) and card(n)['mv'] <= limit and ok(n)]
        return max(pool, key=lambda n: card(n)['mv']) if pool else None
    def resolve(s, g, c):
        if c == 'Enlightened Tutor':                                   # artifact to the top of the library
            e = s.eq_pick(g)
            if e: g.lib.remove(e); g.lib.insert(0, e); g.stats['tutored'] += 1
            g.gy.append(c); return
        if c in ("Steelshaper's Gift", 'Open the Armory'):
            p = s.eq_pick(g)
            if p: g.lib.remove(p); g.hand.append(p); g.stats['tutored'] += 1
            g.gy.append(c); return
        if c in ("Eladamri's Call", 'Sylvan Tutor', "Summoner's Pact", "Worldly Tutor"):
            p = s.cre_pick(g, green=(c == "Summoner's Pact"))
            if c == "Summoner's Pact": g.pact = g.T + 1
            if p:
                g.lib.remove(p); g.stats['tutored'] += 1
                if c in ('Sylvan Tutor', 'Worldly Tutor'): g.lib.insert(0, p)
                else: g.hand.append(p)
            g.gy.append(c); return
        if c in ("Nature's Rhythm", 'Chord of Calling'):
            p = s.cre_pick(g, 2)
            if p: g.lib.remove(p); g.enter(p); g.stats['tutored'] += 1
            g.gy.append(c); return
        if c in ("Nature's Lore", 'Three Visits', 'Farseek', 'Rampant Growth', 'Skyshroud Claim'):      # 'a Forest card' ramp the generic rule misses
            g.put_lands(2 if c == 'Skyshroud Claim' else 1, tapped=c in ('Farseek', 'Rampant Growth')); g.gy.append(c); return
        if c in ('Utopia Sprawl', 'Wild Growth'):
            g.enter('Sprawl', token=True, sick=False, tags=('src', 'any')); return
        super().resolve(g, c)
    def on_enter(s, g, p):
        n = p.name
        if n == CMDR: s.vib(g, 1)
        if n == "Shuri's Fabricator": s.vib(g, 2)
        if n == 'Chrome Mox':
            x = next((h for h in sorted(g.hand, key=lambda h: card(h)['mv'], reverse=True) if not g.is_land(h) and not is_art(h) and h not in s.KEY), None)
            if x: g.hand.remove(x)
            else: g.bf.remove(p); return
        if n == 'Mox Diamond':
            x = next((h for h in g.hand if g.is_land(h)), None)
            if x and g.n_lands() + sum(1 for h in g.hand if g.is_land(h)) >= 3: g.hand.remove(x)
            else: g.bf.remove(p); return
        if n == 'Stoneforge Mystic':
            e = s.eq_pick(g)
            if e: g.lib.remove(e); g.hand.append(e); g.stats['tutored'] += 1
        if n == 'Brightglass Gearhulk':
            for _ in range(2):
                e = s.small_pick(g, art_only=False)
                if e: g.lib.remove(e); g.hand.append(e)
        if n == 'Tezzeret, Cruel Captain':
            e = s.small_pick(g)
            if e: g.lib.remove(e); g.hand.append(e)
        if n == "Urza's Saga": g.saga[id(p)] = g.T
        if n == 'Weapons Vendor': g.draw(1)
        if n == 'Kor Outfitter':
            car = s.carrier(g); loose = [e for e in s.equips(g) if car and g.att.get(id(e)) is not car]
            if loose: s.attach(g, max(loose, key=lambda e: s.equip_cost(g, e, car)), car)
        if is_eq(n):
            i = eqinfo(n)
            if g.on('Puresteel Paladin'): g.draw(1)
            if i['germ']:
                germ = g.enter('Germ', token=True, p=0, t=0, tags=('creature', 'germ')); germ.sick = 'haste' not in i['kw']; s.attach(g, p, germ)
            car = s.carrier(g)
            if car and (i['auto'] or g.on('Hammer of Nazahn') or g.on("Sigarda's Aid")) and not (i['germ'] and car.name != g.cmd): s.attach(g, p, car)
    def on_land(s, g, p):
        if p.name == "Urza's Saga": g.saga[id(p)] = g.T
    # ---------------- activated abilities, equipping, spare mana ----------------
    def abilities(s, g):
        sfm = next((p for p in g.bf if p.name == 'Stoneforge Mystic' and not p.sick and not p.tapped), None)
        if sfm:
            big = [e for e in g.hand if is_eq(e) and card(e)['mv'] >= 3]
            if big and s.can(g, '{1}{W}'):
                e = max(big, key=lambda e: card(e)['mv']); s.spend(g, '{1}{W}'); sfm.tapped = True; g.hand.remove(e); g.enter(e); g.stats['stoneforge'] += 1
        sh = next((p for p in g.bf if p.name == 'Stonehewer Giant' and not p.sick and not p.tapped), None)
        if sh and s.can(g, '{1}{W}'):
            e = s.eq_pick(g); car = s.carrier(g)
            if e and car: s.spend(g, '{1}{W}'); sh.tapped = True; g.lib.remove(e); pe = g.enter(e); s.attach(g, pe, car); g.stats['tutored'] += 1
        fm = next((p for p in g.bf if p.name == 'Kuldotha Forgemaster' and not p.sick and not p.tapped), None)
        if fm:
            fod = [p for p in g.bf if 'vib' in p.tags or p.name in ('Chrome Mox', 'Mox Amber') and not p.token][:3]
            tgt = next((n for n in ('Kaldra Compleat', 'Colossus Hammer', 'Genji Glove', 'Leyline Axe') if n in g.lib), None)
            if len(fod) == 3 and tgt:
                for p in fod: g.leave(p)
                fm.tapped = True; g.lib.remove(tgt); g.enter(tgt); g.stats['forgemaster'] += 1
        for p in [p for p in g.bf if p.name == "Urza's Saga" and g.T - g.saga.get(id(p), g.T) >= 2]:
            e = s.small_pick(g); g.leave(p)
            if e: g.lib.remove(e); g.enter(e); g.stats['saga'] += 1
    def equip_pass(s, g):
        car = s.carrier(g)
        if not car: return
        todo = [e for e in s.equips(g) if g.att.get(id(e)) is not car and not (eqinfo(e.name)['germ'] and g.att.get(id(e)) in g.bf and car.name != g.cmd and False)]
        have = s.kws(g, car)
        def rank(e):
            i = eqinfo(e.name); c = s.equip_cost(g, e, car)
            return (e.name != 'Genji Glove', -(bool(i['kw'] & {'trample', 'flying', 'unblockable'}) and not have & {'trample', 'flying', 'unblockable'}), -('double strike' in i['kw'] and 'double strike' not in have), c - i['p'] - (5 if i['sc'] else 0))
        movers = [p for p in g.bf if p.name in ('Brass Squire', 'Auriok Windwalker') and not p.sick and not p.tapped]
        vendor = g.on('Weapons Vendor')
        for e in sorted(todo, key=rank):
            c = s.equip_cost(g, e, car)
            if 'power 3 or greater' in (card(e.name)['text'] or '') and s.power(g, car) < 3: continue      # O-Naginata
            if movers and c > 0 and not (eqinfo(e.name)['germ'] and g.att.get(id(e)) in g.bf): movers.pop().tapped = True; s.attach(g, e, car); g.stats['equips'] += 1; continue
            if vendor and c > 1 and s.can(g, '{1}'): vendor = False; s.spend(g, '{1}'); s.attach(g, e, car); g.stats['equips'] += 1; continue
            if eqinfo(e.name)['germ'] and g.att.get(id(e)) in g.bf and c > 3: continue        # the Germ keeps swinging on its own
            if s.can(g, s.gen(c)): s.spend(g, s.gen(c)); s.attach(g, e, car); g.stats['equips'] += 1
    def spare(s, g):
        fair = next((p for p in g.bf if p.name == "Inventors' Fair" and not p.tapped), None)     # {4}, T, sacrifice: artifact to hand (Genji Glove first)
        if fair and s.n_art(g) >= 3 and g.T >= 5 and not g.on('Genji Glove') and 'Genji Glove' not in g.hand and 'Genji Glove' in g.lib and g.avail() >= 5 and s.can(g, '{4}'):
            s.spend(g, '{4}'); g.leave(fair); g.lib.remove('Genji Glove'); g.hand.append('Genji Glove'); g.stats['tutored'] += 1
        mound = next((p for p in g.bf if p.name == 'The Great Mound' and not p.tapped), None)
        if mound and g.avail() >= 4 and s.can(g, '{3}'): s.spend(g, '{3}'); mound.tapped = True; s.vib(g, 1)
    # ---------------- turn hooks ----------------
    def upkeep(s, g):
        if g.on('The One Ring'): g.ring += 1; g.draw(min(g.ring, 3))
        if g.on('Sylvan Library'): g.draw(1)
        if getattr(g, 'pact', 0) == g.T: g.pact = 0; s.spend(g, '{2}{G}{G}', art=False)      # Summoner's Pact comes due
        if g.T >= 4: g.mylife -= 3 if g.prof['block'] else 0                     # the table chips at us from turn 4 (estimate)
        g.att = {k: v for k, v in g.att.items() if v in g.bf}
    def end_step(s, g):
        if g.on('Chimil, the Inner Sun'):
            for i, c in enumerate(g.lib[:12]):
                if not g.is_land(c) and card(c)['mv'] <= 5:
                    g.lib.pop(i); t = card(c)['type']
                    if 'Instant' in t or (c in s.HOLD): g.hand.append(c)
                    else: s.resolve(g, c)
                    g.stats['discover'] += 1; break
    def cmd_shield(s, g):
        car = next((p for p in g.bf if p.name == g.cmd), None)
        if not car: return False
        if any(p.name in ('Mother of Runes', 'Giver of Runes') and not p.sick for p in g.bf) and g.rng.random() < .7: return True
        return 'indestructible' in s.kws(g, car) and g.rng.random() < .5          # destroy effects miss; exile, bounce and edicts do not
    def engine_target(s, g):
        car = s.carrier(g); on = s.on_carrier(g, car) if car else []
        return max(on, key=lambda e: eqinfo(e.name)['p'] + (5 if eqinfo(e.name)['sc'] else 0) + (4 if 'double strike' in eqinfo(e.name)['kw'] else 0)) if on else None
    def after_wipe(s, g): g.att = {k: v for k, v in g.att.items() if v in g.bf}
    # ---------------- combat ----------------
    def hit(s, g, dmg, cmd=False, infect=False, link=False):
        """One creature's combat damage goes to one opponent: the one it finishes fastest. Returns True if it connected with a living player."""
        al = g.alive()
        if not al or dmg <= 0: return False
        def need(k): return min(g.life[k], (21 - g.cdmg[k]) if cmd else 99, (10 - g.poison[k]) if infect else 99)
        k = min(al, key=need)
        if g.early():                                       # house rule: hold back, nobody eliminated before the floor
            ok = [x for x in al if need(x) > 1]
            if not ok: g.stats['held_dmg'] += dmg; g.ready_T = min(g.ready_T, g.T); return False
            k = min(ok, key=need); dmg = min(dmg, need(k) - 1)
        if infect:
            g.poison[k] += dmg
            if g.poison[k] >= 10: g.life[k] = 0
        else: g.life[k] -= dmg
        if cmd: g.cdmg[k] += dmg
        g.lost_turn[k] += dmg
        if link: g.mylife += dmg
        return True
    def one_combat(s, g, car, first):
        atk = [p for p in s.attackers(g) if p is car or s.power(g, p) >= 2 and p.name not in DORKS]
        if g.on('Bast, Panther Goddess') and g.count(g.is_cre_perm) < 3: atk = [p for p in atk if p.name != 'Bast, Panther Goddess']
        if not atk: return False
        for p in atk:
            if not any(e.name == 'Batterskull' for e in s.on_carrier(g, p)): p.tapped = True
        lead = car if car in atk else max(atk, key=lambda p: s.power(g, p))
        if lead.name == CMDR: s.vib(g, 1)
        bonus = 0
        if g.on('Bast, Panther Goddess'): bonus += g.count(g.is_cre_perm)
        storm = next((p for p in atk if p.name == 'Storm, Queen of Wakanda' and p is not lead), None)
        k = s.kws(g, lead)
        if storm: bonus += s.power(g, storm); k = k | {'flying'}
        if any(e.name == 'Adaptive Omnitool' for e in s.on_carrier(g, lead)):
            top = g.lib[:6]; a = [c for c in top if is_art(c)]
            if a:
                best = s.eq_pick(g, pool=a) or a[0]; g.lib.remove(best); g.hand.append(best); g.stats['omnitool'] += 1
        pw = s.power(g, lead) + bonus
        # tricks: Inscription (+2 counters), Rogue's Passage, Akroma's Will if it finishes a player
        if 'Inscription of Abundance' in g.hand and s.can(g, '{1}{G}', art=False): s.spend(g, '{1}{G}', art=False); g.hand.remove('Inscription of Abundance'); lead.ctr += 2; pw += 2
        evasive = bool(k & {'flying', 'unblockable', 'trample'})
        if not evasive and g.blockers() and g.on("Rogue's Passage") and g.avail() >= 5 and s.can(g, '{4}'): s.spend(g, '{4}'); evasive = True
        ds = 'double strike' in k; cmd = lead.name == g.cmd; inf = 'infect' in k
        al = g.alive(); need = min(min(g.life[x], (21 - g.cdmg[x]) if cmd else 99, (10 - g.poison[x]) if inf else 99) for x in al)
        if "Akroma's Will" in g.hand and not g.cmd_zone and not ds and pw * 2 >= need > pw * (1 if evasive else 0) and s.can(g, '{3}{W}', art=False):
            s.spend(g, '{3}{W}', art=False); g.hand.remove("Akroma's Will"); ds = True; evasive = True; g.stats['akroma'] += 1
            for p in atk: p.tags.add('flying')
        blocked = (not evasive) and g.blockers() > 0 and g.rng.random() < 0.5
        if 'flying' in k and 'trample' not in k and 'unblockable' not in k and g.blockers() and g.rng.random() < 0.15: blocked = True
        if not blocked:
            dmg = pw * (2 if ds else 1)
            if 'trample' in k and not (k & {'flying', 'unblockable'}) and g.blockers() and g.rng.random() < 0.5: dmg = max(0, dmg - 3 * (2 if ds else 1) + (3 if ds else 0))   # a chump soaks ~3
            link = any(e.name in ('Shadowspear', 'Batterskull', 'Loxodon Warhammer') for e in s.on_carrier(g, lead))
            if s.hit(g, dmg, cmd, inf, link) and any(e.name == 'Vibranium Strike Gauntlets' for e in s.on_carrier(g, lead)): g.draw(1)
        others = [p for p in atk if p is not lead]
        kblock = max(0, g.blockers() - (1 if blocked else 0))
        ground = sorted([p for p in others if not (s.kws(g, p) & {'flying', 'unblockable', 'trample'})], key=lambda p: s.power(g, p), reverse=True)
        for p in others:
            if p in ground[:kblock]: continue
            s.hit(g, s.power(g, p) * (2 if 'double strike' in s.kws(g, p) else 1), p.name == g.cmd, 'infect' in s.kws(g, p), any(e.name in ('Shadowspear', 'Batterskull', 'Loxodon Warhammer') for e in s.on_carrier(g, p)))
        for p in atk: p.tags.discard('flying') if (p.token or 'Flying' not in (card(p.name).get('kw') or [])) else None
        again = first and any(e.name == 'Genji Glove' for e in s.on_carrier(g, lead))
        if again: lead.tapped = False
        return again
    def combat(s, g):
        g.snap = (list(g.cdmg), list(g.poison))
        car = s.carrier(g)
        if s.one_combat(g, car, True) and not g.dead(): s.one_combat(g, car, False)
        if g.on('Aetherflux Reservoir'):
            g.mylife += max(1, g.casts) * (g.casts + 1) // 2                       # 1 + 2 + ... for the spells cast this turn
            while g.mylife >= 51 and g.alive() and not (g.early() and max(g.life[k] for k in g.alive()) <= 50):                                   # pay 50 life: 50 damage to the healthiest opponent left
                k = max(g.alive(), key=lambda k: g.life[k]); g.mylife -= 50; g.life[k] -= 50; g.lost_turn[k] += 50; g.stats['reservoir_shots'] += 1

MOD = Wakanda()
def run(deck, cmd, N=4000, seed=1, mode='gold'): return core.run(deck, cmd, MOD, N, seed, mode)

if __name__ == '__main__':
    d, c = core.load(sys.argv[1] if len(sys.argv) > 1 else 'wakanda_v4')
    for mode in ('gold', 'pod', 'mix'):
        K, ST = run(d, c, 3000, 11, mode)
        print(mode, 'T6', core.cum(K, 6), 'T8', core.cum(K, 8), 'T10', core.cum(K, 10), 'T12', core.cum(K, 12), 'podwin', core.podwin(K), {k: round(v, 2) for k, v in sorted(ST.items())})
