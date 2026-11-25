# Team library

All files in `teams/` were validated with `engine.validator.validate_team` against `simulator/cynthia_data`. Costs are species costs from the point table.

## Submission team

`team2.json` / `team.json` / `teams/team_current.json` — **cost 40/40, legal, recommended**.

| Slot | Species | Cost | Moves | Role |
|---:|---|---:|---|---|
| 0 | Slaking | 13 | strength, earthquake, ice-punch, fire-punch | Lead; removes Roserade/Lucario, softens Giratina, trades into Milotic |
| 1 | Starmie | 9 | surf, ice-beam, thunderbolt, psychic | 4× Ice Beam on Garchomp; Surf on Gastrodon/Milotic |
| 2 | Alakazam | 8 | psychic, shadow-ball, energy-ball, focus-blast | 4× Energy Ball on Gastrodon; Psychic on Roserade |
| 3 | Staraptor | 8 | brave-bird, take-down, aerial-ace, quick-attack | Brave Bird trades into Giratina/Milotic/Gastrodon |
| 4 | Ralts | 1 | psychic, shadow-ball, thunderbolt, magical-leaf | Cheap insurance; should not be sent into a lethal matchup |
| 5 | Pichu | 1 | thunderbolt, thunder, shock-wave, iron-tail | Cheap insurance; same caveat |

Slot order matters. Slaking must lead; all other permutations tested worse (`BENCHMARKS.md` §3).

## Candidate archetypes (all legal)

| File | Cost | Composition | Verdict |
|---|---:|---|---|
| `team_current.json` | 40 | Slaking/Starmie/Alakazam/Staraptor/Ralts/Pichu | Best proxy mean (85.0%) and best real result (91.8%) |
| `team_official_best.json` | 40 | Roserade/Weavile/Flygon/Sceptile/Swinub/Pichu | 36.0% — strong on paper, poor with this policy |
| `team_eval_default.json` | 40 | Weavile/Starmie/Gengar/Gyarados/Swinub/Pichu | 34.7% |
| `team_a_generalist.json` | 39 | Weavile/Starmie/Roserade/Gengar/Swinub/Pichu | 11.3% |
| `team_b_coverage.json` | 38 | Weavile/Starmie/Roserade/Electabuzz/Swinub/Pichu | 21.7% |
| `team_c_speed.json` | 40 | Weavile/Starmie/Rotom/Sneasel/Swinub/Dugtrio | 31.3%; originally illegal (Rotom `air-slash`, Sneasel `night-slash`), fixed |
| `team_d_bulky.json` | 37 | Vaporeon/Gliscor/Skarmory/Staraptor/Swinub/Pichu | 5.0% |
| `team_e_special.json` | 38 | Gengar/Alakazam/Starmie/Roserade/Swinub/Pichu | 18.0% |
| `team_f_priority.json` | 40 | Current core with Sneasel + Swinub replacing Staraptor/Ralts | 70.3%; +4 on Giratina, large losses elsewhere |
| `team_g_haunter.json` | 39 | Current core with Haunter + Swinub | 47.7% |
| `team_h_no_alakazam.json` | 40 | Current core without Alakazam, with Sneasel + Swinub | 57.0% |

## Legality traps discovered

- `night-slash` is **not** Gen-4-learnable by Sneasel in this dataset (Weavile can). Use `x-scissor`, `shadow-claw`, `iron-tail`, or `brick-break`.
- `air-slash` is **not** Gen-4-learnable by Rotom.
- Unsupported/setup moves are rejected globally; see `simulator/config/unsupported_moves.json`.

## If a private variant breaks the chain

The team has no redundancy outside its counter chain. Likely dangerous swaps: Dark types (beat Alakazam/Starmie, resist Psychic), Fire types (2× Staraptor), or Steel/Fighting types (blunt Ice Punch or hit Slaking 2×). Any new team must keep a 4× or 2× answer to Garchomp, Gastrodon, and Milotic and must stay ≤40 points.
