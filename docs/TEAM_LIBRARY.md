# Team library

All archived files in `versions/teams/` were validated with the local proxy validator. Costs are species costs from the point table; official-engine legality is recorded in root `VERSIONS.csv`.

## Submission team

`team5.json` / `team.json` / `versions/teams/team5.json` / `versions/teams/team_current.json` — **cost 40/40, official-engine legal, promoted**. This is the generalized priority core built after the Giratina troll variant was ruled out.

| Slot | Species | Cost | Moves | Role |
|---:|---|---:|---|---|
| 0 | Slaking | 13 | strength, earthquake, ice-punch, fire-punch | Lead; removes Roserade/Lucario, trades into Milotic |
| 1 | Weavile | 9 | ice-punch, night-slash, brick-break, x-scissor | Fast Ice/Fighting answer to Salamence, Garchomp and Lucario |
| 2 | Alakazam | 8 | psychic, shadow-ball, energy-ball, focus-blast | 4× Energy Ball on Gastrodon; Psychic on Roserade |
| 3 | Sneasel | 7 | ice-shard, ice-punch, brick-break, shadow-claw | Priority Ice/Pressure backup; finishes weakened Dragon/Flying types |
| 4 | Ralts | 1 | psychic, shadow-ball, thunderbolt, magical-leaf | Cheap insurance; should not be sent into a lethal matchup |
| 5 | Swinub | 2 | ice-shard, earthquake, ice-beam, take-down | Second priority Ice plus Ground coverage |

Slot 0 is fixed as Slaking. Official-engine record with the troll variant excluded: 91.51% on seeds 0–499 and 92.44% on holdout 500–699, zero fallbacks (`BENCHMARKS.md` §10). It trades the old team's defensive strength for Salamence coverage.

### Previous submission

`versions/teams/team2.json` — **cost 40/40, legal on both engines, archived**. Slaking/Starmie/Alakazam/Staraptor/Ralts/Pichu. This is the team behind the user-reported 91.8% real-simulator run; that result does not apply to `team5`. Its official-engine weakness was Salamence swaps (73.8–76.8%).

## Candidate archetypes (all legal)

| File | Cost | Composition | Verdict |
|---|---:|---|---|
| `team_current.json` | 40 | Slaking/Weavile/Alakazam/Sneasel/Ralts/Swinub | Now mirrors promoted `team5`; the old counter-chain copy is preserved as `team2.json` |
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
- Pure setup/status moves are legal only if the official engine supports them; the authoritative cache is `CynthiaXCustodia/config/unsupported_moves.json`. Complex unmodelled effects are still rejected globally.
- **Official-engine caveat:** the organizer simulator uses its own `CynthiaXCustodia/config/unsupported_moves.json`. It rejects `thunder-wave`, `will-o-wisp`, and `close-combat`, so `team3.json`, `team4.json`, and `team_i_generalist.json` are illegal there even though the proxy accepts them. Treat proxy legality as stale.

## Post-rewrite status/setup screens

All teams below were validated under the rewritten CSV-derived support rule. `status-policy` is an experimental, import-free variant of `policy2` that scores ailment/setup/healing moves; it was kept in `/tmp` and is **not** a submission artifact. Means are 100 seeds × six public variants unless noted.

| Plan | Cost | Composition / key moves | `policy2` | `status-policy` | Verdict |
|---|---:|---|---:|---:|---|
| **team2 (unchanged)** | 40 | Slaking / Starmie / Alakazam / Staraptor / Ralts / Pichu | **86.8%** | 86.8% | Archived previous submission; 91.8% on the real sim |
| **team3 / status_insurance** | 40 | Core four unchanged; Ralts `thunder-wave`+`will-o-wisp`, Pichu `thunder-wave` | **86.8%** | 86.8% | Proxy-legal only; the official engine rejects those status moves. Matches team2 but no measured gain. `versions/policies/policy3.py` deliberately suppresses status turns |
| status_lite | 40 | Same core; Starmie `recover`, Alakazam `calm-mind`, Ralts `thunder-wave`+`will-o-wisp`, Pichu `thunder-wave` | 83.7% | 82.8% | Closest drop-in status tech; still worse than team2 |
| ns_weavile | 40 | Weavile / Starmie / Alakazam / Gengar / Duskull / Pichu; `swords-dance`, `calm-mind`, `will-o-wisp`, `thunder-wave`, `recover` | 58.7% | 55.0% | Best non-Slaking status team; clearly worse |
| spore_setup | 40 | Slaking / Starmie / Alakazam / Parasect / Riolu / Pichu; `spore`, `swords-dance`, `calm-mind` | — | 65.3% | Legal and works, but too frail |
| burn_wave | 39 | Slaking / Starmie / Gengar / Duskull / Riolu / Pichu; `will-o-wisp`+`thunder-wave` | — | 50.0% | Rejected |
| core_status | 37 | Slaking / Starmie / Gengar / Duskull / Ralts / Pichu; burn + paralysis | — | 48.3% | Rejected |
| bulk_burn | 40 | Slaking / Milotic / Gengar / Duskull / Riolu / Pichu; `bulk-up`, `toxic`, burn | — | 32.2% | Rejected |
| dragon_wisp | 39 | Slaking / Starmie / Altaria / Staryu / Riolu / Ralts; `dragon-dance`, `roost`, burn | — | 29.3% | Rejected |
| toxic_wall | 39 | Slaking / Milotic / Skarmory / Duskull / Riolu / Pichu; `toxic`, `roost`, `iron-defense` | — | 26.2% | Rejected |

Non-Slaking lead screen for `ns_weavile` (50 seeds × six variants): Weavile is the best lead at 61.7% with `policy2` and 54.3% with `status-policy`; every other lead is ≥10 points worse. Even with the best lead, the non-Slaking teams are far below the current submission.

Parked support/status ideas for the 1-point slots, including the exact gating rules to try if simulator support changes, are in `docs/STATUS_TECH.md`.

## Generalist experiment (new)

`versions/teams/team4.json` / `versions/teams/team_i_generalist.json` — **cost 40/40, proxy-legal only, rejected**. The official validator rejects Staraptor's `close-combat`.

| Slot | Species | Cost | Moves | Role |
|---:|---|---:|---|---|
| 0 | Garchomp | 11 | earthquake, dragon-claw, stone-edge, fire-fang | Fast physical lead |
| 1 | Starmie | 9 | surf, ice-beam, thunderbolt, psychic | Special coverage; 4× Ice Beam on Garchomp |
| 2 | Alakazam | 8 | psychic, shadow-ball, energy-ball, focus-blast | 4× Energy Ball on Gastrodon |
| 3 | Staraptor | 8 | brave-bird, close-combat, aerial-ace, quick-attack | Flying/Fighting pressure |
| 4 | Kirlia | 3 | psychic, shadow-ball, thunderbolt, magical-leaf | Upgraded insurance slot |
| 5 | Pichu | 1 | thunderbolt, thunder, shock-wave, iron-tail | Insurance |

This replaces Slaking with Garchomp and upgrades Ralts to Kirlia. It is the strongest "general Pokémon" build found: **63.2%** mean over 100 seeds × six public variants, versus **86.8%** for `team.json`. The main failure mode is Garchomp being 4× weak to Ice Beam: Gastrodon and Milotic both carry it, so the lead often faints before trading. A Garchomp + Metagross core is worse still (~29%): the two 11-point mons force three frail slots. Do not promote this team over `team.json` without a real-simulator run.

## If a private variant breaks the chain

The team has no redundancy outside its counter chain. Likely dangerous swaps: Dark types (beat Alakazam/Starmie, resist Psychic), Fire types (2× Staraptor), or Steel/Fighting types (blunt Ice Punch or hit Slaking 2×). Any new team must keep a 4× or 2× answer to Garchomp, Gastrodon, and Milotic and must stay ≤40 points.
