# Primitive → handler status (2026-11-09)

A primitive without a handler is ⚠️ unmodelled, never scored as zero.

| Primitive | Cards | One-off handler | Generic engine (L2) |
|---|---|---|---|
| body | 18259 | yes (backup carriers) | — |
| removal | 2992 | no | — |
| token | 2300 | Germ/Hero only | — |
| lifegain | 1416 | no | — |
| land | 1178 | yes (prod, tapped) | — |
| burn | 1041 | no | — |
| attach | 908 | yes | — |
| counters | 835 | partial (static) | — |
| draw_spell | 773 | yes | — |
| recursion | 587 | no | — |
| trick | 560 | yes | — |
| draw_engine | 557 | partial (on attack) | — |
| cast_trigger | 479 | no | — |
| etb_trigger | 442 | no | — |
| tutor | 432 | yes (to hand, equipment pick) | — |
| drain | 417 | no | — |
| mode_cycling | 409 | no | — |
| sac_outlet | 402 | no | — |
| counterspell | 389 | no | — |
| copy | 308 | no | — |
| ramp | 265 | yes | — |
| rock | 241 | yes | — |
| attack_trigger | 227 | no | — |
| dork | 196 | yes | — |
| death_trigger | 188 | no | — |
| reducer | 128 | yes (artifact) | — |
| life_payoff | 127 | no | — |
| doubler | 80 | no (1.7 params: what, factor, static, who, on, src) | — |
| stax | 97 | no | — |
| flag_monarch | 89 | no | — |
| anthem | 82 | yes | — |
| protect | 79 | yes | — |
| grant | 65 | yes | — |
| alt_win | 62 | no | — |
| regenerate | 55 | no | — |
| flicker | 50 | yes (equipment drops, ETB re-fires) | — |
| extra_combat | 46 | Genji Glove only | — |
| mode_channel | 41 | no | — |
| phase | 30 | yes (equipment stays) | — |
| ritual | 25 | no | — |
| draw_trigger *(1.8)* | 879 | no | — |
| self_grow *(1.8)* | 879 | no | — |
| mana *(1.8)* | 507 | no | — |
| self_pump *(1.8)* | 354 | no | — |
| dig *(1.8)* | 292 | no | — |
| pump_target *(1.8)* | 285 | no | — |
| gy_hate *(1.8)* | 195 | no | — |

Counts above the 1.8 rows predate parser 1.8; current counts for every class are in `library/coverage.txt` (1.8 extended removal → 4,702, burn → 1,160, drain → 573, protect → 197, discard → 467, impulse → 178, counterspell → 479, artifact_token → 688, lifegain → 1,578).

## Deck sims built 15 Nov 2026 (core.py + base.py + one module per deck)
| Module | Deck | Engine modelled | Kill modelled |
|---|---|---|---|
| sim_landfall.py | aesi_landfall_v3 | extra land drops, fetch = 2 landfalls, land recursion, Aesi/Tatyova draws | Craterhoof on Avenger/Scute/Baloths/Field tokens, Tatyova flying lands |
| sim_winota.py | winota_v2 | non-Human attack -> top-6 Human onto battlefield attacking | combat with Blade Historian x2, Angrath x2, Picard anthem, extra combats |
| sim_korvold.py | korvold | every sacrifice = counter + card, Manufactor tripling, free outlets | Korvold commander damage, Devil/Artist/Bombardment drain, Revel, Torment, 3-card loops |
| sim_yuriko.py | yuriko_v2 | evasive bodies -> ninjutsu (Yuriko first), top-of-library setup | Yuriko reveal drain (each opponent), Gul Dukat doubling, combat |
Modes: gold / disrupt / pod (see core.py docstring). Calibration: assumed (0 logged games) - use for comparing versions of a deck, not exact turns.
Known gaps: interaction cards are only "held protection"; opponents' creatures/blocks are abstract; Yuriko's ninjas on the battlefield get blocked like any ground creature.
