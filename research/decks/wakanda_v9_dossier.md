# Wakanda v9: certification, win routes and commander denial (2026-11-25, commit f60bee5)

All numbers here are diagnostics on the corrected engine. None of them count as competitive evidence, because the gate is still blocked by the opponent-model limits in section 1.

## 1. Certification (A0.0)

**Result:** 100/100 slots and 81/81 distinct cards certified. 188 fixtures pass. All 10 deliberate-breakage mutations are caught.

**Ledger:** `cert/ledger_wakanda_v9.json`. It holds one ruling per Oracle clause, each with a code reference and the fixtures that test it.

**Gate:** BLOCKED. Seven clauses depend on things the abstract opponent model never does. Until the owner accepts these or the model is extended, competitive runs stay blocked (`cert/owner_policy.json`).

| Card | Clause the model can't act on | Why |
|---|---|---|
| The One Ring | Protection from everything | Opponents never damage us directly; our death is the measured clock |
| Flare of Fortitude | "Your life total can't change" | Same reason |
| Chimil, the Inner Sun | Our spells can't be countered | Opponents never counter our spells |
| Veil of Summer | Our spells can't be countered | Same reason |
| Akroma's Will | Mode 2: indestructible and protection from each colour | Answers during our combat are a typeless stop |
| Brightglass Gearhulk | First strike | Opponents never block or fight our creatures |
| Stonehewer Giant | Vigilance | Opponents never attack us |

**Limitation:** the same author wrote the engine and the rulings. This is not an independent review.

## 2. Defects found and fixed

| Defect | Effect on Wakanda win by T8 |
|---|---|
| Stoneforge Mystic tutored twice (shared ETB rule plus the deck handler) | about +11 points |
| Hexproof or protection counted as stopping "destroy all"; one-target saves counted as saving the whole board | about +4 points |
| Wipe "one-target save" kept an Equipment instead of T'Challa | about −2 points |

Life is now charged for pain lands, Ancient Tomb, Horizon Canopy, fetches, shocks, Sylvan Library and The One Ring. These cost about 5 life per game in total, and no game was lost to them.

The remaining fixes are rules accuracy: The One Ring, Sylvan Library, Chimil, Cloud, Mox Amber, Fellwar Stone, Command Tower, Veil of Summer, the land rules and the Vanquish the Horde pilot rule. The full list is in the commit message.

**Corrected Wakanda v9** (1,000 games):

| | Win by T8 | Pod win |
|---|---|---|
| Before the fixes | 47.9 | 60.8 |
| After the fixes | 36–39 | 54–56 |

Every earlier Wakanda number from v6 onward was inflated by the Stoneforge bug.

## 3. Win routes (A0.W)

**Primary route:** T'Challa equipment voltron, killing with combat and commander damage. It accounts for 81% of wins.

**Secondary route:** poison, through Grafted Exoskeleton on T'Challa. It accounts for 19% of wins. It needs a different card and a different damage threshold, but it uses the same carrier. It has the same weakness as the primary: remove T'Challa and both routes stop.

**Commander-independent route:** Cloud, Puresteel Paladin, Gearhulk or a token carrying the Equipment. In normal games it delivers almost no wins (under 1%).

**Status: WIN_ARCHITECTURE_INCOMPLETE.** The routes are distinct, but they are not resilient to losing the commander.

## 4. Commander denial (A0.C)

These are labelled artificial interventions (1,000 games each):

| Scenario | Win by T8 | Pod win | Games we ever kill |
|---|---|---|---|
| Normal pod (T'Challa removed 0.45 times per game) | 36% | 54 | 98% |
| T'Challa forced off on turn 5 | 22% | 47 | 98% |
| T'Challa never available | 3% | 15 | 56% |

The deck depends almost entirely on T'Challa. Without him, the backup carriers win slowly and rarely.

## 5. Next decisions

1. **Owner:** accept the 7 model-limited clauses for comparisons, or have the opponent model extended first. The extension would add opponent damage to our life, counterspells against our spells, and blocks.
2. **Design:** find a real commander-independent secondary route for Wakanda. One example is a second big carrier that tutors its own Equipment. Any candidate must be certified before it is scored.

## Update 2026-11-26: v13, seat-aware turn-6 rule, second-route search (A0.W)
- Owner rule confirmed: nobody may be eliminated until every player has had turn 6. Modelled by seat (random 1-4): seat 4 may kill on its own turn 6, seats 1-3 from turn 7. Fixtures POLICY-seat-*.
- Engine fix: living-weapon Germs (0/0 tokens) were never allowed to attack even when equipped (base.attackers). Fixture GERM-attacks.
- v13 routes (pod model, 1000 games): wins by T'Challa 98%, other carriers 2%. Diagnostic with T'Challa never available: pod win 10.2%, win by T8 2.8%.
- Candidate secondary route: Kaldra Compleat Germ + Super State (14/14 flying, first strike, trample; Super State copies the hit to every opponent). Legal trace fixture ROUTE2-kaldra-superstate (kills all three on turn 8 with T'Challa unavailable) and ROUTE2-kaldra-hold-early.
- Package screen vs v13 (800 paired games, cut Reprieve first): Kaldra -1.0, +Ardenn -0.3, +Memorial -0.6, +Captain -0.7, +Skyhunter -0.8, +Danitha -1.1, +Batterskull -2.0, Ardenn alone -0.8, Batterskull alone -1.3. None positive, none confirmed.
- Pilot pivot (tutors fetch Kaldra once T'Challa has been answered): -1.25 [-2.33, -0.16]; no help.
- v13 + Kaldra with T'Challa never available: pod win 12.8% (v13 10.2%). The backup is real but weak.
- Status: WIN_ARCHITECTURE_INCOMPLETE. No certified second-route package beats v13 under the 14-situation gate. v13 (and v12) are nonconforming under A0.W; residual trade-off sent to the owner for review.
- Owner suggestion (26 Nov): Storm, Queen of Wakanda as route B. Paired 2000 games vs v13: Storm for Reprieve -1.31 [-1.92, -0.69]; Storm + Kaldra for Reprieve + Talisman -2.71 [-3.99, -1.43]. With T'Challa never available Storm's list wins 10.2% (same as v13): she takes over wins other carriers already made, she does not add new ones. Not adopted; owner chose option A (keep v13) as the leading consideration.

## Update 2026-11-26: pod model v2 (opponents' threat boards) - owner: removal and wipes must count as control
- threats.py: Krenko / Sephiroth / Y'shtola play the non-interaction part of their real Forge lists on public boards; damage to us (and each other) comes from those boards. Our instant removal (pod.window), sorcery removal, wipes and edicts hit named pieces; opponents answer each other (cross removal, wipes when a board is out of hand). Pod win = we eliminate the table before we are eliminated. 13 fixtures (V2-*).
- Calibration (POLICY=0): a lands-only dummy dies at median turn 9 (Forge games with real decks: median 10).
- v13 under v2: win by T8 ~24%, pod win ~56%, eliminated in ~39% of games.
- Sensitivity: Krenko never cast -> deaths 0.40 -> 0.35; Krenko's whole board inert -> 0.19; no opponent threats -> 0.00. The pod's lethality is the wide Goblin board (Kreat, Coat of Arms, Shared Animosity, token makers), not the commander alone.
- Removal vs an empty slot (1500 paired games): Swords -0.20, Dispatch -0.23, Force of Vigor -0.30, Vanquish (old rule) -0.30, Generous Gift / Beast Within -0.47, Portal to Phyrexia +0.83. Packages: 3 removal -1.6 / -0.9 (looser pilot), 6 removal -3.3 / -2.4. Vanquish with a v2 wipe rule (cast when opponents' creatures >= 8 and >= 2x ours): -1.0 (cast in 8% of games).
- Why: one copy is cast in 10-14% of games; the other opponents already answer Krenko; the pod casts ~0.5 wipes a game that hit every board; Krenko's army also damages the other two opponents, which speeds our kill. Removal displaces speed.
- Limits: Propaganda / Ghostly Prison tax not modelled; opponents' targeting between themselves is a split rule; opponents' blocks against us remain abstract; Sephiroth and Y'shtola deal little damage in this model (Krenko dominates) - needs real-game calibration.
- Owner's account of real games (26 Nov) added as POL=seb: Propaganda / Ghostly Prison tax ({2} per attacker into Y'shtola), Krenko answered on sight the first time he lands by turn 6 (70%), Sephiroth left alone to build until turn 9 and never answers Krenko; Sephiroth now recurs every recursive body and draws off deaths.
- v13 under POL=seb: win by T8 20.9%, pod win 50.7%, eliminated 44%. Vs an empty slot: Reprieve +1.03, Force of Vigor +0.53, Swords +0.33, Generous Gift +0.03, Portal +0.27, Vanquish -0.23; 3-removal package -1.4, 6-removal -3.2. Removal now hits Sephiroth's engine most, but the elimination rate does not move (0.44 -> 0.44 / 0.46). v13 unchanged.
- 26 Nov: opponents now block with their real untapped creatures (attackers stay tapped, fliers/reach, menace, trample, chump deaths drain). 14-situation test re-mapped to v2 uncertainties (Krenko handicap, Sephiroth left alone, open politics, attack focus, cross damage, replacement speed, pace, focus, our answer threshold). v12 -> v13 re-checked: ADOPT, robust in all 14 (base +4.3; weakest 'fast pod' +1.8 [0.11, 3.49]). v13: win by T8 23.2%, pod win 48.5%.
- 26 Nov speed layer (fastrun.py): chunked cached parallel runs. On the new chunked shuffles, v12 -> v13 at 2000 games was positive in all 14 situations but three ranges dipped below zero (noise); at 6000 games ADOPT, robust in all 14 (base +4.59 [3.61, 5.57], weakest 'open politics' +2.31 [1.34, 3.28]). Lesson: 2000 games is too few for close calls - use 6000 now that cached games make it cheap (559 s for the whole 14-situation test).
- Known minor issue: about 1 game in 1000 can differ between a fresh process and a pool worker (some order-dependent state not yet found). Cached chunks freeze results, so reruns are consistent.
