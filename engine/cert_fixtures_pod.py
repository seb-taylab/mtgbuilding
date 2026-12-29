"""Certification fixtures for the pod model's Y'shtola card flow (27 Nov, Forge calibration: the model's Y'shtola drew one card a turn,
her draw engines and draw spells did nothing, and her Wizard tokens were missing). Expected results are written from Oracle text."""
import core
from cert_fixtures import fx, PV
def Y(g, cmd=True, lib=12):
    y = g.pod.opp[2]; y.cmd_on = cmd; y.hand = []; y.lib = ['Island'] * lib; return y
@fx('Y-end-step-draw')
def _():   # 'At the beginning of each end step, if a player lost 4 or more life this turn, you draw a card.'
    g = PV(T=5); y = Y(g); y.end_draw([4, 0, 0, 0]); a = len(y.hand) == 1
    y.end_draw([3, 3, 0, 2]); b = len(y.hand) == 1                       # nobody lost 4: no card
    y.cmd_on = False; y.end_draw([9, 0, 0, 0]); return a and b and len(y.hand) == 1   # not on the battlefield: no card
@fx('Y-end-step-hook')
def _():   # the pod calls it after our turn with what the opponents lost on our turn
    g = PV(T=5); y = Y(g); g.lost_turn = [5, 0, 0]; seen = []
    y.end_draw = lambda lost: seen.append(list(lost))
    for o in g.pod.opp: o.step = lambda: None
    g.pod.their_turns(); return seen and seen[0][:3] == [5, 0, 0] and len(seen) == 4
@fx('Y-archmage-magecraft')
def _():   # 'Whenever you cast or copy an instant or sorcery spell, draw a card.' - not for other spells
    g = PV(T=5); y = Y(g); y.bf['Archmage Emeritus'] = 1; y.trigger('Swords to Plowshares'); a = len(y.hand) == 1
    y.trigger('Propaganda'); return a and len(y.hand) == 1
@fx('Y-alphinaud-second-spell')
def _():   # 'Whenever you cast your second spell each turn, draw a card.' - the second only, not the third
    g = PV(T=5); y = Y(g); y.bf['Alphinaud Leveilleur'] = 1
    y.trigger('Propaganda'); a = len(y.hand) == 0; y.trigger('Ghostly Prison'); b = len(y.hand) == 1; y.trigger('Curiosity'); return a and b and len(y.hand) == 1
@fx('Y-risky-shortcut')
def _():   # 'Draw two cards. Each player loses 2 life.'
    g = PV(T=5); y = Y(g); l = list(g.life); my = g.mylife; y.spell('Risky Shortcut')
    return len(y.hand) == 2 and g.mylife == my - 2 and all(g.life[j] == l[j] - 2 for j in range(3))
@fx('Y-circle-wizard')
def _():   # Circle of Power: draw two, lose 2, a Wizard 'whenever you cast a noncreature spell, this token deals 1 damage to each opponent'
    g = PV(T=5); y = Y(g, cmd=False); l2 = g.life[2]; y.spell('Circle of Power'); a = len(y.hand) == 2 and g.life[2] == l2 - 2
    my = g.mylife; y.trigger('Propaganda'); b = g.mylife == my - 1
    my = g.mylife; y.trigger('Baleful Strix'); return a and b and g.mylife == my   # a creature spell: no ping
@fx('Y-syphon-mind')
def _():   # 'Each other player discards a card. You draw a card for each card discarded this way.' (we and both others: 3)
    g = PV(T=5); y = Y(g); g.hand = ['Forest', 'Swords to Plowshares']; y.spell('Syphon Mind')
    return len(y.hand) == 3 and g.hand == ['Swords to Plowshares']
@fx('Y-black-market')
def _():   # Buy Information: draw a card, lose 2 life - at her first main phase
    g = PV(T=5); y = Y(g, cmd=False); y.bf['Black Market Connections'] = 1; l = g.life[2]; y.develop()
    return g.stats.get('y_draw_bmc') == 1 and g.life[2] == l - 2
@fx('Y-aura-connects')
def _():   # Curiosity: 'Whenever enchanted creature deals damage to an opponent, you may draw a card.' - only when damage got through
    g = PV(T=6); y = Y(g); y.bf['Curiosity'] = 1; y.bf['Baleful Strix'] = 2; y.atk_us = lambda: True
    y.swing_us = lambda n, a, f: 2; y.engines(); a = g.stats.get('y_draw_aura') == 1
    y.swing_us = lambda n, a, f: 0; y.engines(); return a and g.stats.get('y_draw_aura') == 1
@fx('Y-off-switch')
def _():   # YCARDS=0 restores the old model (one card a turn): nothing above fires
    import threats; old = threats.YCARDS; threats.YCARDS = False
    try:
        g = PV(T=5); y = Y(g); y.bf['Archmage Emeritus'] = 1; y.trigger('Swords to Plowshares'); y.spell('Risky Shortcut'); y.end_draw([9, 0, 0, 0])
        return len(y.hand) == 0
    finally: threats.YCARDS = old
@fx('DMG-scale-pressure')
def _():   # gate situation 15: DMGUS scales the pod's damage at us; fractions carry over (2.5 x two hits of 1 = 2 + 3 = 5)
    import threats; old = threats.DMGUS; threats.DMGUS = 2.5
    try:
        g = PV(T=9); o = g.pod.opp[0]; my = g.mylife; o.hit_us(1); a = g.mylife == my - 2; o.hit_us(1); return a and g.mylife == my - 5
    finally: threats.DMGUS = old
@fx('DMG-scale-off')
def _():   # default: unchanged
    g = PV(T=9); my = g.mylife; g.pod.opp[0].hit_us(3); return g.mylife == my - 3
# ------------------------------------------------------------------ 29 Nov: spot removal at decks with no carrier (Winota, landfall, Arcum)
def NG(T=6):
    """A landfall game with the pod model v2 and empty opponent boards (the deck defines no carrier())."""
    import cert_fixtures_landfall as L, pod
    g = L.LG(T=T); g.pod = pod.Pod(g)
    for o in g.pod.opp: o.hand = []; o.lib = []; o.bf.clear(); o.tok = 0; o.cmd_on = False; o.lands = 0; o.spent = 0
    return g
@fx('POD-nocarrier-target-cmd')
def _():   # no carrier: the commander on the battlefield is the table's spot-removal target, and a threat on sight
    g = NG(); a = g.pod.target_cre() is None and not g.pod.threat()
    c = g.enter(g.cmd, sick=False); return a and g.pod.target_cre() is c and g.pod.threat()
@fx('POD-nocarrier-big-body')
def _():   # commander not out: a creature with power 6+ is the target; a 2-power one is not
    g = NG(); g.enter('Wood Elves', sick=False); a = g.pod.target_cre() is None
    b = g.enter('Craterhoof Behemoth', sick=False); return a and g.pod.target_cre() is b
@fx('POD-nocarrier-kill')
def _():   # Swords at the commander removes it: back to the command zone, tax +2
    g = NG(); g.enter(g.cmd, sick=False); g.cmd_zone = False; g.hand = []
    ok = g.pod.kill_creature(1, 'Swords to Plowshares', {'how': 'exile'}, 'W')
    return ok and not g.on(g.cmd) and g.cmd_zone and g.tax == 2
@fx('POD-nocarrier-greaves')
def _():   # Lightning Greaves on the battlefield (equip {0}): the commander has shroud - the removal fails, no carrier map needed
    g = NG(); g.enter(g.cmd, sick=False); g.enter('Lightning Greaves', sick=False)
    ok = g.pod.kill_creature(1, 'Swords to Plowshares', {'how': 'exile'}, 'W'); return ok and g.on(g.cmd) and g.stats['pod_shielded'] == 1
@fx('POD-alseid-skrelv')
def _():   # Alseid: sacrifice - protection from a colour; Skrelv: {T}: another creature gains hexproof (not itself)
    g = NG(); c = g.enter(g.cmd, sick=False); a = g.enter("Alseid of Life's Bounty", sick=False)
    ok1 = g.pod.shielded(c, 'W') and not g.on("Alseid of Life's Bounty")
    sk = g.enter('Skrelv, Defector Mite', sick=False); ok2 = g.pod.shielded(c, 'W') and sk.tapped
    sk.tapped = False; ok3 = not g.pod.shielded(sk, 'W')
    return ok1 and ok2 and ok3
# ------------------------------------------------------------------ 29 Nov: She-Ra (the Krenko player's alternate deck) - ASSUMED combo
def SH(T=6, arcum=False):
    """A pod game with She-Ra in seat 0 (Krenko's seat) and empty boards."""
    import threats, pod
    old = threats.SHERA; threats.SHERA = True
    try:
        if arcum:
            import cert_fixtures_arcum as A; g = A.AG(T=T)
        else:
            import cert_fixtures_landfall as L; g = L.LG(T=T)
        g.pod = pod.Pod(g); s = threats.Shera(g.pod, 0, set()); g.pod.opp[0] = s; s.cmd_on = False
        for o in g.pod.opp: o.hand = []; o.lib = []; o.bf.clear(); o.tok = 0; o.cmd_on = False; o.lands = 0; o.spent = 0
    finally: threats.SHERA = old
    return g, s
@fx('SH-lines')
def _():   # her Spellbook lines: Derevi + Emiel + Bloom Tender (infinite mana) is live only with She-Ra out; Aminatou + Nicol Bolas + Oath of Teferi wins alone
    g, s = SH(); [s.bf.update({n: 1}) for n in ('Derevi, Empyrial Tactician', 'Emiel the Blessed', 'Bloom Tender')]; a = not s.combo_live(); s.cmd_on = True; b = s.combo_live()
    g2, s2 = SH(); [s2.bf.update({n: 1}) for n in ('Aminatou, the Fateshifter', 'Nicol Bolas, Dragon-God')]; c = not s2.combo_live(); s2.bf['Oath of Teferi'] = 1
    return a and b and c and s2.combo_live()
@fx('SH-wins-any-turn')
def _():   # owner rule 29 Dec: her live line wins on turn 4 too
    g, s = SH(T=4); s.cmd_on = True; [s.bf.update({n: 1}) for n in ('Marvin, Murderous Mimic', 'Ioreth of the Healing House')]; s.engines(); return g.mylife <= 0
@fx('SH-wins-from-6')
def _():   # a live line on her turn wins (our life 0) from turn 6 - not before (house rule)
    g, s = SH(T=5); s.cmd_on = True; [s.bf.update({n: 1}) for n in ('Marvin, Murderous Mimic', 'Ioreth of the Healing House')]; s.engines(); a = g.mylife > 0
    g2, s2 = SH(T=6); s2.cmd_on = True; [s2.bf.update({n: 1}) for n in ('Marvin, Murderous Mimic', 'Ioreth of the Healing House')]; s2.engines(); return a and g2.mylife <= 0
@fx('SH-fetch')
def _():   # She-Ra: {W}{U}{B}{R}{G} - a legendary permanent with mana value less than her power (2 + colours among her other legendaries)
    g, s = SH(); s.cmd_on = True; s.lands = 6; s.bf['Derevi, Empyrial Tactician'] = 1; s.bf['Bloom Tender'] = 1; s.lib = ['Emiel the Blessed', 'Forest']
    b = s.power() == 5; s.engines(); return b and s.on('Emiel the Blessed') and g.stats['shera_fetch'] == 1          # Derevi G U W: power 5 > Emiel's 4
@fx('SH-tutor')
def _():   # her tutors fetch the missing piece: Demonic Tutor -> hand; Vampiric Tutor -> top; Chord of Calling -> battlefield
    g, s = SH(); s.bf['Derevi, Empyrial Tactician'] = 1; s.bf['Bloom Tender'] = 1; s.lib = ['Forest', 'Emiel the Blessed']; s.spell('Demonic Tutor'); a = 'Emiel the Blessed' in s.hand
    g2, s2 = SH(); s2.bf['Derevi, Empyrial Tactician'] = 1; s2.bf['Bloom Tender'] = 1; s2.lib = ['Forest', 'Emiel the Blessed']; s2.spell('Vampiric Tutor'); b = s2.lib[0] == 'Emiel the Blessed'
    g3, s3 = SH(); s3.bf['Derevi, Empyrial Tactician'] = 1; s3.bf['Bloom Tender'] = 1; s3.lib = ['Forest', 'Emiel the Blessed']; s3.spell('Chord of Calling'); return a and b and s3.on('Emiel the Blessed')
@fx('SH-counter-piece')
def _():   # our Counterspell counters Emiel (a creature key piece) as she casts it; the line stays one short
    import cert_fixtures_landfall as L
    g, s = SH(); g.hand = ['Counterspell']; g.pool_left = 2; [L.land(g, 'Island') for _ in range(2)]; g.cmd_zone = False; g.enter(g.cmd, sick=False)
    s.cmd_on = True; s.bf['Derevi, Empyrial Tactician'] = 1; s.bf['Bloom Tender'] = 1; s.hand = ['Emiel the Blessed']; s.lands = 9; s.develop()
    return not s.on('Emiel the Blessed') and 'Counterspell' in g.gy and not s.combo_live()
@fx('SH-drana-locks-arcum')
def _():   # Drana and Linvala out: our creatures' activated abilities can't be activated - Arcum fetches nothing, Silver Myr makes no mana
    import cert_fixtures_arcum as A
    g, s = SH(arcum=True); g.lib = ['Simulacrum Synthesizer']; a = A.arcum(g); A.perm(g, 'Memnite'); A.perm(g, 'Silver Myr')
    s.bf['Drana and Linvala'] = 1; A.MO().engine(g); ok = g.stats['arcum_act'] == 0 and g.avail() == 0
    s.bf['Drana and Linvala'] = 0; A.MO().engine(g); return ok and g.stats['arcum_act'] == 1 and g.avail() == 1
@fx('SH-seat-swap')
def _():   # SHERA=1 puts her interaction (Swords, Counterspell, Capsize ...) in seat 0 and takes Krenko's out; SHERA=0 the reverse
    import threats, pod
    old = threats.SHERA
    try:
        threats.SHERA = True; a = pod.seat_of(pod.CARDS['Swords to Plowshares#H']) == 0 and pod.seat_of(pod.CARDS['Abrade']) is None
        threats.SHERA = False; b = pod.seat_of(pod.CARDS['Swords to Plowshares#H']) is None and pod.seat_of(pod.CARDS['Abrade']) == 0
    finally: threats.SHERA = old
    return a and b
# ------------------------------------------------------------------ 29 Nov audit: opponents' cards that were cast for nothing
@fx('OPP-ritual')
def _():   # Dark Ritual: +2 mana this turn (BBB for B); Brightstone Ritual: R per Goblin
    g = NG(); s = g.pod.opp[1]; s.lands = 3; s.spent = 0; s.resolve('Dark Ritual'); a = s.mana() - s.spent == 5
    k = g.pod.opp[0]; k.lands = 3; k.spent = 0; k.tok = 4; k.resolve('Brightstone Ritual'); return a and k.mana() - k.spent == 6
@fx('OPP-sac-draw')
def _():   # Village Rites: sacrifice a creature (a death - Sephiroth's drain triggers), draw two; no creature: nothing
    g = NG(); s = g.pod.opp[1]; s.cmd_on = True; s.tok = 1; s.lib = ['Swamp'] * 4; h = len(s.hand); s.resolve('Village Rites')
    a = s.tok == 0 and len(s.hand) == h + 2 and g.life[0] < 40 and g.life[1] > 40     # Sephiroth's trigger: an opponent loses 1, he gains 1
    s2 = g.pod.opp[1]; s2.tok = 0; s2.fod = 0; h2 = len(s2.hand); s2.resolve('Village Rites'); return a and len(s2.hand) == h2
@fx('OPP-tribe-tutor')
def _():   # Goblin Matron: a Goblin key piece from the library to hand
    g = NG(); k = g.pod.opp[0]; k.lib = ['Mountain', 'Goblin Bombardment', 'Skirk Prospector']; k.KEY = dict(k.KEY, **{'Skirk Prospector': 3})
    k.resolve('Goblin Matron'); return 'Skirk Prospector' in k.hand
@fx('OPP-bowmasters')
def _():   # Orcish Bowmasters (She-Ra's list): 1 damage kills our weakest X/1 creature; an Army token for her
    g, s = SH(); g.enter('Birds of Paradise', sick=False); t = s.tok; s.resolve('Orcish Bowmasters'); return not g.on('Birds of Paradise') and s.tok == t + 1
@fx('OPP-new-removal')
def _():   # Chaos Warp (Krenko), Blasphemous Edict (Sephiroth), Observed Stasis (Y'shtola) are now in their interaction
    import pod
    return pod.CARDS['Chaos Warp'][1] == 'kill' and pod.CARDS['Blasphemous Edict'][1] == 'edict' and pod.CARDS['Observed Stasis'][1] == 'kill'
@fx('OPP-treasure-one-shot')
def _():   # Treasure is spent once: 4 lands + 2 Treasure (no answer held), Rabblemaster (3) uses lands only - both kept; then Siege-Gang (5) uses 1 (1 left)
    g = NG(); k = g.pod.opp[0]; g.pod.hand[0] = []; k.cmd_on = True; k.lands = 4; k.spent = 0; k.treasure = 2; k.lib = []; k.land_drop = lambda: None
    k.hand = ['Goblin Rabblemaster']; k.develop(); a = k.treasure == 2
    k.spent = 0; k.hand = ['Siege-Gang Commander']; k.develop(); return a and k.treasure == 1 and 'Siege-Gang Commander' not in k.hand
@fx('CORE-fair-not-a-fetch')
def _():   # Inventors' Fair is a land with a paid ability ({4}, {T}, sacrifice: an artifact to hand) - playing it keeps it; a real fetch still cracks
    import core, random, sim_arcum as A
    D, C = core.load('../decks/arcum_v57'); g = core.Game(D, C, A.MOD, random.Random(1), 'gold'); g.bf = []; g.hand = ["Inventors' Fair", 'Evolving Wilds']; g.lib = ['Island'] * 5
    g.play_land("Inventors' Fair"); a = g.on("Inventors' Fair"); g.play_land('Evolving Wilds'); return a and not g.on('Evolving Wilds') and g.on('Island')
@fx('POD-dead-seat-silent')
def _():   # an eliminated player casts nothing: Krenko at 0 life holding Swords and Counterspell can neither cast them nor answer our attack
    g = NG(); p = g.pod; p.hand[0] = ['Swords to Plowshares', 'Counterspell']; g.life[0] = 0; p.opp[0].dead = True
    return not p.can_cast(0, 'Swords to Plowshares') and not p.can_cast(0, 'Counterspell')
@fx('CORE-pay-scarce-colour-first')
def _():   # {G}{U} from Island (also a Forest under Yavimaya: G or U) + Field of the Dead (C or G): pay U from the Island, G from Field
    import cert_fixtures_landfall as L
    g = L.LG(T=5); g.bf = []
    for n in ('Island', 'Field of the Dead', 'Yavimaya, Cradle of Growth'):
        p = g.enter(n, sick=False, tags=('land',)); p.born = 1
    next(p for p in g.bf if p.name.startswith('Yavimaya')).tapped = True
    return g.can_pay('{G}{U}') and g.pay('{G}{U}') and all(p.tapped for p in g.bf)
@fx('OPP-draw-guide-rhythm')
def _():   # 30 Nov audit: Thrill of Possibility nets a card, Dig Through Time two; Elvish Spirit Guide one mana this turn
    g = NG(); s = g.pod.opp[1]; s.lib = ['Swamp'] * 10; h = len(s.hand); s.resolve('Dig Through Time'); a = len(s.hand) == h + 2
    s.lands = 2; s.spent = 0; s.resolve('Elvish Spirit Guide'); return a and s.mana() - s.spent == 3
@fx('SH-answer-window')
def _():   # 30 Nov: She-Ra's live line on turn 6+ gives us a window: instant removal (mana open) on a single-copy creature piece breaks it - no loss;
           # with no removal but a Trickbind, the activation is stopped this turn (stalled); with neither she wins
    import threats
    def mk(hand, pool):
        g, sh = SH(T=7); sh.cmd_on = True; sh.cmd_sick = False
        for n in ('Marvin, Murderous Mimic', 'Ioreth of the Healing House'): sh.bf[n] = 1
        g.hand = list(hand); g.pool_left = pool; g.mylife = 40; sh.engines(); return g
    a = mk(['Swords to Plowshares'], 1); b = mk(['Trickbind'], 2); c = mk([], 3)
    return a.mylife > 0 and a.stats['combo_piece_answered'] == 1 and b.mylife > 0 and b.stats['combo_stifled'] == 1 and c.mylife <= 0
@fx('OPP-reanimate')
def _():   # 30 Nov: a creature our removal kills goes to its owner's graveyard; Reanimate returns their best one (they lose life = its mana value)
    g = NG(); s = g.pod.opp[1]; n = next(x for x in s.KEY if 'Creature' in __import__('core').card(x)['type'] and __import__('core').card(x)['mv'] >= 2)
    s.bf[n] = 1; import threats; old = threats.ANSW; threats.ANSW = 1.0; s.rng.random = lambda: 0.99
    s.remove(n); threats.ANSW = old; a = n in getattr(s, 'gyc', []) and s.bf[n] == 0
    l0 = g.life[1]; s.resolve('Reanimate'); return a and s.bf[n] == 1 and g.life[1] == l0 - int(__import__('core').card(n)['mv'])
@fx('POD-needle-names')
def _():   # 30 Nov: Pithing Needle / Phyrexian Revoker name a card. Vs She-Ra: the activation piece blocking most of her lines (Emiel: 5 lines) -
           # a line needing it is not live; vs Krenko: Krenko (his token ability stops)
    g, sh = SH(T=7); sh.cmd_on = True
    for n in ('Derevi, Empyrial Tactician', 'Emiel the Blessed', 'Bloom Tender'): sh.bf[n] = 1
    a = sh.combo_live(); p = g.enter('Pithing Needle'); b = 'names:Emiel the Blessed' in p.tags and not sh.combo_live()
    g.leave(p); c = sh.combo_live()
    g2 = NG(); k = g2.pod.opp[0]; q = g2.enter('Phyrexian Revoker'); d = ('names:' + k.CMD) in q.tags
    return a and b and c and d
@fx('SH-window-channel-bounce')
def _():   # 30 Nov card audit: in the window of She-Ra's combo - Boseiju (channel {1}{G}) destroys Oath of Teferi: broken; Otawara (channel)
           # returns Ioreth to her hand: stalled; Sink into Stupor returns a piece: stalled; with no mana open nothing happens
    def run(hand, pool, line):
        g, sh = SH(T=7); sh.cmd_on = True; sh.cmd_sick = False
        for n in line: sh.bf[n] = 1
        g.hand = list(hand); g.pool_left = pool; g.mylife = 40; sh.engines(); return g, sh
    g1, s1 = run(['Boseiju, Who Endures'], 2, ('Aminatou, the Fateshifter', 'Nicol Bolas, Dragon-God', 'Oath of Teferi'))
    g2, s2 = run(['Otawara, Soaring City'], 4, ('Marvin, Murderous Mimic', 'Ioreth of the Healing House'))
    g3, s3 = run(['Sink into Stupor // Soporific Springs'], 3, ('Marvin, Murderous Mimic', 'Ioreth of the Healing House'))
    g4, s4 = run(['Otawara, Soaring City'], 1, ('Marvin, Murderous Mimic', 'Ioreth of the Healing House'))
    return (g1.mylife > 0 and g1.stats['combo_piece_channel'] == 1 and s1.bf['Oath of Teferi'] == 0 and g2.mylife > 0 and g2.stats['combo_piece_bounced'] == 1
            and g3.mylife > 0 and g4.mylife <= 0)
@fx('CORE-hold-channel-land')
def _():   # a channel land is played last; from 5 lands it stays in hand as an answer
    import cert_fixtures_landfall as L
    g = L.LG(T=6, hand=['Otawara, Soaring City', 'Island']); g.bf = [p for p in g.bf if 'land' not in p.tags]
    for _ in range(5): g.enter('Island', sick=False, tags=('land',)).born = 1
    import core; old = core.HOLD_CHANNEL; core.HOLD_CHANNEL = 5; g.mod.land_drops(g); a = 'Otawara, Soaring City' in g.hand and g.hold_land('Otawara, Soaring City')
    core.HOLD_CHANNEL = old; return a and not g.hold_land('Otawara, Soaring City')        # default: never held (measured)
@fx('SH-window-otawara-tokens')
def _():   # Otawara's legendary-creature discount ignores tokens (30 Nov: a token on our side crashed the cost count)
    g, sh = SH(T=7); sh.cmd_on = True; sh.cmd_sick = False
    for n in ('Marvin, Murderous Mimic', 'Ioreth of the Healing House'): sh.bf[n] = 1
    g.enter('Construct', token=True, p=1, t=1, tags=('creature', 'artifact', 'construct')); g.hand = ['Otawara, Soaring City']; g.pool_left = 4; g.mylife = 40; sh.engines()
    return g.mylife > 0 and g.stats['combo_piece_bounced'] == 1
