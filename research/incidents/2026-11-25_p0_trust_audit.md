# P0 trust audit — 2026-11-25 (commit 971583c)

Mode: TRUST AUDIT (v9 charter A2). Question: can today's engine be trusted for adoption?

## 1. Mana Vault (owner-reported incident)
- **Reproduced in history.** Before commit 341bb72 (Wakanda v6), Vault untapped every turn.
  - Affected: Winota ≤ v5, Vivi ≤ v5 and Korvold searches.
  - Every later version was re-searched on the fixed engine. Winota v8: "Mana Vault kept, no swap passed".
  - Not re-opened: structural choices made before the fix (e.g. Winota land count).
- **Current engine.** Vault taps once for {C}{C}{C} and then stays tapped.
  - Was a name list, now an Oracle-text rule (`NOUNTAP`).
  - The optional {4} upkeep untap is never paid. Pay 4 to get 3 has no gain without untap synergies, and none are in our lists.
  - Not modelled: the 1 draw-step damage (our life is not tracked; opponent clock only).
- **Fixtures:** 7, all pass. Mutation "untaps every turn" is caught (8 turns = 24 mana, expected 3). Mutation "colourless is wild" is caught.

## 2. Turn-6 elimination rule (interpretation A)
**Defect found (material).**
- An early kill was re-timed to T6 for pod win, with no waiting turns played.
- The engine could eliminate single opponents before T6.
- The measured opponent clock eliminated us before T6 in 3/46 calibration games.

**Exposure, share of kills ready before T6:**

| Deck | Ready before T6 |
|---|---|
| Winota | 25% |
| Vivi | 14% |
| Wakanda | 0.4% |
| Landfall | 0.5% |

**Fix:**
- Nobody is eliminated before FLOOR=6. Voluntary damage is held back: Wakanda and Landfall leave each opponent ≥1 life, Winota ≥2 (Khan's ping), Vivi ≥10 (spell pings).
- Casts or flashbacks whose mandatory pings would eliminate someone are skipped.
- Any remaining early elimination is a policy failure scored as no win.
- Opponents follow the rule too: their clock is floored at T7.
- Readiness turn is recorded separately (`ready_T`).

**Fixtures:** 7, all pass. Mutations caught: "no policy", "floor = 0".

**Effect, 1,000 games, seed 7:**

| Deck | Legacy T8 / pod win | Policy T8 / pod win | Policy failures |
|---|---|---|---|
| Wakanda v9 | 48.9 / 61.7 | 47.9 / 60.8 | 0 |
| Winota v9 | 79.9 / 81.3 | 79.9 / 84.6 | 0 |
| Vivi v9 | 72.6 / 77.6 | 72.4 / 79.5 | 0 |
| Landfall v9 | 46.4 / 68.1 | 46.4 / 68.5 | 0 |

A naive pilot that held opponents at 1 life produced 9–17% policy failures for Winota and Vivi. The buffers above remove them.

## 3. Invalidated / re-run
- Voided: r21 searches for Vivi and Landfall, which ran on legacy timing (results/void_policy).
- Re-run on the fixed engine: Wakanda v8→v9 and Winota v8→v9 adoption checks, and new r22 searches for Vivi and Landfall.
- Wakanda v9 and Winota v9 stay printed pending re-confirmation. The policy change is small for both, but the gate decides.

## 4. Known gaps, not fixed (queue)
- **Opponents are abstract.** No sacrifice/edict effects against our board, so the Sephiroth matchup is unmodelled. Our life total is not tracked.
- **Partial cards:**
  - Cloud: trigger doubling not modelled.
  - Test of Conviction: the opponent's card is not charged.
  - Lotus Petal: may be spent before a land.
- **Exact turn-6 boundary** (round 6 vs each player's 6th turn) is not configured per seat. Current rule: the deck's own turn 6.
- **No independent rules oracle.** Fixtures were written from the Oracle text, by hand.
