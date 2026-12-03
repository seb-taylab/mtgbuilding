"""Winota v10 certification ledger: one ruling per Oracle clause, where the engine executes it, and the fixtures that prove it.
Rulings written from each card's Oracle text; fixtures (cert_fixtures_winota.py) carry the expected outcomes. Run: python3 cert_ledger_winota.py
Status: HANDLED (code + passing fixtures) | INAPPLICABLE (written reason + reopen condition) | MODEL_LIMIT (executed or irrelevant to the
pod model; the model has nothing for it to act on). Adjudicator: Claude, same author as the engine - not an independent review."""
import json, os, sys
import core, cert
from core import card
DECK = '../decks/winota_v13'
INH = ['INH-landdrop', 'INH-sick', 'INH-pool-empties']
def H(where, fx, note=''): return {'status': 'HANDLED', 'where': where, 'fixtures': list(fx), 'note': note}
def IN(note): return {'status': 'INAPPLICABLE', 'note': note}
def ML(note, where='', fx=()): return {'status': 'MODEL_LIMIT', 'note': note, 'where': where, 'fixtures': list(fx)}
RANK = {'GAP': 0, 'MODEL_LIMIT': 1, 'INAPPLICABLE': 2, 'HANDLED': 3}
L = {}
def merge(parts):
    st = min((p['status'] for p in parts), key=lambda x: RANK[x])
    return {'status': st, 'where': '; '.join(p.get('where', '') for p in parts if p.get('where')), 'fixtures': sorted({f for p in parts for f in p.get('fixtures', [])}),
            'note': ' | '.join('%s: %s' % (p['status'], p.get('note') or p.get('where', '')) for p in parts), 'parts': parts}
def C(name, cls, roles, pilot, ufx, inter=(), inherent=None):
    want = cert.clauses(card(name)['text'])
    cls = [merge(c) if isinstance(c, list) else c for c in cls]
    if len(want) == 1 and len(cls) > 1: cls = [merge(cls)]
    assert len(want) == len(cls), (name, len(want), len(cls), want)
    e = {'oracle_hash': cert.ohash(name), 'clauses': [dict(text=t, **c) for t, c in zip(want, cls)],
         'usage': {'roles': roles, 'pilot': pilot, 'fixtures': list(ufx)}, 'interactions': [dict(x) for x in inter], 'adjudicator': 'Claude (same author as the engine - not independent)'}
    if inherent: e['inherent'] = inherent
    L[name] = e
def I(w, fx): return {'with': w, 'status': 'HANDLED', 'fixtures': list(fx)}
LR = ['mana', 'land drop']; PL = 'base.land_drops: untapped lands first after turn 2, basics last'
def UL(n): return ['WU-land-' + n]
def UC(n): return ['WU-cast-' + n]
FETCH = H('core.play_land -> fetch_crack: pay 1 life, a land card of either named type (nonbasics with the type included), untapped unless its own rule says otherwise', ['WN-L-fetch', 'WN-L-fetch-type'])
# ------------------------------------------------------------------ commander
C('Winota, Joiner of Forces', [H('sim_winota.one_combat: each declared non-Human attacker (tokens included) -> winota_trigger: top six, best Human (HIT_RANK) onto the battlefield tapped, attacking, indestructible; rest to the bottom in random order; put-in Humans never "attack"',
    ['WN-C-trigger', 'WN-C-no-human', 'WN-C-humans-dont-trigger', 'WN-C-celebrant-declared-only'])],
  ['commander', 'engine'], 'cast as soon as affordable; every non-Human attacks each combat', ['WN-C-trigger'],
  [I('Combat Celebrant / Raph & Leo / Voice / Myrel only when declared', ['WN-C-celebrant-declared-only', 'WN-C-voice-mobilize']), I('Kira +1/+1 on entering', ['WN-C-kira']), I('Khan ping on entering', ['WN-C-khan-v2'])])
# ------------------------------------------------------------------ lands
C('Plains', [], LR, PL, UL('Plains'), [], inherent={'note': 'basic Plains: {T}: Add {W}', 'fixtures': ['WN-L-gemstone-no-luck'] + INH})
C('Mountain', [], LR, PL, UL('Mountain'), [I('Arena of Glory / Clifftop condition', ['WN-L-arena', 'WN-L-clifftop'])], inherent={'note': 'basic Mountain: {T}: Add {R}', 'fixtures': ['WN-L-sokenzan'] + INH})
C('Plateau', [], LR, PL, UL('Plateau'), [I('fetch target (Mountain Plains types)', ['WN-L-fetch']), I('Arena of Glory Mountain', ['WN-L-arena'])], inherent={'note': 'Mountain Plains: {R} or {W}', 'fixtures': ['WN-L-plateau'] + INH})
C('Ancient Tomb', [H('core.sources {C}{C}; core.pain 2 every use', ['WN-L-tomb'])], LR, PL, UL('Ancient Tomb'))
C('Arena of Glory', [H('core.enters_tapped: unless we control a Mountain', ['WN-L-arena']), H('core.sources: {R}', ['WN-L-arena']),
   IN('exert for {R}{R} with haste: the pilot does not exert (legal choice; slightly conservative). Reopen if a key hasty creature is ever short of mana')], LR, PL, UL('Arena of Glory'))
C('Arid Mesa', [FETCH], LR + ['fixing'], PL + '; cracked at once', UL('Arid Mesa'))
C('Bloodstained Mire', [FETCH], LR + ['fixing'], PL + '; cracked at once', UL('Bloodstained Mire'))
C('Flooded Strand', [FETCH], LR + ['fixing'], PL + '; cracked at once', UL('Flooded Strand'))
C('Marsh Flats', [FETCH], LR + ['fixing'], PL + '; cracked at once', UL('Marsh Flats'))
C('Windswept Heath', [FETCH], LR + ['fixing'], PL + '; cracked at once', UL('Windswept Heath'))
C('Battlefield Forge', [H('core.sources {C}', ['WN-L-pain-forge']), H('core.pain: 1 only for coloured mana; painless sources preferred', ['WN-L-pain-forge'])], LR, PL, UL('Battlefield Forge'))
C('Cavern of Souls', [H('Human chosen (sim_winota.CAVERN_TYPE)', ['WN-L-cavern-human']), H('core.land_colours: {C}', ['WN-L-cavern-human']),
   [H('core.land_colours: any colour only while paying for a Human creature spell (base.main sets paying_for)', ['WN-L-cavern-human']), H("base.countered: a Human creature spell can't be countered while Cavern of Souls is on the battlefield", ['WN-X-cavern-uncounterable', 'WN-X-countered'])]],
  LR, PL, UL('Cavern of Souls'))
C('Chrome Mox', [H('core: imprint the least useful nonartifact nonland card on entering (shared engine)', ['K-chrome']), H('core.sources: that card\'s colours', ['K-chrome'])], ['mana'], 'cast for free with a spare coloured card', UC('Chrome Mox'))
C('City of Brass', [H('core.pain: 1 damage whenever tapped', ['WN-L-city-brass']), H('core.sources: any colour', ['WN-L-city-brass'])], LR, PL, UL('City of Brass'))
C('City of Traitors', [H('core.play_land: sacrificed when we play another land', ['WN-L-traitors']), H('core.sources {C}{C}', ['WN-L-traitors'])], LR, PL, UL('City of Traitors'))
C('Clifftop Retreat', [H('core.enters_tapped: unless a Mountain or a Plains', ['WN-L-clifftop']), H('core.sources: R or W', ['WN-L-clifftop'])], LR, PL, UL('Clifftop Retreat'))
C('Exotic Orchard', [H("core.land_colours: any colour a land an opponent controls could produce - the pod's lands make R, W, U and B, so R or W for us", ['WN-L-orchard'])], LR, PL, ['WN-L-orchard'])
C('Command Tower', [H('core.land_colours: commander identity R/W only', ['WN-L-tower'])], LR, PL, UL('Command Tower'))
C('Eiganjo, Seat of the Empire', [H('core.sources: {W}', ['WN-L-eiganjo']), IN('channel (4 damage to an attacking or blocking creature): the pilot keeps Eiganjo as a land (legal choice). Reopen if their blockers become the bottleneck')],
  LR, PL, UL('Eiganjo, Seat of the Empire'))
C('Gemstone Caverns', [H('core.Game.__init__: in the opening hand and not the starting player (seat 2-4): starts on the battlefield with a luck counter, a card from hand exiled', ['WN-L-gemstone-luck']),
   H('core.land_colours: {C}; any colour only with the luck counter', ['WN-L-gemstone-luck', 'WN-L-gemstone-no-luck'])], LR, PL, UL('Gemstone Caverns'))
C('Inspiring Vantage', [H('core.enters_tapped: tapped once we control three or more other lands', ['WN-L-vantage']), H('core.sources: R or W', ['WN-L-vantage'])], LR, PL, UL('Inspiring Vantage'))
C('Mana Confluence', [H('core.pain: pay 1 life every use; any colour', ['WN-L-confluence'])], LR, PL, UL('Mana Confluence'))
C('Needleverge Pathway // Pillarverge Pathway', [H('core.sources: {R} (red face)', ['WN-L-pathway']), IN('the // separator is not a rule'),
   H('core.sources: {W} (white face) - the engine offers R or W from one land; one mana either way (the face is fixed only when played - a small generosity)', ['WN-L-pathway'])], LR, PL, UL('Needleverge Pathway // Pillarverge Pathway'))
C('Sacred Foundry', [H('core.enters_tapped: pay 2 life from turn 2 with 11+ life, else tapped; Mountain Plains types', ['WN-L-foundry'])], LR, PL, UL('Sacred Foundry'),
  inherent={'note': 'Mountain Plains: {R} or {W}', 'fixtures': ['WN-L-foundry'] + INH})
C('Sokenzan, Crucible of Defiance', [H('core.sources: {R}', ['WN-L-sokenzan']), H('sim_winota.channel: {3}{R} less 1 per legendary creature, two hasty 1/1 Spirits (non-Humans: Winota triggers); used with Winota out and 4+ lands', ['WN-L-sokenzan'])],
  LR + ['Winota triggers'], 'held for channel once Winota is out and 4 lands are in play, else played as a land', UL('Sokenzan, Crucible of Defiance'))
C('Spectator Seating', [H('core.enters_tapped: untapped (always three opponents)', ['WN-L-seating']), H('core.sources: R or W', ['WN-L-seating'])], LR, PL, UL('Spectator Seating'))
C('Sunbaked Canyon', [H('core.pain: pay 1 life every use', ['WN-L-canyon']), IN('{1},T,sacrifice: draw - the pilot keeps the land (legal choice). Reopen if late card flow matters')], LR, PL, UL('Sunbaked Canyon'))
C('Sundown Pass', [H('core.enters_tapped: tapped unless two or more other lands', ['WN-L-sundown-tapped']), H('core.sources: R or W', ['WN-L-sundown-tapped'])], LR, PL, UL('Sundown Pass'))
C("Urza's Saga", [H('core.sources {C} (chapter I)', ['WN-L-saga']), H('sim_winota.saga: chapter II from its second turn - {2},T: a Construct (+1/+1 per artifact, itself included)', ['WN-L-saga']),
   H('sim_winota.saga: chapter III - an artifact with mana cost {0}/{1} onto the battlefield (Sol Ring / Vault early, else Signal Pest...), the Saga sacrificed', ['WN-L-saga'])],
  LR + ['Construct attackers', 'artifact tutor'], PL, UL("Urza's Saga"))
# ------------------------------------------------------------------ mana rocks
R = ['mana']
C('Sol Ring', [H('core.producer {C}{C}', ['WN-R-sol'])], R, 'cast at once', UC('Sol Ring'))
C('Mana Vault', [H('core.NOUNTAP: once used it stays tapped (spent)', ['WN-R-vault']), IN('pay {4} to untap: never worth it for this deck (legal choice)'),
   H('core._run: draw step - 1 damage while it is tapped', ['WN-R-vault-ping']), H('core.producer {C}{C}{C}', ['WN-R-vault'])], R, 'cast for a burst turn', UC('Mana Vault'))
C('Boros Signet', [H('core.producer: {1},T -> {R}{W} (net +1)', ['WN-R-signet'])], R, 'cast early', UC('Boros Signet'))
C('Talisman of Conviction', [H('core.producer {C}', ['WN-R-talisman']), H('core.pain: 1 for {R}/{W}', ['WN-R-talisman'])], R, 'cast early', UC('Talisman of Conviction'))
C('Lotus Petal', [H('core.pay: any colour, sacrificed when spent', ['WN-R-petal'])], R, 'cast for free', UC('Lotus Petal'))
C('Mox Opal', [H('core.sources: only with three or more artifacts', ['WN-R-opal'])], R, 'cast for free', UC('Mox Opal'))
C('Mox Amber', [H('core.sources: colours among our legendary creatures (Winota R/W); none without one', ['WN-R-amber'])], R, 'cast for free', UC('Mox Amber'))
C('Springleaf Drum', [H('core.sources: needs an untapped creature to tap; any colour', ['WN-R-drum'])], R, 'cast early', UC('Springleaf Drum'))
C('Ornithopter of Paradise', [H('base.kws flying (abstract blockers / real fliers)', ['WN-C-zero-power-attacks']), H('core.producer: any colour, summoning sick', ['WN-R-ornithopter-paradise'])], R + ['non-Human attacker'], 'cast early; attacks when Winota is out', UC('Ornithopter of Paradise'))
# ------------------------------------------------------------------ the Humans Winota finds
C("Angrath's Marauders", [H('sim_winota.one_combat: combat damage x2 (mult); core.dmg_x: every other source we control too - pain lands / Ancient Tomb / City of Brass to us, Khan and Kreat pings (paying life is not damage)', ['WN-C-blade-angrath', 'WR-marauders-noncombat', 'WR-marauders-paylife-not-doubled'])], ['finisher (Winota hit)'], 'top of HIT_RANK; cast with 7 mana', UC("Angrath's Marauders"))
C('Blade Historian', [H('sim_winota: attacking creatures deal double (double strike)', ['WN-C-blade-angrath'])], ['finisher (Winota hit)'], 'HIT_RANK 2', UC('Blade Historian'))
C('Combat Celebrant', [H('sim_winota.one_combat: only when declared, once a turn - untap all others and one more combat; exerted, it stays tapped through our next untap step (sim_winota.upkeep)', ['WN-C-celebrant-declared-only', 'WR-celebrant-exert-untap'])], ['extra combat'], 'attacks when it can exert', UC('Combat Celebrant'))
C('Raph & Leo, Sibling Rivals', [H('sim_winota.one_combat: declared in the first combat - untap one or two attackers (Winota first), one more combat', ['WN-C-raph-two'])], ['extra combat'], 'attacks each turn', UC('Raph & Leo, Sibling Rivals'))
C('Captain Jean-Luc Picard', [H('sim_winota.power: other creatures +1/+1', ['WN-C-picard']), H('sim_winota.resolve: casting a creature spell -> 1/1 Officer', ['WN-C-picard']),
   IN('tap seven Officers for a Spacecraft: the deck has no Spacecraft card')], ['anthem', 'token maker'], 'cast; usually found by Winota', UC('Captain Jean-Luc Picard'))
C('Khan, Despot by Design', [H('kws trample (real blocks: trample through chumps)', ['V2-trample-through-chump']), H('sim_winota.on_enter: 1 damage to each opponent; their 1/1 tokens die (v2 boards); Winota skips him before the floor if the ping would eliminate', ['WN-C-khan-v2', 'WN-C-khan-skip-early'])],
  ['token sweeper', 'damage'], 'HIT_RANK; held back before the floor (HOLD_LIFE 2 / ping_cost)', UC('Khan, Despot by Design'))
C('Myrel, Shield of Argive', [H('pod.our_lock: during our turn they cast no spells (counters and combat answers off); creature/artifact abilities on our turn are not used by the pod model', ['WN-H-myrel-lock']),
   H('sim_winota.one_combat: declared -> X 1/1 Soldier artifact tokens, X = Soldiers we control', ['WN-C-myrel'])], ['lock', 'token engine'], 'cast; attacks every turn', UC('Myrel, Shield of Argive'))
C('Thalia, Guardian of Thraben', [H('kws first strike (real blocks)', ['WN-C-humans-dont-trigger']), H('pod.tax / threats.develop: their noncreature spells cost {1} more (ours too: base cost)', ['WN-H-thalia-tax'])],
  ['tax'], 'cast early', UC('Thalia, Guardian of Thraben'))
C('Boromir, Warden of the Tower', [H('vigilance: no tap on attack in the model (it never needs to block)', ['WN-C-humans-dont-trigger']), H('pod.counters: a free spell (Fierce Guardianship...) is countered', ['WN-H-boromir-free']),
   [H('pod.respond: sacrificed - creatures gain indestructible (destroy wipes / removal)', ['WN-P-boromir-sac']), H('pod.respond: the Ring tempts us - Winota becomes Ring-bearer (legendary already; can\'t be blocked by greater power: their blockers are 1/1 tokens, so it rarely matters)', ['WN-X-ring'])]], ['protection', 'anti-free-spell'], 'cast; sacrificed against a destroy wipe', UC('Boromir, Warden of the Tower'))
C('Ranger-Captain of Eos', [H('base.generic_etb -> do_tutor: creature with mana value 1 or less to hand', ['WN-C-ranger-tutor']), H('sim_winota.one_combat: sacrificed on the turn-6+ swing when we are the threat -> pod.our_lock (no noncreature spells)', ['WN-C-ranger-sac'])],
  ['tutor', 'lethal-turn protection'], 'cast; sacrificed for the big swing', UC('Ranger-Captain of Eos'))
C('Voice of Victory', [H('sim_winota.one_combat: declared -> two 1/1 Warriors tapped and attacking, sacrificed at end of combat', ['WN-C-voice-mobilize']), H('pod.our_lock: they cast no spells during our turn', ['WN-H-myrel-lock'])],
  ['lock', 'attackers'], 'cast early', UC('Voice of Victory'))
C('Loyal Apprentice', [H('core.enter: haste', ['WN-C-haste']), H('sim_winota.one_combat: a hasty 1/1 flying Thopter each combat while Winota is on the battlefield', ['WN-C-loyal-apprentice'])], ['token maker'], 'cast early', UC('Loyal Apprentice'))
C('Yuffie, Materia Hunter', [IN('ninjutsu: the pilot casts Yuffie normally (legal choice)'), [H("sim_winota.on_enter: gain control of their best noncreature artifact (Coat of Arms, an Altar, a rock) - v2 boards", ['WN-C-yuffie-steal']), IN('attach an Equipment: the deck has no Equipment')]],
  ['theft'], 'cast', UC('Yuffie, Materia Hunter'))
C('Sunset Strikemaster', [H('core.producer {R}', ['WU-cast-Sunset Strikemaster']), IN('6 damage to a flier: the pilot keeps it as a mana dork (legal choice). Reopen if Faerie blockers stop Winota')], ['mana', 'Human'], 'cast early', UC('Sunset Strikemaster'))
C('Cathar Commando', [IN('flash: cast in our main phase (legal)'), H('pod.window: {1}, sacrifice - destroy their best artifact/enchantment at instant speed (Impact Tremors, Coat of Arms, Altars, Propaganda)', ['WN-H-cathar'])], ['answer'], 'cast; held as an answer on the battlefield', UC('Cathar Commando'))
# ------------------------------------------------------------------ non-Human attackers
C('Goblin Rabblemaster', [H('base.attackers: every able creature attacks each combat - other Goblins included', ['WN-C-rabblemaster']), H('sim_winota.one_combat: hasty 1/1 Goblin each combat', ['WN-C-rabblemaster']), H('sim_winota.power: +1/+0 per other attacking Goblin', ['WN-C-rabblemaster'])],
  ['token maker', 'Winota triggers'], 'cast early', UC('Goblin Rabblemaster'))
C('Legion Warboss', [H('sim_winota.one_combat: mentor - +1/+1 counter on an attacker with lesser power', ['WN-X-mentor']), H('sim_winota.one_combat: a hasty Goblin each combat that attacks', ['WN-C-rabblemaster'])], ['token maker'], 'cast early', UC('Legion Warboss'))
C('Howlsquad Heavy', [H('sim_winota.end_step: speed +1 once a turn when an opponent lost life during our turn (max 4)', ['WN-X-speed']), H('core.enter: Goblins with haste is printed on it - tokens enter unsick in sim_winota', ['WN-C-rabblemaster']), H('sim_winota.one_combat: a Goblin token each combat that attacks', ['WN-C-rabblemaster']), H('sim_winota.max_speed: at speed 4, {T}: {R} per Goblin (this turn only) when there is something to cast', ['WN-X-speed'])],
  ['token maker'], 'cast early', UC('Howlsquad Heavy'))
C('Legion Loyalist', [H('core.enter: haste', ['WN-C-haste']), H('sim_winota.v2_damage: battalion - first strike, trample, creature tokens can\'t block', ['WN-C-loyalist-battalion'])], ['evasion'], 'cast early; attacks with two others', UC('Legion Loyalist'))
C('Goblin Matron', [H('base.generic_etb -> do_tutor: a Goblin card to hand', ['WN-C-matron'])], ['tutor', 'non-Human'], 'cast', UC('Goblin Matron'))
C('Signal Pest', [H('sim_winota.power: battle cry only when it attacks', ['WN-C-pest-battlecry']), H('sim_winota.kws: blockable only by fliers / reach', ['WN-C-pest-battlecry'])], ['pump', 'non-Human'], 'cast early', UC('Signal Pest'))
C('Gingerbrute', [H('core.enter: haste', ['WN-C-haste']), H('sim_winota.one_combat: {1} paid as it attacks -> only haste creatures can block it this turn; unpaid, it is blockable', ['WN-C-zero-power-attacks', 'WR-gingerbrute-pays']), IN('{2},T,sacrifice: gain 3 life - not used')], ['non-Human attacker'], 'cast early', UC('Gingerbrute'))
C('Hope of Ghirapur', [H('kws flying', ['WN-H-hope']), H('sim_winota.v2_damage: after it connects on turn 5+, sacrificed - that player casts no noncreature spells until our next turn', ['WN-H-hope'])], ['lock', 'non-Human'], 'cast early', UC('Hope of Ghirapur'))
C('Ornithopter', [H('kws flying', ['WN-C-zero-power-attacks'])], ['non-Human attacker (0 power)'], 'cast for free', UC('Ornithopter'))
C('Memnite', [], ['non-Human attacker'], 'cast for free', UC('Memnite'), [], inherent={'note': 'vanilla 1/1 artifact creature', 'fixtures': ['WN-C-trigger'] + INH})
C('Phyrexian Walker', [], ['non-Human attacker (0 power)'], 'cast for free', UC('Phyrexian Walker'), [], inherent={'note': 'vanilla 0/3', 'fixtures': ['WN-C-zero-power-attacks'] + INH})
C('Crookshank Kobolds', [], ['non-Human attacker (0 power)'], 'cast for free', UC('Crookshank Kobolds'), [], inherent={'note': 'vanilla 0/1', 'fixtures': ['WN-C-zero-power-attacks'] + INH})
C('Kobolds of Kher Keep', [], ['non-Human attacker (0 power)'], 'cast for free', UC('Kobolds of Kher Keep'), [], inherent={'note': 'vanilla 0/1', 'fixtures': ['WN-C-zero-power-attacks'] + INH})
C('Rograkh, Son of Rohgahh', [H('sim_winota.kws: first strike, menace (two blockers), trample', ['WN-C-zero-power-attacks']), IN('partner: commander-only rule; Rograkh is in the 99')], ['non-Human attacker (0 power)'], 'cast for free', UC('Rograkh, Son of Rohgahh'))
C('Quicksilver, Brash Blur', [H('sim_winota.setup: begins on the battlefield from the opening hand', ['WN-C-haste']), H('core.enter: haste', ['WN-C-haste']), H('sim_winota.main: power-up {4}{R} once with nothing better to cast -> +1/+1 and double strike', ['WN-C-quicksilver-power'])],
  ['non-Human attacker'], 'starts on the battlefield when in the opening hand', UC('Quicksilver, Brash Blur'))
C('Ragavan, Nimble Pilferer', [[H('sim_winota.v2_damage: combat damage to a player -> a Treasure', ['WN-C-ragavan']), H('sim_winota.ragavan_exile: their top card exiled (denied); cast after combat if its colours are ours and affordable (a creature joins us, removal hits their best threat)', ['WN-X-ragavan-cast'])], H('sim_winota.dash: Dash {1}{R} when Winota is out - haste, attacks this turn (a Winota trigger), back to hand at end step; otherwise cast for {R} and stays', ['WN-C-ragavan-dash'])], ['non-Human attacker', 'mana'], 'cast turn one', UC('Ragavan, Nimble Pilferer'))
C('Fíli and Kíli, Joyous', [H('core.enter: haste', ['WN-C-haste']), IN('{T}: {R}{R} only for Dwarf / Equipment / Saga spells - the deck casts none (Urza\'s Saga is played as a land)')], ['non-Human attacker'], 'cast', UC('Fíli and Kíli, Joyous'))
C('Phelia, Exuberant Shepherd', [IN('flash: cast in our main phase'), [H('sim_winota.v2_damage: attacks -> one blocker of the defending opponent is exiled until end step', ['WN-C-phelia']), H('sim_winota.v2_damage / combat: no blocker to remove -> blink our best ETB creature (exiled, no dies trigger; Khan skipped if its ping would eliminate before the floor); it returns at end step (ETB again) and Phelia gets the +1/+1 counter', ['WN-X-phelia-own'])]], ['blocker removal'], 'cast', UC('Phelia, Exuberant Shepherd'))
C('Archon of Emeria', [H('kws flying', ['WN-H-archon-one-spell']), H('pod.can_cast / threats.develop: each opponent one spell a turn; core.one_spell binds us', ['WN-H-archon-one-spell', 'WN-H-archon-us']), H('threats.land_drop: a nonbasic land they play enters tapped - one less mana that turn', ['WN-X-archon-land'])],
  ['lock'], 'cast', UC('Archon of Emeria'))
C('Aven Mindcensor', [IN('flash: cast in our main phase'), H('kws flying', ['WN-H-mindcensor']), H('threats.develop: their removed pieces come back from searches less often (top four only)', ['WN-H-mindcensor'])], ['hate'], 'cast', UC('Aven Mindcensor'))
C('Linvala, Keeper of Silence', [H('kws flying', ['WN-H-linvala-krenko']), H("threats: their creatures' activated abilities can't be activated (Krenko, Kiki-Jiki, creature sac outlets)", ['WN-H-linvala-krenko', 'WN-H-linvala-outlets'])], ['hate'], 'cast', UC('Linvala, Keeper of Silence'))
C('Soulless Jailer', [H('threats.Sephiroth: no recursion from the graveyard (loops and recursive fodder off)', ['WN-H-jailer-loop']), H("threats.Krenko: no Faithless Looting flashback; pod: no Emet-Selch recast from Y'shtola's graveyard", ['WN-X-jailer-flashback', 'WN-X-emet'])], ['hate'], 'cast', UC('Soulless Jailer'))
C('Archivist of Oghma', [IN('flash: cast in our main phase'), H('core.opponents_turns: opponents search about one round in two -> draw (abstract rate)', ['WU-cast-Archivist of Oghma'], 'rate assumed, not counted from their boards')], ['card draw'], 'cast early', UC('Archivist of Oghma'))
C('Selfless Spirit', [H('kws flying', ['WN-P-selfless']), H('pod.respond: sacrificed - creatures gain indestructible against a destroy wipe / removal', ['WN-P-selfless'])], ['protection'], 'cast; sacrificed against a wipe', UC('Selfless Spirit'))
C('Mother of Runes', [H('sim_winota.cmd_shield: protects Winota from a targeted answer ~70%', ['WN-P-shield'])], ['protection'], 'cast early', UC('Mother of Runes'))
C('Giver of Runes', [H('sim_winota.cmd_shield: protects Winota ~70%', ['WN-P-shield'])], ['protection'], 'cast early', UC('Giver of Runes'))
C('Skrelv, Defector Mite', [H('sim_winota.v2_damage: toxic 1 - a poison counter when it connects', ['WN-X-toxic']), H("threats.Krenko: our blockers exclude a creature that can't block", ['WN-C-skrelv-no-block']), H('sim_winota.cmd_shield: hexproof from a colour for Winota ~70%', ['WN-P-shield'])], ['protection'], 'cast early', UC('Skrelv, Defector Mite'))
C("Alseid of Life's Bounty", [H('lifelink: sim_winota.v2_damage gains life when a lifelink creature connects', ['WN-C-ocelot-lifelink']), H('sim_winota.cmd_shield: sacrificed for protection once ~70%', ['WN-P-shield'])], ['protection'], 'cast early', UC("Alseid of Life's Bounty"))
C('Ocelot Pride', [H('kws first strike; lifelink gains life on connecting', ['WN-C-ocelot-lifelink']), H("core.generic_end_step: ascend - the city's blessing is kept once we control ten permanents", ['WN-X-ocelot-blessing']), H("core.generic_end_step: life gained this turn -> a 1/1 Cat; with the city's blessing a copy of each token that entered this turn", ['WN-C-ocelot-lifelink', 'WN-X-ocelot-blessing'])],
  ['token maker'], 'cast turn one', UC('Ocelot Pride'))
C('Kira Nerys, Firebrand', [H('kws trample', ['WN-C-kira']), H("sim_winota.one_combat: creatures entering while we attack enter tapped and attacking (Myrel's Soldiers; Winota's Humans already do)", ['WN-X-kira-soldiers']), H('sim_winota.on_enter / on_token: another creature entering gets +1/+1', ['WN-C-kira'])],
  ['pump'], 'cast', UC('Kira Nerys, Firebrand'))
C('White Orchid Phantom', [H('kws flying, first strike', ['WU-cast-White Orchid Phantom']), H('sim_winota.on_enter: their nonbasic destroyed, a basic searched that enters tapped - one less mana on their next turn', ['WN-X-orchid'])], ['attacker'], 'cast', UC('White Orchid Phantom'))
C('Pilgrim of the Ages', [H('base.do_tutor: a basic Plains card to hand (basic only)', ['WN-C-pilgrim']), IN('{6}: return from graveyard - not used')], ['land'], 'cast', UC('Pilgrim of the Ages'))
C('Solitude', [IN('flash: evoked at instant speed instead'), H('lifelink: when it connects', ['WN-C-ocelot-lifelink']), H('core.control_shot -> pod.answer / pod.window evoke: exile their best creature (they gain life = power, not tracked)', ['WN-H-solitude-evoke']),
   H('pod.window: evoke by exiling a white non-key card from hand', ['WN-H-solitude-evoke'])], ['answer'], 'evoked at their best creature threat', ['WN-H-solitude-evoke'])
# ------------------------------------------------------------------ spells
C('Deflecting Swat', [H('core.try_protect / pod.respond: free while we control our commander', ['P-flawless-free']), H('core.SWAP: redirect a targeted answer (never a wipe)', ['P-flawless-free'])], ['protection'], 'held for a targeted answer at Winota', ['P-flawless-free'])
C('Flare of Fortitude', [H('pod.respond: alternative cost - sacrifice a nontoken white creature (not the one saved)', ['WN-P-flare-sac']), H('pod.respond: hexproof + indestructible -> stops destroy wipes and targeted removal', ['WN-P-flare-sac'])], ['protection'], 'held for a wipe', ['WN-P-flare-sac'])
C('Flawless Maneuver', [H('free while we control our commander', ['WN-P-flawless']), H('indestructible: stops destroy, not -X/-X', ['WN-P-flawless', 'WN-P-flawless-minus'])], ['protection'], 'held for a wipe', ['WN-P-flawless'])
C("Loran's Escape", [[H('pod.respond: one target hexproof + indestructible - on a wipe only that one survives (wipe_keep: Winota)', ['WN-P-loran']), H('scry 1', ['P-loran-one'])]], ['protection'], 'held for removal on Winota', ['WN-P-loran'])
C("Tibalt's Trickery", [[H('pod.respond: counter target spell (a wipe or removal)', ['WN-P-trickery']), H('pod.respond: they mill 1-3, then cast the next nonland card of their library free', ['WN-X-trickery-freecast'])]], ['protection'], 'held for a wipe', ['WN-P-trickery'])
C('Surge of Salvation', [[H('pod.respond: hexproof for us and our permanents (targeted answers)', ['WN-P-shield']), H('pod.wipe: damage from red/black sources prevented - Blasphemous Act kills only their creatures', ['WN-H-surge-blasphemous'])]], ['protection'], 'held for a red/black wipe', ['WN-H-surge-blasphemous'])
C("Scout's Warning", [IN('the next creature card as though it had flash: our creatures are cast in our own main phase'), H('base.resolve: draw a card', ['WN-S-scout'])], ['cantrip'], 'cast as a cantrip', ['WN-S-scout'])
C('Test of Conviction', [IN('choose one: the pilot picks'), H('sim_winota.resolve: four or more creatures -> a +1/+1 counter on each', ['WN-S-test-counters']), H('sim_winota.resolve: otherwise draw two (an opponent draws one)', ['WN-S-test-draw'])], ['pump', 'card draw'], 'cast with four creatures, else for cards', UC('Test of Conviction'))

# ------------------------------------------------------------------ search candidates (not in the list; certified so searches may score them)
C('Swords to Plowshares', [H('pod.window / pod.answer: exile their best creature threat at instant speed; its controller gains life equal to its power', ['WK-swords'])], ['answer'], 'held as an instant answer', ['WK-swords'])
C('Path to Exile', [H('pod.answer: exile their best creature threat; they search a basic land tapped (+1 land, not usable that turn)', ['WK-path'])], ['answer'], 'held as an instant answer', ['WK-path'])
C('Skyclave Apparition', [H('core.control_shot -> pod.answer: their best nonland, nontoken permanent with mana value 4 or less (exile: Purphoros too)', ['WK-skyclave', 'WK-skyclave-mv']),
   H('pod.wipe: when it dies the owner of the exiled card gets an Illusion token', ['WK-skyclave-leaves'])], ['answer'], 'cast when a target is worth it', ['WK-skyclave'])
C('Grand Abolisher', [H('pod.our_lock: during our turn they cast no spells (counters and combat answers off)', ['WK-abolisher'])], ['lock'], 'cast early', ['WK-abolisher'])
C('Deafening Silence', [H('pod.can_cast / threats.develop: one noncreature spell each turn for them; base.main: us too', ['WK-deafening', 'WK-deafening-us'])], ['lock'], 'cast early', ['WK-deafening-us'])
C('Drannith Magistrate', [H('threats.develop: they cannot cast their commander from the command zone; pod: no Emet-Selch graveyard recast', ['WK-drannith'])], ['lock'], 'cast early', ['WK-drannith'])
C('Eidolon of Rhetoric', [H('pod.archon: each player one spell a turn (core.one_spell binds us)', ['WK-eidolon'])], ['lock'], 'cast early', ['WK-eidolon'])
C('Ethersworn Canonist', [H('pod.noncre_cap / threats.develop: one nonartifact spell a turn for them; base.main: us too (our artifact creatures still flow)', ['WK-canonist'])], ['lock'], 'cast early', ['WK-canonist'])
C('Esper Sentinel', [H('pod.sentinel: their first noncreature spell each turn - we draw unless they pay {1} (about half the time)', ['WK-sentinel'])], ['card draw'], 'cast turn one', ['WK-sentinel'])
C('Thalia, Heretic Cathar', [H('first strike', ['WK-thalia-hc']), H('threats: their creatures enter tapped (no hasty attacks, no blocks on our turn); their nonbasic lands enter tapped', ['WK-thalia-hc'])], ['lock'], 'cast early', ['WK-thalia-hc'])
C('Silence', [H('sim_winota.one_combat: cast on the turn-6+ swing when we are the threat -> pod.our_lock this turn', ['WK-silence'])], ['lethal-turn protection'], 'held for the swing that matters', ['WK-silence'])
C('Professional Face-Breaker', [H('menace (two blockers needed)', ['WK-facebreaker']), H('sim_winota.v2_damage: combat damage to a player -> a Treasure', ['WK-facebreaker']), H('sim_winota.facebreaker: second main - sacrifice a Treasure, play our top card if possible', ['WK-facebreaker'])],
  ['mana', 'card advantage'], 'cast; found by Winota', ['WK-facebreaker'])
C('Lena, Selfless Champion', [H('sim_winota.on_enter: a 1/1 Soldier for each nontoken creature', ['WK-lena']), H('pod.respond: sacrificed against a destroy wipe - creatures with power less than 3 survive (Winota does not)', ['WK-lena'])], ['tokens', 'protection'], 'found by Winota', ['WK-lena'])
C('Goldnight Commander', [H('sim_winota.goldnight: another creature enters -> our creatures +1/+1 until end of turn (tokens and Winota hits too)', ['WK-goldnight'])], ['pump'], 'top of HIT_RANK after the doublers', ['WK-goldnight'])
C('Imperial Recruiter', [H('base.do_tutor: a creature with power 2 or less to hand', ['WK-imperial'])], ['tutor'], 'cast', ['WK-imperial'])
C('Recruiter of the Guard', [H('base.do_tutor: a creature with toughness 2 or less to hand', ['WK-recruiter-guard'])], ['tutor'], 'cast', ['WK-recruiter-guard'])
C("Greymond, Avacyn's Stalwart", [IN('the two abilities are chosen as it enters: first strike and lifelink'), H('sim_winota.v2_damage: Humans have lifelink (first strike only matters in blocks the model abstracts)', ['WK-greymond']),
   H('sim_winota.power: four or more Humans -> Humans +2/+2', ['WK-greymond'])], ['anthem'], 'found by Winota', ['WK-greymond'])
C('Geist-Honored Monk', [H('vigilance: it never needs to block', ['WK-monk']), H('sim_winota.power: power = creatures we control', ['WK-monk']), H('sim_winota.on_enter: two 1/1 flying Spirits (non-Human attackers)', ['WK-monk'])], ['tokens'], 'found by Winota', ['WK-monk'])
C('Phoenix Chick', [H('flying, haste', ['WK-phoenix']), H("threats: can't block - excluded from our blockers", ['WK-phoenix-no-block']), H('sim_winota.one_combat: attacking with three or more, pay {R}{R}: back tapped and attacking with a +1/+1 counter', ['WK-phoenix'])],
  ['recursive attacker'], 'cast early; returns when we go wide', ['WK-phoenix'])
C('Spirit of the Labyrinth', [H('core.draw / threats.draw: each player draws at most one card a turn', ['WK-labyrinth', 'WK-labyrinth-them'])], ['lock'], 'cast early', ['WK-labyrinth'])
C('Captain of the Watch', [H('vigilance', ['WK-captain']), H('sim_winota.power: other Soldiers +1/+1', ['WK-captain']), H('sim_winota.on_enter: three 1/1 Soldiers', ['WK-captain'])], ['tokens', 'anthem'], 'found by Winota', ['WK-captain'])

# ------------------------------------------------------------------ round 2 candidates (owner 26 Nov 20:18)
C('Aurelia, the Warleader', [H('flying (kws); vigilance - attacks without tapping (one_combat); haste (card keyword: never sick)', ['WR-aurelia', 'WR-vigilance']),
   H('sim_winota.one_combat: first attack this turn - untap all our creatures, one more combat (combat chains extra combats)', ['WR-aurelia', 'WR-combats-chain'])], ['extra combat', 'non-Human attacker'], 'cast at 6 mana', ['WR-aurelia'])
C('Karlach, Fury of Avernus', [H('sim_winota.one_combat: we attack in the first combat - attackers untap, first strike until end of turn (fs_t, kws), one more combat', ['WR-karlach']),
   IN('Choose a Background: a commander-zone rule - Karlach is not our commander')], ['extra combat', 'non-Human'], 'cast at 5 mana', ['WR-karlach'])
C('Port Razer', [H('sim_winota.v2_damage/one_combat: combat damage to a player - untap each creature, one more combat', ['WR-razer', 'WR-combats-chain']),
   H('v2_damage: never sent at a player it attacked this turn; stays home once it has attacked all of them (base.attackers no longer reads this as "can\'t attack")', ['WR-razer'])], ['extra combat', 'non-Human'], 'cast at 5 mana', ['WR-razer'])
C('General Kreat, the Boltbringer', [H('sim_winota.one_combat: one or more Goblins attack - a 1/1 Goblin tapped and attacking (no Winota trigger)', ['WR-kreat-goblin']),
   H('sim_winota.kreat: another creature or creature token enters - 1 damage to each opponent (mandatory; Winota skips a Human whose ping would eliminate before the floor)', ['WR-kreat-ping'])], ['damage', 'Goblin'], 'cast early', ['WR-kreat-ping'])
C('Odric, Lunarch Marshal', [[H('sim_winota.odric: beginning of each combat - flying, first strike, double strike, indestructible, lifelink, menace, trample, haste, vigilance shared to all our creatures until end of turn', ['WR-odric', 'WR-odric-indestructible', 'WR-vigilance']),
   IN('deathtouch, hexproof, reach, skulk: no creature in the Winota list has them - reopen if one is added')]], ['keyword sharing (evasion, indestructible)'], 'cast early', ['WR-odric'])
C('Théoden, King of Rohan', [H('sim_winota.on_enter: Théoden or another Human enters - our biggest creature gains double strike until end of turn (v2_damage doubles it)', ['WR-theoden', 'WR-theoden-damage'])], ['damage (double strike)'], 'cast early; each Winota Human grants double strike', ['WR-theoden'])
C('Reinforcements', [H('sim_winota.reinforce: before combat with Winota out - up to three Human creature cards from the graveyard on top (best on top); held otherwise', ['WR-reinforce'])], ['library refill (Humans for Winota)'], 'held; cast before combat', ['WR-reinforce'])
C('Elixir of Immortality', [H('sim_winota.elixir: end step, four+ Humans in the graveyard (or library < 16) - gain 5; it and the graveyard shuffle into the library', ['WR-elixir', 'WR-elixir-waits'])], ['library refill', 'life'], 'cast early; used once', ['WR-elixir'])
C('Perpetual Timepiece', [IN('{T}: mill two - the pilot never mills (it could bin Humans Winota wants); a legal choice'),
   H('sim_winota.timepiece: {2}, exile it - the Human creature cards in the graveyard shuffle into the library (three or more)', ['WR-timepiece'])], ['library refill'], 'cast early; used once', ['WR-timepiece'])
C('Smothering Tithe', [H('sim_winota.opp_turn (pod hook): each opponent draws each turn - pays {2} about half the time when its mana allows, else we create a Treasure', ['WR-tithe'])], ['ramp (Treasures)'], 'cast early', ['WR-tithe'])

# ------------------------------------------------------------------ synergy-map leads (owner 26 Nov 22:18)
C('Bomat Courier', [H('core.enter: Haste keyword - attacks the turn it arrives (a Winota trigger)', ['WS-bomat']), H('sim_winota.one_combat: attacks - our top card exiled face down', ['WS-bomat']),
   H('sim_winota.bomat: second main, two+ exiled and a hand of one card or less - {R}, discard, sacrifice: the exiled cards to hand', ['WS-bomat'])], ['non-Human attacker (haste)', 'card advantage'], 'cast early', ['WS-bomat'])
C('Great Train Heist', [H('spree: modes chosen as it is cast (below)', ['WS-heist']), H('sim_winota.one_combat: held; after a combat - {3}{R}{R} total: untap all our creatures, one more combat', ['WS-heist']),
   H('+{2} if spare mana: our creatures +1/+0 and first strike until end of turn', ['WS-heist']), IN('Treasure mode: the pilot never adds it (mana is spent on the combat modes) - a legal choice; reopen if mana is spare')],
  ['extra combat'], 'held for after the first combat', ['WS-heist'])
C('Krenko, Tin Street Kingpin', [H('sim_winota.one_combat: attacks - +1/+1 counter, then Goblins equal to its power (not attacking; next turn\'s non-Human attackers)', ['WS-tsk'])], ['non-Human attacker', 'tokens'], 'cast early', ['WS-tsk'])
C('Stadium Headliner', [H('sim_winota.one_combat: mobilize 1 - a tapped attacking Warrior, gone after combat', ['WS-headliner']),
   H('sim_winota.headliner: {1}{R}, sacrifice - their best creature dies when our creature count reaches its toughness', ['WS-headliner'])], ['non-Human attacker', 'removal'], 'cast early', ['WS-headliner'])
C('Goblin Champion', [H('core.enter: Haste keyword (a Winota trigger the turn it arrives)', ['WS-champion']), H('sim_winota.one_combat: exalted - a lone attacker +1/+1', ['WS-champion'])], ['non-Human attacker (haste)'], 'cast early', ['WS-champion'])
C('Scourge of the Throne', [H('kws: flying', ['WS-scourge']), H('v2_damage: sent at the player with the most life; +1/+1 counter each attack', ['WS-scourge']),
   H('sim_winota.one_combat: first attack this turn (at the most-life player) - untap attackers, one more combat', ['WS-scourge'])], ['extra combat', 'non-Human evasive attacker'], 'cast at 6 mana', ['WS-scourge'])

if __name__ == '__main__':
    D, Cm = core.load(DECK); miss = [n for n in dict.fromkeys(D) if n not in L]
    if miss: print('NOT ADJUDICATED:', miss); sys.exit(1)
    os.makedirs(cert.CERT, exist_ok=True); json.dump(L, open(cert.ledger_path(DECK), 'w'), indent=1, ensure_ascii=False)
    print('wrote', cert.ledger_path(DECK), len(L), 'cards')
