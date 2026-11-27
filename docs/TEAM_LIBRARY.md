# Team library

All archived files in `versions/teams/` were validated with the local proxy validator. Costs are species costs from the point table; official-engine legality is recorded in root `VERSIONS.csv`.

## Submission team

`team.json` / `versions/teams/team5.json` / `versions/teams/team_current.json` — **cost 40/40, official-engine legal, finalized by the user**. `team.json` is the only team file at the repo root. Generalized priority core (Slaking/Weavile/Alakazam/Sneasel/Ralts/Swinub).

| Slot | Species | Cost | Moves | Role |
|---:|---|---:|---|---|
| 0 | Slaking | 13 | strength, earthquake, ice-punch, fire-punch | Lead; removes Roserade/Lucario, trades into Milotic |
| 1 | Weavile | 9 | ice-punch, night-slash, brick-break, x-scissor | Fast Ice/Fighting answer to Salamence, Garchomp and Lucario |
| 2 | Alakazam | 8 | psychic, shadow-ball, energy-ball, focus-blast | 4× Energy Ball on Gastrodon; Psychic on Roserade |
| 3 | Sneasel | 7 | ice-shard, ice-punch, brick-break, shadow-claw | Priority Ice answer to dragons and Lucario chip |
| 4 | Ralts | 1 | psychic, shadow-ball, thunderbolt, magical-leaf | Cheap insurance; should not be sent into a lethal matchup |
| 5 | Swinub | 2 | ice-shard, earthquake, ice-beam, take-down | 2-cost priority Ice plus Ground coverage |

Slot 0 is fixed as Slaking, but Slaking is not locked out of in-battle switching. Official-engine record with `policy4` and the troll variant excluded: 91.51% on seeds 0–499 and 92.94% on holdout 500–699, zero fallbacks. Randomized API mean across five public-derived rosters: 92.88%. Real simulator with Cynthia's battle policy enabled: 69.2% over 500 combined public ± Giratina iterations, the best measured pair. See `BENCHMARKS.md` §§9–11, 14, and 17.

### Previous submission

`versions/teams/team6.json` — **cost 39/40, official-engine legal, archived**. Haunter anti-Lucario core (Slaking/Weavile/Alakazam/Haunter/Ralts/Swinub) promoted earlier after the seed 91557 loss log. Local screen regressed to 86.0% over 50 seeds × eight variants (Salamence 76% vs 96%; troll 60% vs 84%), and the corrected real-simulator run scored 64.2%. Superseded when the user finalized `team5`.

### Earlier submission

`versions/teams/team2.json` — **cost 40/40, legal on both engines, archived**. Slaking/Starmie/Alakazam/Staraptor/Ralts/Pichu. With Cynthia's battle policy enabled, it scored 64.4% on the real simulator over 500 combined public ± Giratina iterations; the older 91.8% figure came from a run without Cynthia's battle policy and is retired. Its official-engine weakness was Salamence swaps (73.8–76.8%).

## Candidate archetypes (all legal)

| File | Cost | Composition | Verdict |
|---|---:|---|---|
| `versions/teams/team_current.json` | 40 | Slaking/Weavile/Alakazam/Sneasel/Ralts/Swinub | Mirrors finalized active `team5`; the old counter-chain copy is preserved as `versions/teams/team2.json` |
| `versions/teams/team_official_best.json` | 40 | Roserade/Weavile/Flygon/Sceptile/Swinub/Pichu | 36.0% — strong on paper, poor with this policy |
| `versions/teams/team_eval_default.json` | 40 | Weavile/Starmie/Gengar/Gyarados/Swinub/Pichu | 34.7% |
| `versions/teams/team_a_generalist.json` | 39 | Weavile/Starmie/Roserade/Gengar/Swinub/Pichu | 11.3% |
| `versions/teams/team_b_coverage.json` | 38 | Weavile/Starmie/Roserade/Electabuzz/Swinub/Pichu | 21.7% |
| `versions/teams/team_c_speed.json` | 40 | Weavile/Starmie/Rotom/Sneasel/Swinub/Dugtrio | 31.3%; originally illegal (Rotom `air-slash`, Sneasel `night-slash`), fixed |
| `versions/teams/team_d_bulky.json` | 37 | Vaporeon/Gliscor/Skarmory/Staraptor/Swinub/Pichu | 5.0% |
| `versions/teams/team_e_special.json` | 38 | Gengar/Alakazam/Starmie/Roserade/Swinub/Pichu | 18.0% |
| `versions/teams/team_f_priority.json` | 40 | Current core with Sneasel + Swinub replacing Staraptor/Ralts | 70.3%; +4 on Giratina, large losses elsewhere |
| `versions/teams/team_g_haunter.json` | 39 | Current core with Haunter + Swinub | 47.7% |
| `versions/teams/team_h_no_alakazam.json` | 40 | Current core without Alakazam, with Sneasel + Swinub | 57.0% |

## Legality traps discovered

- `night-slash` is **not** Gen-4-learnable by Sneasel in this dataset (Weavile can). Use `x-scissor`, `shadow-claw`, `iron-tail`, or `brick-break`.
- `air-slash` is **not** Gen-4-learnable by Rotom.
- Pure setup/status moves are legal only if the official engine supports them; the authoritative cache is `CynthiaXCustodia/config/unsupported_moves.json`. Complex unmodelled effects are still rejected globally.
- **Official-engine caveat:** the organizer simulator uses its own `CynthiaXCustodia/config/unsupported_moves.json`. It rejects `thunder-wave`, `will-o-wisp`, and `close-combat`, so `versions/teams/team3.json`, `versions/teams/team4.json`, and `versions/teams/team_i_generalist.json` are illegal there even though the proxy accepts them. Treat proxy legality as stale.

## Post-rewrite status/setup screens

All teams below were validated under the rewritten CSV-derived support rule. `status-policy` is an experimental, import-free variant of `policy2` that scores ailment/setup/healing moves; it was kept in `/tmp` and is **not** a submission artifact. Means are 100 seeds × six public variants unless noted.

| Plan | Cost | Composition / key moves | `policy2` | `status-policy` | Verdict |
|---|---:|---|---:|---:|---|
| **team2 (unchanged)** | 40 | Slaking / Starmie / Alakazam / Staraptor / Ralts / Pichu | **86.8%** | 86.8% | Archived previous submission; 64.4% on the real sim with Cynthia's battle policy |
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

## Mix-and-match hybrids — 2026-11-27

Eight numbered teams were built from the `team2`, `team5`, and `team6` cores and screened together with the three baselines on seeds 0–49. All are official-engine legal. Only `team12` was close enough for a full run, and it still trailed `team5`; none was promoted.

| File | Cost | Composition | Screen mean (non-troll) | Verdict |
|---|---:|---|---:|---|
| `versions/teams/team7.json` | 40 | Slaking/Starmie/Alakazam/Sneasel/Ralts/Swinub | 78.89% | Rejected; defensive 66%, Salamence 72% |
| `versions/teams/team8.json` | 40 | Slaking/Weavile/Alakazam/Staraptor/Ralts/Pichu | 79.56% | Rejected; glaceon-for-Roserade-Salamence 60% |
| `versions/teams/team9.json` | 39 | Slaking/Starmie/Alakazam/Haunter/Ralts/Swinub | 73.11% | Rejected; offensive 52%, troll 46% |
| `versions/teams/team10.json` | 39 | Slaking/Starmie/Alakazam/Sneasel/Ralts/Pichu | 78.22% | Rejected; cheaper `team7` arm |
| `versions/teams/team11.json` | 40 | Slaking/Starmie/Alakazam/Haunter/Kirlia/Pichu | 77.78% | Rejected despite 88% on the worst Salamence swap |
| `versions/teams/team12.json` | 39 | Slaking/Weavile/Alakazam/Sneasel/Ralts/Pichu | 89.78% | Closest hybrid; full run 90.69% / 91.78% vs `team5` 91.51% / 92.94%. Rejected. |
| `versions/teams/team13.json` | 40 | Slaking/Weavile/Alakazam/Haunter/Kirlia/Pichu | 84.44% | Rejected; no priority Ice |
| `versions/teams/team14.json` | 38 | Slaking/Starmie/Alakazam/Haunter/Ralts/Pichu | 72.89% | Rejected; isolates Swinub loss in `team9` |

The useful negative result is that Starmie does not slot cleanly into the priority core, and Haunter does not recover `team6`'s regression just by restoring Starmie. The only near-substitute, swapping Swinub for Pichu in `team5`, loses about 0.8–1.2 points on the full official run. See `BENCHMARKS.md` §13 and the `logs/official_eval_*_screen50.json` files.

## Moveset and insurance optimization — 2026-11-27

Seven more teams tested the exact-damage idea that Slaking should use Thunder Punch for Milotic and that Pichu should replace a low-impact insurance slot. All are legal and were benchmarked through `POST /api/evaluate` with one shared randomized 500-seed list per variant (`tools/api_random_bench.py`).

| File | Cost | Change from `team5` | Five-variant API mean | Verdict |
|---|---:|---|---:|---|
| `versions/teams/team15.json` | 40 | Slaking Strength → Thunder Punch | 91.64% | 98.2% Salamence, but 86.8% public and 91.6% Glaceon. Rejected. |
| `versions/teams/team16.json` | 39 | `team6` with Slaking Thunder Punch | 86.24% | 95.8% on Glaceon-for-Roserade-Salamence but 74.4% on Glaceon-Salamence. Rejected. |
| `versions/teams/team17.json` | 39 | `team15` with Swinub → Pichu | 91.16% | Strong Salamence row, weak public/Glaceon rows. Rejected. |
| `versions/teams/team18.json` | 40 | Slaking Fire Punch → Thunder Punch | 88.32% | Collapses to 68.2% without Fire Punch against Glaceon. Rejected. |
| `versions/teams/team19.json` | 39 | `team18` with Swinub → Pichu | 87.44% | 65.8% on Glaceon-for-Roserade-Salamence. Rejected. |
| `versions/teams/team20.json` | 39 | `team18` on the Haunter core | 84.80% | Same missing-Fire-Punch problem. Rejected. |
| `versions/teams/team21.json` | 40 | `team5` with Ralts → Pichu | 86.28% | Pichu chips Milotic but cannot touch Gastrodon; rejected. |

`team5 + policy4` remains the strongest generalized pair (92.88% mean, 82.8% worst row). The key constraint is that Slaking's Strength is its best Gastrodon move, Fire Punch is the Glaceon answer, Ice Punch is the Dragon answer, and Earthquake is the Lucario answer; there is no free slot for Thunder Punch. Weavile and Sneasel cannot learn damaging Grass/Electric moves at all. See `BENCHMARKS.md` §15.

## Garchomp / Metagross dragon-answer rebuilds — 2026-11-27

Seventeen legal teams (`team22`–`team38`) tested the user's suggestion to replace Alakazam with Garchomp or Metagross and rebuild around a single dedicated dragon answer. All were screened on 50 seeds × nine non-troll variants; the best arms were confirmed with randomized 500-seed API runs. None was promoted.

| File | Cost | Composition | Screen mean | Verdict |
|---|---:|---|---:|---|
| `versions/teams/team22.json` | 37 | Slaking/Garchomp/Weavile/Ralts/Pichu/Swinub | 66.00% | Rejected; public 58%, defensive 48% |
| `versions/teams/team23.json` | 39 | Slaking/Garchomp/Weavile/Kirlia/Pichu/Swinub | 73.56% | Best direct replacement on the screen; API mean 78.64%. Rejected. |
| `versions/teams/team24.json` | 40 | Slaking/Garchomp/Sceptile/Kirlia/Pichu/Swinub | 59.78% | Rejected; Grass slot cannot replace Ice priority |
| `versions/teams/team25.json` | 39 | Slaking/Garchomp/Abomasnow/Kirlia/Pichu/Swinub | 56.22% | Rejected; too slow and Fire-weak |
| `versions/teams/team26.json` | 40 | Slaking/Garchomp/Sneasel/Kirlia/Pikachu/Swinub | 71.33% | API mean 71.48%; 45.6% on the worst roster. Rejected. |
| `versions/teams/team27.json` | 39 | Slaking/Metagross/Weavile/Kirlia/Pichu/Swinub | 58.22% | Rejected; Metagross has no Grass/Electric answer |
| `versions/teams/team28.json` | 39 | `team27` with Thunder Punch Slaking | 55.33% | Rejected; loses Fire Punch without enough gain |
| `versions/teams/team29.json` | 40 | Slaking/Metagross/Sceptile/Kirlia/Pichu/Swinub | 36.22% | Rejected; collapsed to 14% offensive |
| `versions/teams/team30.json` | 39 | Slaking/Metagross/Abomasnow/Kirlia/Pichu/Swinub | 32.00% | Rejected |
| `versions/teams/team31.json` | 40 | Slaking/Metagross/Sneasel/Kirlia/Pikachu/Swinub | 52.67% | Rejected |
| `versions/teams/team32.json` | 37 | `team27` with Ralts and Thunder Punch Slaking | 53.56% | Rejected |
| `versions/teams/team33.json` | 38 | Slaking/Garchomp/Alakazam/Kirlia/Pichu/Swinub | 74.00% | Keeps Alakazam but drops both Ice hitters; API mean 78.60%. Rejected. |
| `versions/teams/team34.json` | 38 | Slaking/Metagross/Alakazam/Kirlia/Pichu/Swinub | 50.22% | API mean 58.80%. Rejected. |
| `versions/teams/team35.json` | 40 | `team23` with Ralts/Pikachu fill | 69.78% | Rejected |
| `versions/teams/team36.json` | 40 | `team27` with Ralts/Pikachu fill | 58.44% | Rejected |
| `versions/teams/team37.json` | 38 | Slaking/Garchomp/Weavile/Kirlia/Pichu/Ralts | **74.22%** | Best direct replacement; API mean **78.76%**, still ~14 points below `team5`. Rejected. |
| `versions/teams/team38.json` | 38 | `team37` with Metagross | 58.22% | Rejected |

The decisive budget constraint is that Slaking (13) + Garchomp/Metagross (11) + Alakazam (8) + the cheapest real Ice hitter (Sneasel, 7) + two 1-point slots is **41 points**. Slaking + Garchomp/Metagross + Weavile + Sneasel + two 1-point slots is **42**. A team can keep Alakazam or the Ice core, but not both. The best compromise, `team37`, still loses Alakazam's Energy Ball OHKO on Gastrodon and its Psychic pressure on Lucario, while Kirlia's Magical Leaf is only 43–52% against Gastrodon and Pichu's Thunderbolt is 0%. See `BENCHMARKS.md` §16.

## If a private variant breaks the chain

The team has no redundancy outside its counter chain. Likely dangerous swaps: Dark types (beat Alakazam/Starmie, resist Psychic), Fire types (2× Staraptor), or Steel/Fighting types (blunt Ice Punch or hit Slaking 2×). Any new team must keep a 4× or 2× answer to Garchomp, Gastrodon, and Milotic and must stay ≤40 points.
