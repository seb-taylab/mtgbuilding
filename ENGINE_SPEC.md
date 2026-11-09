# ENGINE_SPEC — generic Commander engine (L2–L4)

Status: design, 2026-11-09. Owner skill: `mtg-deck-architect` §8. Build it in the order in §10. Each milestone has an acceptance test, and nothing moves on until the test passes.

## 1. Purpose and non-goals

**Purpose:** a Monte Carlo simulator of 4-player Commander games that is good enough to *compare deck versions*. It answers "does swap X make this deck win faster or more often against this pod?", with paired seeds and a noise bar.

**Non-goals:**
- It is not a full rules engine or a rules judge (the `mtg-judge` skill does that).
- No priority-perfect stack, no layer-perfect continuous effects beyond §4, no politics deals, no hidden-information bluffing.

**Every simplification is written down (§4).** A card that depends on an unmodelled rule is flagged `unmodelled`, and its screen result is suppressed. It never gets a number.

## 2. Architecture

```
engine/
  state.py      GameState, Player, Permanent, zones, event log
  cards.py      loads library/cardlib.json + library/hand.json (plug-ins); Card view by oracle_id
  mana.py       sources, colours, restrictions, cost solver, reducers, tax
  turn.py       turn structure and phase loop
  combat.py     attacks, blocks, damage steps, keywords
  sba.py        state-based actions, commander zone moves
  respond.py    response hooks (the stack abstraction, §4.2)
  handlers/     one module per primitive group (mana, cards, board, combat, interaction, protection, life, triggers)
  plugins/      hand-written card behaviours keyed by oracle_id (only where the primitive vocabulary can't express a card)
  modules/      L3 win routes: voltron, wide, drain, spellslinger, combo, altwin
  policy.py     Pilot: POLICY knobs + decision functions (one Pilot per player)
  agents/       L4 opponent decks + their policies; archetype-curve fallback
  run.py        run(deck, table, N, seed, mode) -> Results
tools/sweep.py  staged screens, control arm, role-matched swaps, coverage report
tests/          unit (rules), golden games, property tests, regression
```

### 2.1 State model
- `GameState`: `players[4]`, `turn`, `active`, `rng` (one `numpy.random.Generator` per game, seeded from `(seed, game_index)`), `log` (an optional event list for debugging and golden tests).
- `Player`:
  - `life=40`; `poison`; zones (library, hand, battlefield, graveyard, exile, command); `commander_ids`.
  - `cmd_cast_count[cmd]`: for tax, CR 903.8.
  - `cmd_damage_taken[(owner, cmd)]`: CR 903.10a.
  - `land_played`; `mana_pool`; `flags` (monarch, initiative, has_lost).
- `Permanent`:
  - Identity: `oid`, `card`, `owner`, `controller`, `timestamp`.
  - Status: `tapped`, `summoning_sick` (CR 302.6), `phased_out` (CR 702.26), `face_down`.
  - Values: `counters{}`, `attached_to`, `damage`.
  - Tokens: `is_token`, `token_template`.
  - `is_commander`.
- **Card conservation invariant:** every non-token card is in exactly one zone at every SBA check (property test).

### 2.2 Card view
`Card(oracle_id)` exposes `name, ci, type, mv, cost, p, t, keywords, prims, conf, plugin`. A plug-in, where present, overrides or extends the primitives for that card. Modes (MDFC, adventure, channel, cycling) are separate `Mode` objects, and the Pilot chooses a mode.

## 3. Handler contract (L1 → L2)

Every primitive in the library maps to exactly one handler module that implements some of:

```python
def cast_cost(state, card, mode) -> Cost                 # cost changes (reducers, tax, alt costs)
def on_resolve(state, card, ctx) -> None                 # spells, ETB
def static(state, perm) -> list[Modifier]                # continuous effects (§4.1 layers)
def activations(state, perm) -> list[Action]             # activated abilities the Pilot may use
def triggers(state, perm, event) -> list[Effect]         # triggered abilities (event bus)
def respond(state, perm_or_card, threat) -> Response|None  # response hooks (§4.2)
RULES = ['CR 702.26', ...]   # rules the handler implements
SIMPLIFIES = ['...']          # stated simplifications, surfaced in reports
```

- **Unhandled primitive:** the card enters as its body (or does nothing if it's a spell). The game records `unmodelled_used[card]+=1`, and the sweep tool suppresses that card's delta.
- **Parser params are the handler's input.** The handler never re-reads oracle text, with one exception: plug-ins may.
- **Who benefits (parser 1.6):** every effect record gets `beneficiary ∈ {you, opponent, each_player, target_player}`. Symmetric gifts ("you and target opponent each draw three") feed opponents through the gift modifier (skill Gate 8), not our own draw.

## 4. Rules coverage

| Area | Modelled | Simplified | Excluded |
|---|---|---|---|
| Turn structure | Untap (phasing first, CR 502.1), upkeep, draw (the first player skips the turn-1 draw unless the house rule says otherwise), main 1, combat, main 2, end, cleanup (max hand size 7, CR 402.2) | Upkeep and end-step triggers batched per step | Mana burn, split second |
| Mana | Colours, colourless, restrictions ("only artifact spells", "can't cast nonartifact"), reducers by scope, tax, convoke and improvise as cost options, treasures | Greedy cost solver with colour reservation (§5) | Hybrid/Phyrexian optimisation beyond the cheapest legal payment |
| Casting | Sorcery and instant timing, flash, commander from the command zone with tax (CR 903.8), alternative costs (free spells), modes | Instants cast only through response hooks or the Pilot's end-of-turn window | Copying with new targets beyond the simple case |
| Combat | Attack any opponent or planeswalker; blocks; first strike and double strike damage steps (CR 510.4); trample (incl. with deathtouch, CR 702.19c); flying/reach; menace; unblockable; vigilance; lifelink; deathtouch; indestructible; extra combats | Blockers chosen by the defending agent's policy (§7); damage assignment order collapsed to the best assignment | Banding, provoke, lure-style forced blocks beyond "must be blocked" |
| Commander rules | 40 life; command-zone replacement choice on death/exile/hand/library (CR 903.9a/b); tax; 21 combat damage per commander (CR 903.10a); partner / Background pairs | — | Companion (rules supported later; flagged) |
| Continuous effects | Layer 7 P/T order: CDA/base → set → modifications and counters → switching (CR 613.4); keyword grants; "loses all abilities" (layer 6) | Layers 1–5 collapsed: copy = template of the copied card; control change = controller field | Full dependency ordering |
| Replacement effects | Doublers (tokens, counters), "enters with counters", commander-zone replacement, regeneration (CR 701.15), indestructible | One replacement per event, controller's choice order | Chains of more than two replacements |
| Triggers | Event bus: ETB, LTB, dies, attacks, blocks, combat damage to a player, cast, upkeep, end step, landfall, lifegain | APNAP order simplified to active-player-first then table order; no trigger stacking tricks | "Whenever a player chooses" style |
| Stack | Response hooks (§4.2) | Not a full priority loop | Stack tricks beyond the hooks |
| Protection | Hexproof, shroud, ward (tax paid or the removal fizzles), protection from X (targeting, blocking, damage), phasing (CR 702.26: stays on the battlefield, attachments phase too, no ETB), flicker (CR 400.7: new object, attachments fall off, counters lost, summoning sick, ETB re-fires), indestructible, regeneration | Ward paid automatically if affordable | — |
| SBA (CR 704) | 0 life, 10 poison, 21 commander damage, 0 toughness, lethal damage, legend rule, aura without a legal object, +1/+1 and −1/−1 annihilation | Checked after each resolution and each combat damage step | — |
| Combos | Spellbook combos present in the deck are detected; when all pieces and mana are available, the game ends (win) if the house rules allow the combo. 2-card infinites are forbidden by house rule, so their presence is a Gate 7 failure, not a win | Assembly = all pieces on battlefield or castable this turn | Loop execution step by step |
| Politics | Targeting policy (skill Gate 9.4); archenemy pressure; no kingmaking | Deals and table talk excluded | — |
| Alt wins | Library-out (Thassa's Oracle family), life-total, counters | Treated as a module (§6) | — |

### 4.1 Continuous-effect evaluation
Compute P/T on demand: base (or CDA) → set effects by timestamp → modifications (anthems, equipment, auras, until-end-of-turn) → counters → switching. Cache per permanent and invalidate on any board change. Keyword grants are evaluated the same way.

### 4.2 Response hooks (the stack abstraction)
Instead of a priority loop, the engine opens a response window at fixed hooks. Each window asks every player's Pilot in APNAP order, and each Pilot may cast at most one instant or ability per window. The resolution is computed after all responses.
- **On a targeted removal / edict / wipe:** the target's controller may phase, flicker, hexproof, indestructible or counter.
- **On a commander or engine cast:** an opponent may counter (from the agents' interaction).
- **On declare-attackers and after blockers:** the attacker may use a trick; the defender may use fog / removal.
- **On a lethal attack (kill turn):** the defender's "answer" (agents: removal or fog; profile: the kill-turn answer rate).
- **End of the opponent's turn:** instant-speed draw / tutor / flash creatures.

## 5. Mana solver
- Sources are enumerated each time a payment is needed: lands, dorks (not summoning sick), rocks, treasures, rituals in hand, and convoke/improvise bodies.
- Payment is greedy: generic is paid last, and restricted mana (Vibranium-type) is spent only on legal spells. Colours keep a reservation for the Pilot's next planned spell this turn.
- Unit test cases: Vibranium can't pay for a nonartifact spell; Ancient Tomb gives {C}{C}; Lush Portico doesn't tap the turn it enters.

## 6. Win-route modules (L3)
A module supplies three things: (a) the extra handlers its plan needs, (b) a policy fragment (attack and sequencing), and (c) its kill check and reported metrics.

| Module | Kill checked by | Metrics |
|---|---|---|
| voltron | Commander damage ≥21 or life ≤0 from one carrier; equipment and aura stacking | Carrier power on the kill turn; turns to assemble |
| wide | Total combat damage through blocks with anthems and overruns | Tokens on the kill turn; wipe recovery |
| drain | Each-opponent life loss from death, ETB and lifegain triggers; sac-outlet loops (finite) | Drain per turn; deaths per turn |
| spellslinger | Spell-cast triggers (burn and drain), copies, cost reducers | Spells per turn |
| combo | Spellbook assembly (allowed combos only) | Assembly turn distribution |
| altwin | Card-specific checks | Assembly turn |

## 7. Pilot and agents (L4)
- **Pilot** (our deck): the POLICY dict from the skill (mulligan, cast order, hold interaction, tutor priority, equip priority, attack target, passage use, sinks last). It always takes the earliest available win. Every knob is tested one at a time on fresh seeds (skill pilot tuning protocol).
- **Agents** (opponents) are real decks run on the same engine, each with an archetype policy (aggro / aristocrats / control). They choose blocks, removal targets (fastest threat first, else our live highest-value permanent), and when to hold up interaction.
  - **Removal finally has a value:** an agent killed earlier delays the table clock.
  - **Fallback:** when a pod list is unknown, use archetype curves (`opp_sim.py`) and label the result `assumed`.
- **Blocks:** the defending agent chump-blocks when an attack would be lethal for it (life or commander damage). Otherwise it blocks only when it kills the attacker or trades favourably, and it never blocks into deathtouch with something valuable.

## 8. Runs, results, determinism
- **Modes:**
  - `goldfish`: 3 × 40-life passive opponents.
  - `disruption`: the skill §2 profile, injected events.
  - `pod`: the profile, or agents when available.
  - `backup`: primary kill pieces removed.
  - `cmdout`: commander removed twice by T6.
  - `table`: agents.
- **Results JSON:** `{deck, version, engine_version, parser_version, mode, N, seed, kill_turn_hist, win_by{T8,T10,T12,T14}, paired_ref, se, unmodelled_used, stats{...}, simplifications[]}`.
- **Determinism:** the same `(deck, table, mode, N, seed)` always gives identical results, which a CI test enforces. Paired comparisons share seeds; re-tests use fresh seeds.
- **Performance target:** ≥500 games/s per core in CPython for a typical deck (profile before optimising). `multiprocessing` splits by seed blocks; results merge deterministically.

## 9. Tests
1. **Rules unit tests** (each cites its CR):
   - Phasing keeps equipment attached and doesn't re-fire ETB.
   - Flicker drops equipment, re-fires ETB, and the creature is summoning sick.
   - Double strike plus first strike damage steps.
   - Trample with deathtouch assigns 1 per blocker.
   - Commander damage counts only combat damage from that commander, and survives zone changes of the commander.
   - Tax increments only on casts from the command zone.
   - Legend rule.
   - Lifelink.
   - Indestructible survives destroy but not exile or −X/−X.
   - Ward fizzles the removal when unpaid.
   - Vibranium restriction.
   - Max hand size 7 at cleanup.
   - The first player skips the draw.
   - Hexproof versus edicts: the edict still works.
2. **Golden games:** scripted libraries with exact expected outcomes (turn of kill, life totals).
3. **Property tests:** card conservation; no negative mana; no permanent in two zones; tax is never negative.
4. **Regression set** (`regression/regression.json`): every engine change re-runs all decks, and drift beyond the noise bar blocks the merge until explained. Starting deck: Wakanda v4.1.
5. **Parser quality:** 20-card spot-check per class each parser version (skill §8 quality gate).

## 10. Build order (milestones and acceptance)

| # | Milestone | Acceptance |
|---|---|---|
| M0 | Repo hygiene: `pyproject`, `pytest`, `ruff`, CI that runs tests on every commit | `pytest` green; deterministic-seed test passes |
| M1 | State, zones, turn loop, land drops, mana solver, casting permanents, commander from the command zone with tax | Vanilla 37-land deck: land-drop curve matches the hypergeometric expectation within 1 point at T1–T8 |
| M2 | Combat, keywords, SBA, commander damage, response-hook skeleton | All §9.1 rules tests pass |
| M3 | Handlers for every primitive Wakanda v4.1 uses, plus plug-ins ported from `engine/oneoff_wakanda/sim_r3.py` (T'Challa, Shuri, Hulkbuster Armor, Kuldotha Forgemaster, Great Mound, Shuri's Fabricator, Dawnsire, Storm, Bast, Rogue's Passage, Ironsoul Enforcer, Retrofitter Foundry, Akroma's Will, and the rest of its hard-coded cards) | **Goldfish T10 = 82.6% ± noise bar** on fresh seeds (12,000 games) |
| M4 | Disruption profile injection, targeted removal, wipes, artifact wipes, protection responses | **Disruption T12 = 72.8% ± noise bar**; pod-profile T12 ≈ 73% |
| M5 | `tools/sweep.py`: staged screens, control arm, role-matched swaps, per-type and universe coverage report, unmodelled suppression | Re-run the Wakanda land and spell sweeps; same verdicts (no swap clears the bar) |
| M6 | Agents: Krenko, Sephiroth, Y'shtola as decks (EDHREC average lists trimmed to B3) with archetype policies; removal valuation | Agent table win curve within 1 turn of the archetype curves (median T10), or the difference explained |
| M7 | Wide + drain modules, with Lathril as regression deck #2 | Lathril numbers stable across two fresh-seed runs; engine regression green |
| M8 | Spellslinger + combo modules with Maralen; parser 1.6 (beneficiary field, doubler/copy tightening) | Regression green; coverage report shows blue ≥70% |

## 11. Risks and how they're contained
- **Pilot weaker than a human:** policy knobs, one-at-a-time tuning, and a "don'ts" list in the pilot guide. Results compare versions under the same pilot, never absolute strength.
- **Parser false positives:** spot-check gate; hand-verified records override; suppression when unmodelled.
- **Rules gaps:** this §4 table is the contract. Anything outside it is `unmodelled`, never zero.
- **Overfitting to the model:** fresh seeds, control arms, calibration against real games (L5), and the noise bar.
- **Speed:** profile first; vectorise the mana solver and combat math; multiprocessing by seed blocks.
