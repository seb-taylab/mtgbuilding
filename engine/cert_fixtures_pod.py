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
