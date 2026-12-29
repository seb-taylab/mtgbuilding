# Roadmap status — 2026-12-29

Universe: **32,654** Commander-legal cards (31,408 non-land, 1,223 non-basic lands).

| Layer | Done when | Status |
|---|---|---|
| L1 Card-effect library | **Non-land cards playable ≥70%**: ≥1 handler-backed primitive from a class that passed its 20-card spot-check (tags, keyword-only bodies and lands don't count); full clause-level coverage measured once L2 handlers exist | **Parser 1.8: 21,876 / 31,157 = 70.2% playable ✅ (bar met, thin margin: ~60 cards).** Any tag or effect: 71.7%. Lands: 1,132 mana-coded, 412 with a utility effect. Per-face modes for 840+ multi-face cards. Not yet spot-checked (coded, not counted): vehicle, copy_spell, proliferate. Next L1 gate is clause-level coverage once L2 handlers exist. The old 71% figure counted tags and lands — retired |
| L2 Generic engine | Reproduces every regression deck within the noise bar | Not started. Stopgap: `engine/oneoff_wakanda` |
| L3 Win-route modules | Voltron · tokens · drain · spellslinger · combo · alt-win | Voltron (one-off) |
| L4 Opponent agents | Pod win from agents | Archetype curves (`opp_sim.py`); removal unvalued |
| L5 Calibration | Pod `calibrated` = real lists + ≥20 logged games (statuses: assumed / partial / calibrated) | **assumed** (EDHREC lists); logs/games.csv ready |
| L6 Deck builder | Builds the best deck for given conditions + theme (BUILDER_SPEC.md) | Designed; manual today via the skill's gates |

## Next steps (demand-driven)
1. L1 hardening (small): spot-check vehicle / copy_spell / proliferate; add a `who` field to burn/discard/counterspell (many 1.8 additions hit *any* player: Eidolon of the Great Revel, Pyrostatic Pillar, Putrefaction).
2. L2: generic engine core (mana, mulligan, draw, casting, combat, commander rules) plus handlers for the primitives Wakanda uses. Port the one-off card code into the library as plug-ins. Gate: Wakanda v4.1 reproduces within the noise bar.
3. L3 / L4 with the next deck: Lathril (black: tokens, drain, sacrifice) brings the go-wide and drain modules and the first opponent agents.

## L1 spot-check log (parser 1.2–1.5, 2026-11-09; ~20 random cards per class)

| Class | Result | Fix |
|---|---|---|
| removal | ~0/10 after fix | 1.1: graveyard-card exile excluded; 1.4: "nonblack" etc. adjectives |
| tutor | 3/10 → ~1/10 | 1.1: basic-land searches excluded, named-card and to-graveyard tutors tagged |
| phase | 8/20 → 1/7 | 1.2: only phasing of your own permanents; phasing keyword drawbacks excluded |
| grant | 4/20 → ~1/20 | 1.2: conditions (as long as, graveyard, kicked, max speed), land/token creatures excluded |
| anthem | 2/20 → ~1/20 | 1.2: planeswalker loyalty lines and +0 boosts excluded |
| alt_win | 3/20 → ~1/20 | 1.2: "when a player loses the game" payoffs excluded |
| stax | 4/20 one-shots → permanents only | 1.2 |
| flag_monarch | ~3/20 → 0 | 1.2: requires becoming the monarch / taking the initiative |
| reducer | scope missing | 1.2: scope + amount recorded (tribal, colour, type, equip) |
| lifegain, regenerate, protect, draw_spell, attach, extra_combat, counterspell, sac_outlet, ritual, rock, burn, drain, token, ramp | ≤1/20 | — |
| doubler, copy, counters, flicker | ~2/20 (loose) | watch; tighten when a deck depends on them |
| trigger tags (cast/etb/attack/death/combat-damage) | ≤2/20 | tags, 10% bar |
| Known parser misses | "you and target opponent each draw" counted as our draw (Secret Rendezvous) | add a who-benefits field in 1.6 |

## L1 spot-check log (parser 1.7, 2026-11-09; fresh seeds, sampler prints full oracle text)

| Class | Result | Fix |
|---|---|---|
| tapper | 1/40 (seeds 911, 912) — only a fateful-hour conditional | none; passed |
| self_recursion | 0/20 (seed 911) | none; passed (the ~25% figure predates 1.6) |
| doubler | 9/20 (seed 911) → 3/20 (913) → 0/20 (914) | static = "if … would … instead" replacement only; triggered/spell doubling = `one_shot`; "enters with twice that many" (Devouring Hellion) is not a doubler; all clauses captured (Doubling Season `tokens\|counters`); new fields `who` (you/all, e.g. Primal Vigor), `on` (recipient scope, e.g. Mauhúr's Army/Goblin/Orc), `src` (e.g. modular); counter kind kept (charge, energy) |
| counters | 2/20 (911) → 2/40 (913, 914) → 0/20 (916) | tribe-only / conditional "enters with an additional" rejected ("non-X" groups kept); counters on opponents' creatures rejected (checked at the target, not the whole sentence); "if you …" and "enters with … if" conditions rejected ("if you do" and kicker kept); any one clean clause counts. Net 903 → 835 |

## L1 coverage push (parser 1.8, 2026-11-09): 61.5% → 70.2%

Gap profiled by clause mining; each new rule spot-checked on 20 fresh random cards (new additions only for extended classes). Fixed and re-sampled where marked.

| Class | New | Result | Notes |
|---|---|---|---|
| draw_trigger (new) | ~880 | 1/20 → 0/20 | "when/whenever/at the beginning … draw N", "if you do, draw"; `n`, `on` (etb/dies/attack/cast/turn/other), `optional`; "for each" → `var` |
| self_grow (new) | ~880 | 2/20 param → 0/20; additions 0/10 | +1/+1 counters on itself; self-reference accepts the card's own name (older/legendary templating) and "… attacks, put a counter on it" |
| self_pump (new) | ~350 | 0/20; additions 0/10 | temporary self pump from triggers/abilities not already firebreathing/attack_pump; +N/−N included |
| dig (new) | ~290 | 0/20 | look at top N, put some into hand; `look` (six–ten parsed), `take`, `filter` ("creature or land", "hero") |
| gy_hate (new) | 195 | 1/20 (borderline: Mnemonic Deluge) | exile cards from graveyards / whole graveyards |
| mana (new) | ~510 | 1/20 (borderline: Glamorous Outlaw fixing) | signets/filters, sacrifice-for-mana, triggered mana, land auras (Utopia Sprawl), Spawn makers; `kind`, `restricted` |
| pump_target (new) | 285 | 0/20 | non-spell "target creature gets +N/+N until end of turn" (spells stay `trick`) |
| removal (extended) | ~560 | 1/20 → 0/20; 0/20 | bite; −1/−1 counters (each → wipe); weakening auras; adjective targets; land destruction (single target, not MLD); damage to attacking/blocking/tapped |
| drain (extended) | 156 | 1/20 → fixed | that player / defending player / its controller / each player loses N (`who`); not when the same player draws |
| protect (extended) | 118 | 0/20 | activated and aura protection/indestructible/hexproof/shroud (Mother and Giver of Runes) |
| lifegain (extended) | 162 | 0/20 | "you gain life equal to" |
| impulse (extended) | 105 | 1/20 (Soulfire Eruption) | **bug fix:** the 1.3 rule never matched "exile the top card" (single-card impulse) |
| burn (extended) | 119 | 1/20 (Aura Barbs) | damage to that player / defending player / its controller; many are symmetric — `who` field open |
| counterspell (extended) | 92 | 1/20 → fixed | "counter that spell", typed spells, "spell or ability"; own-spell drawbacks (Grandmother Goby) excluded |
| discard (extended) | 108 | 1/20 (Robber Fly wheel) | that player / defending player discards |
| token (extended) | 53 | 0/20 | X/X tokens |
| artifact_token (extended) | 148 | 0/20 | investigate, "that many", "a Clue, Food, or Treasure" |

No tag present in 1.7 was lost; 2 multi-face records now show the front face's new tag in the merged summary (both faces still in `modes`).

## Independent audit, 2026-11-09 (fixed in ENGINE_SPEC rev 2 and parser 1.6)
- Blockers fixed: multiplayer first draw (CR 103.8c, house flag for the one-off sim); M3/M4 reproducibility (`abstract_table` profile, M3a faithful port then M3b explained deltas, unpaired noise bar); per-face parsing; keywords from Scryfall's field (menace/hexproof/flying misses).
- Major fixed: commander to command zone is an SBA from graveyard/exile (903.9a); all doublers stack; vehicles, monarch/initiative, archenemy formula, gift modifier, `pod_win`, `kill_pieces`, cmdout turns, London mulligan; missing SBAs; parser recursion/tapper/bounce/doubler/copy/wipe fixes; read-only sampling; honest coverage metric.
- Minor fixed: citations (702.19b + 702.2c, 514.1, layer 7a–7d, APNAP order, hexproof player vs edicts), milestone test assignment, performance target after profiling, PYTHONHASHSEED.
- Open: agadeem/shatterskull-style front faces still miss ("return from your graveyard … any number of target"; "divided among"); ~~tapper/doubler/counters/self_recursion need another pass~~ (done, parser 1.7); who-benefits field (doubler has `who` since 1.7; other classes still open).

## Holistic audit, 2026-11-09 (fixed in skill v5.13 and this repo)
- Reproducible: the one-off sim is self-contained (`engine/oneoff_wakanda/`, relative paths), `reproduce.py` gives exact-seed numbers (goldfish T10 82.6, disrupt T12 85.0, pod T12 73.7, pod win 31.3). Earlier "disruption T12 72.8" was the pod profile; relabelled.
- Lifecycle: `tools/decklist.py` (import/export/proxies), `tools/check_all.py` (Gates 7–8 incl. commander pairs, Spellbook 2-card infinites), `decks/`, `owned/`, `pods/`, `logs/games.csv`. Card data now records pull date, price and per-card text hash (errata trigger re-parse). Big data files are regenerated, not committed.
- Skill: three tiers (Quick/Tune/Full), pace offsets for every turn number, calibration statuses with ≥20 games, winner's-curse re-tests + holdout, fun descriptors until validated, commander pair/companion/bracket checks, 5-line layman summary first.
- Open: ~~push to GitHub~~ (done: github.com/seb-taylab/mtgbuilding); record official bracket definitions with verified date in pods/seb_pod.yaml; beneficiary field (parser 1.7); real opponent lists.

## Adoption log - owner-delegated decisions
- 29 Nov 2026 - **winota_v14 ADOPTED** (Ornithopter of Paradise -> Ethersworn Canonist). Owner: "You decide". Strict gate: REJECT on one world only
  ("table ignores us" +0.71 [-0.01, 1.42]; earlier run: slow pod). SECOND OPINION: PASS - base +1.15 [+0.43, +1.87], positive point estimate in
  all 17 worlds, worst +0.47. Canonist owned (printed proxy). Log: results/adopt_winota_v14.log. The strict rule stays the default for future
  candidates; second-opinion adoption only when the owner hands over the call.
- 29 Nov 2026 - **arcum_v58 ADOPTED** by the strict gate (God-Pharaoh's Statue -> Buried Ruin): base +2.14 [+1.51, +2.77], positive in all 17 worlds,
  worst 'table always focuses us' +1.09. Log: results/adopt_arcum_v58.log.
- 30 Nov 2026 - wakanda_v17 (Shuri for a Plains) REJECTED, strict gate (worst world +0.06; second opinion PASS). arcum_v59 (Trickbind -> Walking
  Ballista) REJECTED (+0.38, -0.03 when focused). Both stay as candidates if the table changes.
- Known simplification kept: opponents only chump-block, never block to kill our attacker (fixture LIM-attack-no-fs-step); small bias in our
  favour for Wakanda / Winota. Sephiroth's reanimation spells are not modelled (opponents keep no graveyard).
- 30 Nov 2026 - owner question: is God-Pharaoh's Statue (spells cost {2} more; 1 drain) better played early? Tested v5.7 with the Statue at three
  places in Arcum's fetch order (2000 games, fixed seeds). Early (first through turn 5): pod win +0.6 (Krenko) / +1.5 (She-Ra) vs current, but turn-8
  kills fall 13.0 -> 10.3 / 12.6 -> 10.0 (the early fetches go to the Statue, not the engine). v5.8 (Buried Ruin instead) beats every Statue
  version on BOTH: T8 14.6 / 14.8, pod win 46.0 / 40.1 (best Statue version 45.1 / 39.6). v5.8 kept. STATUE_POS=early|late|first switch kept.
- 30 Nov 2026 - aesi_landfall_v12 (Pongify for Kodama's Reach) REJECTED: -1.0 vs Krenko, +0.5 / +0.75 vs She-Ra (the screen's +2.0 was noise).
- 30 Nov 2026 - **arcum_v61 (v5.11) ADOPTED** by the strict gate (Trickbind -> Phyrexian Revoker): +0.84 [+0.56, +1.12], positive in all 17 worlds, worst 'table always focuses us' +0.36. Revoker names She-Ra's key activation piece / Krenko. Log: results/adopt_arcum_v61.log.
- 30 Nov 2026 - fresh sweeps: no clearly negative card in Arcum v5.11 or Wakanda v16. Screens of the modelled She-Ra answers (Rapid Hybridization,
  Pithing Needle) against Arcum's weakest (Colossal Whale, Crystalline Entity): nothing positive at both tables. The four decks are close to
  tuned against the owned pool; the remaining big unknown is She-Ra's real list.

- 30 Nov 2026 - Semantic card review (Oracle text vs engine, 4 decks): 10 play errors fixed. Greaves' shroud now blocks our own targeted untaps on Arcum, which cut its worth to about +0.2.
- 30 Nov 2026 - **arcum_v62 (v5.12) ADOPTED** by the strict gate (Lightning Greaves -> Thousand-Year Elixir, newly modelled): +1.45 [+0.95, +1.95], positive in all 17 worlds, worst 'table always focuses us' +0.94. Elixir is not owned - add to the next proxy print order.
- 1 Dec 2026 - EDHREC combo pull (tools/edhrec_combos.py): commander + colour-identity combo pages for all 4 decks -> research/combos/<deck>.json 'edhrec', played by combo2. 453 lines 1-2 cards away; 54 honest (3+ cards). Screened: Kodama of the East Tree ~0, Retreat to Coralhelm package +0.7 (noise), Jolly Balloon Man package -1.3, Voltaic Key + Rings +0.6 (noise); Fable not modelled (saga flip) - not a fair test.
- 1 Dec 2026 - **arcum_v63 (v5.13) ADOPTED**: Tezzeret the Seeker + Colossal Whale -> Myr Galvanizer + Clock of Omens, +1.18 [+0.61, +1.74], all 17 worlds, worst focused +0.50. Most of the gain is cheaper Arcum fodder, not the Galvanizer loop (it rarely assembles). combo2 now checks 'at least two additional <type>' and the extra mana-Myr condition.
- 3 Dec 2026 - Container reset: card DB rebuilt from Scryfall; pod lists (Krenko/Sephiroth/Y'shtola) rebuilt from EDHREC Bracket-3 averages into decks/pod_forge (regress unchanged).
- 3 Dec 2026 - Dead-weight sweep (winota_v14, arcum_v63) + EDHREC screen of the weakest slot: in both decks the best add was one more land. **arcum_v64 (v5.14) ADOPTED** (Crystalline Entity -> Sink into Stupor, +1.06 [+0.46, +1.67], all 17 worlds). winota_v15 (Goldnight -> Exotic Orchard) REJECTED: +0.84 [-0.15].
- 3 Dec 2026 - **aesi_landfall_v11 ADOPTED** (Tatyova -> Fabled Passage, +2.04 [+1.00, +3.08], all 17 worlds; Tatyova worth -1.45 in the dead-weight check). Fabled Passage's four-lands untap modelled. wakanda_v17 (Idyllic Tutor -> Bountiful Promenade) REJECTED -0.42.
- 3 Dec 2026 - **aesi_landfall_v12 ADOPTED** (Genesis Wave + Inspired Idea -> Yavimaya Coast + Blighted Woodland): +5.51 [+4.30, +6.72], all 17 worlds, worst fast pod +3.51. Landfall was over-loaded with big draw/ramp spells and short of lands. Harrow also cut screened worse (+3.17 vs +4.53) - kept.
- 4 Dec 2026 - Blighted Woodland's ability modelled; Jitte / Blackblade stat parsing fixed; tools/have_need.py; owned-only lists wakanda_v19, arcum_v65. aesi_landfall_v13 (See Beyond -> Thought Vessel): strict gate REJECT (+0.90 [+0.12], worst +0.47 [-0.31]); second opinion PASS - left to the owner.
- 15 Dec 2026 - **Commander Brackets update (14 Dec 2026) applied.** data/brackets_2026-12-14.json is the authoritative Game Changers list (59 cards, by category; Scryfall agrees). Bracket 3 ('Clash'): <=3 Game Changers, NONE from Permanent Fast Mana (Ancient Tomb, Chrome Mox, Mox Amber, Mox Opal, Gemstone Caverns, ...), no 2-card combos at any turn. check_all + cert enforce it. wakanda_v16, winota_v14, arcum_v64 and the owned-only lists FAIL the new rule; landfall_v12 passes. Compliant base lists cost about 0-1.5 points.
- 29 Dec 2026 (later): search tools run on Windows (engine/fastrun.py); the drift check also covers the six legal lists; dead-weight scans of the b3base lists are in results/blank_*_b3base.json - retuning them for the no-fast-mana rules is the next deck step (weakest: Wakanda Nettlecyst, Idyllic Tutor; Winota Khan, Thalia; Arcum Force of Will, Force of Negation; differences this small are noise until gated). New: web/, the Game night app (decks, box, game log), fed by tools/app_data.py and read back by tools/app_import.py.
- 29 Dec 2026 - Lines joined: parser 1.7/1.8 and the Windows UTF-8 fixes (made on the 9 Nov `main`) replayed onto `engine-2026-11-29`. Card data re-pulled (32,654 cards, 59 Game Changers, Scryfall and the brackets file agree). One-off Wakanda regression exact; certification fixtures 1242/1242. Drift check (tools/regress.py; needs numpy) clean: 6 of 8 deck/table results identical, Landfall v12 pod win +0.1 / +0.3 (tolerance 3.0). p0_tests updated to the seat-aware turn-6 rule, all pass. Code map: `graphify update .` (scope in .graphifyignore).
- 29 Dec 2026 - **Retune under 'no turn limit'.** Owner reported Arcum short of mana (stuck to turn 5): confirmed, 29-30 lands gave Arcum by T4 in 68-69% of games. More basics for the weakest slots: arcum_v67 (play-now) 79%, arcum_v68 (full) 76%. winota_v18 (rocks -> basics) also passes; winota_v19 rejected; wakanda_b3base: best pack +0.85, not clear of zero, no change. Known gaps: sim_arcum has no opp_turn, so Unwinding Clock does nothing, and free counterspells cannot protect our own spells - neither was cut on the sim's word. New tools: tools/variants.py, tools/mana_curve.py.
