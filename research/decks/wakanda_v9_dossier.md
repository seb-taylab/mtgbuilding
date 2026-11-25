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
