"""Winota, Joiner of Forces model.
Each non-Human attacker triggers Winota: look at the top 6, put the best Human onto the battlefield attacking (indestructible).
Modelled: haste/0-drop non-Humans, Rabblemaster / Warboss / Howlsquad goblins, Loyal Apprentice thopters, Voice of Victory warriors
(created attacking, so no Winota trigger), Kira Nerys (+1/+1, enter attacking), Picard anthem, Signal Pest battle cry,
Blade Historian double strike, Angrath's Marauders double damage, Combat Celebrant / Raph & Leo extra combat,
Quicksilver starting on the battlefield, Ragavan dash. Grand Abolisher / Myrel stop the lethal-turn answer.
Not modelled: Aether Vial, hate pieces' effect on opponents, Mentor/first strike details."""
KILL_BLOCK = __import__('os').environ.get('KILL_BLOCK', '1') == '1'   # opponents block to kill our attackers (0 = old: chump only)
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
from core import card
from base import Base

HIT_RANK = ["Angrath's Marauders", 'Blade Historian', 'Combat Celebrant', 'Goldnight Commander', 'Khan, Despot by Design', 'Captain Jean-Luc Picard', 'Captain of the Watch', 'Lena, Selfless Champion', 'Geist-Honored Monk',
            'Greymond, Avacyn\'s Stalwart', 'Myrel, Shield of Argive', 'Grand Abolisher', 'Thalia, Heretic Cathar', 'Professional Face-Breaker',
            'Yuffie, Materia Hunter', 'Imperial Recruiter', 'Recruiter of the Guard', 'Ranger-Captain of Eos', 'Black Widow, Agile Avenger',
            'Boromir, Warden of the Tower', 'Voice of Victory', 'Loyal Apprentice', 'Serra Ascendant', 'Thalia, Guardian of Thraben']
TOKEN_EACH_COMBAT = {'Goblin Rabblemaster': 'Goblin', 'Legion Warboss': 'Goblin', 'Howlsquad Heavy': 'Goblin', 'Loyal Apprentice': 'Thopter'}

def human(c): return 'Human' in card(c)['type']
TEMP_TAGS = ('gb_t', 'ind_t', 'ds_t', 'fs_t', 'od_flying', 'od_first strike', 'od_trample', 'od_menace', 'od_lifelink', 'od_indestructible', 'od_ds', 'od_haste', 'od_vigilance')   # until end of turn

SAGA_PICK = ['Signal Pest', 'Gingerbrute', 'Hope of Ghirapur', 'Memnite', 'Ornithopter', 'Sol Ring', 'Mana Vault', 'Springleaf Drum', 'Chrome Mox', 'Mox Opal', 'Mox Amber', 'Lotus Petal', 'Phyrexian Walker']
class Winota(Base):
    POD_READY = True               # certified 100/100 against the pod model v2 (26 Nov)
    CAVERN_TYPE = 'Human'          # Cavern of Souls names Human: coloured mana for our Human creature spells, {C} otherwise
    KEY = ["Angrath's Marauders", 'Blade Historian', 'Combat Celebrant', 'Khan, Despot by Design', 'Captain Jean-Luc Picard', 'Goblin Rabblemaster', 'Legion Warboss']
    def setup(s, g):
        g.saga = {}
        if 'Quicksilver, Brash Blur' in g.hand: g.hand.remove('Quicksilver, Brash Blur'); g.enter('Quicksilver, Brash Blur', sick=False)
    def priority(s, g, c):
        if c == g.cmd: return None
        if c in ('Reinforcements', 'Great Train Heist'): return None        # held: Reinforcements before combat, the Heist after a combat's damage
        u = card(c)
        if 'Creature' in u['type'] and g.early() and s.ping_cost(g, c) >= min((g.life[k] for k in g.alive()), default=99): return None   # house rule: a mandatory entry ping (Khan, Kreat) must not eliminate anyone before the floor (29 Nov audit: Khan was cast from hand at 1 life)
        if 'Creature' in u['type']:
            if not human(c): return 85 - u['mv']          # non-Humans first: they are Winota's triggers
            return 60 + u['mv']
        if c == 'Own the Day': return 40
        return super().priority(g, c)
    RAGAVAN = 'Ragavan, Nimble Pilferer'
    def dash(s, g):
        """Dash {1}{R}: Ragavan enters with haste and returns to hand at end step. Used only when Winota is out - it attacks this turn and triggers her; otherwise it is cast for {R} and stays."""
        if s.RAGAVAN in g.hand and g.on(g.cmd) and g.can_pay('{1}{R}') and s.priority(g, s.RAGAVAN) is not None:
            g.hand.remove(s.RAGAVAN); g.pay('{1}{R}'); p = g.enter(s.RAGAVAN, sick=False); p.tags.add('dashed'); p.tags.add('haste'); g.stats['ragavan_dash'] += 1
    HOLD_LIFE = 2                   # before turn 6 leave 2+ life: Khan (put in by Winota) pings each opponent for 1
    def ping_cost(s, g, c): return ((1 if c == 'Khan, Despot by Design' else 0) + sum(1 for q in g.bf if q.name == 'General Kreat, the Boltbringer')) * g.dmg_x()   # Angrath's Marauders doubles it
    def kreat(s, g):
        for q in [q for q in g.bf if q.name == 'General Kreat, the Boltbringer']: g.drain(g.dmg_x()); g.stats['kreat_ping'] += 1     # another creature enters: 1 damage to each opponent (mandatory)
    def odric(s, g):
        """Beginning of each combat: our creatures gain each listed keyword any of them has (flying, first strike, double strike, indestructible, lifelink, menace, trample)."""
        cre = [q for q in g.bf if g.is_cre_perm(q)]; have = set()
        for q in cre:
            have |= s.kws(g, q) & {'flying', 'first strike', 'trample', 'menace'}
            if q.tags & {'ds', 'ds_t'}: have.add('ds')
            if 'indestructible' in q.tags or (not q.token and 'Indestructible' in (card(q.name).get('kw') or [])): have.add('indestructible')
            if not q.token and ('Lifelink' in (card(q.name).get('kw') or []) or (g.on("Greymond, Avacyn's Stalwart") and human(q.name))): have.add('lifelink')
            if not q.token and 'Haste' in (card(q.name).get('kw') or []): have.add('haste')
            if not q.token and 'Vigilance' in (card(q.name).get('kw') or []): have.add('vigilance')
        if g.on('Blade Historian'): have.discard('ds')                     # attacking creatures already have it
        for q in cre:
            for k in have:
                q.tags.add('od_' + k)
                if k == 'indestructible': q.tags.add('indestructible'); q.tags.add('ind_t')
                if k == 'flying': q.tags.add('flying') if q.token else None
                if k == 'haste': q.sick = False                              # summoning-sick creatures can attack this combat
        g.stats['odric_share'] += len(have)
    def on_enter(s, g, p):
        if p.name == "Urza's Saga": g.saga[p] = g.T                  # chapter I on entry; II next turn; III the turn after (then it is sacrificed)
        if g.on('Kira Nerys, Firebrand') and p.name != 'Kira Nerys, Firebrand' and g.is_cre(p.name): p.tmp += 1     # +1/+1 until end of turn
        if g.is_cre(p.name): s.goldnight(g, p)
        if g.is_cre(p.name) and human(p.name) and g.on('Théoden, King of Rohan'):    # Théoden or another Human enters: target creature gains double strike until end of turn
            t = max([q for q in g.bf if g.is_cre_perm(q) and not q.tags & {'ds', 'ds_t'}], key=lambda q: s.token_power(g, q), default=None)
            if t: t.tags.add('ds_t'); g.stats['theoden_ds'] += 1
        if g.is_cre(p.name) and p.name != 'General Kreat, the Boltbringer': s.kreat(g)
        if p.name == 'Lena, Selfless Champion':                             # a 1/1 Soldier for each nontoken creature we control
            n = sum(1 for q in g.bf if g.is_cre_perm(q) and not q.token)
            for _ in range(n): g.enter('Soldier', token=True, p=1, t=1, tags=('creature', 'soldier'))
        if p.name == 'Captain of the Watch':
            for _ in range(3): g.enter('Soldier', token=True, p=1, t=1, tags=('creature', 'soldier'))
        if p.name == 'Geist-Honored Monk':
            for _ in range(2): g.enter('Spirit', token=True, p=1, t=1, tags=('creature', 'spirit', 'flying'))
        if p.name == 'Khan, Despot by Design':                            # 1 damage to each opponent and each creature they control (2 with Angrath's Marauders)
            g.drain(g.dmg_x())
            if g.pod and g.pod.v2:
                for o in g.pod.opp:
                    if not o.dead and o.tok: n = o.tok; o.tok = 0; o.fly_tok = 0; o.died(n); g.stats['khan_tokens'] += n
        if p.name == 'White Orchid Phantom' and g.pod and g.pod.v2:
            cr = next((o for o in g.pod.opp if not o.dead and o.bf.get("Gaea's Cradle", 0) > 0), None)
            if cr:                                                         # 30 Nov audit: a nonbasic that matters - She-Ra's Gaea's Cradle (a combo piece) is destroyed; she fetches a basic (tapped)
                cr.bf["Gaea's Cradle"] -= 1; cr.tapped_next = getattr(cr, 'tapped_next', 0) + 1; g.stats['orchid_cradle'] += 1
            else:
                o = max([o for o in g.pod.opp if not o.dead], key=lambda o: sum(sc for sc, _, _ in o.threats()), default=None)
                if o: o.tapped_next = getattr(o, 'tapped_next', 0) + 1; g.stats['orchid_land'] += 1
        if p.name == 'Yuffie, Materia Hunter' and g.pod and g.pod.v2:      # gain control of a noncreature artifact: their best one (Coat of Arms, an Altar, a rock)
            import threats
            best = None
            for o in g.pod.opp:
                if o.dead: continue
                for n, q in o.bf.items():
                    if q > 0 and 'Artifact' in card(n)['type'] and 'Creature' not in card(n)['type']:
                        v = o.KEY.get(n, 0) * 2 + threats.ROCK.get(n, 0)
                        if best is None or v > best[0]: best = (v, o, n)
            if best:
                best[1].bf[best[2]] -= 1; q = g.enter(best[2], sick=False); q.owner = best[1].k; q.held_by = p; g.stats['yuffie_steal'] += 1   # theirs, while we control Yuffie
    def on_token(s, g, p):
        if g.on('Kira Nerys, Firebrand') and 'creature' in p.tags: p.tmp += 1
        if 'creature' in p.tags: s.kreat(g)
        if 'creature' in p.tags: s.goldnight(g, p)
    def goldnight(s, g, p):
        """Goldnight Commander: whenever another creature enters under our control, our creatures get +1/+1 until end of turn."""
        for gc in [q for q in g.bf if q.name == 'Goldnight Commander' and q is not p]:
            for q in g.bf:
                if g.is_cre_perm(q): q.tmp += 1
            g.stats['goldnight'] += 1
    def resolve(s, g, c):
        if c == 'Test of Conviction':                                     # wide board: +1/+1 counter on each creature; otherwise draw two (an opponent draws one)
            cres = [p for p in g.bf if g.is_cre_perm(p)]
            if len(cres) >= 4:
                for p in cres: p.ctr += 1
                g.stats['test_counters'] += 1
            else:
                g.draw(2); g.stats['test_draw'] += 1
                if g.pod and g.pod.v2: o = min([o for o in g.pod.opp if not o.dead], key=lambda o: g.life[o.k], default=None); o and o.draw(1)
            g.gy.append(c); return
        if g.on('Captain Jean-Luc Picard') and g.is_cre(c):                # whenever we cast a creature spell: a 1/1 Officer (a non-Human attacker)
            g.enter('Officer', token=True, p=1, t=1, tags=('creature', 'officer')); g.stats['picard_officer'] += 1
        super().resolve(g, c)
    def winota_trigger(s, g, atk):
        top = g.lib[:6]; g.lib = g.lib[6:]
        hum = [c for c in top if 'Creature' in card(c)['type'] and human(c)]
        if g.early():                                                        # 'may put': skip a Human whose mandatory ping would eliminate someone before the floor (Khan)
            low = min((g.life[k] for k in g.alive()), default=99)
            hum = [c for c in hum if s.ping_cost(g, c) < low]
        if not hum: g.lib += top; return None
        best = min(hum, key=lambda c: HIT_RANK.index(c) if c in HIT_RANK else 99)
        top.remove(best); g.rng.shuffle(top); g.lib += top
        p = g.enter(best, sick='Haste' not in (card(best).get('kw') or [])); p.tapped = True; p.tags.add('indestructible'); p.tags.add('ind_t'); atk.append(p); g.stats['winota_hits'] += 1   # tapped and attacking - still summoning sick: no extra-combat attack (29 Nov audit)
        return p
    def power(s, g, atk, dec=None):
        anthem = 1 if g.on('Captain Jean-Luc Picard') else 0
        dec = atk if dec is None else dec
        pest = sum(1 for p in dec if p.name == 'Signal Pest')                  # battle cry: only a Signal Pest that attacked
        gob = sum(1 for p in atk if 'goblin' in p.tags or (not p.token and 'Goblin' in card(p.name)['type']))
        humans = sum(1 for q in g.bf if g.is_cre_perm(q) and not q.token and human(q.name))
        grey = 2 if g.on("Greymond, Avacyn's Stalwart") and humans >= 4 else 0
        capt = sum(1 for q in g.bf if q.name == 'Captain of the Watch')
        ncre = sum(1 for q in g.bf if g.is_cre_perm(q))
        def pw(p):
            base = s.token_power(g, p) + (anthem if p.name != 'Captain Jean-Luc Picard' else 0)
            if p.name == 'Geist-Honored Monk': base += ncre                   # P/T = creatures we control
            if grey and not p.token and human(p.name): base += grey
            if capt and p.name != 'Captain of the Watch' and ('soldier' in p.tags or (not p.token and 'Soldier' in card(p.name)['type'])): base += capt
            if p.name == 'Goblin Rabblemaster' and p in dec: base += gob - 1      # +1/+0 for each other attacking Goblin
            return max(0, base + pest - (1 if p.name == 'Signal Pest' and pest else 0))
        return pw
    def one_combat(s, g, first=True):
        """One combat. Declared attackers are the creatures that 'attack' (Winota, battle cry, Myrel, Voice of Victory, Combat Celebrant's exert,
        Raph & Leo, Rabblemaster, Legion Loyalist's battalion, Phelia); Humans Winota puts in enter tapped and attacking - they never 'attack'."""
        for n, kind in TOKEN_EACH_COMBAT.items():
            for p in [p for p in g.bf if p.name == n]:
                if n == 'Loyal Apprentice' and not g.on(g.cmd): continue        # lieutenant: only while we control our commander
                t = g.enter(kind, token=True, p=1, t=1, tags=('creature', kind.lower()) + (('flying',) if kind == 'Thopter' else ()))
                t.sick = False
        g.kz_n = getattr(g, 'kz_n', 0) + 1
        if g.on('Odric, Lunarch Marshal'): s.odric(g)
        dec = s.attackers(g)
        if 'Port Razer' in [p.name for p in dec] and getattr(g, 'razer', (None,))[0] == g.T and not [k for k in g.alive() if k not in g.razer[1]]: dec = [p for p in dec if p.name != 'Port Razer']
        if not dec: return False
        for p in dec: p.tapped = not ('od_vigilance' in p.tags or (not p.token and 'Vigilance' in (card(p.name).get('kw') or [])))   # vigilance: attacks without tapping (stays a blocker)
        atk = list(dec); names = [p.name for p in dec]
        for p in dec:
            if p.name == 'Gingerbrute' and 'gb_t' not in p.tags and g.can_pay('{1}'): g.pay('{1}'); p.tags.add('gb_t'); g.stats['gingerbrute_evade'] += 1
        if g.on('General Kreat, the Boltbringer') and any('goblin' in p.tags or (not p.token and 'Goblin' in card(p.name)['type']) for p in dec):   # one or more Goblins attack: a 1/1 Goblin tapped and attacking
            t = g.enter('Goblin', token=True, p=1, t=1, tags=('creature', 'goblin')); t.tapped = True; atk.append(t); g.stats['kreat_goblin'] += 1   # no haste: not in an extra combat
        if g.on('Karlach, Fury of Avernus') and first:                            # whenever we attack, first combat: attackers untap, first strike, one more combat
            for p in dec: p.tags.add('fs_t')
        trig = [p for p in dec if p.token or not human(p.name)]
        for p in dec:
            if p.name == 'Bomat Courier' and g.lib: g.bomat = getattr(g, 'bomat', []) + [g.lib.pop(0)]; g.stats['bomat_exile'] += 1     # exile the top card face down
            if p.name == 'Krenko, Tin Street Kingpin':                       # +1/+1 counter, then Goblins equal to its power (not attacking)
                p.ctr += 1
                kp = s.power(g, dec)(p)
                for _ in range(max(0, kp)): g.enter('Goblin', token=True, p=1, t=1, tags=('creature', 'goblin'))
                g.stats['tsk_goblins'] += kp
            if p.name == 'Stadium Headliner':                                # mobilize 1: a tapped and attacking Warrior (sacrificed at end of turn)
                w = g.enter('Warrior', token=True, p=1, t=1, tags=('creature', 'warrior')); w.tapped = True; atk.append(w)   # mobilize: no haste
            if p.name == 'Scourge of the Throne' and getattr(g, 'scourge_T', -1) != g.T:   # sent at the player with the most life: dethrone counter; first attack this turn: untap attackers, one more combat
                g.scourge_T = g.T; p.ctr += 1; g.scourge_extra = True; g.stats['scourge'] += 1
            elif p.name == 'Scourge of the Throne': p.ctr += 1
        if len(dec) == 1:                                                   # exalted: attacks alone
            dec[0].tmp += sum(1 for q in g.bf if q.name == 'Goblin Champion'); g.stats['exalted'] += sum(1 for q in g.bf if q.name == 'Goblin Champion')
        if 'Voice of Victory' in names:                                     # mobilize 2: tapped and attacking (no Winota trigger)
            for _ in range(2): w = g.enter('Warrior', token=True, p=1, t=1, tags=('creature', 'warrior')); w.tapped = True; atk.append(w)   # mobilize: no haste
        if 'Myrel, Shield of Argive' in names:                              # X 1/1 Soldier artifact tokens, X = Soldiers we control (not attacking)
            x = sum(1 for q in g.bf if 'soldier' in q.tags or (not q.token and 'Soldier' in card(q.name)['type']))
            for _ in range(x):
                t = g.enter('Soldier', token=True, p=1, t=1, tags=('creature', 'soldier', 'artifact'))
                if g.on('Kira Nerys, Firebrand'): t.tapped = True; atk.append(t); g.stats['kira_attacking'] += 1    # Kira: enters tapped and attacking
            g.stats['myrel_soldiers'] += x
        if 'Legion Warboss' in names:                                      # mentor: +1/+1 counter on an attacking creature with lesser power
            m = next((p for p in atk if s.token_power(g, p) < 2 and p.name != 'Legion Warboss'), None)
            if m: m.ctr += 1; g.stats['mentor'] += 1
        if 'Phoenix Chick' in g.gy and len(dec) >= 3 and g.can_pay('{R}{R}'):  # pay {R}{R}: back from the graveyard tapped and attacking with a +1/+1 counter (not declared: no Winota trigger)
            g.pay('{R}{R}'); g.gy.remove('Phoenix Chick'); ph = g.enter('Phoenix Chick', sick=False); ph.tapped = True; ph.ctr += 1; ph.tags.add('flying'); atk.append(ph); g.stats['phoenix_back'] += 1
        if not g.cmd_zone and any(p.name == g.cmd for p in g.bf):
            for _ in trig: s.winota_trigger(g, atk)
        if g.pod and g.pod.v2:
            if 'Silence' in g.hand and g.T >= core.FLOOR and g.pod.threat() and not g.pod.our_lock() and g.can_pay('{W}'):     # Silence on the swing that matters
                g.pay('{W}'); g.hand.remove('Silence'); g.gy.append('Silence'); g.silence_T = g.T; g.stats['silence_cast'] += 1
            rc = next((p for p in g.bf if p.name == 'Ranger-Captain of Eos'), None)
            if rc and g.T >= core.FLOOR and g.pod.threat() and not g.pod.our_lock():      # the swing that matters: sacrifice for 'no noncreature spells this turn'
                g.leave(rc); g.ranger_T = g.T; g.stats['ranger_sac'] += 1; atk = [p for p in atk if p is not rc]
            lead = next((p for p in atk if p.name == g.cmd), None) or max(atk, key=lambda p: s.token_power(g, p), default=None)
            if lead: g.pod.combat_window(lead)                                  # they answer the attack with held instants
            atk = [p for p in atk if p in g.bf]
            if not atk: return False
        pw = s.power(g, atk, dec)
        mult = 2 if g.on("Angrath's Marauders") else 1
        ds = g.on('Blade Historian')
        battalion = 'Legion Loyalist' in names and len(dec) >= 3
        if g.pod and g.pod.v2: s.v2_damage(g, atk, pw, mult, ds, battalion, dec)
        else:
            hit, dmg = s.swing(g, atk, pw)
            cmd_part = sum(pw(p) for p in hit if p.name == g.cmd) * mult * (2 if ds else 1)
            g.damage(cmd_part, cmd=True); g.damage(dmg * mult * (2 if ds else 1) - cmd_part)
        if 'Aurelia, the Warleader' in names and getattr(g, 'aurelia_T', -1) != g.T:   # attacks for the first time this turn: untap all our creatures, one more combat
            g.aurelia_T = g.T
            for p in g.bf: p.tapped = False if g.is_cre_perm(p) else p.tapped
            g.stats['aurelia'] += 1; return True
        if g.on('Karlach, Fury of Avernus') and first:
            for p in atk:
                if p in g.bf: p.tapped = False
            g.stats['karlach'] += 1; return True
        if getattr(g, 'razer_hit', None) == (g.T, g.kz_n):                 # Port Razer dealt combat damage to a player: untap each creature, one more combat
            for p in g.bf: p.tapped = False if g.is_cre_perm(p) else p.tapped
            g.stats['razer'] += 1; return True
        if getattr(g, 'scourge_extra', False):
            g.scourge_extra = False
            for p in atk:
                if p in g.bf: p.tapped = False
            return True
        if 'Great Train Heist' in g.hand and getattr(g, 'heist_T', -1) != g.T and g.can_pay('{3}{R}{R}') and not g.dead():   # spree: untap all creatures + one more combat (+ {2}: +1/+0 and first strike if spare)
            g.pay('{3}{R}{R}'); g.hand.remove('Great Train Heist'); g.gy.append('Great Train Heist'); g.heist_T = g.T; g.stats['heist'] += 1
            for p in g.bf: p.tapped = False if g.is_cre_perm(p) else p.tapped
            if g.can_pay('{2}'):
                g.pay('{2}')
                for p in g.bf:
                    if g.is_cre_perm(p): p.tmp += 1; p.tags.add('fs_t')
                g.stats['heist_pump'] += 1
            return True
        if not first: return False
        if 'Combat Celebrant' in names and not getattr(g, 'exerted_T', -1) == g.T:        # exert as it attacks: untap all others, one more combat
            g.exerted_T = g.T
            for p in g.bf:
                if p.name != 'Combat Celebrant': p.tapped = False
                elif p in dec: g.exerted = [p]                              # exerted: it won't untap during our next untap step (30 Nov review)
            g.stats['celebrant'] += 1; return True
        if 'Raph & Leo, Sibling Rivals' in names:                           # untap one or two target attacking creatures, one more combat
            for p in sorted([p for p in atk if p in g.bf and p.name != 'Raph & Leo, Sibling Rivals'], key=lambda p: (p.name == g.cmd, pw(p)), reverse=True)[:2]: p.tapped = False
            g.stats['raph'] += 1; return True
        return False
    def ragavan_exile(s, g, o):
        """Their top card is exiled (gone from their library); we cast it after combat if its colours are ours and we can pay:
        a creature joins our board, a removal spell hits their best threat; anything else is just denied to them."""
        import threats
        while o.lib and o.lib[0] == '_answer': o.lib.pop(0)
        if not o.lib: return
        x = o.lib.pop(0); g.stats['ragavan_exiled'] += 1
        if threats.is_land(x) or not set(card(x)['ci']) <= set(g.ci) or not g.can_pay(card(x)['cost'] or '{0}'): return
        if g.is_cre(x): g.pay(card(x)['cost'] or '{0}'); q = g.enter(x); q.owner = o.k; g.stats['ragavan_cast'] += 1     # their card: dies into their graveyard
        elif g.REMOVAL.search(g.text(x)) and g.pod.answer(x): g.pay(card(x)['cost'] or '{0}'); g.stats['ragavan_cast'] += 1
    def kws(s, g, p, battalion=False):
        k = set()
        if p.token:
            if 'flying' in p.tags: k.add('flying')
        else:
            kw = ' '.join(card(p.name).get('kw') or [])
            for w in ('Flying', 'Trample', 'Menace', 'First strike'):
                if w in kw: k.add(w.lower())
            if p.name == 'Signal Pest': k.add('flying')                        # can't be blocked except by fliers / reach
            if p.name == 'Gingerbrute' and 'gb_t' in p.tags: k.add('unblockable')   # {1} paid this turn: only haste creatures can block it (30 Nov review: was free)
        if 'fs_t' in p.tags: k.add('first strike')
        k |= {t[3:] for t in p.tags if t.startswith('od_') and t != 'od_ds'}
        if battalion: k |= {'trample', 'no_token_block'}
        return k
    def v2_damage(s, g, atk, pw, mult, ds, battalion, dec):
        """Pod v2: each attacker goes at the opponent closest to death; that opponent blocks with its real untapped creatures.
        Phelia exiles one blocker for the turn. Before the floor every opponent is left at HOLD_LIFE or more."""
        al = g.alive()
        if not al: return
        if 'Phelia, Exuberant Shepherd' in [p.name for p in dec]:
            k0 = min(al, key=lambda x: g.life[x]); o0 = g.pod.opp[k0]
            if o0.creatures() - o0.tapped_n > 0: o0.blocked_n = getattr(o0, 'blocked_n', 0) + 1; g.stats['phelia_blink'] += 1
            else:
                own = next((q for n in ('Khan, Despot by Design', 'Solitude', 'Yuffie, Materia Hunter', 'Goblin Matron', 'Ranger-Captain of Eos', 'Pilgrim of the Ages') for q in g.bf if q.name == n and q not in atk and not (g.early() and s.ping_cost(g, n) >= min((g.life[k] for k in g.alive()), default=99))), None)
                if own: g.phelia_back = own.name; g.leave(own, to='exile'); g.stats['phelia_own'] += 1   # 30 Nov review: exiled, not put in the graveyard (no dies trigger)
        for o in g.pod.opp: o.blocked_n = getattr(o, 'blocked_n', 0) if 'Phelia, Exuberant Shepherd' in [p.name for p in dec] else 0
        plan = {k: 0 for k in al}; cmdd = {k: 0 for k in al}
        for p in sorted(atk, key=lambda p: pw(p), reverse=True):
            dmg = pw(p) * (2 if ds or p.tags & {'ds', 'ds_t', 'od_ds'} else 1)
            if dmg <= 0: continue
            live = [k for k in al if g.life[k] - plan[k] > 0] or al
            if p.name == 'Scourge of the Throne' and not p.token: live = [max(live, key=lambda x: g.life[x] - plan[x])]   # dethrone: at the player with the most life
            if p.name == 'Port Razer' and not p.token:
                rz = g.razer[1] if getattr(g, 'razer', (None,))[0] == g.T else set(); live = [x for x in live if x not in rz]
                if not live: continue
            if KILL_BLOCK and not ('indestructible' in p.tags):                 # 30 Nov: send it where no blocker kills it for free (if there is such a player)
                safe = [x for x in live if not g.pod.opp[x].kill_block(dmg, s.kws(g, p, battalion), p, dry=True)]
                if safe: live = safe
            k = min(live, key=lambda x: g.life[x] - plan[x])
            if p.name == 'Port Razer' and not p.token: g.razer = (g.T, (g.razer[1] if getattr(g, 'razer', (None,))[0] == g.T else set()) | {k})
            o = g.pod.opp[k]; kk = s.kws(g, p, battalion)
            if 'no_token_block' in kk:                                      # Legion Loyalist: creature tokens can't block
                saved = o.tok; o.tok = 0; thru = o.block(dmg, kk, g.life[k] - plan[k]); o.tok = saved
            else: thru = 0 if (KILL_BLOCK and o.kill_block(dmg, kk, p)) else o.block(dmg, kk, g.life[k] - plan[k])   # 30 Nov: their creature may block to kill
            plan[k] += thru * mult
            if thru > 0: p.hit_T = g.T                                        # connected (Ocelot Pride's lifelink check, Ragavan)
            if thru > 0 and p.name == 'Port Razer' and not p.token: g.razer_hit = (g.T, g.kz_n)
            if p.name == g.cmd: cmdd[k] += thru * mult
            if p.name == 'Skrelv, Defector Mite' and thru > 0:              # toxic 1: a poison counter; ten poison counters eliminate (not before the floor)
                g.poison[k] += 1; g.stats['toxic'] += 1
                if g.poison[k] >= 10 and not g.early(): g.life[k] = 0
            if p.name == 'Ragavan, Nimble Pilferer' and thru > 0:              # combat damage to a player: a Treasure, and exile their top card - we may cast it this turn
                g.enter('Treasure', token=True, tags=('treasure', 'artifact')); g.stats['ragavan_treasure'] += 1
                s.ragavan_exile(g, g.pod.opp[k])
            if thru > 0 and ('od_lifelink' in p.tags or (not p.token and ('Lifelink' in (card(p.name).get('kw') or []) or (g.on("Greymond, Avacyn's Stalwart") and human(p.name))))): g.gain_life(thru * mult)   # Greymond: Humans have lifelink (first strike + lifelink chosen)
            if p.name == 'Hope of Ghirapur' and thru > 0 and g.T >= 5 and p in g.bf:      # sacrifice after damage: that player can't cast noncreature spells until our next turn
                g.leave(p); g.hope_k = k; g.hope_T = g.T; g.stats['hope_sac'] += 1
        if g.on('Professional Face-Breaker') and any(d > 0 for d in plan.values()):    # creatures dealt combat damage to a player: a Treasure
            g.enter('Treasure', token=True, tags=('treasure', 'artifact')); g.stats['facebreaker_treasure'] += 1
        H = getattr(s, 'HOLD_LIFE', 1)
        for k, d in plan.items():
            if d <= 0: continue
            if g.early():
                d = min(d, max(0, g.life[k] - H)); 
                if d <= 0: g.stats['held_dmg'] += 1; g.ready_T = min(g.ready_T, g.T); continue
            g.life[k] -= d; g.lost_turn[k] += d; g.cdmg[k] += min(d, cmdd[k])
    def combat(s, g):
        more = s.one_combat(g, True); n = 0
        while more and not g.dead() and n < 5: more = s.one_combat(g, False); n += 1       # extra combats chain (Celebrant / Raph, Aurelia, Karlach, Port Razer)
        if getattr(g, 'phelia_back', None):                                # returns at the beginning of the next end step (its ETB fires again); it entered under our control -> a +1/+1 counter on PHELIA (30 Nov review: was put on the returned card)
            g.enter(g.phelia_back); g.phelia_back = None
            ph = next((p for p in g.bf if p.name == 'Phelia, Exuberant Shepherd'), None)
            if ph: ph.ctr += 1
        for p in [p for p in g.bf if 'warrior' in p.tags]: g.leave(p)
    def saga(s, g):
        """Urza's Saga, precombat main: chapter II from its second turn - {2},{T}: a 0/0 Construct (+1/+1 per artifact we control, a non-Human attacker);
        chapter III on its third turn - search for an artifact with mana cost {0} or {1}, put it onto the battlefield, sacrifice the Saga."""
        for p in [p for p in g.bf if p.name == "Urza's Saga"]:
            age = g.T - g.saga.get(p, g.T)
            if age >= 2:
                pick = next((n for n in (['Sol Ring', 'Mana Vault'] if g.n_lands() < 4 else []) + SAGA_PICK if n in g.lib and re.fullmatch(r'(\{[01]\})?', card(n)['cost'] or '')), None)
                g.leave(p); g.stats['saga_sac'] += 1
                if pick: g.lib.remove(pick); g.enter(pick); g.stats['saga_tutor'] += 1
            elif age >= 1 and not p.tapped and g.can_pay('{2}'):
                p.tapped = True; g.pay('{2}'); g.enter('Construct', token=True, p=0, t=0, tags=('creature', 'construct', 'artifact')); g.stats['saga_construct'] += 1
    def channel(s, g):
        """Sokenzan, Crucible of Defiance: channel {3}{R} (1 less per legendary creature we control), discard it - two 1/1 hasty Spirits: two more Winota triggers.
        Pilot: only with Winota on the battlefield, 4+ lands out, before combat."""
        if 'Sokenzan, Crucible of Defiance' not in g.hand or g.cmd_zone or not g.on(g.cmd) or g.n_lands() < 4: return
        legend = sum(1 for p in g.bf if not p.token and 'Legendary' in card(p.name)['type'] and 'Creature' in card(p.name)['type'])
        cost = '{%d}{R}' % max(0, 3 - legend)
        if g.can_pay(cost):
            g.pay(cost); g.hand.remove('Sokenzan, Crucible of Defiance'); g.gy.append('Sokenzan, Crucible of Defiance'); g.stats['sokenzan_channel'] += 1
            for _ in range(2): t = g.enter('Spirit', token=True, p=1, t=1, tags=('creature', 'spirit')); t.sick = False
    def end_step(s, g):
        for p in g.bf:                                                      # until-end-of-turn grants wear off (Winota's indestructible, Théoden's double strike, Karlach's first strike, Odric's keywords)
            if 'ind_t' in p.tags: p.tags.discard('indestructible')
            for t in TEMP_TAGS: p.tags.discard(t)
        for p in [p for p in g.bf if 'dashed' in p.tags]: g.leave(p, to='hand'); g.stats['ragavan_dash_back'] += 1   # dash: back to its owner's hand
        s.elixir(g)
        if sum(g.lost_turn) > 0 and getattr(g, 'speed', 0) < 4 and (g.on('Howlsquad Heavy') or getattr(g, 'speed', 0) > 0):   # start your engines: speed +1 a turn when an opponent lost life
            g.speed = getattr(g, 'speed', 0) + 1; g.stats['speed_up'] += 1
        super().end_step(g)
    def max_speed(s, g):
        """Max speed - {T}: add {R} for each Goblin we control (used before casting when there is something to cast; Howlsquad then does not attack)."""
        h = next((p for p in g.bf if p.name == 'Howlsquad Heavy' and not p.tapped and not p.sick), None)
        if not h or getattr(g, 'speed', 0) < 4 or not [c for c in g.hand if not g.is_land(c)]: return
        n = sum(1 for q in g.bf if 'goblin' in q.tags or (not q.token and 'Goblin' in card(q.name)['type']))
        h.tapped = True
        for _ in range(n): g.enter('Speed', token=True, sick=False, tags=('src', 'any', 'temp'))
        g.stats['max_speed_mana'] += n
    def facebreaker(s, g):
        """Professional Face-Breaker: sacrifice a Treasure - exile our top card, we may play it this turn (a land if we still have a drop, else cast it if we can pay)."""
        if not g.on('Professional Face-Breaker'): return
        for t in [p for p in g.bf if 'treasure' in p.tags]:
            if not g.lib: return
            drop = g.drops_used < 1 + g.bonus_drops
            if not drop and g.avail() - 1 < 2: return                    # decided BEFORE seeing the card (29 Nov audit: it peeked first and kept the Treasure on a land)
            g.leave(t); x = g.lib.pop(0)
            if g.is_land(x):
                if drop: g.hand.append(x); s.land_drops(g); g.stats['facebreaker_card'] += 1; continue
                g.stats['facebreaker_miss'] += 1; return                  # a land with no drop left: lost
            hold = 'Creature' in card(x)['type'] and g.early() and s.ping_cost(g, x) >= min((g.life[k] for k in g.alive()), default=99)   # 'may play': not a ping that eliminates before the floor
            if g.can_pay(card(x)['cost'] or '{0}') and not hold: g.pay(card(x)['cost'] or '{0}'); s.resolve(g, x); g.stats['facebreaker_card'] += 1
            else: g.stats['facebreaker_miss'] += 1
            return
    def main(s, g, second=False):
        if second: s.facebreaker(g); s.bomat(g); s.headliner(g)
        if not second: s.reinforce(g); s.timepiece(g)
        if not second: s.max_speed(g)
        if not second: s.channel(g)                                     # before the land drop would use Sokenzan as a land
        if not second: s.dash(g)
        super().main(g, second)
        if not second: s.saga(g); s.channel(g)
        q = next((p for p in g.bf if p.name == 'Quicksilver, Brash Blur' and 'ds' not in p.tags), None)
        if q and not second and g.can_pay('{4}{R}') and not [c for c in g.hand if not g.is_land(c) and g.can_pay(card(c)['cost'] or '{0}')]:
            g.pay('{4}{R}'); q.ctr += 1; q.tags.add('ds'); g.stats['quicksilver_power'] += 1      # power-up: +1/+1 counter and a double strike counter
    def bomat(s, g):
        """Bomat Courier: {R}, discard our hand, sacrifice it - the exiled cards to hand. Used once two+ are exiled and our hand holds at most one card."""
        b = next((p for p in g.bf if p.name == 'Bomat Courier'), None); ex = getattr(g, 'bomat', [])
        if not b or len(ex) < 2 or len(g.hand) > 1 or not g.can_pay('{R}'): return
        g.pay('{R}'); g.gy += g.hand; g.hand = list(ex); g.bomat = []; g.leave(b); g.stats['bomat_cash'] += len(ex)
    def headliner(s, g):
        """Stadium Headliner: {1}{R}, sacrifice - damage equal to our creatures to target creature: their best creature once we have 3+ creatures (tokens and the commander included)."""
        h = next((p for p in g.bf if p.name == 'Stadium Headliner'), None)
        if not h or not (g.pod and g.pod.v2) or not g.can_pay('{1}{R}') or g.count(g.is_cre_perm) < 3: return
        b = g.pod.best_threat({'creature'})
        if not b or b[0] < 4: return
        n = b[1].CMD if b[2] == b[1].CMD else b[2]; tough = 1 if n == 'token' else (int(card(n)['t']) if str(card(n)['t']).isdigit() else 1)
        if g.count(g.is_cre_perm) < tough: return          # damage = creatures we control: must reach its toughness
        g.pay('{1}{R}'); g.leave(h); b[1].remove(b[2]); g.stats['headliner_kill'] += 1
    def reinforce(s, g):
        """Reinforcements ({W}, instant): up to three creature cards from our graveyard on top - cast before combat while Winota is out and Humans are there (best Human ends on top)."""
        if 'Reinforcements' not in g.hand or g.cmd_zone or not g.on(g.cmd) or not g.can_pay('{W}'): return
        hum = sorted([c for c in g.gy if g.is_cre(c) and human(c)], key=lambda c: HIT_RANK.index(c) if c in HIT_RANK else 99)[:3]
        if not hum: return
        g.pay('{W}'); g.hand.remove('Reinforcements'); g.gy.append('Reinforcements')
        for c in reversed(hum): g.gy.remove(c); g.lib.insert(0, c)
        g.stats['reinforce'] += len(hum)
    def elixir(s, g):
        """Elixir of Immortality ({2}, T): gain 5; it and our graveyard shuffle into the library - used at end of turn once four Humans are in the graveyard (or the library runs low)."""
        e = next((p for p in g.bf if p.name == 'Elixir of Immortality' and not p.tapped), None)
        if not e or not g.can_pay('{2}'): return
        if sum(1 for c in g.gy if g.is_cre(c) and human(c)) < 4 and len(g.lib) > 15: return
        g.pay('{2}'); g.bf.remove(e); g.gain_life(5); g.lib += g.gy + ['Elixir of Immortality']; g.gy = []; g.rng.shuffle(g.lib); g.stats['elixir'] += 1
    def timepiece(s, g):
        """Perpetual Timepiece: {2}, exile it - shuffle the Human creature cards in our graveyard into the library (once three are there). The mill ability is never used (it could bin Humans)."""
        t = next((p for p in g.bf if p.name == 'Perpetual Timepiece'), None)
        if not t or not g.can_pay('{2}'): return
        hum = [c for c in g.gy if g.is_cre(c) and human(c)]
        if len(hum) < 3: return
        g.pay('{2}'); g.bf.remove(t)
        for c in hum: g.gy.remove(c); g.lib.append(c)
        g.rng.shuffle(g.lib); g.stats['timepiece'] += len(hum)
    def opp_turn(s, g, k):
        """Smothering Tithe: the opponent draws (each turn) - pays {2} if its mana allows about half the time, otherwise we get a Treasure."""
        for _ in range(sum(1 for p in g.bf if p.name == 'Smothering Tithe')):
            o = g.pod.opp[k] if g.pod and g.pod.opp else None
            if o is not None and o.mana() - o.spent >= 2 and g.pod.rng.random() < 0.5: o.spent += 2; g.stats['tithe_paid'] += 1
            else: g.enter('Treasure', token=True, sick=False, tags=('treasure', 'artifact')); g.stats['tithe_treasure'] += 1
    def upkeep(s, g):
        if getattr(g, 'exerted_T', -9) == g.T - 1:
            for p in getattr(g, 'exerted', []):
                if p in g.bf: p.tapped = True; g.stats['celebrant_exerted_skip'] += 1   # exert: stays tapped through this untap step
        if g.on('Grand Abolisher') or g.on('Myrel, Shield of Argive'): g.stop_p = 0
        else: g.stop_p = g.prof['stop']
    KEY_SPELLS = ["Angrath's Marauders", 'Blade Historian', 'Combat Celebrant', 'Captain Jean-Luc Picard', 'Myrel, Shield of Argive', 'Linvala, Keeper of Silence', 'Archon of Emeria']
    def wipe_keep(s, g, n=1):
        """Single-target protection on a wipe saves Winota first, then the best other creatures."""
        cres = sorted([p for p in g.bf if g.is_cre_perm(p)], key=lambda p: (p.name == g.cmd, p.name in s.KEY, s.token_power(g, p)), reverse=True)
        return cres[:n]
    def engine_target(s, g): return next((p for p in g.bf if p.name == g.cmd), None)
    def cmd_shield(s, g):
        """Mother / Giver of Runes and Skrelv give Winota protection each turn; Alseid does it once."""
        if any(p.name in ('Mother of Runes', 'Giver of Runes', 'Skrelv, Defector Mite') and not p.sick for p in g.bf) and g.rng.random() < .7: return True
        a = next((p for p in g.bf if p.name == "Alseid of Life's Bounty"), None)
        if a and g.rng.random() < .7: g.leave(a); return True
        return False

MOD = Winota()
def run(deck, cmd, N=4000, seed=1, mode='gold'): return core.run(deck, cmd, MOD, N, seed, mode)

if __name__ == '__main__':
    d, c = core.load(sys.argv[1] if len(sys.argv) > 1 else 'winota_v2')
    for mode in ('gold', 'disrupt', 'pod'):
        K, ST = run(d, c, 3000, 11, mode)
        print(mode, 'T6', core.cum(K, 6), 'T8', core.cum(K, 8), 'T10', core.cum(K, 10), 'T12', core.cum(K, 12), core.podwin(K) if mode == 'pod' else '', {k: round(v, 2) for k, v in ST.items()})
