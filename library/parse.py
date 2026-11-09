"""L1 card-effect parser (skill §8). Reads data/universe.json (one record per oracle_id) and writes library/cardlib.json:
   oracle_id -> {name, ci, type, mv, prims: {primitive: params}, conf: 'auto'|'hand-verified'|'unmodelled', parser}
Hand-verified records in library/hand.json are never overwritten. Reminder text is stripped before parsing; static effects reject
tribe-only, conditional and until-end-of-turn matches. Each primitive maps to one engine handler (engine/HANDLERS.md)."""
import json, re, collections, os, sys
PARSER = '1.1'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = json.load(open(os.path.join(ROOT, 'data/universe.json')))
HAND = json.load(open(os.path.join(ROOT, 'library/hand.json'))) if os.path.exists(os.path.join(ROOT, 'library/hand.json')) else {}
KW = ('flying', 'double strike', 'trample', "can't be blocked", 'haste', 'indestructible', 'hexproof', 'first strike', 'menace', 'deathtouch', 'lifelink', 'vigilance')
NUM = {'a': 1, 'an': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'x': 3, 'that many': 2}
def n_(s): return int(s) if s.isdigit() else NUM.get(s, 1)
def sent(t, a, b):
    s = t.rfind('.', 0, a) + 1; e = t.find('.', b); return t[s:(e if e >= 0 else len(t))]
def mana_n(cost): return sum(int(x) for x in re.findall(r'\{(\d+)\}', cost)) + len(re.findall(r'\{[WUBRGCS](?:/[WUBRGP])?\}', cost)) + 3 * cost.count('{X}')
ANCHOR = r'(?:^|\n|\. |, |and )'
def parse(c):
    ty = c['type']; T = re.sub(r'\([^)]*\)', '', c['text'] or ''); t = T.lower(); P = {}
    cre, art, ench, landT = 'Creature' in ty, 'Artifact' in ty, 'Enchantment' in ty, ('Land' in ty and '//' not in ty.split('—')[0] or ty.startswith('Land'))
    spell = 'Instant' in ty or 'Sorcery' in ty; inst = 'Instant' in ty
    # ---- mana
    if landT:
        P['land'] = dict(prod=c['prod'], tapped=bool(re.search(r'enters( the battlefield)? tapped', t) and 'unless' not in t and 'you may pay' not in t))
    if cre and 'spend this mana only' not in t and re.search(r'(^|\n)\{t\}: add (\{[wubrgc]\}|one mana|two mana|\{[wubrg]\} or \{[wubrg]\}|mana of any|.*any color)', t): P['dork'] = dict(prod=c['prod'] or ['any'])
    if art and not cre and not landT and c['mv'] <= 4 and "doesn't untap" not in t:
        m = re.search(r'(^|\n)\{t\}: add ((\{[wubrgcs]\})+|one mana of any color)', t)
        if m and 'sacrifice' not in t.split('{t}: add')[0][-30:]: P['rock'] = dict(n=max(1, m.group(2).count('{')), prod=c['prod'])
    if spell and re.search(r'add (\{[wubrgc]\}){2,}|add (two|three) mana', t) and 'land' not in t: P['ritual'] = 1
    if re.search(r'search your library for (up to (one|two|three) )?(basic )?land cards?.{0,80}onto the battlefield|put (a|up to one|up to two) land cards? from your hand onto the battlefield|search your library for (a|up to two) (basic )?(forest|plains|island|swamp|mountain|land)[^.]{0,40}onto the battlefield', t):
        P['ramp'] = 2 if re.search(r'up to two|two basic', t) else 1
    if re.search(r'(artifact|equipment|historic|creature|instant and sorcery|noncreature|instant|sorcery|enchantment|aura) spells you cast cost \{?\d?\}? ?less|equip abilities you activate cost \{\d\} less|spells you cast cost \{1\} less', t): P['reducer'] = 1
    # ---- cards
    m = re.search(r'draw (a|two|three|four|x) cards?', t)
    if spell and m and 'each player' not in t and 'target player' not in t: P['draw_spell'] = n_(m.group(1))
    if not spell and re.search(r'(at the beginning of your (upkeep|end step|draw step)|whenever [^.]{0,60}(attacks|deals combat damage to a player|enters|dies|you cast)[^.]{0,30},)[^.]{0,40}draw (a|two) cards?', t): P['draw_engine'] = 1
    if not spell and re.search(r'(^|\n)[^\n:]*\{t\}[^\n:]*: draw a card', t) and not re.search(r'(^|\n)[^\n:]*sacrifice this[^\n:]*: draw', t): P['draw_engine'] = 1
    m = re.search(r'search your library for (a|an|up to one|up to two|any)[^.]{0,50}?(artifact|equipment|aura|creature|enchantment|instant|sorcery|planeswalker|legendary|land)? ?card', t)
    if m and not re.search(r'basic|land card', t[m.start():m.end() + 25]):
        dest = 'graveyard' if 'graveyard' in t[m.end():m.end() + 80] and 'into your hand' not in t[m.end():m.end() + 80] else 'battlefield' if 'onto the battlefield' in sent(t, m.start(), m.end()) else ('top' if 'on top' in t[m.end():m.end() + 120] else 'hand')
        P['tutor'] = dict(kind='named' if 'card named' in t[m.start():m.end() + 15] else (m.group(2) or 'any'), dest=dest)
    if re.search(r'return (target|up to (one|two) target|another target|a) [^.]{0,40}card[s]? from your graveyard to (your hand|the battlefield)', t): P['recursion'] = 1
    # ---- board
    if cre:
        try: pw = int(c['p'])
        except Exception: pw = 0
        P['body'] = dict(p=pw, kw=[k for k in KW if re.search(r'(^|\n|, )' + k + r'(,|\n|$)', t)])
    m = re.search(r'create (a|an|one|two|three|four|five|x|that many|\d+) [^.]{0,60}?(\d+)/(\d+) [^.]{0,40}creature tokens?', t)
    if m: P['token'] = dict(n=n_(m.group(1)), p=int(m.group(2)), repeat=not spell and bool(re.search(r'(whenever|at the beginning|\{t\}|: create)', t)))
    if re.search(r"create a token that's a copy|create a copy of|becomes a copy", t): P['copy'] = 1
    if re.search(r'twice that many|double the number of|instead create twice|that many plus one|puts? twice that many', t): P['doubler'] = 1
    m = re.search(ANCHOR + r'(creatures you control|other creatures you control|commander creatures you control|legendary creatures you control|attacking creatures you control) gets? \+(\d+)/\+(\d+)', t)
    if m and not re.search(r'until end of turn|as long as|if you|for each', sent(t, m.start(), m.end())) and not spell and 'Equipment' not in ty and 'Aura' not in ty: P['anthem'] = int(m.group(2))
    g = re.search(ANCHOR + r'(creatures you control|other creatures you control|commander creatures you control|legendary creatures you control|attacking creatures you control) (have|gain) ([a-z ,]+?)(\.| until| as long)', t)
    if g and not spell and g.group(4).strip() != 'until' and 'until end of turn' not in sent(t, g.start(), g.end()):
        kws = [k for k in KW[:9] if k in g.group(3)]
        if kws: P['grant'] = kws
    if re.search(r'put (a|two|three|x|\d) \+1/\+1 counters? on (target|each|another target|up to one target) creature', t) or re.search(r'enters with (a|two|three|x|\d+|an additional) \+1/\+1 counter', t): P['counters'] = 1
    # equipment / aura attach (v1 logic)
    if 'Equipment' in ty or ('Aura' in ty and 'enchant creature' in t):
        who = 'equipped creature' if 'Equipment' in ty else 'enchanted creature'
        a = dict(pow=0, scale=None, mult=0, kw=[], draw=0, auto='Aura' in ty or bool(re.search(r'when this (equipment|aura) enters, attach it', t)), equip=None)
        m = re.search(who + r' gets \+(\d+)/[+-]\d+(?! for each)', t); a['pow'] = int(m.group(1)) if m else 0
        m = re.search(who + r' gets \+(\d+)/\+\d+ for each (artifact|equipment|land|aura and equipment|creature|color)', t)
        if m: a['mult'] = int(m.group(1)); a['scale'] = m.group(2)
        a['kw'] = [k for k in KW if re.search(who + r'[^.]*(has|have|gains?)[^.]*' + re.escape(k), t)]
        if re.search(r'deals combat damage to a player,[^.]*draw a card', t): a['draw'] = 1
        m = re.findall(r'equip \{(\d+)\}', t); a['equip'] = int(m[-1]) if m else None
        if a['pow'] or a['mult'] or a['kw'] or a['draw']: P['attach'] = a
    # ---- combat
    if spell:
        m = re.search(r'target creature( you control)? gets \+(\d+|x)/\+(\d+|x)', t); kws = [k for k in KW if re.search(r'target creature[^.]*gains? [^.]*' + re.escape(k), t)]
        if m or kws: P['trick'] = dict(n=n_(m.group(2)) if m else 0, kw=kws)
    if 'additional combat phase' in t: P['extra_combat'] = 1
    # ---- interaction
    m = re.search(r'(destroy|exile) (target|each|all|up to one target|up to two target|any number of target) (attacking |tapped |nonland |noncreature )?(creature|artifact|enchantment|nonland permanent|permanent|artifact or enchantment|creature or planeswalker|planeswalker)s?', t)
    if m and 'you control' not in t[m.start():m.end() + 25] and not re.search(r'card (from|in) (a|your|an opponent.s) graveyard', t[m.start():m.end() + 30]) and not re.search(r'exile [^.]{0,40}you (control|own)[^.]*return', t):
        P['removal'] = dict(scope='wipe' if m.group(2) in ('each', 'all') else 'target', hits=m.group(4), speed='instant' if inst or 'flash' in t else 'sorcery')
    if re.search(r'(each|target) (player|opponent) sacrifices (a|an|two)', t): P.setdefault('removal', dict(scope='edict', hits='creature', speed='instant' if inst else 'sorcery'))
    m = re.search(r'deals (\d+|x) damage to (any target|target creature|each creature|target creature or planeswalker)', t)
    if m and 'removal' not in P: P['removal'] = dict(scope='wipe' if 'each creature' in m.group(2) else 'target', hits='creature', speed='instant' if inst else 'sorcery', dmg=n_(m.group(1)))
    if re.search(r'counter target (spell|noncreature spell|creature spell|instant|activated)', t): P['counterspell'] = 1
    if re.search(r"(players|each player|your opponents|opponents) can't (cast|untap|search|draw more|gain life|activate)|spells your opponents cast cost|each player can't", t): P['stax'] = 1
    # ---- protection
    if 'phase out' in t or 'phases out' in t:
        if re.search(r'(you control|you phase out|your )', t): P['phase'] = dict(mass=bool(re.search(r'(creatures|permanents) you control|you phase out', t)))
    if re.search(r'exile (up to (one|two) |another |any number of )?target (creature|creatures|nonland permanent|nonland permanents|artifact or creature|permanent)s?[^.]{0,30}you (control|own)[^.]*(, then return|\. return)', t): P['flicker'] = dict(inst=inst)
    if inst and re.search(r'(target creature you control|creatures you control|permanents you control|target permanent you control)[^.]{0,40}(gains? |have )?(hexproof|indestructible|protection from|shroud)', t): P['protect'] = dict(mass=bool(re.search(r'(creatures|permanents) you control', t)))
    if re.search(r'(^|\n)regenerate', t) or 'regenerate target' in t: P['regenerate'] = 1
    # ---- life, triggers
    m = re.search(r'(each opponent|target opponent|target player|each other player) loses (\d+|x|that much|one) life', t)
    if m: P['drain'] = dict(each='each' in m.group(1), n=n_(m.group(2)) if m.group(2) not in ('that much',) else 2)
    m = re.search(r'deals (\d+|x) damage to (each opponent|target player|any target|each player|target opponent)', t)
    if m and 'drain' not in P: P['burn'] = dict(each=m.group(2) in ('each opponent', 'each player'), n=n_(m.group(1)))
    if re.search(r'you gain (\d+|x|that much) life', t): P['lifegain'] = 1
    if re.search(r'whenever you gain life|for each 1 life you gained|life you gained this turn|if you have \d+ or more life', t): P['life_payoff'] = 1
    if re.search(r'(^|\n)[^\n:]*sacrifice (a|another|an?) (creature|artifact|permanent|token)[^\n:]*:', t): P['sac_outlet'] = 1
    if re.search(r'whenever (a|another|one or more) (nontoken )?(creature|creatures)( you control)? (dies|die|is put into a graveyard)', t): P['death_trigger'] = 1
    if re.search(r'whenever you cast (a|an|your first)? ?(instant|sorcery|noncreature|artifact|enchantment|creature|historic|multicolored|legendary)', t): P['cast_trigger'] = 1
    if re.search(r'whenever (a|another|one or more) (nontoken )?(creature|artifact|equipment|land|enchantment)s? (you control )?enters?', t): P['etb_trigger'] = 1
    if re.search(r'whenever (a creature you control|one or more creatures you control|you) attacks?', t): P['attack_trigger'] = 1
    # ---- flags
    if 'monarch' in t or 'the initiative' in t: P['flag_monarch'] = 1
    if 'you win the game' in t or 'loses the game' in t: P['alt_win'] = 1
    if 'channel' in t: P['mode_channel'] = 1
    if 'cycling' in t: P['mode_cycling'] = 1
    return P
LIB = {}; cls = collections.Counter()
for oid, c in U.items():
    if oid in HAND: LIB[oid] = HAND[oid]; continue
    P = parse(c)
    real = {k: v for k, v in P.items() if k not in ('body', 'land', 'mode_channel', 'mode_cycling')}
    if 'body' in P and P['body']['kw']: real.setdefault('evasive_body', 1)
    LIB[oid] = dict(name=c['name'], ci=c['ci'], type=c['type'], mv=c['mv'], prims=P, conf='auto' if real or 'land' in P and P['land']['prod'] else 'unmodelled', parser=PARSER)
    for k in P: cls[k] += 1
json.dump(LIB, open(os.path.join(ROOT, 'library/cardlib.json'), 'w'))
def has_text(c): return bool(re.sub(r'\([^)]*\)', '', c['text'] or '').strip())
txt = [o for o, c in U.items() if has_text(c)]
coded = [o for o in txt if LIB[o]['conf'] != 'unmodelled']
print(f'universe {len(U)} | with rules text {len(txt)} | effect-coded {len(coded)} = {100*len(coded)/len(txt):.1f}% (target 70%)')
print(dict(cls.most_common()))
if len(sys.argv) > 1:   # spot-check: python parse.py sample <class>
    import random; random.seed(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    xs = [o for o in LIB if sys.argv[2] in LIB[o]['prims']]
    for o in random.sample(xs, min(20, len(xs))): print('  ', U[o]['name'], '|', LIB[o]['prims'][sys.argv[2]], '|', re.sub(r'\s+', ' ', U[o]['text'])[:120])
