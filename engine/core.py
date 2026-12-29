"""Shared goldfish / disruption core for the deck sims (Landfall-Aesi, Winota, Korvold, Yuriko).

Scope (stated, not hidden):
- 3 opponents x 40 life. A game is won when every opponent is at 0 life or has taken 21 commander damage.
- Mana: each producer has a colour set and an amount; colourless/generic is paid last. Fetchlands crack at once.
- Card behaviour comes from a deck module (engine + kill). The core only knows lands, mana producers,
  land-search ramp, plain "draw N" spells, and which cards are held up as protection.
- Modes:  gold    = nobody interacts.
          disrupt = commander removed once on T3-6 (p .5), creature wipe on T5-7 (p .6),
                    the lethal turn is stopped once (p .3), blockers from T4 (k = 1..3).
          pod     = same but harsher (wipe .68, commander .75, lethal stop .4, engine removal .5).
  Held protection (counterspells, Heroic Intervention-type) can stop a removal/wipe/lethal-stop if its mana is open.
- Results are for comparing versions of the same deck, not exact win turns. Calibration status: assumed (0 logged games).
"""
import json, os, random, re, collections, sys
import functools
# 29 Nov speed-up: re.search / re.match on the same (pattern, text, flags) give the same Match - card texts never change, so the result is
# cached. Strings that are not card text are cached too (bounded). Match objects are read-only. Results are identical (tools/bench.py).
_re_search, _re_match = re.search, re.match
@functools.lru_cache(maxsize=1 << 18)
def _cs(p, t, f): return _re_search(p, t, f)
@functools.lru_cache(maxsize=1 << 16)
def _cm(p, t, f): return _re_match(p, t, f)
def _search(p, t, flags=0):
    try: return _cs(p, t, flags)
    except TypeError: return _re_search(p, t, flags)
def _match(p, t, flags=0):
    try: return _cm(p, t, flags)
    except TypeError: return _re_match(p, t, flags)
if os.environ.get('RECACHE', '1') == '1': re.search, re.match = _search, _match
HERE = os.path.dirname(os.path.abspath(__file__))
IVAL = float(os.environ.get('IVAL', '0.4'))   # turns the fastest opponent is slowed per answer we spend on them (0 = old model)
ICAP = 1.2; IQ = 0.5                           # ICAP: max delay from instant answers per game; IQ: chance per opp round a threat worth answering appears
LOCK = float(os.environ.get('LOCK', '0.5'))    # scale on per-turn lock/tax value (assumption, not measured; 1.0 = each tax piece ~0.16 turns per turn)
CT, CG, ANN = 2.0, 1.6, 0.3                    # caps on targeted / table-wide delay per game; delay per annihilator point per attack
CTRL_ETB = re.compile(r'(when|whenever)[^.]*enters[^.]*(destroy|exile) (up to \w+ )?(other |another )?target (creature|artifact|enchantment|permanent|nonland|noncreature|planeswalker)', re.I)
FLICKER = re.compile(r'exile (another )?target (creature|nonland permanent|permanent) you control, then return', re.I)
_CTL = {}
# How much each kind of table-wide control slows each opponent of Seb's pod: (Krenko goblins, Sephiroth sacrifice, Y'shtola spells).
# Assumptions from what each deck leans on; change here if the pod changes.
PODW = dict(tax=(.3, .6, 1.0), one=(.5, .7, 1.0), tapped=(1.0, .6, .3), atk=(1.0, .5, .2), act=(1.0, .4, .2), art=(.2, .3, .4),
            edict=(.3, .6, .8), sweep=(1.0, .8, .4), hand=(1.0, 1.0, 1.0))
MUSTP, MUST, MUSTLATE = float(os.environ.get('MUSTP', '0.35')), float(os.environ.get('MUST', '2.0')), 0.7   # chance a game has a threat that must be answered; turns the table speeds up if we can't / can only answer a turn late
AUDIT = os.environ.get('AUDIT') == '1'
HOLDMANA = int(os.environ.get('HOLDMANA', '0'))   # pilot policy: from turn 4, keep mana open for the cheapest instant answer in hand (0 = tap out)
HOSER = re.compile(r'target (white|blue|black|red|green|multicolored|colorless) (spell|permanent|creature)|if it.s (white|blue|black|red|green)', re.I)
SILENCE = re.compile(r"opponents can't cast spells this turn", re.I)
def ctl(n):
    """Board-control value of a card, in 'answers' (1 answer = IVAL turns of delay).
    Returns (shot_t, shot_g, turn_t, turn_g, ann): one-off answers when it resolves/enters, and answers per turn while it stays on the battlefield.
    _t slows only the fastest opponent (the next one takes over); _g slows the whole table (tax, lock pieces, one-sided wipes, each-opponent edicts)."""
    if n in _CTL: return _CTL[n]
    u = card(n); t = (u['text'] or ''); L = t.lower(); ty = u['type']; perm = 'Instant' not in ty and 'Sorcery' not in ty
    st = tt = 0.0; ann = 0; sg = [0.0, 0.0, 0.0]; tg = [0.0, 0.0, 0.0]
    def add(vec, v, cls):
        for k in range(3): vec[k] += v * PODW[cls][k]
    opp = r"(your opponents control|you don't control|an opponent controls)"
    if re.search(r'(destroy|exile|return) (all|each) [^.]*' + opp, L) or re.search(r'(creatures|permanents) your opponents control get -\d+/-\d+', L): add(sg, 2, 'sweep')      # one-sided sweep
    elif re.search(r'(each opponent|each other player) sacrifices', L) and not re.search(r'at the beginning|whenever', L): add(sg, 0.7, 'edict')
    if perm:
        if CTRL_ETB.search(t) and 'you control' not in L.split('enters')[-1][:90]: st += 1
        elif re.search(r'when[^.]*enters[^.]*(gain control of target|deals? [3-9x] damage to (any target|target creature)|fights? (up to one )?(other )?target|target opponent sacrifices|return (up to one )?(other )?target (creature|nonland permanent|permanent)[^.]*owner.s hand)', L): st += 0.8
        # lock / tax pieces: slow everybody
        if re.search(r'spells[^.]*(your opponents cast )?cost \{\d\} more', L): add(tg, 0.4, 'tax')
        if re.search(r'(your opponents|opponents) control enter (the battlefield )?tapped', L): add(tg, 0.4, 'tapped')
        if re.search(r"can't cast more than one spell each turn|can't cast more than one noncreature spell|each player[^.]*can't cast additional", L): add(tg, 0.5, 'one')
        if re.search(r"can't attack you[^.]*unless", L): add(tg, 0.4, 'atk')
        if re.search(r"(your opponents control|creatures)[^.]*can't be activated|opponents can't (activate|search)", L): add(tg, 0.5, 'act')
        elif re.search(r"activated abilities of [^.]*can't be activated", L): add(tg, 0.4, 'art')      # symmetric hate (also hits our own rocks): half value. Land-denial orbs are deliberately not valued (Bracket 3: no mass land denial)
        if re.search(r'at the beginning of [^.]*(upkeep|end step)[^.]*(each opponent|each other player|each player) sacrifices', L): add(tg, 0.6, 'edict')
        # repeatable spot control: slows the fastest opponent
        m = re.search(r'^([^:\n]*): (tap|destroy|exile) (up to one )?(another )?target ([a-z ]{0,18})?(creature|permanent|artifact|nonland)([^.]*)', L, re.M)
        if m and 'you control' not in m.group(7) and 'discard' not in m.group(1) and 'Land' not in ty:
            if 'sacrifice' in m.group(1): st += 1            # one-shot: Seal of Cleansing, Cathar Commando
            else: tt += 0.6 if m.group(2) != 'tap' else 0.25  # repeatable kill (Royal Assassin) vs tap-down (Icy Manipulator, Opposition)
        if re.search(r'whenever [^.]*(attacks|deals combat damage)[^.]*(destroy|exile|tap|gain control of) (up to one )?(other )?target', L): tt += 0.5
        m = re.search(r'annihilator (\d)', L)
        if m: ann = int(m.group(1))
        if re.search(r"opponents can't cast spells from anywhere other than", L): add(tg, 1.0, 'hand')
        elif re.search(r"if an opponent would search a library|your opponents can't search", L): add(tg, 0.3, 'act')                  # Aven Mindcensor: tutors and fetches
        if re.search(r"players can't cast noncreature spells from graveyards or exile|permanent cards in graveyards can't enter", L): add(tg, 0.3, 'act')   # Soulless Jailer            # shuts off commanders
        if 'Aura' in ty and re.search(r'enchant (creature|permanent)', L) and re.search(r"loses all abilities|is a [a-z ]*land|can't attack or block[^.]*activated abilities can't", L): st += 1   # aura removal (Song of the Dryads, Imprisoned in the Moon)
    else:
        if 'Sorcery' in ty and re.search(r'(destroy|exile) (up to (one|two) )?target (creature|artifact|enchantment|permanent|nonland|planeswalker)|gain control of target|return target (creature|nonland permanent|permanent)[^.]*owner.s hand|target (opponent|player) sacrifices|deals? [3-9x] damage to (any target|target creature)', L) and 'you control' not in L[:60]: st += 1
    _CTL[n] = (st, tuple(sg), tt, tuple(tg), ann); return _CTL[n]
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import decklist as DL
U, IDX = DL.universe()
BLANK = 'Empty Slot'                                   # a true empty slot for leave-one-out tests: a dead card that can never be cast (Wastes is a land, and lands are worth something - most of all in landfall)
if BLANK.lower() not in IDX:
    U[BLANK] = ({'name': BLANK, 'layout': 'normal', 'type': 'Sorcery', 'ci': [], 'mv': 99.0, 'cost': '{99}', 'text': '', 'p': None, 't': None, 'prod': [], 'rar': 'common', 'gc': False, 'kw': [], 'released': '2000-01-01'})
    IDX[BLANK.lower()] = BLANK

PROF = {'gold': dict(cmd=0, wipe=0, stop=0, engine=0, block=False),
        'disrupt': dict(cmd=.5, wipe=.6, stop=.3, engine=.0, block=True),
        'pod': dict(cmd=.75, wipe=.68, stop=.4, engine=.5, block=True, must=MUSTP),
        # archenemy: the table has spotted us as the threat and focuses us - a second commander removal, a second lethal stop.
        # Why: measured 4-player data shows even decks two brackets above the table win only ~30%, i.e. leaders get ganged up on.
        'arch': dict(cmd=.9, wipe=.8, stop=.6, engine=.7, block=True, again=.6, stops=2, must=MUSTP)}
# When the table's first board wipe lands. measured = the 19 first wipes cast by the real Krenko / Sephiroth / Y'shtola lists in 45 logged Forge games
# (median round 7, as late as 10); old = the earlier guess of turns 5-7.
WIPE_T = [5, 6, 7] if os.environ.get('WIPET') == 'old' else [5, 5, 5, 6, 6, 6, 6, 7, 7, 7, 7, 7, 8, 8, 8, 9, 9, 9, 10]
KEEP_MODE = 'smart'   # 'smart' uses the deck module's keep() rule
NUM = {'a': 1, 'an': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7}
WUBRG = 'WUBRG'

_PROD = {}   # producer() memo: card name -> (colours, amount) or None
_CARD = {}; _LC = {}
HOLD_CHANNEL = int(os.environ.get('HOLD_CHANNEL', '99'))   # lands from which a channel land is kept in hand; measured 30 Nov: holding (5 or 7) costs tempo, channel answers are used in 1-2% of games - so never held (it is still played last)
FLASH_EOT = os.environ.get('FLASH_EOT', '1') == '1'   # 30 Nov: flash creatures at the end of the opponents' turn (0 = old)
NAMERS = ('Pithing Needle', 'Phyrexian Revoker', 'Sorcerous Spyglass')   # choose a card name: its activated abilities can't be activated
def card(n):
    try: return _CARD[n]                                                 # memo by exact name (29 Nov: card() was the top hot spot)
    except KeyError:
        v = _CARD[n] = U[IDX[n.lower()]]; return v

PACT = re.compile(r"at the beginning of your next upkeep, pay (\{[^.]*?\})\. if you don't, you lose the game", re.I)
HOPE = re.compile(r"target player who was dealt combat damage by [^.]* this turn can't cast noncreature spells", re.I)
OCELOT = re.compile(r"at the beginning of your end step, if you gained life this turn, create a 1/1", re.I)
ARCHIVIST = re.compile(r"whenever an opponent searches their library, you [^.]*draw a card", re.I)
SOFT = re.compile(r"unless its controller pays \{(\d+|X)\}", re.I)
def soft_miss(t, rng):
    """A tax counter fails when the opponent can pay: {1}-{2} taxes usually get paid in Commander, {3}+ / X less often."""
    m = SOFT.search(t)
    if not m: return False
    v = m.group(1)
    p = 0.6 if v == 'X' or int(v) >= 3 else (0.7 if v == '1' else 0.55)
    return rng.random() < p
DRAWBACK = re.compile(r"sacrifice (it|this creature|this artifact|this permanent|this enchantment) unless|^echo|\necho|cumulative upkeep|suspend \d|vanishing|fading|you lose the game|skip your (next )?(turn|untap|draw)|as an additional cost to cast this spell, (sacrifice|discard|exile)|doesn't untap during your untap step|at the beginning of your upkeep, sacrifice|can't attack|enters with \w+ -1/-1|at the beginning of (the|your|each) end step, (sacrifice|return) (it|this)|return a land you control to its owner's hand|defending player reveals|as an additional cost to cast this spell, tap \w+ untapped", re.I)
def offerable(n):
    """Can a card search fairly offer this card? Not if it cannot be cast (no mana cost: suspend-only cards, meld backs), is an X creature
    that dies at X=0, or carries a drawback the generic model cannot see."""
    u = card(n); t = u['text'] or ''
    if 'Land' in u['type']: return 'Basic' in u['type']
    if not u['cost'] or '{S}' in u['cost'] or ' // ' in n: return False      # snow costs and two-faced / split cards need their own rules
    if '{X}' in u['cost'] and 'Creature' in u['type'] and str(u['p']) in ('0', '*') : return False
    return not DRAWBACK.search(t)
def pips(cost):
    c = collections.Counter()
    for sym in re.findall(r'\{([^}]+)\}', cost or ''):
        if sym.isdigit(): c['G#'] += int(sym)
        elif sym in WUBRG: c[sym] += 1
        elif sym == 'C': c['C'] += 1
        elif sym == 'X': pass
        elif '/' in sym:
            a = sym.split('/')[0]                       # hybrid and Phyrexian-hybrid symbols: pay the first colour
            c[a if a in WUBRG else 'G#'] += 1
    return c

class Perm:
    __slots__ = ('name', 'sick', 'tapped', 'p', 't', 'ctr', 'token', 'tags', 'tmp', 'hit_T', 'born', 'owner', 'held_by')   # owner: opponent seat for a card we took / cast from them
    def __init__(s, name, sick=True, token=False, p=0, t=0, tags=()):
        s.name, s.sick, s.tapped, s.token = name, sick, False, token
        s.p, s.t, s.ctr, s.tags, s.tmp, s.hit_T, s.born = p, t, 0, set(tags), 0, 0, -1
        s.owner = s.held_by = None

class Game:
    def __init__(s, deck, cmd, mod, rng, mode='gold', maxT=14):
        if mode == 'mix': mode = 'arch' if rng.random() < 0.5 else 'pod'   # half the games the table focuses us
        s.seat = SEATFIX or (1 + int(rng.random() * 4)) if SEATRULE == 'all6' else 4   # our seat 1-4 (owner rule 26 Nov: nobody is eliminated until EVERY player has had turn 6)
        s.rng, s.mod, s.mode, s.prof, s.maxT = rng, mod, mode, PROF[mode], maxT
        s.cmd = cmd; s.ci = set(card(cmd)['ci'])
        s.lib = [c for c in deck if c != cmd]; rng.shuffle(s.lib)
        s.hand, s.gy, s.bf, s.lands = [], [], [], []; s.seenT = {}; s.playT = {}; s.trace_T = []
        s.cmd_zone, s.tax = True, 0
        s.life = [40, 40, 40]; s.cdmg = [0, 0, 0]; s.lost_turn = [0, 0, 0]; s.mylife = 40   # our life: our own costs and gains, plus the pod model's attacks and drains at us (threats.hit_us)
        s.T = 0; s.ready_T = 99; s.died_T = -1; s.extra_blockers = 0; s.rebound_q = []; s.shield_T = -1; s.protect_n = 1; s.drops_used = 0; s.pool_left = 0; s.stop_used = False; s.bonus_drops = 0; s.pact_due = []
        s.cmd_out_T = rng.choice([3, 4, 5, 6]) if rng.random() < s.prof['cmd'] else 99
        s.wipe_T = rng.choice(WIPE_T) if rng.random() < s.prof['wipe'] else 99
        s.eng_T = rng.choice([4, 5, 6, 7]) if rng.random() < s.prof['engine'] else 99
        s.stop_p = s.prof['stop']; s.stats = collections.Counter(); s.delay = 0.0; s.gd = [0.0, 0.0, 0.0]; s.idelay = 0.0; s.no_art = False; s.one_spell = False; s.casts = 0
        s.cmd_out_T2 = s.cmd_out_T + rng.choice([2, 3]) if s.prof.get('again') and s.cmd_out_T < 99 and rng.random() < s.prof['again'] else 99
        s.must_T = rng.choice([4, 5, 6, 7]) if s.prof.get('must') and rng.random() < s.prof['must'] else 99
        s.poison = [0, 0, 0]                                      # poison counters per opponent (infect / toxic); deck modules may reset it
        s.mulligan()
        s.luck = False
        if 'Gemstone Caverns' in s.hand and s.seat != 1:             # not the starting player: begin with it on the battlefield (luck counter), exile a card from hand
            s.hand.remove('Gemstone Caverns'); s.enter('Gemstone Caverns', sick=False, tags=('land',)); s.luck = True; s.stats['gemstone_luck'] += 1
            lands = [c for c in s.hand if s.is_land(c)]
            x = lands[-1] if len(lands) >= 3 else max((c for c in s.hand if not s.is_land(c)), key=lambda c: card(c)['mv'], default=None) or (lands[-1] if lands else None)
            if x: s.hand.remove(x); s.exile.append(x) if hasattr(s, 'exile') else None
        mod.setup(s)
        s.pod = None
        if POD and getattr(mod, 'POD_READY', False):                    # card-based opponent interaction from the pod's real lists
            import pod; s.pod = pod.Pod(s)

    # ---------------- library ----------------
    def mulligan(s):
        for size in (7, 7, 6):
            hand = s.lib[:7]
            nl = sum(1 for c in hand if s.is_land(c))
            keep = s.mod.keep(s, hand) if hasattr(s.mod, 'keep') and KEEP_MODE == 'smart' else 2 <= nl <= 5
            if keep or size == 6:
                s.hand = hand; s.lib = s.lib[7:]; s.stats['open_lands'] = nl
                s.seenT = {x: 0 for x in hand}
                if size == 6:   # put the worst card on the bottom
                    worst = max(s.hand, key=lambda c: (s.is_land(c) and nl > 3, card(c)['mv']))
                    s.hand.remove(worst); s.lib.append(worst)
                return
            s.rng.shuffle(s.lib); s.stats['mull'] += 1
    def draw(s, n=1):
        for _ in range(n):
            if getattr(s, 'drawn_T', (-1, 0))[0] == s.T and s.drawn_T[1] >= 1 and s.on('Spirit of the Labyrinth'): s.stats['labyrinth_self'] += 1; return   # one card a turn (us too)
            s.drawn_T = (s.T, (s.drawn_T[1] + 1) if getattr(s, 'drawn_T', (-1, 0))[0] == s.T else 1)
            if not s.lib: s.decked = True; return
            x = s.lib.pop(0); s.hand.append(x); s.stats['drawn'] += 1
            if AUDIT: s.seenT.setdefault(x, s.T)

    # ---------------- card facts ----------------
    def is_land(s, c): return 'Land' in card(c)['type'] and not card(c)['type'].startswith('Land Creature') or c == 'Dryad Arbor'
    def is_cre(s, c): return 'Creature' in card(c)['type']
    def text(s, c): return (card(c)['text'] or '')
    def on(s, n):
        for p in s.bf:
            if p.name == n: return True
        return False
    def count(s, pred): return sum(1 for p in s.bf if pred(p))

    def flash_eot(s):
        """30 Nov (card audit): a creature with flash is cast at the end of the last opponent's turn with the mana we left open (it was only
        ever cast in our main phase). One per turn cycle, if the deck module would cast it at all; it untaps and can attack on our turn."""
        for c in sorted(s.hand, key=lambda c: -card(c)['mv']):
            u = card(c)
            if 'Creature' not in u['type'] or not re.search(r'(^|\n)Flash', u['text'] or '') or int(u['mv']) > s.pool_left: continue
            if s.mod.priority(s, c) is None: continue
            s.hand.remove(c); s.pool_left -= int(u['mv']); s.mod.resolve(s, c); s.stats['flash_eot'] += 1; return
    def hold_land(s, c):
        """30 Nov (card audit): a channel land (Boseiju, Otawara) is played last, and from 5 lands on it is kept in hand as an instant answer."""
        return 'Channel —' in (card(c)['text'] or '') and s.n_lands() >= HOLD_CHANNEL
    def named(s):
        """Card names our Pithing Needle / Phyrexian Revoker / Sorcerous Spyglass named (30 Nov) - while they are on the battlefield."""
        return {str(t)[6:] for p in s.bf for t in p.tags if str(t).startswith('names:')}
    def has_yav(s):
        """Is Yavimaya, Cradle of Growth in this deck at all (speed-up: skip the battlefield scan when it cannot be there)."""
        y = getattr(s, '_yav', None)
        if y is None: y = s._yav = 'Yavimaya, Cradle of Growth' in (set(s.lib) | set(s.hand) | set(s.gy) | {p.name for p in s.bf})
        return y
    def land_colours(s, c):
        cols = s._land_colours(c)
        if s.has_yav() and c != 'Yavimaya, Cradle of Growth' and any(q.name == 'Yavimaya, Cradle of Growth' and not q.token for q in s.bf): cols = cols | {'G'}   # a Forest also taps for {G}
        return cols
    def _land_colours(s, c):
        k = _LC.get(c)
        if k is None:                                    # the card-text classification is static: computed once per card (29 Nov speed-up; same rules as before)
            u = card(c); prod = set(u.get('prod') or []); t = u['text'] or ''
            fm = re.search(r'\{T\}: Add \{C\}\.\n\{(\w)/(\w)\}, \{T\}: Add \{\1\}\{\1\}', t)
            if c == 'Cavern of Souls': k = ('cavern', None)
            elif c == 'Gemstone Caverns': k = ('gemstone', None)
            elif fm: k = ('filter', {fm.group(1), fm.group(2)})        # filter lands (Flooded Grove)
            elif re.search(r'(^|\n)\{T\}: Add \{C\}\.\n\{1\}, \{T\}: Add one mana of any color', t): k = ('fixed', {'C'})   # The Mycosynth Gardens: net {C}
            elif re.search(r"any color in your commander's color identity", t): k = ('tower', None)
            elif re.search(r'any color that a land an opponent controls could produce', t): k = ('orchard', None)
            elif 'any' in prod or not prod and re.search(r'search your library for a', t, re.I): k = ('anyci', None)
            else: k = ('fixed', {x for x in prod if x in WUBRG or x == 'C'} or {'C'})
            _LC[c] = k
        kind, d = k
        if kind == 'fixed': return set(d)
        if kind == 'cavern':                             # any colour only for a creature spell of the chosen type (the deck's main type, e.g. Human), else {C}
            pf = getattr(s, 'paying_for', None); ty = getattr(s.mod, 'CAVERN_TYPE', None)
            return (set(s.ci) | {'C'}) if pf and ty and 'Creature' in card(pf)['type'] and ty in card(pf)['type'] else {'C'}
        if kind == 'gemstone': return (set(s.ci) | {'C'}) if getattr(s, 'luck', False) else {'C'}   # any colour only with its luck counter
        if kind == 'filter':                             # {C} alone; with another untapped source of either colour the pair makes two coloured mana
            other = any(not q.tapped and 'land' in q.tags and q.name != c and (s.land_colours_plain(q.name) & d) for q in s.bf)
            return ({'C'} | d) if other else {'C'}
        if kind == 'tower': return set(s.ci) or {'C'}
        if kind == 'orchard': return set(s.ci) & OPP_COLOURS or {'C'}
        return set(s.ci) | {'C'}
    def mod_haste(s, p):
        """Haste for a land creature (a module may grant it; none does yet)."""
        return bool(getattr(s.mod, 'land_haste', lambda g, q: False)(s, p))
    def ltype(s, p):
        """A permanent's type line on the battlefield: with Yavimaya, Cradle of Growth out, every land is also a Forest."""
        t = card(p.name)['type'] if not p.token else ''
        if 'land' in p.tags and s.has_yav() and any(q.name == 'Yavimaya, Cradle of Growth' and not q.token for q in s.bf): t += ' Forest'
        return t
    def land_colours_plain(s, c):
        """A land's colours without the filter-land rule (to avoid two filter lands vouching for each other)."""
        if re.search(r'\{T\}: Add \{C\}\.\n\{(\w)/(\w)\}, \{T\}: Add', s.text(c)): return {'C'}
        return s.land_colours(c)
    def producer(s, c):
        """(colours, amount) if a nonland permanent taps for mana. Depends only on the card's Oracle text, so it is memoised."""
        k = (c, tuple(sorted(s.ci)))                     # keyed by commander identity too: Arcane Signet / Command Tower-style mana depends on it (28 Nov: a mixed run kept the first deck's colours)
        if k in _PROD: return _PROD[k]
        r = _PROD[k] = s._producer(c); return r
    def _producer(s, c):
        t = re.sub(r'\([^)]*\)', '', s.text(c))          # reminder text (a token's mana ability) is not this card's ability
        t = re.sub(r'"[^"]*"', '', t)                    # nor is an ability it grants to something else (Paradise Mantle)
        if 'Land' in card(c)['type']: return None
        cols, amt = set(), 0
        for m in re.finditer(r'((?:\{[0-9WUBRGCX]+\}, )*)\{T\}(?:, [^:]*)?: Add ([^.]*)', t):      # every mana ability; a Signet's {1} comes off what it makes
            if re.match(r' *Spend this mana only', t[m.end() + 1:]) or t[:m.start()].rstrip().endswith('Max speed —'): continue
            if re.search(r'\{T\}, (Remove [^:]*counter|Sacrifice this creature)[^:]*: Add', m.group(0), re.I): continue
            if re.match(r'[^.]*\. *Activate only if', t[m.end():]) and c != 'Mox Opal': continue      # conditional mana (Mox Jasper) is not steady mana   # stored mana (Jeweled Amulet) and sacrifice-me dorks (Goldhound) are not steady mana   # restricted or locked mana is not general mana
            add = m.group(2); paid = sum(int(x) if x.isdigit() else 1 for x in re.findall(r'\{([0-9WUBRGC]+)\}', m.group(1)))
            if 'that a land an opponent controls could produce' in add: cs = set(s.ci) & OPP_COLOURS or {'C'}
            elif 'any color' in add or 'any one color' in add: cs = set(s.ci)
            else: cs = set(re.findall(r'\{([WUBRGC])\}', add)) or {'C'}
            if 'for each' in add and 'counter' in add: continue      # empty at cost zero (Everflowing Chalice)
            a = max(1, len(re.findall(r'\{[WUBRGC]\}', add)))
            wm = re.match(r'(two|three|four|five) mana of any', add)          # Command Chair: 'Add three mana of any one color' (29 Nov: counted as one)
            if wm: a = {'two': 2, 'three': 3, 'four': 4, 'five': 5}[wm.group(1)]
            if re.search(r'Add \{[WUBRGC]\} or \{', add) or ' or ' in add: a = 1
            a -= paid
            if a <= 0: continue
            cols |= cs; amt = max(amt, a)
        if not amt: return None
        if cols - {'C'}: cols = cols if len(cols) > 1 else cols
        return cols, amt

    # ---------------- mana ----------------
    def sources(s):
        out = []
        for p in s.bf:
            if p.tapped: continue
            if 'land' in p.tags:
                if not p.token and 'Land' not in card(p.name)['type'] and s.is_cre(p.name):
                    if p.sick: continue                      # creature-land (Ashaya Forest) still summoning sick
                    pr = s.producer(p.name); out.append([p, {'G'} | (pr[0] if pr else set()), max(1, pr[1] if pr else 1)])
                else:
                    if not p.token and 'Creature' in card(p.name)['type'] and getattr(p, 'born', -1) == s.T and not s.mod_haste(p): continue   # Dryad Arbor: a land creature is summoning sick the turn it enters (28 Nov)
                    out.append([p, s.land_colours(p.name), 2 if p.name in ('Ancient Tomb', 'City of Traitors') else 1])
            elif 'treasure' in p.tags:
                if not s.no_art: out.append([p, set(s.ci), 1])
            elif 'src' in p.tags:                           # module-made mana sources (Vibranium tokens, land auras): colourless unless tagged 'any' or a colour
                if 'aura' in p.tags:                         # Utopia Sprawl: only while its Forest is still here, only the chosen colour
                    if getattr(s, 'sprawl_host', {}).get(p) not in s.bf: continue
                    out.append([p, {x for x in p.tags if x in WUBRG}, 1]); continue
                if not (s.no_art and 'artifact' in p.tags): out.append([p, set(s.ci) if 'any' in p.tags else {'C'}, 1])
            else:
                if s.no_art and not p.token and 'Artifact' in card(p.name)['type']: continue      # our own Stony Silence shuts our rocks off
                if p.name == 'Chrome Mox' and 'imprinted' not in p.tags and not getattr(s.mod, 'OWN_MOX', False): continue   # imprint nothing, no mana
                if p.name == 'Mox Opal' and sum(1 for q in s.bf if 'Artifact' in (card(q.name)['type'] if not q.token else '') or 'artifact' in q.tags) < 3: continue
                if p.name == 'Mox Amber':
                    cols = set().union(*[set(card(q.name)['ci']) for q in s.bf if not q.token and 'Legendary' in card(q.name)['type'] and ('Creature' in card(q.name)['type'] or 'Planeswalker' in card(q.name)['type'])] or [set()])
                    if cols: out.append([p, cols, 1])
                    continue
                if 'spent' in p.tags: continue                 # Mana Vault and the Monoliths do not untap by themselves: one burst
                if p.name == 'Springleaf Drum' and not any(q is not p and s.is_cre_perm(q) and not q.tapped for q in s.bf): continue   # needs a creature to tap
                pr = s.mod.mana_of(s, p) if hasattr(s.mod, 'mana_of') else (s.producer(p.name) if not p.token else None)   # a deck module may size dynamic mana (Command Chair X, Metalworker, copies)
                if pr and not ((p.sick or s.cre_locked()) and s.is_cre_perm(p)): out.append([p, pr[0], pr[1]])   # is a creature NOW (an animated rock entered this turn is sick too - 29 Nov audit)   # Drana and Linvala: no creature mana abilities
        if out and all(not p.token and 'land' not in p.tags and s.needs_mana(p.name) for p, _, _ in out): return []   # Signets: '{1}, {T}' needs mana from something else (28 Nov: made mana alone)
        return out
    def needs_mana(s, c):
        """A mana ability that itself costs mana and nothing else taps for free ({1}, {T}: Add {G}{U}) - it cannot start the chain."""
        t = s.text(c); return bool(re.search(r'\{\d\}, \{T\}: Add', t)) and not re.search(r'(^|\n)\{T\}: Add', t)
    def avail(s): return sum(a for _, _, a in s.sources())
    def pain(s, p, coloured):
        """Life a mana source costs when tapped: Ancient Tomb 2 always; pain lands / Talismans 1 only for coloured mana; Horizon lands 1 always."""
        if p.token: return 0
        t = s.text(p.name); m = re.search(r'\{T\}, Pay (\d+) life: Add', t)
        if m: return int(m.group(1))
        m = re.search(r'deals (\d+) damage to you', t)
        if not m: return 0
        if re.search(r'(^|\n)\{T\}: Add \{C\}\.', t): return int(m.group(1)) * s.dmg_x() if coloured else 0     # a separate painless {C} ability
        return int(m.group(1)) * s.dmg_x()                              # damage from a source we control: doubled by Angrath's Marauders (paying life is not)
    def dmg_x(s):
        """Angrath's Marauders: damage a source we control deals is doubled (two of them: x4)."""
        return 2 ** sum(1 for p in s.bf if p.name == "Angrath's Marauders" and not p.token)
    def pay(s, cost, extra_generic=0, dry=False):
        need = pips(cost); gen = need.pop('G#', 0) + extra_generic + need.pop('C', 0)
        src = sorted(s.sources(), key=lambda x: (len(x[1]), s.pain(x[0], True) > 0, 'treasure' in x[0].tags))
        used = []; coloured = set(); left = {id(x[0]): x[2] for x in src}
        for col, k in sorted(need.items(), key=lambda ck: sum(x[2] for x in src if ck[0] in x[1])):   # scarcest colour first (29 Nov audit: {G}{U} with Island-that-is-also-a-Forest + Field of the Dead failed)
            for _ in range(k):
                hit = next((x for x in used if col in x[1] and left[id(x[0])] > 0), None) or next((x for x in src if col in x[1] and x not in used), None)   # a multi-mana source pays several pips of its colour (Command Chair {U}{U}{U}; 29 Nov: one pip per source)
                if not hit: return False
                if hit not in used: used.append(hit)
                left[id(hit[0])] -= 1
                if col != 'C': coloured.add(id(hit[0]))
        rest = [x for x in src if x not in used]
        rest.sort(key=lambda x: ('treasure' in x[0].tags, s.pain(x[0], False) > 0, -x[2]))
        g = gen - sum(left[id(x[0])] for x in used)   # multi-mana producers used for a pip pay extra generic with the rest
        for x in rest:
            if g <= 0: break
            used.append(x); g -= x[2]
        if g > 0: return False
        if not dry:
            for p, _, _ in used:
                p.tapped = True; s.lose_life(s.pain(p, id(p) in coloured), 'mana')
                if not p.token and NOUNTAP.search(s.text(p.name)) and not s.is_land(p.name): p.tags.add('spent')   # Mana Vault, Monoliths: stay tapped (the optional {4} / {1} untap is never worth it alone)
                if 'treasure' in p.tags: s.sacrifice(p)
                elif not p.token and re.search(r'\{T\}, Sacrifice (this artifact|' + re.escape(p.name) + r')[^:]*: Add', s.text(p.name)): s.sacrifice(p)   # Lotus Petal is one mana, once
        return True
    def can_pay(s, cost, extra=0): return s.pay(cost, extra, dry=True)

    # ---------------- permanents ----------------
    def enter(s, c, token=False, sick=True, tags=(), p=None, t=None, ctr=0):
        u = card(c) if not token else None
        pw = p if p is not None else _int(u['p']) if u else 0
        tg = t if t is not None else _int(u['t']) if u else 0
        perm = Perm(c, sick=sick, token=token, p=pw, t=tg, tags=tags); perm.born = s.T; perm.ctr = ctr   # ctr: 'enters with N +1/+1 counters'
        if u and 'Land' in u['type'] and 'Creature' in u['type']: perm.sick = not s.mod_haste(perm)   # a land creature (Dryad Arbor) is summoning sick - lands are entered 'not sick' (29 Nov audit: Arbor attacked the turn it was played)
        if u and 'Haste' in (u.get('kw') or []): perm.sick = False
        s.bf.append(perm)
        if not token:
            if hasattr(s.mod, 'generic_etb'): s.mod.generic_etb(s, perm)
            s.control_shot(c)
            Lc = (u['text'] or '').lower()
            if re.search(r"activated abilities of artifacts can't be activated", Lc): s.no_art = True
            if re.search(r"can't cast more than one spell each turn|each player[^.]*can't cast additional", Lc): s.one_spell = True
            s.mod.on_enter(s, perm)
            if c in NAMERS and s.pod is not None:                             # 'As this enters, choose a card name'
                import threats; nm = threats.name_choice(s)
                if nm: perm.tags.add('names:' + nm); s.stats['named:' + nm] += 1
            if 'Creature' in u['type'] and str(u.get('t')) == '0' and perm.t + perm.ctr <= 0 and perm in s.bf and not any(str(x).startswith('as:') for x in perm.tags) \
               and 'construct' not in perm.tags:                                # state-based action: a 0-toughness creature dies at once (Hangarback / Ballista with X = 0; 29 Nov audit)
                s.stats['sba_zero_toughness'] += 1; s.leave(perm)
        else: s.mod.on_token(s, perm)
        return perm
    def leave(s, perm, to='gy'):
        if perm in s.bf: s.bf.remove(perm)
        if to == 'gy' and s.is_cre_perm(perm) and hasattr(s.mod, 'on_die'): s.mod.on_die(s, perm)     # dies triggers (Hangarback Walker, Dross Scorpion) - from any cause
        if getattr(perm, 'ctr', 0) > 0 and s.is_cre_perm(perm) and any(q.name == 'The Ozolith' and not q.token for q in s.bf):   # its counters go onto The Ozolith
            s.ozo = getattr(s, 'ozo', 0) + perm.ctr; s.stats['ozolith_kept'] += perm.ctr
        if perm.name == 'The Ozolith' and not perm.token: s.ozo = 0
        if to == 'gy' and not perm.token and re.search(r'would be put into a graveyard from anywhere, reveal [^.]* shuffle it into its owner.s library instead', s.text(perm.name)):
            s.lib.insert(int(s.rng.random() * (len(s.lib) + 1)), perm.name); s.stats['colossus_shuffled'] += 1; return   # Darksteel Colossus
        if to == 'gy' and s.is_cre_perm(perm): s.died_T = s.T          # morbid (Caravan Vigil)
        if perm.token: return
        for q in [q for q in list(s.bf) if getattr(q, 'held_by', None) is perm]:   # 29 Nov audit: control 'for as long as you control X' ends with X (Yuffie)
            s.bf.remove(q); o = s.pod.opp[q.owner] if (s.pod and getattr(s.pod, 'opp', None)) else None
            if o is not None and not o.dead: o.bf[q.name] += 1
            s.stats['steal_returned'] += 1
        if getattr(perm, 'owner', None) is not None:                    # an opponent's card under our control: it goes to ITS owner's graveyard, not ours
            if to == 'hand' and s.pod and getattr(s.pod, 'opp', None) and not s.pod.opp[perm.owner].dead: s.pod.opp[perm.owner].hand.append(perm.name)
            return
        if perm.name == s.cmd: s.cmd_zone = True; s.tax += 2; return
        if to == 'gy': s.gy.append(perm.name)
        if to == 'hand': s.hand.append(perm.name)                       # bounced to its owner's hand (karoo)
    def sacrifice(s, perm):
        s.leave(perm); s.mod.on_sac(s, perm)
    def tokx(s):
        """Token doublers we control: Anointed Procession, Doubling Season - 'twice that many' each, so they stack (both: four times)."""
        return 2 ** sum(1 for p in s.bf if not p.token and p.name in ('Anointed Procession', 'Doubling Season'))
    def ctrx(s):
        """Doubling Season: 'If an effect would put one or more counters on a permanent you control, it puts twice that many of those counters.'"""
        return 2 ** sum(1 for p in s.bf if not p.token and p.name == 'Doubling Season')
    def make(s, kind, n=1):
        n *= s.tokx()                                                   # twice that many tokens (per doubler)
        for _ in range(n):
            if kind in ('treasure', 'clue', 'food'):
                s.enter(kind.title(), token=True, sick=False, tags=('artifact', kind))
            else:
                p, t, tags = kind
                s.enter(tags[0] if tags else 'Token', token=True, p=p, t=t, tags=('creature',) + tuple(tags))

    # ---------------- lands ----------------
    # 29 Nov audit: tried paying shock life only when the extra mana is usable this turn - measured worse (Landfall -1.3 to -1.6 T8: it cannot
    # see cards drawn later in the turn, e.g. Aesi's landfall draws). Kept: pay from turn 2 with 11+ life.
    def enters_tapped(s, c, forced=None):
        """Whether land c enters tapped, paying a shock land's life when that is worth it (from turn 2 with 11+ life)."""
        t = s.text(c)
        m = re.search(r"As this land enters, you may pay (\d+) life\. If you don't, it enters tapped", t)
        if m:
            if s.T >= 2 and s.mylife > 10: s.lose_life(int(m.group(1)), 'shock'); return bool(forced)
            return True
        m = re.search(r'you may reveal an? (\w+) or (?:an? )?(\w+) card from your hand\. If you don\'t, this land enters tapped', t)   # snarls (28 Nov: entered untapped always)
        if m: return bool(forced) or not any(h != c and (m.group(1) in card(h)['type'] or m.group(2) in card(h)['type']) for h in s.hand)
        m = re.search(r'enters tapped unless you control an? (\w+) or an? (\w+)', t)
        if m: return bool(forced) or not any('land' in p.tags and not p.token and (m.group(1) in s.ltype(p) or m.group(2) in s.ltype(p)) for p in s.bf)
        m = re.search(r'enters tapped unless you control an? ([A-Z]\w+)\.', t)                      # Arena of Glory: unless you control a Mountain
        if m: return bool(forced) or not any('land' in p.tags and not p.token and m.group(1) in s.ltype(p) for p in s.bf)
        if re.search(r'enters tapped unless you control two or more other lands', t): return bool(forced) or s.n_lands() < 2      # Sundown Pass (slow lands)
        if re.search(r'enters tapped unless you control two or fewer other lands', t): return bool(forced) or s.n_lands() > 2     # Inspiring Vantage (fast lands)
        if re.search(r'enters tapped unless you have two or more opponents', t): return bool(forced)                          # Spectator Seating: always 3 opponents here
        if re.search(r'(^|\n)This land enters tapped\.', t) or re.search(r'enters tapped\.', t) and not re.search(r'unless|if ', t): return True
        return bool(forced)
    def land_etb(s, perm):
        t = s.text(perm.name)
        if re.search(r'When this land enters, surveil 1', t): s.surveil(1)
        if re.search(r'When this land enters, return a land you control to its owner\'s hand', t):      # karoo (28 Nov: was free): a tapped land back if we have one, else itself
            ls = [q for q in s.bf if 'land' in q.tags and not q.token]
            back = min(ls, key=lambda q: (q is perm, not q.tapped, len(s.land_colours(q.name)), 'Basic' not in card(q.name)['type']), default=None)
            if back: s.leave(back, 'hand'); s.stats['karoo_bounce'] += 1
    def surveil(s, n):
        for _ in range(n):
            if not s.lib: return
            top = s.lib[0]
            if s.is_land(top) and s.n_lands() + sum(1 for h in s.hand if s.is_land(h)) >= 6: s.lib.pop(0); s.gy.append(top); s.stats['surveil_bin'] += 1
            elif not s.is_land(top) and card(top)['mv'] > s.n_lands() + 3: s.lib.pop(0); s.gy.append(top); s.stats['surveil_bin'] += 1
    def play_land(s, c):
        s.hand.remove(c); t = s.text(c)
        for q in [q for q in s.bf if q.name == 'City of Traitors' and not q.token]: s.sacrifice(q); s.stats['traitors_sac'] += 1    # when you play another land, sacrifice it
        tapped = s.enters_tapped(c)
        perm = s.enter(c, sick=False, tags=('land',)); perm.tapped = tapped and not s.on('Amulet of Vigor')     # Amulet: a permanent entering tapped untaps
        s.land_etb(perm); s.landfall(perm)
        if re.search(r'(^|\n)(\{T\}, )?(Pay \d+ life, )?Sacrifice (this land|it|' + re.escape(c) + r'): Search your library for [^.]*onto the battlefield', t) or \
           re.search(r'(^|\n)\{T\}, (Pay \d+ life, )?Sacrifice [^:]*: Search your library for [^.]*onto the battlefield', t):   # a fetch: the ability starts at {T} and finds a land (29 Nov audit: Inventors' Fair's '{4}, {T}, Sacrifice' was cracked for free on play)
            s.fetch_crack(perm)
    def fetch_crack(s, perm):
        t = s.text(perm.name); s.sacrifice(perm)
        m = re.search(r'Pay (\d+) life, Sacrifice', t)
        if m: s.lose_life(int(m.group(1)), 'fetch')
        m = re.search(r'Search your library for an? ([A-Z]\w+)(?: or ([A-Z]\w+))? card', t)       # Windswept Heath: a Forest or Plains card (any land with that type)
        want = [x for x in (m.groups() if m else ()) if x and x != 'basic']
        ok = (lambda c: any(w in card(c)['type'] for w in want)) if want and want[0] in ('Plains', 'Island', 'Swamp', 'Mountain', 'Forest') else \
             (lambda c: 'Basic' in card(c)['type']) if re.search(r'basic land card', t) else (lambda c: True)
        pool = [c for c in s.lib if s.is_land(c) and ok(c) and not re.search('search your library', s.text(c), re.I)]
        have = set().union(*[s.land_colours(p.name) for p in s.bf if 'land' in p.tags and not p.token]) if s.bf else set()
        tgt = max(pool, key=lambda c: (len(s.land_colours(c) - have - {'C'}), not s.enters_tapped_peek(c), len(s.land_colours(c))), default=None)
        if tgt:
            tap = bool(re.search(r'put it onto the battlefield tapped', t))             # Evolving Wilds / Terramorphic Expanse (28 Nov: entered untapped)
            if tap and re.search(r'if you control four or more lands, untap that land', t) and s.n_lands() >= 3: tap = False   # Fabled Passage: four or more lands (counting the fetched one) -> untapped (3 Dec)
            s.lib.remove(tgt); tp = tap or s.enters_tapped(tgt); p = s.enter(tgt, sick=False, tags=('land',)); p.tapped = tp and not s.on('Amulet of Vigor'); s.land_etb(p); s.landfall(p)   # tapped decided before it enters (29 Nov)
    def enters_tapped_peek(s, c):
        t = s.text(c)
        return bool(re.search(r'enters tapped', t)) and not re.search(r'unless|you may pay', t)
    def put_lands(s, n, tapped=True, from_hand=False, types=None):
        """Put n lands onto the battlefield (tapped if the spell says so; a land's own enters-tapped rule still applies).
        types: the spell's restriction, e.g. ('Forest',) for Nature's Lore; default a basic land."""
        for _ in range(n):
            pool = s.hand if from_hand else s.lib
            if types: cand = [c for c in pool if s.is_land(c) and any(x in card(c)['type'] for x in types)]
            elif from_hand: cand = [c for c in pool if s.is_land(c)]
            else: cand = [c for c in pool if s.is_land(c) and 'Basic' in card(c)['type']] or [c for c in pool if s.is_land(c)]   # uncertified callers: old behaviour
            if not cand: return
            have = set().union(*[s.land_colours(p.name) for p in s.bf if 'land' in p.tags and not p.token]) if s.bf else set()
            tgt = max(cand, key=lambda c: (len(s.land_colours(c) - have - {'C'}), not s.enters_tapped_peek(c)))
            pool.remove(tgt); tp = tapped or s.enters_tapped(tgt); p = s.enter(tgt, sick=False, tags=('land',)); p.tapped = tp and not s.on('Amulet of Vigor'); s.land_etb(p); s.landfall(p)
    def landfall(s, perm):
        s.stats['landfall'] += 1; s.mod.on_land(s, perm)
    def n_lands(s): return s.count(lambda p: 'land' in p.tags)

    # ---------------- damage / win ----------------
    def alive(s): return [k for k in range(3) if s.life[k] > 0 and s.cdmg[k] < 21]
    def dead(s): return not s.alive()
    def lose_life(s, n, why='cost'):
        if n > 0: s.mylife -= n; s.stats['life_' + why] += n
    def gain_life(s, n):
        if n > 0: s.gained_T = s.T
        if n > 0: s.mylife += n; s.stats['life_gain'] += n
    def early(s): return POLICY and (s.T < FLOOR or (s.T == FLOOR and s.seat < 4))   # never true under the current rule (FLOOR 0). FLOOR=6 plays the old one: no elimination until every player has had turn FLOOR, on turn FLOOR only the last seat may kill
    def drain(s, n):
        """Each opponent loses n: a mandatory effect - never held back. Before the floor a lethal drain is a recorded policy violation."""
        for k in s.alive():
            s.life[k] -= n; s.lost_turn[k] += n
            if s.early() and s.life[k] <= 0: s.stats['early_elim'] += 1
    def damage(s, n, cmd=False):
        """Assign n damage to the opponent closest to death (commander damage counts toward 21).
        Before the floor the pilot legally holds back (fewer attackers / other targets): nobody is taken below 1 life or past 20 commander damage."""
        while n > 0 and s.alive():
            k = min(s.alive(), key=lambda k: min(s.life[k], 21 - s.cdmg[k] if cmd else 99))
            room = min(s.life[k], (21 - s.cdmg[k]) if cmd else s.life[k])
            if s.early():
                room -= getattr(s.mod, 'HOLD_LIFE', 1)           # leave each opponent this much life (a ping deck leaves room to keep casting)
                if room <= 0:
                    H = getattr(s.mod, 'HOLD_LIFE', 1); rest = [x for x in s.alive() if min(s.life[x], (21 - s.cdmg[x]) if cmd else s.life[x]) > H]
                    if not rest: s.stats['held_dmg'] += n; s.ready_T = min(s.ready_T, s.T); return
                    k = min(rest, key=lambda x: min(s.life[x], 21 - s.cdmg[x] if cmd else 99)); room = min(s.life[k], (21 - s.cdmg[k]) if cmd else s.life[k]) - H
            d = min(n, room); s.life[k] -= d; s.lost_turn[k] += d
            if cmd: s.cdmg[k] += d
            n -= d

    # ---------------- protection held up ----------------
    PROTECT = re.compile(r'Counter target|counter target spell|gain(s)? indestructible|protection from|phase out|hexproof|change the target|Return target spell to its owner', re.I)
    SINGLE = re.compile(r'(?<!any number of )target (creature|permanent|artifact)[^.]*you control', re.I)
    SWAP = re.compile(r'choose new targets|change the target', re.I)
    def n_artifacts(s): return sum(1 for q in s.bf if 'artifact' in q.tags or (not q.token and 'Artifact' in card(q.name)['type']))
    def scry(s, n):
        for i in range(min(n, len(s.lib))):
            top = s.lib[0]; nl = s.n_lands() + sum(1 for h in s.hand if s.is_land(h))
            if (s.is_land(top) and nl >= 6) or (not s.is_land(top) and card(top)['mv'] > nl + 3): s.lib.append(s.lib.pop(0)); s.stats['scry_bottom'] += 1
            else: break
    def try_protect(s, kind='any'):
        """kind: 'wipe' (mass removal), 'target' (one-target removal), 'stop' (lethal answered).
        Returns 'all' (fully stopped), 'one' (single-target protection used on a wipe: only the commander survives) or False."""
        if s.shield_T == s.T and kind in ('stop', 'target'): s.stats['rebound_saved'] += 1; return 'all'    # Invisible Force Field's rebound copy this turn
        if getattr(s, 'pod', None) and s.pod.v2 and s.pod.teferi() and kind in ('target', 'wipe'): s.stats['teferi_blocked'] += 1; return False   # Teferi, Time Raveler: sorcery speed only
        best = None
        for c in list(s.hand):
            t = s.text(c)
            if 'Instant' not in card(c)['type']: continue
            swap = bool(s.SWAP.search(t)) and 'target spell' in t
            tp = re.sub(r'you gain (hexproof|protection)[^.]*\.', '', t, flags=re.I)      # a player-only shield (Blossoming Calm) saves no permanent
            if not (s.PROTECT.search(tp) or swap): continue
            if HOSER.search(t): continue                    # a blue-only counter is not general protection
            if swap and kind == 'wipe': continue            # redirect spells do nothing to a wrath
            if kind == 'wipe' and not re.search(r'indestructible|phases? out|counter target|Return target spell', tp, re.I): continue   # hexproof / protection from a colour do not stop 'destroy all creatures'
            if kind == 'wipe' and re.search(r'counter target [^.]*that targets', t, re.I) and not re.search(r'indestructible|phase out', t, re.I): continue   # Dawn Charm-style counters miss a wrath
            free = 'without paying its mana cost' in re.sub(r'\([^)]*\)', '', t) and not s.cmd_zone   # not from reminder text (cascade)
            alt = None
            if not free and 'rather than pay' in t:                                     # pitch costs must actually be paid
                m = re.search(r'exile an? (white|blue|black|red|green) card from your hand', t, re.I)
                if m:
                    col = {'white': 'W', 'blue': 'U', 'black': 'B', 'red': 'R', 'green': 'G'}[m.group(1).lower()]
                    x = next((h for h in s.hand if h != c and not s.is_land(h) and col in card(h)['ci'] and h not in getattr(s.mod, 'KEY', [])), None)
                    if x: alt = ('exile', x)
                m = re.search(r'sacrifice an? (nontoken )?(white |blue |black |red |green )?creature', t, re.I)
                if m:
                    col = {'white': 'W', 'blue': 'U', 'black': 'B', 'red': 'R', 'green': 'G'}.get((m.group(2) or '').strip(), None)
                    x = next((p for p in s.bf if s.is_cre_perm(p) and p.name != s.cmd and (not m.group(1) or not p.token) and (not col or (not p.token and col in card(p.name)['ci']))), None)
                    if x: alt = ('sac', x)
                if re.search(r'pay \d+ life', t, re.I) and not alt: alt = ('life', None)
                free = alt is not None
            if not (free or s.pool_left >= card(c)['mv']): continue
            if not s.pact_ok(c): continue
            if SOFT.search(t) and kind != 'stop' and best is not None: continue           # prefer a hard answer over a tax counter
            single = (bool(s.SINGLE.search(t)) or bool(re.search(r'(^|\. )Target (artifact or creature|creature|permanent|artifact)\b', t))) and not re.search(r'counter target', t, re.I)
            mn = re.search(r'[Uu]p to (two|three|four|five) target permanents you control', t)
            res = 'one' if (single and kind == 'wipe') else 'all'
            if best is None or (res == 'all' and best[1] == 'one'): best = (c, res, free, alt); s.protect_n = WORD_N.get(mn.group(1), 1) if mn else 1
        if not best: return False
        c, res, free, alt = best
        if re.search(r'hexproof from blue and from black', s.text(c)) and not re.search(r'indestructible|counter target', s.text(c), re.I):
            if s.rng.random() >= UB_SHARE: return False                    # the removal came from a non-blue, non-black opponent: Veil does nothing (kept in hand)
            s.draw(1)                                                       # an opponent cast a blue or black spell this turn: draw
        s.hand.remove(c); s.gy.append(c)
        if soft_miss(s.text(c), s.rng):                                                    # Mana Tithe / Spell Pierce: the opponent usually just pays
            if not free: s.pool_left -= int(card(c)['mv'])
            s.stats['soft_miss'] += 1; return False
        t = s.text(c)
        m = re.search(r'You gain (\d+) life', t)
        if m: s.gain_life(int(m.group(1)))
        m = re.search(r'Scry (\d+)', t)
        if m: s.scry(int(m.group(1)))
        if re.search(r'(^|\n)Rebound', t) and c in s.gy: s.gy.remove(c); s.rebound_q.append(c)      # exiled; cast again free next upkeep
        if re.search(r'Return target spell to its owner', t):
            s.draw(1); s.stats['reprieve'] += 1
            if kind == 'wipe': s.wipe_T = s.T + 2
            elif kind == 'target': s.cmd_out_T = s.T + 2 if s.cmd_out_T == s.T + 1 else s.cmd_out_T
        if alt and alt[0] == 'exile' and alt[1] in s.hand: s.hand.remove(alt[1])
        if alt and alt[0] == 'sac' and alt[1] in s.bf: s.leave(alt[1])
        if not free: s.pool_left -= int(card(c)['mv'])
        s.charge_pact(c)
        s.stats['protected'] += 1
        return res

    # ---------------- turn ----------------
    def cast_cmd_cost(s): return s.tax
    def run(s):
        t = s._run()
        if t < 99 and s.stats.get('early_elim'): s.stats['policy_fail'] += 1; return 99   # an early elimination is a house-rule failure, never a win
        if t < 99 and s.ready_T > t: s.ready_T = t
        return t
    def untap_step(s):
        for p in s.bf: p.tapped = False; p.sick = False; p.tmp = 0     # 'spent' sources (Mana Vault) produce nothing even when untapped here
    def _run(s):
        while s.T < s.maxT:
            s.T += 1; s.lost_turn = [0, 0, 0]; s.drops_used = 0; s.casts = 0; s.bonus_drops = 0
            s.untap_step()
            for cost in s.pact_due:                         # Pact upkeep: pay it or lose the game
                if s.can_pay(cost): s.pay(cost); s.stats['pact_paid'] += 1
                else: s.stats['pact_lost'] += 1; return 99
            s.pact_due = []
            for c in s.rebound_q:                          # rebound: cast from exile without paying (Invisible Force Field: indestructible this turn)
                if re.search(r'gain indestructible until end of turn', s.text(c)): s.shield_T = s.T
                s.gy.append(c); s.stats['rebound_cast'] += 1
            s.rebound_q = []
            for p in s.bf:                                     # Mana Vault: at the beginning of our draw step, if it is tapped (it stays tapped once used), 1 damage to us
                if 'spent' in p.tags and not p.token and re.search(r'draw step, if this artifact is tapped, it deals 1 damage to you', s.text(p.name)): s.lose_life(1, 'vault'); s.stats['vault_ping'] += 1
            s.mod.upkeep(s)
            if s.dead(): return s.T
            if s.T > 1: s.draw(1)
            if hasattr(s.mod, 'draw_step_extra'): s.mod.draw_step_extra(s)
            if getattr(s, 'decked', False): s.stats['decked_loss'] += 1; return 99
            if s.pod and s.pod.v2: s.pod.our_main()
            s.mod.main(s)
            if getattr(s.mod, 'COMBOS', False): __import__('combo').go(s)
            if __import__('combo2').go(s): return s.T                    # Spellbook lines (29 Nov)
            if s.mylife <= 0: s.stats['self_dead'] += 1; return 99
            if getattr(s, 'decked', False): s.stats['decked_loss'] += 1; return 99   # drew from an empty library: we lose (29 Nov audit: the flag was set and ignored)
            if s.dead(): return s.T
            before = [l for l in s.life]
            s.mod.combat(s)
            if getattr(s, 'decked', False): s.stats['decked_loss'] += 1; return 99
            if s.dead():
                sp = s.stop_p * (2 / 3 if any(HOPE.search(s.text(p.name)) and getattr(p, 'hit_T', 0) == s.T for p in s.bf if not p.token) else 1)
                if not s.pod and s.rng.random() < sp and s.stop_used < s.prof.get('stops', 1) and not s.silence() and not s.try_protect('stop'):
                    s.stop_used += 1; s.life = before; s.stats['lethal_stopped'] += 1
                else: return s.T
            s.mod.main(s, second=True)
            if getattr(s.mod, 'COMBOS', False) and __import__('combo').go(s): return s.T
            if __import__('combo2').go(s): return s.T
            s.mod.end_step(s)
            s.bf = [p for p in s.bf if 'temp' not in p.tags]      # mana that lasts only this turn (Howlsquad's max speed)
            s.generic_end_step()
            if s.mylife <= 0: s.stats['self_dead'] += 1; return 99
            if s.dead(): return s.T
            s.cleanup()
            if AUDIT:                                          # impact report: first turn each card was played / used (battlefield or graveyard; lands excluded)
                for c in [p.name for p in s.bf if not p.token] + list(s.gy): s.playT.setdefault(c, s.T)
                s.trace_T.append((s.T, s.mylife, sum(1 for p in s.bf if p.name == s.cmd), len(s.hand)))
            s.pool_left = s.avail()
            s.opponents_turns()
            if FLASH_EOT and s.mylife > 0 and not s.dead(): s.flash_eot()
            if s.pod and s.pod.v2:
                if s.mylife <= 0: s.stats['killed_by_pod'] += 1; s.stats['died_T_%d' % s.T] += 1; return 99
                if s.dead(): s.stats['table_fell'] += 1; return s.T
        return 99
    def cleanup(s):
        """Cleanup step: discard down to the maximum hand size (7, minus 3 for each Inspired Idea-style card we cast; none with Reliquary Tower effects).
        The pilot pitches spare lands once 5 are in play, otherwise the most expensive spells; a deck module can choose instead (discard_pick)."""
        if HANDMAX == 0: return
        if any(not p.token and re.search(r'no maximum hand size', s.text(p.name), re.I) for p in s.bf): return
        mx = max(0, (10 if any(not p.token and re.search(r'Your maximum hand size is ten', s.text(p.name)) for p in s.bf) else 7) - 3 * max(0, sum(1 for c in s.gy if re.search(r'maximum hand size is reduced by three', s.text(c), re.I)) - getattr(s, 'cleaved', 0)))   # a cleaved Inspired Idea has no penalty
        while len(s.hand) > mx:
            pick = getattr(s.mod, 'discard_pick', None)
            c = pick(s) if pick else None
            if c is None:
                lands = [c for c in s.hand if 'Land' in card(c)['type']]
                inplay = sum(1 for p in s.bf if 'land' in p.tags and not p.token)
                c = lands[0] if lands and inplay >= 5 and len(lands) > 1 else max(s.hand, key=lambda c: (0 if 'Land' in card(c)['type'] else 1, card(c)['mv']))
            s.hand.remove(c); s.gy.append(c); s.stats['eot_discard'] += 1; s.stats['disc:' + c] += 1
    def generic_end_step(s):
        """Ocelot Pride: a 1/1 Cat if we gained life this turn (a lifelink creature connected); with ten permanents, copies of this turn's tokens too."""
        if any(not p.token and OCELOT.search(s.text(p.name)) for p in s.bf) and len(s.bf) >= 10: s.blessing = True     # ascend: the city's blessing stays once we control ten permanents
        for p in [p for p in s.bf if not p.token and OCELOT.search(s.text(p.name))]:
            if not any(getattr(q, 'hit_T', 0) == s.T and 'Lifelink' in (card(q.name).get('kw') or []) for q in s.bf if not q.token) and not getattr(s, 'gained_T', -1) == s.T: continue
            for _ in range(s.tokx()): s.enter('Cat', token=True, p=1, t=1, tags=('creature',)); s.stats['ocelot_cat'] += 1
            if getattr(s, 'blessing', False):                    # a copy of each token that entered this turn
                for q in [q for q in s.bf if q.token and getattr(q, 'born', -1) == s.T and 'creature' in q.tags]:
                    for _ in range(s.tokx()): s.enter(q.name, token=True, p=q.p, t=q.t, tags=tuple(q.tags)); s.stats['ocelot_copy'] += 1
    def opponents_turns(s):
        if s.pod:
            for p in s.bf:
                if not p.token and ARCHIVIST.search(s.text(p.name)) and s.rng.random() < 0.5: s.draw(1); s.stats['archivist'] += 1
            s.pod.their_turns(); s.interact(); return
        for p in s.bf:                                  # Archivist of Oghma: three opponents search (fetches, tutors, ramp) about one round in two
            if not p.token and ARCHIVIST.search(s.text(p.name)) and s.rng.random() < 0.5: s.draw(1); s.stats['archivist'] += 1
        if (s.T + 1 in (s.cmd_out_T, s.cmd_out_T2) or (REPEAT and s.rng.random() < REPEAT)) and not s.cmd_zone:   # REPEAT: stress test - the table answers the commander each round with this chance
            if any(p.name in ('Swiftfoot Boots', 'Lightning Greaves', 'Whispersilk Cloak') and getattr(s.mod, 'on_cmd', lambda g, q: True)(s, p) for p in s.bf) and s.rng.random() < .6:   # hexproof/shroud stops targeted removal, not edicts or bounce-all
                s.stats['shielded'] += 1
            elif getattr(s.mod, 'cmd_shield', None) and s.mod.cmd_shield(s):      # deck-specific shields (Mother of Runes, indestructible equipment)
                s.stats['shielded'] += 1
            elif not s.try_protect('target'):
                p = next(p for p in s.bf if p.name == s.cmd); s.leave(p); s.stats['cmd_removed'] += 1
        if s.T + 1 == s.wipe_T:
            spirit = next((p for p in s.bf if p.name in ('Selfless Spirit', 'Boromir, Warden of the Tower')), None)
            if spirit:                                    # sac it in response: everything else survives
                s.leave(spirit); s.stats['protected'] += 1
            else:
                r = s.try_protect('wipe')
                if r != 'all':
                    hook = getattr(s.mod, 'before_wipe', None)
                    if hook: hook(s)
                    keep = []
                    if r == 'one':                                   # single- or few-target protection: the creatures that matter most survive
                        wk = getattr(s.mod, 'wipe_keep', None)
                        keep = wk(s, s.protect_n) if wk else [s.mod.engine_target(s)]
                    for p in [p for p in s.bf if s.is_cre_perm(p) and 'indestructible' not in p.tags and p not in keep]: s.leave(p)
                    s.stats['wiped'] += 1
                    s.mod.after_wipe(s)
        if s.T + 1 == s.eng_T:
            tgt = s.mod.engine_target(s)
            if tgt and not s.try_protect('target'): s.leave(tgt); s.stats['engine_removed'] += 1
        if s.T + 1 == s.must_T: s.must_answer()
        s.interact()
    REMOVAL = re.compile(r'(destroy|exile) (up to (one|two|three) )?target (creature|artifact|artifacts|enchantment|permanent|nonland|planeswalker)|exile that creature|return target (creature|nonland permanent|permanent)[^.]*to its owner.s hand|counter target (spell|creature spell|noncreature spell|artifact)|deals? ([3-9]|x) damage to (any target|target creature)', re.I)
    def interact(s):
        """Spend leftover mana on an opponent's threat: each answer slows the fastest opponent by IVAL turns (capped)."""
        if getattr(s, 'pod', None) and s.pod.v2: return     # v2: answers hit real pieces on their boards (pod.window)
        if not IVAL or s.prof['wipe'] == 0 or s.T < 3: return
        for p in s.bf:                                   # control engines already on the battlefield work every turn
            if p.token: continue
            st, sg, tt, tg, ann = ctl(p.name)
            if tt: s.delay = min(CT, s.delay + IVAL * tt * LOCK)
            for k in range(3):
                if tg[k]: s.gd[k] = min(CG, s.gd[k] + IVAL * tg[k] * LOCK)
            if ann and not p.sick: s.delay = min(CT, s.delay + ANN * ann); s.stats['annihilate'] += 1   # each attack strips permanents from the defender
            if tt or any(tg): s.stats['lock_turns'] += 1
        if s.delay < CT and any(not p.token and ctl(p.name)[0] for p in s.bf):      # flicker a removal body at instant speed = another answer
            f = next((c for c in s.hand if 'Instant' in card(c)['type'] and FLICKER.search(s.text(c)) and s.pool_left >= card(c)['mv']), None)
            if f and s.rng.random() < IQ:
                s.hand.remove(f); s.gy.append(f); s.pool_left -= int(card(f)['mv']); s.delay = min(CT, s.delay + IVAL); s.stats['flicker_answers'] += 1
        if s.idelay >= ICAP or s.delay >= CT or s.rng.random() > IQ: return
        opts = s.answer_options()
        if not opts: return
        ctr, mv, c, free, pitch = min(opts)
        s.hand.remove(c); s.gy.append(c)
        if free and pitch and pitch in s.hand: s.hand.remove(pitch)
        if not free: s.pool_left -= int(mv)
        s.charge_pact(c)
        if soft_miss(s.text(c), s.rng): s.stats['soft_miss'] += 1; return
        s.answer_gift(c)
        s.idelay += IVAL; s.delay = min(CT, s.delay + IVAL); s.stats['answers'] += 1
    def answer_options(s):
        """Instant removal we can cast right now: (is counter, mana value, card, free, pitch card)."""
        opts = []
        for c in s.hand:
            u = card(c); t = s.text(c)
            if 'Instant' not in u['type'] or not s.REMOVAL.search(t): continue
            if HOSER.search(t): continue   # colour-hosers (Red Elemental Blast) are not general answers
            if re.search(r'target (creature|permanent)[^.]*you control', t) and not re.search(r'(destroy|exile) target', t, re.I): continue
            if re.search(r'Metalcraft — If you control three or more artifacts, exile', t) and s.n_artifacts() < 3: continue     # Dispatch without metalcraft only taps
            free = 'rather than pay' in t
            pitch = None
            if free:
                m = re.search(r'exile an? (white|blue|black|red|green) card from your hand', t, re.I)
                if m:
                    col = {'white': 'W', 'blue': 'U', 'black': 'B', 'red': 'R', 'green': 'G'}[m.group(1).lower()]
                    pitch = next((h for h in s.hand if h != c and not s.is_land(h) and col in card(h)['ci'] and h not in getattr(s.mod, 'KEY', [])), None)
                    free = pitch is not None
                elif not re.search(r'without paying', t): free = False
            if not (free or s.pool_left >= u['mv']): continue
            if not s.pact_ok(c): continue
            ctr = bool(re.search(r'counter target', t, re.I))
            if ctr and sum(1 for x in s.hand if 'Instant' in card(x)['type'] and s.PROTECT.search(s.text(x))) < 2: continue   # keep the last counter as protection
            opts.append((ctr, u['mv'], c, free, pitch))
        return opts
    def answer_gift(s, c):
        """What our answer hands its target's controller (abstract target: an opponent's threat of power 3)."""
        t = s.text(c)
        if re.search(r'controller gains life equal to its power', t) and s.alive(): s.life[s.rng.choice(s.alive())] += 3; s.stats['gift_life'] += 3
        if re.search(r'controller creates a 3/3', t): s.extra_blockers += 1; s.stats['gift_body'] += 1
    def control_shot(s, c):
        """One-off control when a card resolves or enters: removal on a body, sorcery removal, edicts, one-sided sweeps."""
        if getattr(s, 'pod', None) and s.pod.v2:              # v2: the card acts on the opponents' boards
            t = s.text(c)
            if re.search(r'(destroy|exile) all (creatures|nonland permanents)|all creatures get -', t, re.I): s.pod.our_wipe(c); return
            m = re.search(r'each opponent sacrifices (a|an|one|two|three|\d+) (creature|creatures|nonland permanent)', t, re.I)
            if m: s.pod.our_edict({'a': 1, 'an': 1, 'one': 1, 'two': 2, 'three': 3}.get(m.group(1).lower(), _int(m.group(1)))); return
            perm = 'Instant' not in card(c)['type'] and 'Sorcery' not in card(c)['type']
            if perm and not re.search(r'when[^.]*enters[^.]*(destroy|exile|return)[^.]*target', t, re.I): return     # only an ETB removal clause acts on entering
            if s.REMOVAL.search(t) and 'Instant' not in card(c)['type'] and not re.search(r'counter target', t, re.I): s.pod.answer(c); return
            return
        if not IVAL or not s.prof['wipe'] or s.T < 3: return
        st, sg = ctl(c)[:2]
        if st: s.delay = min(CT, s.delay + IVAL * st); s.stats['body_answers'] += 1
        if any(sg):
            f = 1.0
            if 'number of islands you control' in s.text(c).lower():      # Scourge of Fleets: only as good as our Island count
                f = min(1.0, sum(1 for p in s.bf if 'land' in p.tags and not p.token and 'Island' in card(p.name)['type']) / 5.0)
            for k in range(3): s.gd[k] = min(CG, s.gd[k] + IVAL * sg[k] * f)
            s.stats['table_answers'] += 1
    def reserve(s):
        """Mana the pilot keeps open under the HOLDMANA policy: the cheapest instant answer in hand (2 or less), turn 4 on, until the threat has shown."""
        if not HOLDMANA or s.T < 4 or s.T >= s.must_T or not s.prof.get('must'): return 0
        mv = [card(c)['mv'] for c in s.hand if 'Instant' in card(c)['type'] and s.REMOVAL.search(s.text(c)) and not HOSER.search(s.text(c)) and 'rather than pay' not in s.text(c)]
        return int(min(mv)) if mv and min(mv) <= 2 else 0
    def charge_pact(s, c):
        m = PACT.search(s.text(c))
        if m: s.pact_due.append(m.group(1))
    def pact_ok(s, c):
        """The pilot only casts a Pact when next turn's lands can pay its upkeep."""
        m = PACT.search(s.text(c))
        if not m: return True
        due = sum(int(x) if x.isdigit() else 1 for x in re.findall(r'\{(\w+)\}', m.group(1))) + sum(len(re.findall(r'\{(\w+)\}', d)) for d in s.pact_due)
        return sum(1 for p in s.bf if 'land' in p.tags) >= due
    def silence(s):
        """Silence-type spell on the kill turn: the table cannot respond."""
        if any(not p.token and re.search(r"opponents can't cast spells during your turn", s.text(p.name), re.I) and getattr(s.mod, 'attached', lambda g, q: True)(s, p) for p in s.bf): return True
        rc = next((p for p in s.bf if not p.token and re.search(r"Sacrifice this creature: Your opponents can't cast noncreature spells this turn", s.text(p.name), re.I)), None)
        if rc: s.leave(rc); s.stats['silenced'] += 1; return True      # Ranger-Captain of Eos
        c = next((c for c in s.hand if SILENCE.search(s.text(c)) and s.can_pay(card(c)['cost'])), None)
        if not c:                                         # one-player versions (Orim's Chant): right only when that player holds the answer
            c = next((c for c in s.hand if c in getattr(s.mod, 'HALF_SILENCE', ()) and s.can_pay(card(c)['cost'])), None)
            if c and s.rng.random() >= 0.5: s.pay(card(c)['cost']); s.hand.remove(c); s.gy.append(c); return False
        if not c: return False
        s.pay(card(c)['cost']); s.hand.remove(c); s.gy.append(c); s.stats['silenced'] += 1; return True
    def must_answer(s):
        """An opponent lands a threat that takes over the game unless it is answered now (a combo piece, a commander engine).
        Instant removal / a counter / a flash or evoke removal body answers it; repeatable control already on board answers it;
        a sorcery-speed answer in hand answers it a turn late; with nothing, the table speeds up by MUST turns."""
        s.stats['must_seen'] += 1; best = None
        for c in s.hand:
            u = card(c); t = s.text(c); ty = u['type']
            inst = 'Instant' in ty and s.REMOVAL.search(t) and not HOSER.search(t) and not (re.search(r'target (creature|permanent)[^.]*you control', t) and not re.search(r'(destroy|exile) target', t, re.I)) and not (re.search(r'Metalcraft — If you control three or more artifacts, exile', t) and s.n_artifacts() < 3)
            body = 'Instant' not in ty and ctl(c)[0] and ('Flash' in (u.get('kw') or []) or 'Evoke' in (u.get('kw') or []))
            if not (inst or body): continue
            free = 'rather than pay' in t or (body and 'Evoke' in (u.get('kw') or []) and '{' not in t.split('Evoke')[-1][:12])
            if free or s.pool_left >= u['mv']:
                if best is None or (free, -u['mv']) > (best[1], -best[2]): best = (c, free, u['mv'])
        if best:
            c, free, mv = best; s.hand.remove(c); s.gy.append(c)
            if not free: s.pool_left -= int(mv)
            s.answer_gift(c)
            s.stats['must_answered'] += 1; return
        if any(not p.token and (ctl(p.name)[2] or ctl(p.name)[4]) for p in s.bf): s.stats['must_answered'] += 1; return
        late = any(ctl(c)[0] or ('Instant' in card(c)['type'] and s.REMOVAL.search(s.text(c)) and not HOSER.search(s.text(c))) for c in s.hand)
        s.delay -= MUSTLATE if late else MUST; s.stats['must_late' if late else 'must_missed'] += 1
    def cre_locked(s):
        """She-Ra's Drana and Linvala is out (pod seat 0, SHERA=1): activated abilities of our creatures can't be activated."""
        po = getattr(s, 'pod', None)
        return bool(po and po.v2 and po.opp and not po.opp[0].dead and po.opp[0].on('Drana and Linvala'))
    def is_cre_perm(s, p): return 'creature' in p.tags or (not p.token and s.is_cre(p.name)) or 'animated' in p.tags
    def blockers(s):
        if not s.prof['block']: return 0
        return min(3, max(0, (s.T - 1) // 2)) + s.extra_blockers

def _int(x):
    try: return int(x)
    except Exception: return 0

def run(deck, cmd, mod, N=4000, seed=1, mode='gold', maxT=14, trace=False):
    rng = random.Random(seed); K = collections.Counter(); ST = collections.Counter(); pw = 0.0; G = []; A = []
    for _ in range(N):
        g = Game(deck, cmd, mod, random.Random(rng.random()), mode, maxT)
        t = g.run(); K[t] += 1; ST.update(g.stats)
        if AUDIT:                                           # where each card ended: library (never seen), hand (seen, never played), elsewhere (played or discarded)
            end = min(t, maxT)
            for c in set(deck):
                if c == cmd or c in g.lib: continue
                if c in g.hand and g.seenT.get(c, end) > end - 2: continue      # drawn on the last two turns: no real chance to play it yet
                ST[('held:' if c in g.hand else 'out:') + c] += 1
        dt = round(g.delay, 1); gd = tuple(round(x, 1) for x in g.gd)
        w = (1.0 if t < 99 else 0.0) if (g.pod and g.pod.v2) else (_pwin(max(t, FLOOR), dt, gd) if t < 99 else 0.0)   # v2: we won if we eliminated the table before they eliminated us
        pw += w; G.append((t, w, g.stats.get('mull', 0), g.stats.get('open_lands', 0), dt, gd))
        if AUDIT:
            for c in [p.name for p in g.bf if not p.token] + list(g.gy): g.playT.setdefault(c, min(t, maxT))
            A.append({'t': t, 'w': w, 'play': dict(g.playT), 'seen': dict(g.seenT), 'trace': list(g.trace_T), 'st': dict(g.stats), 'life': g.mylife})
    R = KDist({t: v / N for t, v in K.items()}); R.pw = round(100 * pw / N, 1); R.games = G; R.audit = A
    return R, {k: v / N for k, v in ST.items()}

# Drawbacks the sim does not charge: the card hands an opponent something, shrinks our hand, or taxes a later upkeep.
# A search never accepts such a card on its own (FLAGOK=1 overrides); adopt.py shows them for a person to read.
GIFT = re.compile(r"its controller (creates|may cast|may search|reveals|draws|gains|puts)|that player (creates|may cast|may search|draws|puts [^.]* onto the battlefield)"
                  r"|(each|target|an) opponent (draws|creates|may (draw|search|put|cast|return))|each player (draws|may draw|may put|creates|returns)"
                  r"|an opponent gains control|at the beginning of your next upkeep, pay|opponents? (may )?(scry|investigate)", re.I)
CHARGED = re.compile(r"(Its|That creature's|That permanent's) controller creates a \d+/\d+ [A-Za-z ]+ creature token")   # 30 Nov: pod.answer gives the opponent this token (GIFT_TOKEN)
def gift(n):
    """The drawback phrase in card n's text the sim does not charge, or None."""
    t = re.sub(r'\([^)]*\)', '', card(n)['text'] or ''); m = GIFT.search(t)
    if m and 'controller creates' in m.group(0) and CHARGED.search(t): return None
    return m.group(0) if m else None

NONGW_SHARE = float(os.environ.get('NONGWSHARE', str((1 + 1 + 2 / 3) / 3)))   # share of the pod's targeted removal that is blue, black or red (Krenko R, Sephiroth B, Y'shtola W/U/B)
BR_SHARE = float(os.environ.get('BRSHARE', str((1 + 1 + 1 / 3) / 3)))   # share of targeted removal that is black or red (Krenko R, Sephiroth B, Y'shtola W/U/B)
UB_SHARE = float(os.environ.get('UBSHARE', str(2 / 3)))   # share of opponents' removal that is blue or black (Sephiroth B, Y'shtola WUB, Krenko R)
POD = os.environ.get('POD', '1') == '1'   # 1: card-based pod interaction for decks with POD_READY (pod.py) | 0: old scheduled removal
REPEAT = float(os.environ.get('REPEAT', '0'))   # diagnostic: chance per opponent round that the commander is answered again (on top of the pod profile)
WORD_N = {'two': 2, 'three': 3, 'four': 4, 'five': 5}
OPP_COLOURS = set(os.environ.get('OPPCOL', 'RBWU'))   # colours the pod's lands make (Krenko R, Sephiroth B, Y'shtola W/U/B; assumed lists)
NOUNTAP = re.compile(r"(this artifact|this permanent|~|it) doesn't untap during your untap step", re.I)
class KDist(dict): pw = None; games = None
HANDMAX = int(os.environ.get('HANDMAX', '1'))    # 1 = discard to hand size at cleanup | 0 = old behaviour (no hand limit)
FLOOR = int(os.environ.get('FLOOR', '0'))   # house rule (owner, 29 Dec 2026): no turn limit - anyone may eliminate anyone on any turn. 6 = the rule of 26 Nov - 29 Dec: nobody is eliminated until every player has had turn 6
POLICY = os.environ.get('POLICY', '1') == '1'   # 1 = elimination policy enforced in play (nobody eliminated before FLOOR, opponents too) | 0 = legacy: early kill re-timed to FLOOR, no waiting turns
SEATRULE = os.environ.get('SEATRULE', 'all6')   # all6 = owner rule: kill on our turn FLOOR only from seat 4, else turn FLOOR+1 | old = any seat kills on turn FLOOR
SEATFIX = int(os.environ.get('SEATFIX', '0'))   # diagnostic: force our seat (1-4)
SEAT = os.environ.get('SEAT', 'avg')        # avg = random seat | first = we act before an opponent killing the same turn | last = after
def _tab():
    """Kill turns of the three modelled opponents (Krenko, Sephiroth, Y'shtola), one row per simulated table."""
    global _TAB
    if _TAB is None:
        import numpy as np
        sys.path.insert(0, os.path.join(HERE, 'oneoff_wakanda')); import opp_sim as O
        D = O.dists(8000, seed=7); _TAB = np.array(list(zip(*D.values())), dtype=float)
    return _TAB
_PW = {}
PODSRC = os.environ.get('PODSRC', 'forge')    # forge = measured elimination clock | model = old goldfish opponent sims (we never die early)
DSHIFT = float(os.environ.get('DSHIFT', '0'))  # stress test: shift the measured clock (a human pilot survives longer than the computer)
_DEATH = None
def _death():
    global _DEATH
    if _DEATH is None:
        import numpy as np, json
        _DEATH = np.array(sum(json.load(open(os.path.join(HERE, 'forge_death.json'))).values(), []), dtype=float)
    return _DEATH
def _pwin(t, dt=0.0, gd=(0.0, 0.0, 0.0), seat=None):
    """P(we kill on turn t before any opponent wins). gd slows each opponent by its own amount (lock pieces hit some decks harder);
    dt then slows only whoever is fastest (the second-fastest sets the pace after that; negative = an unanswered threat speeds them up).
    Fractional turns are spread linearly over the two neighbouring turns. Same-turn races go by seat."""
    import numpy as np
    seat = seat or SEAT; k = (t, dt, gd, seat)
    if k in _PW: return _PW[k]
    if PODSRC == 'forge':
        # measured clock: the first turn we no longer get, from 46 logged Forge games of Seb's decks vs the real Krenko / Sephiroth / Y'shtola lists.
        # We win only if our kill turn comes before it. Table-wide control delays it by its average effect; spot answers by half (three decks share the job).
        x = _death() + DSHIFT + sum(gd) / 3 + (dt * 0.5 if dt >= 0 else dt * 0.5)
        if POLICY: x = np.maximum(x, FLOOR + 1)          # the opponents follow the house rule too: we always get turn FLOOR
        lo = np.floor(x); f = x - lo; W = lambda turn: np.where(turn > t, 1.0, 0.0)
        _PW[k] = float(((1 - f) * W(lo) + f * W(lo + 1)).mean()); return _PW[k]
    X = np.sort(_tab() + np.array(gd), axis=1); x = np.minimum(X[:, 0] + dt, X[:, 1]) if dt >= 0 else X[:, 0] + dt
    lo = np.floor(x); f = x - lo; tw = {'first': 1.0, 'last': 0.0}.get(seat, 0.5)
    W = lambda turn: np.where(turn > t, 1.0, np.where(turn == t, tw, 0.0))
    _PW[k] = float(((1 - f) * W(lo) + f * W(lo + 1)).mean()); return _PW[k]

def cum(K, t): return round(100 * sum(v for k, v in K.items() if k <= t), 1)

_TAB = None
def podwin(K, shift=0, seat=None):
    """Chance we win before any opponent in the assumed pod (opp_sim models); same-turn races go by seat order."""
    if shift == 0 and seat is None and getattr(K, 'pw', None) is not None: return K.pw
    if getattr(K, 'games', None): return round(100 * sum(_pwin(max(g[0], FLOOR), g[4], tuple(x + shift for x in g[5]), seat) for g in K.games if g[0] < 99) / len(K.games), 1)
    return round(100 * sum(p * _pwin(max(t, FLOOR), 0.0, (shift,) * 3, seat) for t, p in K.items() if t < 99), 1)

def load(deckname):
    L = DL.load(deckname); cmd = next(n for q, n, c in L if c)
    deck = [n for q, n, c in L for _ in range(q)]
    return [card(n)['name'] for n in deck], card(cmd)['name']
