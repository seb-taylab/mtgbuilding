"""T'Challa, the Black Panther - green-white equipment voltron ("fast Vibranium"), on the shared engine.
Modelled: Vibranium tokens (enter tapped, mana for artifact spells and abilities only), T'Challa's +2 counters per artifact spell of MV 4+,
equipment with printed or parsed power, double strike, trample, flying, infect, indestructible; equip costs incl. Puresteel metalcraft, Hammer of Nazahn
free attach, Blackblade's legendary cost; living-weapon Germs; Genji Glove extra combat; Storm / Bast pumps; Akroma's Will on a lethal turn;
Stoneforge, Steelshaper's Gift, Open the Armory, Gearhulk, Tezzeret, Urza's Saga, Forgemaster, creature tutors; One Ring / Sylvan Library /
Sram / Puresteel / Gauntlets / Omnitool / Chimil card flow; Rogue's Passage, The Great Mound; Mother / Giver of Runes shielding the commander.
A carrier kills one opponent per combat (trample does not spill over), so three opponents need three connecting combats.
Lifelink (Shadowspear, Batterskull) feeds Aetherflux Reservoir's 50-life shot; our life is hit by the pod model (Krenko's Goblins, drains).
Vigilance and first strike are real keywords: a vigilant attacker stays a blocker, a first-strike blocker kills its Goblin first.
Not modelled: opponents' edicts and artifact wipes, Vanquish the Horde (held)."""
KILL_BLOCK = __import__('os').environ.get('KILL_BLOCK', '1') == '1'   # opponents block to kill our attackers (0 = old: chump only)
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
from core import card
import combo
from base import Base, WORD

CMDR = "T'Challa, the Black Panther"
EQP = {'Colossus Hammer': 10, 'Kaldra Compleat': 5, 'Batterskull': 4, 'Vibranium Strike Gauntlets': 3, 'Hammer of Nazahn': 2, 'Grafted Exoskeleton': 2,
       'Shadowspear': 1, 'Leyline Axe': 1, 'Genji Glove': 0, 'Blackblade Reforged': 0, 'Adaptive Omnitool': 0, 'Swiftfoot Boots': 0, 'Lightning Greaves': 0}
DORKS = ('Birds of Paradise', 'Mother of Runes', 'Giver of Runes', 'Llanowar Elves', 'Elvish Mystic', "Avacyn's Pilgrim", 'Stoneforge Mystic')
CRE_AURAS = {'All That Glitters': 84, 'Rancor': 83, 'Ethereal Armor': 82}
CRE_TUT = ['Stoneforge Mystic', 'Puresteel Paladin', 'Sram, Senior Edificer', 'Storm, Queen of Wakanda', 'Brightglass Gearhulk', 'Bast, Panther Goddess', 'Kuldotha Forgemaster']
_EQ = {}
GENJI_FIRST = os.environ.get('GENJI', '1') == '1'
HASTE_FIRST = os.environ.get('HASTE', '0') == '1'   # 1: a summoning-sick carrier gets a haste Equipment before anything else
WIPE_OPP = int(os.environ.get('WIPEOPP', '8'))   # v2 pilot: cast a creature wipe once the opponents control this many creatures
PIVOT = os.environ.get('PIVOT', '0') == '1'; PIVOT_TAX = int(os.environ.get('PIVOTTAX', '4'))   # pilot variant: after T'Challa has been answered (tax >= PIVOTTAX) equipment tutors fetch Kaldra Compleat
SS_TARGET = os.environ.get('SSTARGET', 'carrier')   # carrier: Super State on T'Challa | other: on a second body
SPLIT = int(os.environ.get('SPLITEQ', '0'))     # two-carrier pilot: T'Challa keeps Equipment until he has this much power and evasion, the rest goes on a second body (0 = off)
SECOND = ('Shuri, the Black Panther', 'Storm, Queen of Wakanda', 'Bast, Panther Goddess', 'Captain America, Liberator', 'Armored Skyhunter', 'Ironsoul Enforcer', 'Cloud, Midgar Mercenary', 'Kutzil, Malamet Exemplar', 'Stonehewer Giant')
FODDER = os.environ.get('FODDER', '0') == '1'   # pilot: never strip the last Germ while it is T'Challa's only other creature (51% of his removals are edicts with him alone)
WAIT = os.environ.get('WAIT', 'old')     # old: wait for T'Challa until tax 4 / turn 9 | mana: wait only if he can be recast now, else equip a backup body
def eqinfo(n):
    """power, per-thing scaling, keywords, equip cost, auto-attach - printed table first, parsed from the text otherwise."""
    if n in _EQ: return _EQ[n]
    t = card(n)['text'] or ''; L = t.lower()
    m = re.search(r'equipped creature gets \+(\d+)/[+-](\d+)(?! until end of turn)', L); pw = EQP.get(n, int(m.group(1)) if m else 0)   # 4 Dec: not Jitte's activated '+2/+2 until end of turn'
    sc = None; m = re.search(r'equipped creature gets \+(\d+)/\+\d+ for each ([a-z /]+?)( you control| attached|\.)', L)
    if m:
        k = m.group(2); sc = (int(m.group(1)), 'artench' if 'enchantment' in k and 'artifact' in k else 'artifact' if 'artifact' in k else 'land' if 'land' in k else
                              ('equipment' if 'attached' in m.group(3) else 'equipment_all') if 'equipment' in k else 'creature' if 'creature' in k else 'color' if 'color' in k else None)
        if sc[1] and n not in EQP: pw = 0
    body = ' '.join(re.sub(r'"[^"]*"', '', x) for x in re.split(r'\.|\n', L.split('equip {')[0]) if 'equipped creature' in x and not re.match(r' *(whenever|at the beginning)', x))   # what the Equipment gives its wearer - not a trigger ('whenever equipped creature attacks, create a 4/4 Angel with flying' gives no flying)
    kw = {k for k in ('double strike', 'trample', 'flying', 'infect', 'indestructible', 'hexproof', 'shroud', 'haste', 'lifelink') if re.search(r'(has|have|and|,) [^.]*' + k, body)}
    if re.search(r"equipped creature[^.]*can't be blocked", L): kw.add('unblockable')
    if 'loses flying' in L: kw.discard('flying')
    ec = [int(x) + len(re.findall(r'\{[wubrg]\}', y)) for x, y in re.findall(r'(?<!equip commander )(?<!equip hero )(?<!equip legendary creature )(?<!equip halfling )equip \{(\d+)\}((?:\{[wubrg]\})*)', L)]
    auto = bool(re.search(r'when (this equipment|' + re.escape(n.lower()) + r') enters[^.]*attach it to target (legendary )?creature you control', L))
    sub = {}                                                                 # restricted equip costs: Equip legendary creature {3}, Equip commander {3}, Equip Hero {3}, Equip Halfling {1}
    for kind, x in re.findall(r'equip (legendary creature|commander|hero|halfling) \{(\d+)\}', L): sub[kind] = int(x)
    mt = re.search(r'equipped creature gets [+-]\d+/([+-]\d+)(?! until end of turn)', L); tg = int(mt.group(1)) if mt else 0                 # toughness bonus (30 Nov: kill-blocks)
    _EQ[n] = dict(p=pw, t=(0 if sc and sc[1] else tg), sc=sc, kw=kw, cost=(min(ec) if ec else 2), leg=sub.get('legendary creature'), sub=sub, auto=auto, germ='living weapon' in L)
    return _EQ[n]
def is_eq(c): return 'Equipment' in card(c)['type']
def is_art(c): return 'Artifact' in card(c)['type']

class Wakanda(Base):
    OWN_MOX = True                 # Chrome Mox / Mox Diamond handled in on_enter here
    PERM_POWER = True              # power(g, p) is per permanent here
    POD_READY = True
    HOLD = {"Akroma's Will", "Orim's Chant", 'Walking Ballista'}   # Ballista: the combo's kill outlet, cast with the infinite mana
    COMBOS = True                                                      # owner 26 Nov: 3+ card infinites allowed (combo.py)
    HALF_SILENCE = ("Orim's Chant",)
    KEY = ['Leyline Axe', 'Shadowspear', 'Vibranium Strike Gauntlets', 'Genji Glove', 'Blackblade Reforged', 'Hammer of Nazahn', 'Kaldra Compleat', 'Colossus Hammer']
    # ---------------- state ----------------
    def setup(s, g):
        g.att = {}; g.poison = [0, 0, 0]; g.ring = 0; g.ring_safe = None; g.saga = {}; g.snap = None; g.stops_seen = 0; g.tez = False
        g.aura = {}; g.chip = 0; g.tez_loy = 0; g.tez_used = -1; g.sprawl = {}; g.sprawl_host = {}
        if 'Leyline Axe' in g.hand: g.hand.remove('Leyline Axe'); g.enter('Leyline Axe')
    def throne(s, g, who):
        """Roaming Throne (pilot names Human: T'Challa, Puresteel Paladin, Cloud): a triggered ability of another Human creature we control triggers twice."""
        return 2 if who != 'Roaming Throne' and any(p.name == 'Roaming Throne' and not p.token for p in g.bf) and 'Human' in card(who)['type'] else 1
    def vib(s, g, n=1):
        n *= g.tokx()                                                # twice that many tokens (Anointed Procession, Doubling Season)
        for _ in range(n):
            p = g.enter('Vibranium', token=True, sick=False, tags=('artifact', 'src', 'vib', 'indestructible')); p.tapped = not g.on('Amulet of Vigor')   # Amulet of Vigor untaps it
            s.artifact_entered(g)
        g.stats['vibranium'] += n
    def artifact_entered(s, g):
        for p in [p for p in g.bf if not p.token and p.name in ('Sarinth Steelseeker', 'Yotian Dissident')]:
            if p.name == 'Sarinth Steelseeker' and g.lib:                       # top card: a land to hand, else maybe to the graveyard
                top = g.lib[0]
                if g.is_land(top): g.lib.pop(0); g.hand.append(top); g.stats['steelseeker_land'] += 1
                elif card(top)['mv'] > g.n_lands() + 3: g.lib.pop(0); g.gy.append(top)
            if p.name == 'Yotian Dissident':
                t = s.carrier(g) or next((q for q in g.bf if g.is_cre_perm(q)), None)
                if t: t.ctr += g.ctrx(); g.stats['dissident_ctr'] += 1
    def n_art(s, g): return sum(1 for p in g.bf if 'artifact' in p.tags or (not p.token and is_art(p.name)))
    def trig_n(s, g, car): return 2 if car is not None and car.name == 'Cloud, Midgar Mercenary' and s.on_carrier(g, car) else 1
    def on_cmd(s, g, e): a = g.att.get(e); return a is not None and a in g.bf and a.name == g.cmd
    def aura_on(s, g, p, name): return any(a.name == name and g.aura.get(a) is p for a in g.bf if not a.token)
    def auras_on(s, g, p): return [a for a in g.bf if not a.token and g.aura.get(a) is p]
    def n_ench(s, g): return sum(1 for q in g.bf if not q.token and 'Enchantment' in card(q.name)['type'])
    def put_aura(s, g, a_name, target):
        a = g.enter(a_name, sick=False); g.aura[a] = target; g.stats['aura_' + a_name] += 1
        if g.on('Sram, Senior Edificer') and False: pass
        return a
    def aura_target(s, g):
        if SS_TARGET == 'other':                                   # a second threat: Super State on the best non-commander body when there is one
            o = max([p for p in g.bf if g.is_cre_perm(p) and p.name not in DORKS and p.name != g.cmd], key=lambda p: s.power(g, p), default=None)
            if o: return o
        return s.carrier(g) or max([p for p in g.bf if g.is_cre_perm(p) and p.name not in DORKS], key=lambda p: s.power(g, p), default=None)
    def attached(s, g, e): return g.att.get(e) in g.bf
    def equips(s, g): return [p for p in g.bf if not p.token and is_eq(p.name)]
    def on_carrier(s, g, car): return [e for e in s.equips(g) if g.att.get(e) is car and car in g.bf]
    def carrier(s, g):
        c = next((p for p in g.bf if p.name == g.cmd), None)
        if c: return c
        if WAIT == 'old':
            if g.tax < 4 and g.T < 9: return None                   # (old rule) the commander is coming back: wait for him
        elif s.can(g, card(g.cmd)['cost'], g.tax, art=False) and g.cmd_zone: return None      # he can be recast right now: he will carry
        bodies = [p for p in g.bf if g.is_cre_perm(p) and p.name not in DORKS]
        return max(bodies, key=lambda p: (p.name == 'Storm, Queen of Wakanda', s.power(g, p))) if bodies else None
    TOKTRIG = re.compile(r"^(At the beginning of (your upkeep|your end step|combat on your turn)|Whenever (this creature|equipped creature) attacks), create (a|an|one|two|three|\d+) (\d+)/(\d+) ([a-z ]*?)([A-Z][a-z]+(?: [A-Z][a-z]+)?) creature tokens?(?: with ((?:flying|vigilance|first strike|reach|trample|lifelink|haste)(?:(?:, | and |, and )(?:flying|vigilance|first strike|reach|trample|lifelink|haste))*))?( that are tapped and attacking)?\.$", re.M)
    ADELINE = re.compile(r"^Whenever you attack, for each opponent, create a (\d+)/(\d+) ([a-z ]*?)([A-Z][a-z]+) creature token that's tapped and attacking that player or a planeswalker they control\.$", re.M)
    BATTLECRY = re.compile(r"^Battle cry\b", re.M)
    def tok_triggers(s, g, when, atk=()):
        """Generic repeatable token makers (owner, 27 Nov: T'Challa dies to back-to-back edicts when he is alone):
        'At the beginning of your upkeep / your end step / combat on your turn, create ...' and 'Whenever this creature / equipped
        creature attacks, create ...' - the tokens (with any listed keywords) enter summoning sick, not attacking."""
        for p in list(g.bf):
            if p.token: continue
            for m in s.TOKTRIG.finditer(g.text(p.name)):
                w = {'your upkeep': 'upkeep', 'your end step': 'end', 'combat on your turn': 'combat'}.get(m.group(2)) or 'attack'
                if w != when: continue
                if w == 'attack':
                    if m.group(3) == 'this creature' and p not in atk: continue
                    if m.group(3) == 'equipped creature' and g.att.get(p) not in atk: continue
                n = core.NUM.get(m.group(4)) or int(m.group(4)); kw = tuple(re.split(r', and |, | and ', m.group(9))) if m.group(9) else ()
                b0 = len(g.bf); g.make((int(m.group(5)), int(m.group(6)), (m.group(8).split()[-1],) + kw), n); g.stats['tok_trig'] += n
                if m.group(10) and w == 'attack' and isinstance(atk, list):        # 'that are tapped and attacking': they join this attack
                    for q in g.bf[b0:]: q.tapped = True; q.sick = False; atk.append(q)
                    g.stats['tok_attacking'] += len(g.bf) - b0
        if when == 'attack' and isinstance(atk, list) and atk:
            for p in [p for p in g.bf if not p.token]:                         # Adeline: 'whenever you attack, for each opponent, create a 1/1 ... tapped and attacking'
                m = s.ADELINE.search(g.text(p.name))
                if m:
                    b0 = len(g.bf); g.make((int(m.group(1)), int(m.group(2)), (m.group(4),)), max(1, len(g.alive())))
                    for q in g.bf[b0:]: q.tapped = True; q.sick = False; atk.append(q)
                    g.stats['adeline_tok'] += len(g.bf) - b0
            for p in [p for p in atk if not p.token and s.BATTLECRY.search(g.text(p.name))]:   # battle cry (after the tokens join, so they get it too)
                for q in atk:
                    if q is not p: q.tmp += 1
                g.stats['battle_cry'] += 1
    def links(s, g, p):
        """Lifelink: an Equipment that grants it, a printed Lifelink keyword, a lifelink token, or Akroma's Will this turn."""
        return any(e.name in ('Shadowspear', 'Batterskull', 'Loxodon Warhammer') or 'lifelink' in eqinfo(e.name)['kw'] for e in s.on_carrier(g, p)) or bool(p.tags & {'lifelink', 'lifelink_t'}) or \
               (not p.token and 'Lifelink' in (card(p.name).get('kw') or []))
    def legendary(s, p): return not p.token and 'Legendary' in card(p.name)['type']
    def kws(s, g, p):
        k = set()
        for e in s.on_carrier(g, p):
            if e.name == "Hero's Heirloom" and not s.legendary(p): continue      # trample and haste only on a legendary creature
            if e.name == "Champion's Helm" and not s.legendary(p): k |= eqinfo(e.name)['kw'] - {'hexproof'}; continue   # hexproof only while legendary
            k |= eqinfo(e.name)['kw']
            k |= {w for w in ('first strike', 'vigilance') if re.search(r'equipped creature (gets [^.]*and )?has [^.]*\b' + w, g.text(e.name).lower())}
        if not p.token and p.name != 'Shalai, Voice of Plenty' and g.on('Shalai, Voice of Plenty'): k.add('hexproof')          # other creatures we control
        if not p.token and 'Human' in card(p.name)['type'] and g.on("Sigarda, Heron's Grace"): k.add('hexproof')             # Humans we control (T'Challa)
        if p.name == g.cmd and g.on('Bastion Protector'): k.add('indestructible')                                            # commander creatures
        if p.token and 'trample' in p.tags: k.add('trample')
        if not p.token:
            kw = card(p.name).get('kw') or []
            for a, b in (('Flying', 'flying'), ('Trample', 'trample'), ('Double strike', 'double strike'), ('Indestructible', 'indestructible'), ('First strike', 'first strike'), ('Vigilance', 'vigilance'), ('Reach', 'reach')):
                if a in kw: k.add(b)
        if s.aura_on(g, p, 'Super State'): k |= {'flying', 'first strike', 'trample', 'haste'}
        if s.aura_on(g, p, 'Rancor'): k.add('trample')
        for a in s.auras_on(g, p): k |= {w for w in ('first strike', 'vigilance') if re.search(r'enchanted creature (gets [^.]*and )?has [^.]*\b' + w, g.text(a.name).lower())}
        if g.on("Akroma's Memorial"): k |= {'flying', 'first strike', 'vigilance', 'trample', 'haste'}
        if any(e.name == 'Colossus Hammer' for e in s.on_carrier(g, p)): k.discard('flying')
        return k | (p.tags & {'flying', 'unblockable', 'double strike', 'vigilance', 'first strike', 'reach'})
    def power(s, g, p):
        base = 9 if any(e.name == 'Hulkbuster Armor' for e in s.on_carrier(g, p)) or s.aura_on(g, p, 'Super State') else p.p
        if not p.token and re.search(r"'s power is equal to the number of creatures you control", g.text(p.name)): base = g.count(g.is_cre_perm)   # Adeline
        v = base + p.ctr + p.tmp + (s.n_art(g) if 'construct' in p.tags else 0) + (2 if p.name == g.cmd and g.on('Bastion Protector') else 0)
        for a in s.auras_on(g, p):
            if a.name == 'All That Glitters': v += s.n_art(g) + sum(1 for q in g.bf if not q.token and 'Enchantment' in card(q.name)['type'] and 'Artifact' not in card(q.name)['type'])
            elif a.name == 'Rancor': v += 2
            elif a.name == 'Ethereal Armor': v += s.n_ench(g)
        if p.name == 'Kor Spiritdancer' and not p.token: v += 2 * len(s.auras_on(g, p))
        if getattr(g, 'shuri_pump', -1) == g.T: v += 2
        for e in s.on_carrier(g, p):
            i = eqinfo(e.name); v += i['p']
            if i['sc'] and i['sc'][1]:
                n = {'artifact': s.n_art(g), 'artench': s.n_art(g) + sum(1 for q in g.bf if not q.token and 'Enchantment' in card(q.name)['type'] and 'Artifact' not in card(q.name)['type']),
                     'land': g.n_lands(), 'equipment': len(s.on_carrier(g, p)), 'equipment_all': len(s.equips(g)), 'creature': g.count(g.is_cre_perm), 'color': s.n_colours(g)}[i['sc'][1]]
                v += i['sc'][0] * n
        return max(0, v)
    def n_colours(s, g):
        """Conqueror's Flail: colours among permanents we control (30 Nov review: was a fixed 2). Nontoken permanents by their mana cost;
        tokens by their printed colour - the living-weapon Germ is black, W'Kabi's Rhino green; Vibranium / Construct / Hero tokens are colourless."""
        cs = set()
        for q in g.bf:
            if q.token:
                if q.name == 'Germ' or 'germ' in q.tags: cs.add('B')
                elif q.name == 'Rhino': cs.add('G')
            elif not g.is_land(q.name): cs |= set(re.findall(r'[WUBRG]', card(q.name)['cost'] or ''))
        return len(cs)
    def toughness(s, g, p):
        """30 Nov: our creature's toughness with Equipment / Auras (for opponents' kill-blocks). Scaled bonuses (+1/+1 for each ...) add to
        toughness like power; Hulkbuster Armor / Super State make it 9."""
        base = 9 if any(e.name == 'Hulkbuster Armor' for e in s.on_carrier(g, p)) or s.aura_on(g, p, 'Super State') else p.t
        v = base + p.ctr + (s.n_art(g) if 'construct' in p.tags else 0)
        for a in s.auras_on(g, p):
            if a.name == 'All That Glitters': v += s.n_art(g)
            elif a.name == 'Ethereal Armor': v += s.n_ench(g)
        for e in s.on_carrier(g, p):
            i = eqinfo(e.name); v += i.get('t', 0)
            if i['sc'] and i['sc'][1]:
                n = {'artifact': s.n_art(g), 'artench': s.n_art(g), 'land': g.n_lands(), 'equipment': len(s.on_carrier(g, p)), 'equipment_all': len(s.equips(g)),
                     'creature': g.count(g.is_cre_perm), 'color': s.n_colours(g)}[i['sc'][1]]
                v += i['sc'][0] * n
        return max(0, v)
    def attach(s, g, e, car):
        old = g.att.get(e); g.att[e] = car
        if e.name == 'Grafted Exoskeleton' and old is not None and old is not car and old in g.bf: g.sacrifice(old); g.stats['exo_sac'] += 1
        if old is not None and old is not car and old in g.bf and 'germ' in old.tags: g.bf.remove(old)     # a bare 0/0 Germ dies
        if 'indestructible' in eqinfo(e.name)['kw']: car.tags.add('indestructible')
        if 'haste' in eqinfo(e.name)['kw'] and not (e.name == "Hero's Heirloom" and not s.legendary(car)): car.sick = False
    def free_equip(s, g): return g.on('Puresteel Paladin') and s.n_art(g) >= 3 or g.on('Ardenn, Intrepid Archaeologist')
    def equip_cost(s, g, e, car):
        if s.free_equip(g): return 0
        i = eqinfo(e.name); off = 1 if g.on('Auriok Steelshaper') else 0
        best = i['cost']
        sub = i.get('sub', {})
        if 'legendary creature' in sub and s.legendary(car): best = min(best, sub['legendary creature'])
        if 'commander' in sub and car.name == g.cmd: best = min(best, sub['commander'])
        if 'hero' in sub and not car.token and 'Hero' in card(car.name)['type']: best = min(best, sub['hero'])
        if 'halfling' in sub and not car.token and 'Halfling' in card(car.name)['type']: best = min(best, sub['halfling'])
        if g.on('Forge Anew') and getattr(g, 'anew_T', -1) != g.T: best = 0                   # the first equip each turn is free
        return max(0, best - off)
    # ---------------- mana: Vibranium pays for artifacts and abilities only ----------------
    def _lock(s, g): v = [p for p in g.bf if 'vib' in p.tags and not p.tapped]; [setattr(p, 'tapped', True) for p in v]; return v
    def can(s, g, cost, extra=0, art=True):
        art = art or g.on('Inspiring Statuary')                    # improvise: untapped Vibranium (any artifact) pays generic for nonartifact spells
        v = [] if art else s._lock(g); r = g.can_pay(cost, extra); [setattr(p, 'tapped', False) for p in v]; return r
    def spend(s, g, cost, extra=0, art=True):
        art = art or g.on('Inspiring Statuary')
        v = [] if art else s._lock(g); r = g.pay(cost, extra); [setattr(p, 'tapped', False) for p in v]; return r
    def gen(s, n): return '{%d}' % n if n else ''
    # ---------------- casting ----------------
    def priority(s, g, c):
        if c in s.HOLD: return None
        if combo.advances(g, c): return 88                             # a combo piece that brings a line to one card short or live
        if c == 'Super State': return 85 if s.aura_target(g) else None
        if c in CRE_AURAS: return CRE_AURAS[c] if s.aura_target(g) else None
        if c == "Akroma's Vengeance": return 62 if s.vengeance_ok(g) else None
        if c == 'Open the Vaults': return 70 if sum(1 for x in g.gy if any(t in card(x)['type'] for t in ('Artifact', 'Enchantment'))) >= 3 else None
        if c == 'Vanquish the Horde':
            if g.pod and g.pod.v2:                                    # v2: wipe when the opponents' creature boards outgrow ours (a Goblin army, a drain engine's fodder)
                opp = sum(o.creatures() for o in g.pod.opp if not o.dead)
                mine = sum(1 for q in g.bf if g.is_cre_perm(q) and 'indestructible' not in q.tags)
                return 60 if g.T >= 4 and opp >= WIPE_OPP and opp >= 2 * mine + 2 and (not g.on(g.cmd) or g.mylife <= 25) else None
            return 60 if (not g.on(g.cmd) and g.blockers() >= 2 and g.T >= 6) else None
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
            cb = next((q for q in g.bf if q.name == 'Command Beacon' and not q.tapped), None)
            if g.cmd_zone and cb and g.tax >= 2 and g.T >= 2:                   # {T}, sacrifice: commander to hand - cast from hand, no tax (and no new tax)
                g.sacrifice(cb)
                if s.can(g, card(g.cmd)['cost'], 0, art=False):
                    s.spend(g, card(g.cmd)['cost'], 0, art=False); g.casts += 1; g.tax -= 2; g.stats['beacon_cast'] += 1
                    if g.pod and g.pod.counters(g.cmd): g.cmd_zone = True; g.stats['cmd_countered'] += 1; s.land_drops(g); continue   # countered from hand: to the command zone (owner's choice)
                    g.cmd_zone = False; g.enter(g.cmd); g.stats['cmd_cast'] += 1; s.land_drops(g); continue
                g.cmd_zone = False; g.tax -= 2; g.cmd_hand = True; g.hand.append(g.cmd); g.stats['beacon_hand'] += 1
            if g.cmd in g.hand and s.can(g, card(g.cmd)['cost'], 0, art=False):
                g.hand.remove(g.cmd); s.spend(g, card(g.cmd)['cost'], 0, art=False); g.casts += 1
                if g.pod and g.pod.counters(g.cmd): g.cmd_zone = True; g.tax += 2; g.stats['cmd_countered'] += 1; continue
                g.enter(g.cmd); g.stats['cmd_cast'] += 1; s.land_drops(g); continue
            if g.cmd_zone and g.T >= 2 and s.can(g, card(g.cmd)['cost'], g.tax, art=False):
                s.spend(g, card(g.cmd)['cost'], g.tax, art=False); g.casts += 1
                if g.pod and g.pod.counters(g.cmd): g.tax += 2; g.stats['cmd_countered'] += 1; s.land_drops(g); continue
                g.cmd_zone = False; g.enter(g.cmd); g.stats['cmd_cast'] += 1
                s.land_drops(g); continue
            opts = sorted([(s.priority(g, c), c) for c in g.hand if not g.is_land(c) and s.priority(g, c) is not None], reverse=True)
            rsv = g.reserve(); cast = False
            for pr, c in opts:
                u = card(c); a = is_art(c); cost = u['cost']; extra = 0
                if c == 'Vanquish the Horde': cost = '{%d}{W}{W}' % max(0, 6 - g.count(g.is_cre_perm) - (sum(o.creatures() for o in g.pod.opp if not o.dead) if g.pod and g.pod.v2 else g.blockers()))
                if g.on('Danitha Capashen, Paragon') and (is_eq(c) or 'Aura' in u['type']) and re.search(r'\{[1-9]', cost): extra = -1
                if c == "Nature's Rhythm" or c == 'Chord of Calling': extra = 2
                if rsv and g.avail() - u['mv'] - extra < rsv: continue
                if s.can(g, cost, extra, art=a):
                    s.spend(g, cost, extra, art=a); g.hand.remove(c); g.casts += 1
                    if a and u['mv'] >= 4:
                        t = next((p for p in g.bf if p.name == CMDR), None)
                        if t: t.ctr += 2 * s.throne(g, CMDR) * g.ctrx(); g.stats['tchalla_counters'] += 2 * s.throne(g, CMDR) * g.ctrx()
                    if (is_eq(c) or 'Aura' in u['type'] or 'Vehicle' in u['type']) and g.on('Sram, Senior Edificer'): g.draw(1)
                    if g.pod and g.pod.counters(c): g.gy.append(c); cast = True; break        # Y'shtola counters it
                    s.resolve(g, c); cast = True; break
            if not cast: break
            s.land_drops(g)
        if g.on("Akroma's Memorial"):
            for q in g.bf:
                if g.is_cre_perm(q): q.sick = False
        s.abilities(g); s.tez_untap(g); s.top(g); s.equip_pass(g); s.beam(g); s.saga_construct(g); s.spare(g); s.fabricate(g); s.canopy(g)
    # ---------------- opponents' turns: Unwinding Clock and instant-speed blinks (Eldrazi Displacer {2}{C}, Emiel {3}) ----------------
    BLINK_ETB = ('Stoneforge Mystic', 'Cloud, Midgar Mercenary', 'Myr Battlesphere', "Kozilek's Predator", 'Brightglass Gearhulk')
    def opp_turn(s, g, k):
        if g.on('Unwinding Clock'):                                      # untap all our artifacts during each other player's untap step
            rocks = 0
            for p in g.bf:
                if p.tapped and ('artifact' in p.tags or (not p.token and is_art(p.name))) and 'land' not in p.tags:
                    p.tapped = False
                    if 'vib' not in p.tags and not p.token and g.producer(p.name): rocks += g.producer(p.name)[1]
            g.pool_left += rocks; g.stats['clock_untap'] += 1
        if g.on('Unwinding Clock') or k == 0: s.blinks(g)
    def blink_target(s, g, blinker):
        """Best use of one blink: an ETB worth repeating (a tutor with something left to find, Battlesphere's Myr) - never T'Challa, who is always the carrier while out -,
        else (Displacer only - it can target any creature) a Goblin token of Krenko's: a token blinked is gone for good."""
        car = s.carrier(g)
        for p in g.bf:
            if p.token or p is blinker or p is car or p.name not in s.BLINK_ETB or s.on_carrier(g, p) or s.auras_on(g, p): continue
            if p.name in ('Stoneforge Mystic', 'Cloud, Midgar Mercenary') and not any(is_eq(c) for c in g.lib): continue
            return ('ours', p)
        if blinker.name == 'Eldrazi Displacer' and g.pod and g.pod.opp:
            o = g.pod.opp[0]
            if not o.dead and o.tok >= 3: return ('token', o)
        return None
    def blinks(s, g):
        for _ in range(6):
            done = False
            for b in [p for p in g.bf if p.name in ('Eldrazi Displacer', 'Emiel the Blessed') and not p.token]:
                if not s.can(g, '{3}'): return
                tg = s.blink_target(g, b)
                if tg is None: continue
                s.spend(g, '{3}'); g.pool_left = max(0, g.pool_left - 3); done = True
                if tg[0] == 'token': tg[1].remove('token', exile=True); g.stats['blink_token'] += 1; continue
                p = tg[1]; g.bf.remove(p); s.after_wipe(g)
                q = g.enter(p.name, sick=False); q.tapped = (b.name == 'Eldrazi Displacer'); g.stats['blink_' + p.name] += 1
            if not done: return
    def vengeance_ok(s, g):
        """Destroy all artifacts, creatures and enchantments - ours too (only Vibranium and indestructible pieces survive): only when we have little to lose
        and the table has a lot (Krenko's army, Sephiroth's engines)."""
        if not (g.pod and g.pod.v2) or g.T < 5: return False
        mine = sum(1 for p in g.bf if not p.token and not g.is_land(p.name) and (is_art(p.name) or g.is_cre(p.name) or 'Enchantment' in card(p.name)['type']) and not re.search(r'(^|\n)Indestructible', g.text(p.name)))
        theirs = sum(o.creatures() + len([1 for _, n, ks in o.threats() if n != o.CMD and set(ks) & {'artifact', 'enchantment'}]) for o in g.pod.opp if not o.dead)
        return mine <= 2 and theirs >= 8
    def cycle(s, g):
        """Cycling {3}: Akroma's Vengeance is drawn away when it is not the reset we want and the mana is spare (end of our turn)."""
        if "Akroma's Vengeance" in g.hand and not s.vengeance_ok(g) and g.T >= 3 and s.can(g, '{3}', art=False):
            s.spend(g, '{3}', art=False); g.hand.remove("Akroma's Vengeance"); g.gy.append("Akroma's Vengeance"); g.draw(1); g.stats['vengeance_cycled'] += 1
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
            if PIVOT and n == 'Kaldra Compleat' and not g.on(g.cmd) and g.tax >= PIVOT_TAX: v += 5     # A0.W pivot: T'Challa answered (tax up) - fetch the threat that brings its own body
            return v
        c = [n for n in pool if is_eq(n) and card(n)['mv'] <= limit]
        return max(c, key=score) if c else None
    def aura_or_eq(s, g):
        have = {e.name for e in s.equips(g)} | set(g.hand)
        genji_done = 'Genji Glove' in have or 'Genji Glove' not in g.lib
        if 'Super State' in g.lib and genji_done and 'Super State' not in g.hand and not g.on('Super State'): return 'Super State'
        return s.eq_pick(g)
    def small_pick(s, g, art_only=True):
        """Best artifact / creature of mana value 1 or less still in the library (Gearhulk, Tezzeret, Urza's Saga)."""
        wide = [] if art_only else ["Sigarda's Aid", 'Mother of Runes', 'Giver of Runes', 'Birds of Paradise', 'Utopia Sprawl']
        for n in (['Colossus Hammer'] if (g.on('Puresteel Paladin') or g.on('Hammer of Nazahn') or g.on("Sigarda's Aid")) else []) + wide[:1] + ['Shadowspear', 'Sol Ring', 'Colossus Hammer'] + wide[1:] + ['Mox Opal', 'Mox Amber', 'Chrome Mox', 'Lotus Petal']:
            if n in g.lib: return n
        return next((n for n in g.lib if card(n)['mv'] <= 1 and is_art(n) and not g.is_land(n)), None)
    def cre_pick(s, g, limit=99, green=False):
        ok = lambda n: not green or 'G' in card(n)['ci']
        cp = combo.missing(g, g.lib, lambda n: g.is_cre(n) and card(n)['mv'] <= limit and ok(n) and (n not in combo.OUTLET or limit >= 99))   # the outlet only to hand / top (Sylvan), never via Chord (X=0 Ballista dies)
        if cp: return cp
        exo = g.on('Grafted Exoskeleton') or 'Grafted Exoskeleton' in g.hand
        if exo and 'Hydra Omnivore' in g.lib and card('Hydra Omnivore')['mv'] <= limit and not g.on('Hydra Omnivore') and 'Hydra Omnivore' not in g.hand: return 'Hydra Omnivore'
        for n in CRE_TUT:
            if n in g.lib and card(n)['mv'] <= limit and not g.on(n) and n not in g.hand and ok(n): return n
        pool = [n for n in g.lib if g.is_cre(n) and card(n)['mv'] <= limit and ok(n)]
        return max(pool, key=lambda n: card(n)['mv']) if pool else None
    def resolve(s, g, c):
        if c == "Akroma's Vengeance":                                  # destroy all artifacts, creatures and enchantments - every board, ours too
            for p in [p for p in g.bf if 'land' not in p.tags and (('artifact' in p.tags or 'creature' in p.tags) if p.token else (is_art(p.name) or g.is_cre(p.name) or 'Enchantment' in card(p.name)['type']))]:
                if 'indestructible' in p.tags or 'indestructible' in s.kws(g, p): continue
                g.leave(p)
                if p.name == g.cmd: g.stats['cmd_removed_own_wipe'] += 1
            s.after_wipe(g)
            if g.pod and g.pod.opp:
                for o in g.pod.opp:
                    if o.dead: continue
                    o.wipe_creatures()
                    for _, n, ks in list(o.threats()):
                        if n != o.CMD and set(ks) & {'artifact', 'enchantment'}:
                            while o.on(n): o.remove(n)
            g.gy.append(c); g.stats['vengeance_cast'] += 1; return
        if c == 'Enlightened Tutor':                                   # artifact to the top of the library
            e = combo.missing(g, g.lib, lambda n: any(t in card(n)['type'] for t in ('Artifact', 'Enchantment'))) or s.eq_pick(g)
            if e: g.lib.remove(e); g.lib.insert(0, e); g.stats['tutored'] += 1
            g.gy.append(c); return
        if c in ('Open the Armory', 'Federation Resupply'):
            p = s.aura_or_eq(g)
            if p: g.lib.remove(p); g.hand.append(p); g.stats['tutored'] += 1
            g.gy.append(c); return
        if c in ("Steelshaper's Gift",):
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
        if c in ("Nature's Lore", 'Three Visits', 'Farseek', 'Rampant Growth', 'Skyshroud Claim'):      # each with its own land restriction
            ty = {"Nature's Lore": ('Forest',), 'Three Visits': ('Forest',), 'Skyshroud Claim': ('Forest',), 'Farseek': ('Plains', 'Island', 'Swamp', 'Mountain'), 'Rampant Growth': ('Basic',)}[c]
            g.put_lands(2 if c == 'Skyshroud Claim' else 1, tapped=c in ('Farseek', 'Rampant Growth'), types=ty); g.gy.append(c); return
        if c == 'Super State' or c in CRE_AURAS:
            t = s.aura_target(g)
            if t:
                s.put_aura(g, c, t)
                if c == 'Super State': t.sick = False
                if g.on('Kor Spiritdancer'): g.draw(1)
            else: g.hand.append(c)
            return
        if c == 'Open the Vaults':                                             # all artifact and enchantment cards from our graveyard back (Auras need a creature)
            back = [x for x in g.gy if any(t in card(x)['type'] for t in ('Artifact', 'Enchantment'))]
            for x in back:
                if 'Aura' in card(x)['type']:
                    t = s.aura_target(g)
                    if not t: continue
                    g.gy.remove(x); s.put_aura(g, x, t)
                else: g.gy.remove(x); g.enter(x)
            g.gy.append(c); g.stats['vaults'] += 1; return
        if c == 'Idyllic Tutor':
            p = combo.missing(g, g.lib, lambda n: 'Enchantment' in card(n)['type']) or next((x for x in ('Super State', 'All That Glitters', 'Sylvan Library', 'Rancor') if x in g.lib and x not in g.hand and not g.on(x)), None)
            if p: g.lib.remove(p); g.hand.append(p); g.stats['tutored'] += 1
            g.gy.append(c); return
        if c == 'Three Dreams':
            for x in [x for x in ('Super State', 'All That Glitters', 'Rancor', 'Ethereal Armor') if x in g.lib and x not in g.hand][:3]: g.lib.remove(x); g.hand.append(x)
            g.gy.append(c); return
        if c == 'Caravan Vigil':                                       # basic land to hand - onto the battlefield instead if a creature died this turn (morbid)
            b = [x for x in g.lib if 'Basic' in card(x)['type'] and g.is_land(x)]
            if b:
                have = set().union(*[g.land_colours(q.name) for q in g.bf if 'land' in q.tags and not q.token]) if g.bf else set()
                x = max(b, key=lambda x: len(g.land_colours(x) - have)); g.lib.remove(x)
                if g.died_T == g.T: q = g.enter(x, sick=False, tags=('land',)); g.landfall(q); g.stats['vigil_morbid'] += 1
                else: g.hand.append(x)
            g.gy.append(c); return
        if c in ('Utopia Sprawl', 'Wild Growth'):                     # enchant Forest: when that Forest is tapped for mana, one more of the chosen colour
            f = next((q for q in g.bf if 'land' in q.tags and not q.token and 'Forest' in card(q.name)['type'] and q not in g.sprawl), None)
            if not f: g.hand.append(c); return
            col = min(('G', 'W'), key=lambda x: sum(1 for q in g.bf if 'land' in q.tags and not q.token and x in g.land_colours(q.name)))
            sp = g.enter('Sprawl', token=True, sick=False, tags=('src', 'aura', col)); g.sprawl[f] = sp; g.sprawl_host[sp] = f; return
        if c == 'Vanquish the Horde':                                  # destroy all creatures - ours too (indestructible survives)
            for q in [q for q in g.bf if g.is_cre_perm(q) and 'indestructible' not in q.tags]: g.leave(q)
            s.after_wipe(g); g.control_shot(c); g.gy.append(c); g.stats['vanquish'] += 1; return
        m = re.search(r'^[Cc]reate (a|an|one|two|three|four|\d+) (\d+)/(\d+) ([a-z ]*?)([A-Z][a-z]+) creature tokens?\.$', g.text(c).strip())
        if m and re.search(r'Instant|Sorcery', card(c)['type']):              # a creature-token spell (Raise the Alarm): bodies - edict fodder for T'Challa
            n = core.NUM.get(m.group(1), None) or int(m.group(1)); g.make((int(m.group(2)), int(m.group(3)), (m.group(5),)), n)
            g.stats['token_spell'] += 1; g.gy.append(c); return
        super().resolve(g, c)
    OWN_ETB = ('Stoneforge Mystic', 'Brightglass Gearhulk', 'Tezzeret, Cruel Captain')
    def generic_etb(s, g, p):
        if p.name in s.OWN_ETB: return                                   # handled in on_enter (the shared rule would tutor a second time)
        for _ in range(s.throne(g, p.name) if g.is_cre(p.name) else 1): super().generic_etb(g, p)   # Roaming Throne: a Human's ETB tutor (Cloud) twice
    def on_enter(s, g, p):
        n = p.name
        if n == CMDR: s.vib(g, s.throne(g, CMDR))
        if n == "Shuri's Fabricator": s.vib(g, 2)
        if n == 'The One Ring':                                         # ETB (if cast): protection from everything until our next turn; it enters untapped, so tap it now: +1 burden, draw 1
            g.ring_safe = g.T
            if g.mylife - (g.ring + 1) > 8: g.ring += 1; g.draw(g.ring); g.stats['ring_draw'] += g.ring
        if n == 'Myr Battlesphere':                                     # four 1/1 Myr artifact creature tokens (Anointed Procession: eight)
            for _ in range(4 * g.tokx()): g.enter('Myr', token=True, p=1, t=1, tags=('creature', 'artifact', 'myr')); s.artifact_entered(g)
        if n in ("Kozilek's Predator", 'Eyeless Watcher'):              # two 0/1 Spawn / 1/1 Scion tokens (sacrifice: {C}); kept as blockers and combo fodder
            for _ in range(2 * g.tokx()): g.enter('Spawn', token=True, p=0 if n != 'Eyeless Watcher' else 1, t=1, tags=('creature', 'spawn'))
        if g.on('Emiel the Blessed') and n != 'Emiel the Blessed' and not p.token and g.is_cre(n) and (n == CMDR or p is s.carrier(g)) and (s.can(g, '{G}', art=False) or s.can(g, '{W}', art=False)):
            s.spend(g, '{G}' if s.can(g, '{G}', art=False) else '{W}', art=False); p.ctr += g.ctrx(); g.stats['emiel_counter'] += 1   # pilot: pays {G/W} for T'Challa / the carrier only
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
            g.tez_loy = 4; e = s.small_pick(g)
            if e: g.lib.remove(e); g.hand.append(e); g.tez_loy -= 3; g.tez_used = g.T; g.stats['tez_minus3'] += 1
        if n == "Urza's Saga": g.saga[p] = g.T
        if n == 'Weapons Vendor': g.draw(1)
        if n == 'Captain America, Liberator':                                   # an Equipment of mana value 3 or less onto the battlefield
            e = s.eq_pick(g, limit=3)
            if e: g.lib.remove(e); pe = g.enter(e, sick=False); g.stats['tutored'] += 1
        if n == "Swordsman's Steel": g.draw(len(s.equips(g)))                    # one card per Equipment we control (itself included)
        if n == 'Forge Anew':
            eq = [c for c in g.gy if is_eq(c)]
            if eq:
                best = max(eq, key=lambda c: card(c)['mv']); g.gy.remove(best); g.enter(best, sick=False); g.stats['forge_anew'] += 1
        if n == 'Kor Outfitter':
            car = s.carrier(g); loose = [e for e in s.equips(g) if car and g.att.get(e) is not car]
            if loose: s.attach(g, max(loose, key=lambda e: s.equip_cost(g, e, car)), car)
        if is_art(n) and g.on('Tezzeret, Cruel Captain') and n != 'Tezzeret, Cruel Captain': g.tez_loy += 1
        if is_art(n) and not g.is_land(n): s.artifact_entered(g)
        if n == 'Portal to Phyrexia':                                           # each opponent sacrifices three creatures
            g.extra_blockers = max(-3, g.extra_blockers - 3); g.control_shot(n); g.stats['portal'] += 1
        if 'Job select' in (card(n)['text'] or ''):                         # Machinist's Arsenal: a 1/1 Hero token, then attach to it
            hero = g.enter('Hero', token=True, p=1, t=1, tags=('creature',)); s.attach(g, p, hero); g.stats['job_select'] += 1
            car = s.carrier(g)
            if car and (g.on('Hammer of Nazahn') or g.on("Sigarda's Aid")): s.attach(g, p, car)
            if g.on('Puresteel Paladin'): g.draw(s.throne(g, 'Puresteel Paladin'))
            return
        if is_eq(n):
            i = eqinfo(n)
            if g.on('Puresteel Paladin'): g.draw(s.throne(g, 'Puresteel Paladin'))
            if i['germ']:
                germ = g.enter('Germ', token=True, p=0, t=0, tags=('creature', 'germ')); germ.sick = 'haste' not in i['kw']; s.attach(g, p, germ)
            car = s.carrier(g)
            if car and (i['auto'] or g.on('Hammer of Nazahn') or g.on("Sigarda's Aid")) and not (i['germ'] and car.name != g.cmd) and not (re.search(r'attach it to target legendary creature', g.text(n)) and not s.legendary(car)): s.attach(g, p, car)
    def on_land(s, g, p):
        if p.name == "Urza's Saga": g.saga[p] = g.T
    # ---------------- activated abilities, equipping, spare mana ----------------
    def abilities(s, g):
        if g.on('Shalai, Voice of Plenty') and s.can(g, '{4}{G}{G}'):           # {4}{G}{G}: a +1/+1 counter on each creature we control (spare mana, after casting)
            s.spend(g, '{4}{G}{G}'); [setattr(q, 'ctr', q.ctr + g.ctrx()) for q in g.bf if g.is_cre_perm(q)]; g.stats['shalai_counters'] += 1
        if g.on("Sigarda, Heron's Grace"):                                       # {2}, exile a card from our graveyard: a 1/1 Human Soldier (chump blockers, Propaganda bodies)
            for _ in range(2):
                if not g.gy or not s.can(g, '{2}'): break
                s.spend(g, '{2}'); g.gy.pop(0); g.make((1, 1, ('Soldier', 'human'))); g.stats['sigarda_token'] += 1
        sa = next((p for p in g.bf if p.name == 'Steelshaper Apprentice' and not p.sick and not p.tapped), None)
        if sa and s.can(g, '{W}', art=False):                                 # {W}, {T}, return it to hand: an Equipment to hand (recast later)
            e = s.eq_pick(g)
            if e: s.spend(g, '{W}', art=False); g.lib.remove(e); g.hand.append(e); g.bf.remove(sa); g.hand.append('Steelshaper Apprentice'); g.stats['apprentice_tutor'] += 1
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
            tgt = combo.missing(g, g.lib, lambda n: 'Artifact' in card(n)['type'] and n not in combo.OUTLET) or next((n for n in ('Kaldra Compleat', 'Colossus Hammer', 'Genji Glove', 'Leyline Axe') if n in g.lib), None)
            if len(fod) == 3 and tgt:
                for p in fod: g.leave(p)
                fm.tapped = True; g.lib.remove(tgt); g.enter(tgt); g.stats['forgemaster'] += 1
        for p in [p for p in g.bf if p.name == "Urza's Saga" and g.T - g.saga.get(p, g.T) >= 2]:
            e = s.small_pick(g); g.leave(p)
            if e: g.lib.remove(e); g.enter(e); g.stats['saga'] += 1
    def second(s, g, car):
        """The second carrier (SPLITEQ on): our best other body from SECOND, only while T'Challa carries."""
        if not SPLIT or car is None or car.name != g.cmd: return None
        c = [p for p in g.bf if not p.token and p.name in SECOND and p is not car]
        return max(c, key=lambda p: (s.power(g, p), 'flying' in s.kws(g, p))) if c else None
    def enough(s, g, car):
        k = s.kws(g, car); return s.power(g, car) >= SPLIT and bool(k & {'flying', 'unblockable', 'trample'})
    def split_pass(s, g, car, sc):
        """Loose Equipment: protection - the first piece to T'Challa, the next to the second body; damage pieces to T'Challa until he is 'enough', then to the second body."""
        loose = [e for e in s.equips(g) if g.att.get(e) not in g.bf and e.name != 'Grafted Exoskeleton']
        prot = lambda e: bool(eqinfo(e.name)['kw'] & {'hexproof', 'shroud', 'indestructible'})
        for e in sorted(loose, key=lambda e: -eqinfo(e.name)['p']):
            to_sc = (prot(e) and (s.kws(g, car) & {'hexproof', 'shroud'})) or (not prot(e) and s.enough(g, car))
            if not to_sc: continue
            c = s.equip_cost(g, e, sc)
            if s.can(g, s.gen(c)): s.spend(g, s.gen(c)); s.attach(g, e, sc); g.stats['equips'] += 1; g.stats['split_equip'] += 1
        return True
    def equip_pass(s, g):
        hy = next((p for p in g.bf if p.name == 'Hydra Omnivore'), None)
        ex = next((e for e in s.equips(g) if e.name == 'Grafted Exoskeleton'), None)
        if hy and ex and not s.attached(g, ex):                                     # the Hydra-infect line: Exoskeleton goes on Hydra (never moved off T'Challa - that would sacrifice him)
            c = s.equip_cost(g, ex, hy)
            if s.can(g, s.gen(c)): s.spend(g, s.gen(c)); s.attach(g, ex, hy); g.stats['equips'] += 1; g.stats['hydra_exo'] += 1
        car = s.carrier(g)
        if not car: return
        sc = s.second(g, car)
        if sc is not None:                                                    # two carriers: what T'Challa doesn't need goes on the second body
            done = s.split_pass(g, car, sc)
        todo = [e for e in s.equips(g) if g.att.get(e) is not car and not (sc is not None and g.att.get(e) is sc) and not (e.name == 'Grafted Exoskeleton' and g.att.get(e) in g.bf) and not (eqinfo(e.name)['germ'] and g.att.get(e) in g.bf and car.name != g.cmd and False)]
        have = s.kws(g, car)
        need_haste = car.sick and not ('haste' in have)
        def gives_haste(e): return 'haste' in eqinfo(e.name)['kw'] and not (e.name == "Hero's Heirloom" and not s.legendary(car))
        def rank(e):
            i = eqinfo(e.name); c = s.equip_cost(g, e, car)
            return (not (HASTE_FIRST and need_haste and gives_haste(e)), e.name != 'Genji Glove', -(bool(i['kw'] & {'trample', 'flying', 'unblockable'}) and not have & {'trample', 'flying', 'unblockable'}), -('double strike' in i['kw'] and 'double strike' not in have), c - i['p'] - (5 if i['sc'] else 0))
        movers = [p for p in g.bf if p.name in ('Brass Squire', 'Auriok Windwalker') and not p.sick and not p.tapped]
        vendor = g.on('Weapons Vendor')
        for e in sorted(todo, key=rank):
            c = s.equip_cost(g, e, car)
            if 'power 3 or greater' in (card(e.name)['text'] or '') and s.power(g, car) < 3: continue      # O-Naginata
            if movers and c > 0 and not (eqinfo(e.name)['germ'] and g.att.get(e) in g.bf): movers.pop().tapped = True; s.attach(g, e, car); g.stats['equips'] += 1; continue
            if vendor and c > 1 and s.can(g, '{1}'): vendor = False; s.spend(g, '{1}'); s.attach(g, e, car); g.stats['equips'] += 1; continue
            if eqinfo(e.name)['germ'] and g.att.get(e) in g.bf and c > 3: continue        # the Germ keeps swinging on its own
            if FODDER and eqinfo(e.name)['germ'] and g.att.get(e) in g.bf and sum(1 for q in g.bf if g.is_cre_perm(q) and q is not car) <= 1:
                g.stats['fodder_kept'] += 1; continue                                           # pilot: the Germ is T'Challa's only edict fodder - keep it
            if s.can(g, s.gen(c)):
                if g.on('Forge Anew') and getattr(g, 'anew_T', -1) != g.T: g.anew_T = g.T
                s.spend(g, s.gen(c)); s.attach(g, e, car); g.stats['equips'] += 1
    def beam(s, g):
        if 'Federation Resupply' not in g.gy or not s.can(g, '{3}{W}', art=False): return
        back = next((p for p in g.bf if not p.token and p.name in ('Stoneforge Mystic', 'Cloud, Midgar Mercenary', 'Birds of Paradise') and p.name != g.cmd), None)
        e = s.aura_or_eq(g)
        if not back or not e: return
        s.spend(g, '{3}{W}', art=False); g.gy.remove('Federation Resupply'); g.leave(back, to='hand')                     # leave() puts it in hand
        g.lib.remove(e); g.hand.append(e); g.casts += 1; g.stats['beam'] += 1                     # exiled after
    def tez_untap(s, g):
        if not g.on('Tezzeret, Cruel Captain') or g.tez_used == g.T: return
        r = [p for p in g.bf if p.tapped and not p.token and is_art(p.name) and g.producer(p.name) and 'spent' not in p.tags]
        if r:
            best = max(r, key=lambda p: g.producer(p.name)[1]); best.tapped = False; g.tez_used = g.T; g.stats['tez_untap'] += 1
    def saga_construct(s, g):
        for p in [p for p in g.bf if p.name == "Urza's Saga" and not p.tapped and g.T - g.saga.get(p, g.T) >= 1]:   # chapter II onward
            if s.can(g, '{2}'):
                s.spend(g, '{2}'); p.tapped = True; g.enter('Construct', token=True, p=0, t=0, tags=('creature', 'artifact', 'construct')); g.stats['construct'] += 1
    def fabricate(s, g):
        f = next((p for p in g.bf if p.name == "Shuri's Fabricator" and not p.tapped), None)
        art = [c for c in g.gy if is_art(c) and not g.is_land(c)]
        if f and art and g.avail() >= 7 and s.can(g, '{6}'):
            best = max(art, key=lambda c: (is_eq(c), card(c)['mv'])); s.spend(g, '{6}'); f.tapped = True; g.gy.remove(best); g.enter(best); g.stats['fabricate'] += 1
    def top(s, g):
        if not g.on("Sensei's Divining Top") or len(g.lib) < 3 or not s.can(g, '{1}'): return
        s.spend(g, '{1}'); three = g.lib[:3]; nl = g.n_lands() + sum(1 for h in g.hand if g.is_land(h))
        val = lambda c: (5 if g.is_land(c) and nl < 5 else -3 if g.is_land(c) else 0) + (4 if c == 'Genji Glove' else 0) + (3 if c == 'Super State' else 0) + (2 if is_eq(c) else 0) - (2 if card(c)['mv'] > g.n_lands() + 2 else 0)
        g.lib[:3] = sorted(three, key=val, reverse=True); g.stats['top_used'] += 1
    def canopy(s, g):
        h = next((p for p in g.bf if p.name == 'Horizon Canopy' and not p.tapped), None)
        if h and g.n_lands() >= 7 and s.can(g, '{1}', art=False):
            s.spend(g, '{1}', art=False); g.sacrifice(h); g.draw(1); g.stats['canopy_draw'] += 1
    def spare(s, g):
        fair = next((p for p in g.bf if p.name == "Inventors' Fair" and not p.tapped), None)     # {4}, T, sacrifice: artifact to hand (Genji Glove first)
        if fair and s.n_art(g) >= 3 and g.T >= 5 and not g.on('Genji Glove') and 'Genji Glove' not in g.hand and 'Genji Glove' in g.lib and g.avail() >= 5 and s.can(g, '{4}'):
            s.spend(g, '{4}'); g.leave(fair); g.lib.remove('Genji Glove'); g.hand.append('Genji Glove'); g.stats['tutored'] += 1
        mound = next((p for p in g.bf if p.name == 'The Great Mound' and not p.tapped), None)
        if mound and g.avail() >= 4 and s.can(g, '{3}'): s.spend(g, '{3}'); mound.tapped = True; s.vib(g, 1)
    # ---------------- turn hooks ----------------
    def upkeep(s, g):
        s.tok_triggers(g, 'upkeep')
        if g.on('The One Ring'):
            g.lose_life(g.ring, 'ring')                                # upkeep: lose 1 life per burden counter
            if g.mylife - (g.ring + 1) > 8: g.ring += 1; g.draw(g.ring); g.stats['ring_draw'] += g.ring     # tap: a burden counter, then draw one per counter (stop before it kills us)
        if g.on("Inventors' Fair") and s.n_art(g) >= 3: g.gain_life(1)
        if g.on('Portal to Phyrexia'):
            cre = [c for c in g.gy if g.is_cre(c)]
            if cre: c = max(cre, key=lambda c: card(c)['mv']); g.gy.remove(c); g.enter(c); g.stats['portal_reanimate'] += 1
        g.lib_pending = g.on('Sylvan Library')
        if getattr(g, 'pact', 0) == g.T:                                            # Summoner's Pact comes due: pay or lose
            g.pact = 0
            if not s.spend(g, '{2}{G}{G}', art=False): g.mylife = 0; g.stats['pact_lost'] += 1
        if g.T >= 4: g.chip += 3 if g.prof['block'] else 0                       # (diagnostic only) the table chips at us from turn 4 - our death is the measured clock
        g.att = {k: v for k, v in g.att.items() if v in g.bf}; s.drop_auras(g)
    def draw_step_extra(s, g):
        """Sylvan Library: draw two more; of the cards drawn this turn choose two - pay 4 life each to keep, or put them back on top."""
        if not getattr(g, 'lib_pending', False) or len(g.lib) < 2: return
        g.lib_pending = False
        normal = [g.hand[-1]] if g.T > 1 and g.hand else []
        drawn = g.lib[:2]; g.lib = g.lib[2:]; g.hand.extend(drawn)
        nl = g.n_lands() + sum(1 for h in g.hand if g.is_land(h))
        val = lambda c: (-5 if g.is_land(c) and nl >= 6 else 0) + (3 if c in s.KEY else 0) + (2 if is_eq(c) else 0) - (2 if card(c)['mv'] > g.n_lands() + 2 else 0)
        chosen = sorted(normal + drawn, key=val)[:2]                    # the two weakest of this turn's draws
        keep = 1 if g.mylife > 20 else 0                                # pay 4 life to keep the better of them
        back = chosen[:2 - keep]
        for c in reversed(back): g.hand.remove(c); g.lib.insert(0, c)   # the better one ends on top
        if keep: g.lose_life(4, 'library'); g.stats['library_paid'] += 1
        g.stats['library_used'] += 1
    def end_step(s, g):
        s.tok_triggers(g, 'end')
        for p in g.bf: p.tmp = 0                                          # 'until end of turn' pumps (battle cry) end here, not at our next untap
        s.cycle(g)
        if g.on('The Ten Rings') and len(g.hand) < 10: n = min(10 - len(g.hand), max(0, len(g.lib) - 2)); g.draw(n); g.stats['ten_rings'] += n
        s._end_step(g)
    def _end_step(s, g):
        if g.on('Chimil, the Inner Sun'):
            ex = []
            while g.lib:
                c = g.lib.pop(0)
                if not g.is_land(c) and card(c)['mv'] <= 5:
                    t = card(c)['type']
                    if 'Instant' in t or c in s.HOLD: g.hand.append(c)      # keep an answer or a held card for later
                    else:
                        g.casts += 1                                       # cast without paying: cast triggers happen
                        if is_art(c) and card(c)['mv'] >= 4:
                            tc = next((p for p in g.bf if p.name == CMDR), None)
                            if tc: tc.ctr += 2 * s.throne(g, CMDR) * g.ctrx(); g.stats['tchalla_counters'] += 2 * s.throne(g, CMDR) * g.ctrx()
                        s.resolve(g, c)
                    g.stats['discover'] += 1; break
                ex.append(c)
            g.rng.shuffle(ex); g.lib.extend(ex)
    def cmd_shield(s, g):
        car = next((p for p in g.bf if p.name == g.cmd), None)
        if not car: return False
        if any(e.name == "Commander's Plate" for e in s.on_carrier(g, car)) and g.rng.random() < core.NONGW_SHARE: g.stats['plate_saved'] += 1; return True
        if g.on("Akroma's Memorial") and g.rng.random() < core.BR_SHARE: g.stats['memorial_saved'] += 1; return True
        if any(p.name in ('Mother of Runes', 'Giver of Runes') and not p.sick for p in g.bf) and g.rng.random() < .7: return True
        return 'indestructible' in s.kws(g, car) and g.rng.random() < .5          # destroy effects miss; exile, bounce and edicts do not
    def engine_target(s, g):
        car = s.carrier(g); on = s.on_carrier(g, car) if car else []
        return max(on, key=lambda e: eqinfo(e.name)['p'] + (5 if eqinfo(e.name)['sc'] else 0) + (4 if 'double strike' in eqinfo(e.name)['kw'] else 0)) if on else None
    def wipe_keep(s, g, n=1):
        """Which creatures a one- (or up-to-n-) target protection spell saves from a wipe: the carrier first, then the biggest bodies."""
        car = s.carrier(g) or next((p for p in g.bf if p.name == g.cmd), None)
        rest = sorted([p for p in g.bf if g.is_cre_perm(p) and p is not car], key=lambda p: s.power(g, p), reverse=True)
        return ([car] if car else []) + rest[:max(0, n - (1 if car else 0))]
    def drop_auras(s, g):
        for a in [a for a in g.bf if not a.token and a in g.aura and g.aura[a] not in g.bf]:
            g.bf.remove(a); g.aura.pop(a, None)
            if a.name == 'Rancor': g.hand.append(a.name); g.stats['rancor_back'] += 1
            else: g.gy.append(a.name)
    def after_wipe(s, g): g.att = {k: v for k, v in g.att.items() if v in g.bf}; s.drop_auras(g)
    # ---------------- combat ----------------
    def route(s, g, p, infect):
        """Win attribution (A0.W): the creature whose hit eliminated the last opponent, and how."""
        if g.dead() and not g.stats.get('routed'):
            g.stats['routed'] = 1
            who = 'tchalla' if p.name == g.cmd else 'other:' + (p.name if not p.token else 'token')
            g.stats['route_' + ('poison_' if infect else '') + who] += 1
    def spreads(s, g, p): return p is not None and (p.name == 'Hydra Omnivore' and not p.token or s.aura_on(g, p, 'Super State'))
    def hit(s, g, dmg, cmd=False, infect=False, link=False, who=None):
        """One creature's combat damage goes to one opponent: the one it finishes fastest. Returns True if it connected with a living player.
        Hydra Omnivore / Super State: that much damage to each other opponent too (non-combat: no commander damage; poison if the source has infect)."""
        r = s._hit(g, dmg, cmd, infect, link, spread=s.spreads(g, who))
        if who is not None: s.route(g, who, infect)
        return r
    def _hit(s, g, dmg, cmd=False, infect=False, link=False, spread=False):
        allal = g.alive(); al = [x for x in allal if x not in getattr(g, 'no_hit', ())]     # Propaganda unpaid: Y'shtola cannot be attacked (Super State still copies the hit to her)
        if not al or dmg <= 0: return False
        def need(k): return min(g.life[k], (21 - g.cdmg[k]) if cmd else 99, (10 - g.poison[k]) if infect else 99)
        def need_nc(k): return min(g.life[k], (10 - g.poison[k]) if infect else 99)
        k = min(al, key=need)
        fk = getattr(g, 'force_k', None)
        if fk in al: k = fk                                  # v2: the opponent we attacked (and who blocked) takes the hit
        if g.early():                                       # house rule: hold back, nobody eliminated before the floor
            ok = [x for x in al if need(x) > 1]
            if not ok: g.stats['held_dmg'] += dmg; g.ready_T = min(g.ready_T, g.T); return False
            if k not in ok: k = min(ok, key=need)
            dmg = min(dmg, need(k) - 1)
            if spread: dmg = min([dmg] + [need_nc(x) - 1 for x in allal if x != k])      # the spread trigger is mandatory: hold back so it cannot eliminate either
            if dmg <= 0: g.stats['held_dmg'] += 1; g.ready_T = min(g.ready_T, g.T); return False
        def deal(x, cmbt):
            if infect:
                g.poison[x] += dmg
                if g.poison[x] >= 10: g.life[x] = 0
            else: g.life[x] -= dmg
            if cmd and cmbt: g.cdmg[x] += dmg
            g.lost_turn[x] += dmg
        deal(k, True); g.hit_k = k
        if spread:
            for x in allal:
                if x != k: deal(x, False)
            g.stats['spread_hits'] += 1
        if link: g.gain_life(dmg)
        return True
    def attack_triggers(s, g, atk, lead):
        for p in list(atk):
            if p.token: continue
            n = p.name
            if n == 'Armored Skyhunter':                                     # top 6: an Equipment onto the battlefield, attached; rest to the bottom
                top = g.lib[:6]; g.lib = g.lib[6:]; e = s.eq_pick(g, pool=[c for c in top if is_eq(c)])
                if e:
                    top.remove(e); pe = g.enter(e, sick=False); s.attach(g, pe, s.carrier(g) or p); g.stats['skyhunter'] += 1
                g.rng.shuffle(top); g.lib.extend(top)
            if n == 'Shuri, the Black Panther':
                if s.n_art(g) >= 3: g.draw(1); g.stats['shuri_draw'] += 1
                if s.n_art(g) >= 6: g.shuri_pump = g.T
            if n == 'Captain America, Liberator':
                for _ in range(len(s.on_carrier(g, p))): g.make((1, 1, ('Soldier',)))
        bs = next((p for p in atk if p.name == 'Myr Battlesphere' and not p.token), None)
        if bs:                                                                # tap X untapped Myr: +X/+0 and X damage to the defending player
            myr = [q for q in g.bf if 'myr' in q.tags and not q.tapped and q not in atk]
            for q in myr: q.tapped = True
            if myr: bs.tmp += len(myr); g.damage(len(myr)); g.stats['battlesphere_dmg'] += len(myr)
        if len(atk) == 1:                                                     # attacks alone
            a = atk[0]
            if any(e.name == "Bilbo's Ring" for e in s.on_carrier(g, a)): g.draw(1); g.lose_life(1, 'bilbo')
            if g.on('Ironsoul Enforcer') and (a.name == 'Ironsoul Enforcer' or a.name == g.cmd):
                art = [c for c in g.gy if is_art(c) and not g.is_land(c)]
                if art:
                    best = max(art, key=lambda c: (is_eq(c), card(c)['mv'])); g.gy.remove(best); g.enter(best); g.stats['ironsoul'] += 1
        if g.on('Cosmic Cube') and g.lib:
            pw = max(s.power(g, p) for p in atk); top = g.lib[:6]; g.lib = g.lib[6:]
            ok = [c for c in top if not g.is_land(c) and card(c)['mv'] <= pw and c not in s.HOLD and 'Instant' not in card(c)['type']]
            if ok:
                c = max(ok, key=lambda c: (c == 'Super State', is_eq(c), card(c)['mv'])); top.remove(c); g.casts += 1; g.stats['cube_cast'] += 1
                if is_art(c) and card(c)['mv'] >= 4:
                    tc = next((p for p in g.bf if p.name == CMDR), None)
                    if tc: tc.ctr += 2 * s.throne(g, CMDR) * g.ctrx()
                s.resolve(g, c)
            g.rng.shuffle(top); g.lib.extend(top)
        j = next((e for e in s.on_carrier(g, lead) if e.name == "Umezawa's Jitte"), None)
        if j and getattr(g, 'jitte', 0): lead.tmp += 2 * g.jitte; g.stats['jitte_pump'] += g.jitte; g.jitte = 0      # spend every counter: +2/+2 each
    def damage_triggers(s, g, p):
        """Combat damage to a player by p: Sword of Fire and Ice, Umezawa's Jitte (Cloud doubles them)."""
        n = s.trig_n(g, p)
        k = getattr(g, 'hit_k', None)
        for e in s.on_carrier(g, p):
            for _ in range(n):
                if e.name == 'Sword of Feast and Famine':                     # that player discards a card (their held answer first); untap all our lands
                    if g.pod and k is not None:
                        if g.pod.hand[k]: g.pod.hand[k].pop(0); g.stats['feast_discard_answer'] += 1
                        elif g.pod.opp and g.pod.opp[k].hand: g.pod.opp[k].hand.pop(0); g.stats['feast_discard'] += 1
                    for q in g.bf:
                        if 'land' in q.tags: q.tapped = False
                    g.stats['feast_untap'] += 1
                if e.name == 'Sword of Light and Shadow':                     # gain 3; a creature card from our graveyard to hand
                    g.gain_life(3); c = next((x for x in sorted(g.gy, key=lambda x: -card(x)['mv']) if g.is_cre(x)), None)
                    if c: g.gy.remove(c); g.hand.append(c); g.stats['las_return'] += 1
                if e.name == 'Sword of War and Peace' and k is not None and g.life[k] > 0:   # damage equal to cards in their hand; we gain 1 per card in ours
                    x = (len(g.pod.hand[k]) + (len(g.pod.opp[k].hand) if g.pod.opp else 0)) if g.pod else 3
                    if g.early(): x = max(0, min(x, g.life[k] - 1))
                    g.life[k] -= x; g.lost_turn[k] += x; g.gain_life(len(g.hand)); g.stats['wap_dmg'] += x
        if g.on('Kutzil, Malamet Exemplar') and getattr(g, 'kz', None) != (g.T, g.kz_n) and s.power(g, p) > p.p:
            g.kz = (g.T, g.kz_n); g.draw(1); g.stats['kutzil_draw'] += 1     # power above its base power connected: draw (once per damage step)
        for e in s.on_carrier(g, p):
            if e.name == 'Sword of Fire and Ice':
                for _ in range(n): g.damage(2); g.draw(1); g.stats['sofi'] += 1
            if e.name == "Umezawa's Jitte": g.jitte = getattr(g, 'jitte', 0) + 2 * n
            if e.name == 'Holy Avenger' and 'Super State' in g.hand and not s.aura_on(g, p, 'Super State'):
                g.hand.remove('Super State'); s.put_aura(g, 'Super State', p); g.stats['avenger_aura'] += 1
    def one_combat(s, g, car, first):
        g.kz_n = getattr(g, 'kz_n', 0) + 1                                   # combat counter (Kutzil: one draw per combat damage step)
        s.tok_triggers(g, 'combat')
        atk = [p for p in s.attackers(g) if p is car or s.power(g, p) >= 2 and p.name not in DORKS]
        if g.on('Bast, Panther Goddess') and g.count(g.is_cre_perm) < 3: atk = [p for p in atk if p.name != 'Bast, Panther Goddess']
        if not atk: return False
        for p in atk:
            if 'vigilance' not in s.kws(g, p): p.tapped = True                # vigilance: attacks without tapping (stays a blocker on their turns)
        lead = car if car in atk else max(atk, key=lambda p: s.power(g, p))
        g.no_hit = set()
        if g.pod and g.pod.v2 and g.life[2] > 0:                       # Propaganda / Ghostly Prison: {2} per creature attacking Y'shtola
            n = g.pod.opp[2].bf['Propaganda'] + g.pod.opp[2].bf['Ghostly Prison']
            if n:
                tax = '{%d}' % (2 * n * len(atk))
                if s.can(g, tax): s.spend(g, tax); g.stats['propaganda_paid'] += 1
                else: g.no_hit = {2}; g.stats['propaganda_blocked'] += 1
        if any(p.name == CMDR for p in atk): s.vib(g, s.throne(g, CMDR))     # 30 Nov review: T'Challa attacks (not only as the lead attacker) -> a tapped Vibranium
        if any(p.name == g.cmd for p in atk) and g.on("W'Kabi, Shield of the Nation") and any(not q.token and is_art(q.name) and card(q.name)['mv'] >= 4 for q in g.bf):
            g.make((4, 4, ('Rhino', 'trample'))); g.stats['wkabi_rhino'] += 1        # attack with our commander + an artifact of mana value 4+: a 4/4 trampling Rhino
        s.attack_triggers(g, atk, lead)
        s.tok_triggers(g, 'attack', atk)
        if g.pod:                                                               # the table answers the attacker with held instants
            if g.silence(): pass
            else:
                g.pod.combat_window(lead)
                atk = [p for p in atk if p in g.bf]
                if not atk: return 0
                if lead not in g.bf: lead = max(atk, key=lambda p: s.power(g, p))
        bonus = 0
        if g.on('Bast, Panther Goddess'): bonus += g.count(g.is_cre_perm)
        storm = next((p for p in atk if p.name == 'Storm, Queen of Wakanda' and p is not lead), None)
        k = s.kws(g, lead)
        if storm: bonus += s.power(g, storm); k = k | {'flying'}
        if any(e.name == 'Adaptive Omnitool' for e in s.on_carrier(g, lead)):
            for _ in range(s.trig_n(g, lead)):                          # Cloud doubles the trigger
                top = g.lib[:6]; g.lib = g.lib[6:]; a = [c for c in top if is_art(c)]
                if a:
                    best = s.eq_pick(g, pool=a) or a[0]; top.remove(best); g.hand.append(best); g.stats['omnitool'] += 1
                g.rng.shuffle(top); g.lib.extend(top)
        pw = s.power(g, lead) + bonus
        # tricks: Inscription (+2 counters), Rogue's Passage, Akroma's Will if it finishes a player
        if 'Inscription of Abundance' in g.hand and s.can(g, '{1}{G}', art=False): s.spend(g, '{1}{G}', art=False); g.hand.remove('Inscription of Abundance'); lead.ctr += 2 * g.ctrx(); pw += 2 * g.ctrx()
        evasive = bool(k & {'flying', 'unblockable', 'trample'})
        if not evasive and g.blockers() and g.on("Rogue's Passage") and g.avail() >= 5 and s.can(g, '{4}'): s.spend(g, '{4}'); evasive = True
        ds = 'double strike' in k; cmd = lead.name == g.cmd; inf = 'infect' in k
        al = g.alive()
        if not al: return 0                                          # the table fell before our damage step (their own drains / fights)
        need = min(min(g.life[x], (21 - g.cdmg[x]) if cmd else 99, (10 - g.poison[x]) if inf else 99) for x in al)
        if "Akroma's Will" in g.hand and not g.cmd_zone and not ds and pw * 2 >= need > pw * (1 if evasive else 0) and s.can(g, '{3}{W}', art=False):
            s.spend(g, '{3}{W}', art=False); g.hand.remove("Akroma's Will"); g.gy.append("Akroma's Will"); ds = True; evasive = True; g.stats['akroma'] += 1
            if not g.cmd_zone: lead.tags.add('lifelink_t')               # we control a commander: both modes (lifelink until end of turn)
            for p in atk: p.tags.add('flying')
        v2 = bool(g.pod and g.pod.v2); g.force_k = None
        if v2:                                                         # v2: the defending opponent blocks with its real untapped creatures
            for o in g.pod.opp: o.blocked_n = 0
            al_h = [x for x in g.alive() if x not in getattr(g, 'no_hit', ())]
            if al_h:
                kd = min(al_h, key=lambda x: min(g.life[x], (21 - g.cdmg[x]) if cmd else 99, (10 - g.poison[x]) if inf else 99))
                if g.early():
                    okd = [x for x in al_h if min(g.life[x], (21 - g.cdmg[x]) if cmd else 99) > 1]
                    kd = min(okd, key=lambda x: g.life[x]) if okd else kd
                if KILL_BLOCK and 'indestructible' not in lead.tags and g.pod.opp[kd].kill_block(pw * (2 if ds else 1), set(k), lead, dry=True, tough=s.toughness(g, lead)):
                    safe = [x for x in al_h if not g.pod.opp[x].kill_block(pw * (2 if ds else 1), set(k), lead, dry=True, tough=s.toughness(g, lead))
                            and (not g.early() or min(g.life[x], (21 - g.cdmg[x]) if cmd else 99) > 1)]
                    if safe: kd = min(safe, key=lambda x: g.life[x]); g.stats['avoid_kill_block'] += 1   # 30 Nov: not into a blocker that kills it for free
                g.force_k = kd; o = g.pod.opp[kd]
                kk = set(k) | ({'menace'} if not lead.token and 'Menace' in (card(lead.name).get('kw') or []) else set())
                if 'flying' in lead.tags: kk.add('flying')                 # Akroma's Will
                if evasive and not (kk & {'flying', 'trample', 'unblockable'}): kk.add('unblockable')   # Rogue's Passage
                kb = KILL_BLOCK and o.kill_block(pw * (2 if ds else 1), kk | ({'first strike'} if ds else set()), lead, tough=s.toughness(g, lead))   # 30 Nov: a blocker that kills it
                thru = 0 if kb else o.block(pw * (2 if ds else 1), kk, g.life[kd])
                blocked = thru <= 0; v2dmg = thru
            else: blocked = True; v2dmg = 0
        else:
            blocked = (not evasive) and g.blockers() > 0 and g.rng.random() < 0.5
            if 'flying' in k and 'trample' not in k and 'unblockable' not in k and g.blockers() and g.rng.random() < 0.15: blocked = True
        if not blocked:
            dmg = pw * (2 if ds else 1)
            if v2: dmg = v2dmg
            elif 'trample' in k and not (k & {'flying', 'unblockable'}) and g.blockers() and g.rng.random() < 0.5: dmg = max(0, dmg - 3 * (2 if ds else 1) + (3 if ds else 0))   # a chump soaks ~3
            link = s.links(g, lead)
            if s.hit(g, dmg, cmd, inf, link, who=lead):
                if any(e.name == 'Vibranium Strike Gauntlets' for e in s.on_carrier(g, lead)): g.draw(s.trig_n(g, lead))
                s.damage_triggers(g, lead)
        others = [p for p in atk if p is not lead]
        kblock = max(0, g.blockers() - (1 if blocked else 0))
        ground = sorted([p for p in others if not (s.kws(g, p) & {'flying', 'unblockable', 'trample'})], key=lambda p: s.power(g, p), reverse=True)
        for p in others:
            if v2 and g.force_k is not None:
                o = g.pod.opp[g.force_k]; pp = s.power(g, p) * (2 if 'double strike' in s.kws(g, p) else 1)
                kb = KILL_BLOCK and o.kill_block(pp, s.kws(g, p), p, tough=s.toughness(g, p))
                thru = 0 if kb else o.block(pp, s.kws(g, p), g.life[g.force_k])
                if thru <= 0: continue
                if s.hit(g, thru, p.name == g.cmd, 'infect' in s.kws(g, p), s.links(g, p), who=p) and s.on_carrier(g, p): s.damage_triggers(g, p)
                continue
            if p in ground[:kblock]: continue
            if s.hit(g, s.power(g, p) * (2 if 'double strike' in s.kws(g, p) else 1), p.name == g.cmd, 'infect' in s.kws(g, p), s.links(g, p), who=p) and s.on_carrier(g, p): s.damage_triggers(g, p)
        g.force_k = None
        for p in atk: p.tags.discard('flying') if (p.token or 'Flying' not in (card(p.name).get('kw') or [])) else None; p.tags.discard('lifelink_t')
        again = (s.trig_n(g, lead) if any(e.name == 'Genji Glove' for e in s.on_carrier(g, lead)) else 0) if first else 0   # Cloud: Genji triggers twice = two extra combats
        if again: lead.tapped = False
        return again
    def tez_emblem(s, g):
        if g.on('Tezzeret, Cruel Captain') and g.tez_loy >= 7 and not getattr(g, 'emblem', False):
            g.tez_loy -= 7; g.emblem = True; g.stats['tez_emblem'] += 1
        if getattr(g, 'emblem', False):
            arts = [p for p in g.bf if 'artifact' in p.tags or (not p.token and is_art(p.name) and not g.is_land(p.name))]
            if arts:
                t = max(arts, key=lambda p: (g.is_cre_perm(p), s.power(g, p)))
                if not g.is_cre_perm(t): t.tags.add('creature'); t.p = 0; t.t = 0; t.sick = False if t.token else t.sick
                t.ctr += 3 * g.ctrx()
    def combat(s, g):
        s.tez_emblem(g)
        if getattr(g, 'ozo', 0) and g.on('The Ozolith'):                   # beginning of combat: move The Ozolith's counters onto the carrier
            tg = s.carrier(g) or next((p for p in g.bf if p.name == g.cmd), None)
            if tg: tg.ctr += g.ozo; g.stats['ozolith_moved'] += g.ozo; g.ozo = 0
        g.snap = (list(g.cdmg), list(g.poison))
        car = s.carrier(g)
        extra = s.one_combat(g, car, True)
        for _ in range(extra or 0):
            if g.dead(): break
            car = s.carrier(g); s.one_combat(g, car, False)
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
