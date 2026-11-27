# Benchmark results

Sections 1–8 are historical results from the removed local proxy engine. That reconstruction was **not** the real competition engine and its stat scaling differed from real logs; keep these tables only for provenance. The authoritative local results are the official-engine runs in §§9–13 and the speculative prediction screen in §17; §14 records the real simulator with Cynthia's battle policy enabled. The older 91.8% `team2` figure came from a run where Cynthia's battle policy was not set and is retired as a performance claim.

Historical proxy variants: `public_canonical`, `policy` (Giratina-Altered), `offensive`, `defensive`, `speed`, `status`. `variants_private/` was never used. §17 adds speculative, user-predicted swap variants; they are robustness checks only. Numbered candidates named below (`policy4.py`, `team5.json`, and so on) now live only in `versions/policies/` and `versions/teams/`; the repo root keeps the active `team.json` and `policy.py`.

## 1. Team screening — 50 seeds × 6 variants, curated policy

| Team | Public | Giratina | Offensive | Defensive | Speed | Status | Mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| **team_current** | 88 | 42 | 94 | 100 | 94 | 92 | **85.0** |
| team_official_best | 46 | 6 | 40 | 16 | 58 | 50 | 36.0 |
| team_eval_default | 48 | 8 | 30 | 30 | 52 | 40 | 34.7 |
| team_c_speed | 34 | 2 | 30 | 28 | 54 | 40 | 31.3 |
| team_b_coverage | 28 | 0 | 8 | 56 | 12 | 26 | 21.7 |
| team_e_special | 24 | 0 | 26 | 24 | 18 | 16 | 18.0 |
| team_a_generalist | 16 | 0 | 8 | 10 | 12 | 22 | 11.3 |
| team_d_bulky | 8 | 0 | 4 | 12 | 0 | 6 | 5.0 |

At 100 seeds, `team_current` scored 86.8% (91 / 50 / 95 / 99 / 92 / 94).

## 2. Policy comparison — 50 seeds × 6 variants, original team

| Policy | Public | Giratina | Offensive | Defensive | Speed | Status | Mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | 54 | 26 | 78 | 48 | 48 | 42 | 49.3 |
| policy1 | 54 | 28 | 46 | 62 | 42 | 48 | 46.7 |
| official `best_policy.py` | 82 | 38 | 80 | 96 | 88 | 90 | 79.0 |
| **curated** | 88 | 42 | 94 | 100 | 94 | 92 | **85.0** |

## 3. Lead order — 50 seeds × 6 variants, team_current

| Lead | Public | Giratina | Offensive | Defensive | Speed | Status | Mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Slaking** | 88 | 42 | 94 | 100 | 94 | 92 | **85.0** |
| Alakazam | 86 | 50 | 84 | 84 | 80 | 84 | 78.0 |
| Ralts | 70 | 40 | 80 | 92 | 86 | 84 | 75.3 |
| Staraptor | 82 | 40 | 78 | 84 | 80 | 80 | 74.0 |
| Starmie | 88 | 36 | 74 | 78 | 82 | 72 | 71.7 |
| Pichu | 60 | 26 | 74 | 86 | 76 | 80 | 67.0 |

## 4. Anti-Giratina swaps — 50 seeds × 6 variants

Sneasel cannot learn `night-slash` in this dataset; `x-scissor` was used instead.

| Team | Public | Giratina | Offensive | Defensive | Speed | Status | Mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| **team_current** | 88 | 42 | 94 | 100 | 94 | 92 | **85.0** |
| team_f_priority | 80 | 46 | 86 | 68 | 74 | 68 | 70.3 |
| team_h_no_alakazam | 56 | 32 | 84 | 60 | 52 | 58 | 57.0 |
| team_g_haunter | 46 | 26 | 78 | 52 | 42 | 42 | 47.7 |

## 5. Policy threshold sweep — 50 seeds × 6 variants

| Variant of policy | Mean |
|---|---:|
| base | 85.0 |
| switch margin 15 | 85.0 |
| switch margin 55 | 85.0 |
| cooldown 1 | 85.0 |
| cooldown 3 | 85.0 |
| walled threshold 0.20 | 85.0 |
| danger threshold 0.45 | 83.3 |
| aggressive (margin 15 + danger 0.45) | 83.3 |

The `conservative` arm was interrupted before completion and is not reported. Conclusion: no threshold change justified without evidence from real loss logs.

## 6. Post-rewrite engine — 100 seeds × 6 variants

The status/setup rewrite changed which moves are legal and added new RNG draws for secondary effects, so the tables above are stale. The current submission pair (`versions/teams/team2.json` + `versions/policies/policy2.py`) was rebenchmarked unchanged after the rewrite:

| Team / policy | Public | Giratina | Offensive | Defensive | Speed | Status | Mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| **team2 + policy2** | 90 | 54 | 96 | 98 | 89 | 94 | **86.8** |

The Giratina variant remains the main local weakness. Treat all numbers in this file as directional only.

## 7. Team-specific status policy — 100 seeds × 6 variants

`versions/teams/team3.json` / `status_insurance` keeps Slaking, Starmie, Alakazam and Staraptor exactly as in team2, so no damage coverage is lost. Ralts and Pichu carry `thunder-wave` / `will-o-wisp`.

| Team / policy | Public | Giratina | Offensive | Defensive | Speed | Status | Mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| team2 + policy2 | 90 | 54 | 96 | 98 | 89 | 94 | 86.8 |
| team3 + policy2 | 90 | 54 | 96 | 98 | 89 | 94 | 86.8 |
| **team3 + policy3** | 90 | 54 | 96 | 98 | 89 | 94 | **86.8** |

`versions/policies/policy3.py` suppresses `thunder-wave`, `will-o-wisp`, `recover`, and `calm-mind`. Across 600 proxy battles, every deliberate use of those moves occurred in a loss; status-policy experiments on `status_lite` were 82.8% versus 83.7% for the damage-only policy. Blank turn-1 moves caused by Cynthia's same-turn switches were investigated, but every tested correction was net negative or required proxy-only boss-damage assumptions. There is no measured gain over team2, and the official engine rejects team3's status moves.

## 8. Generalist screen — 100 seeds × 6 variants

`versions/teams/team4.json` (Garchomp-led generalist, also `versions/teams/team_i_generalist.json`) versus the unchanged submission, using the unchanged `policy.py`. The official validator rejects this team's `close-combat`:

| Team | Public | Giratina | Offensive | Defensive | Speed | Status | Mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| **team.json / team_current** | 90 | 54 | 96 | 98 | 89 | 94 | **86.8** |
| team4 / team_i_generalist | 72 | 36 | 71 | 69 | 67 | 64 | 63.2 |

A 50-seed screen found Garchomp was the best pseudo-legendary core (67.3%), ahead of Salamence (51.0%), Metagross (38.0%), Dragonite (32.7%) and Tyranitar (17.7%). A Garchomp + Metagross core scored 29.3% with a Garchomp lead and 27.3% with a Metagross lead. Leading Kirlia instead of Garchomp gave a marginal 69.3% on 50 seeds but was not adopted. Proxy numbers only; the old 91.8% real-simulator figure was retired after it was traced to a run without Cynthia's battle policy.

## 9. Official-engine evaluation — 500 seeds

Run with `tools/official_bench.py` against the organizer-supplied `CynthiaXCustodia/`
engine. `troll` is the shipped `variants/policy.json` (Giratina-Altered);
`public_canonical` uses the shipped `variants/public.json` team. The last four
rows are locally defined what-if variants built from the published D/P/Pt core
under the new intel: no legendaries/mythicals, Glaceon and/or Salamence swaps,
and no reading of `variants_private/`.

| Variant | Wins | Win rate | Avg turns in wins |
|---|---:|---:|---:|
| troll (Giratina) | 370/500 | 74.0% | 11.61 |
| public_canonical | 444/500 | 88.8% | 11.87 |
| offensive | 473/500 | 94.6% | 11.15 |
| defensive | 482/500 | 96.4% | 12.59 |
| speed | 479/500 | 95.8% | 12.38 |
| status | 466/500 | 93.2% | 12.13 |
| glaceon (Spiritomb → Glaceon) | 468/500 | 93.6% | 10.32 |
| salamence (Garchomp → Salamence) | 369/500 | 73.8% | 11.07 |
| glaceon_salamence | 473/500 | 94.6% | 9.80 |
| glaceon_for_roserade_salamence | 384/500 | 76.8% | 12.41 |
| **Overall** | **4408/5000** | **88.16%** | — |

Zero policy fallbacks across all 5,000 battles. The 50% crit-rate sensitivity
run (`logs/official_eval_crit50.json`, 200 seeds × same ten variants) scored
**89.40%** overall; its lowest rows were troll 83.0% and defensive 87.5%, while
the Salamence rows rose to 93.5–97.0% because crits usually shorten the chain
in our favour. Treat it as a sensitivity check, not a tuning target.

Caveats: this is the published local engine, not the hidden scoring harness.
The 74.0% troll result is not part of private scoring — the updated intel says
the Giratina troll team will not appear in a private variant — and it should not
be compared to the retired 91.8% run. The Salamence placements that keep
Garchomp are the main observed weakness, so do not assume the proxy's 85–87%
mean transfers to the official engine.

## 10. Generalized team screen and `team5` — 2026-11-26

With the Giratina troll variant excluded from private scoring, the old team's
Salamence weakness (73.8–76.8% in §9) became the main target. I screened legal
40-point builds on the official engine using only seeds 0–49 and the nine
non-troll variants. The best screen results were:

| Candidate | Mean | Public | Defensive | Salamence | glaceon_for_roserade_salamence |
|---|---:|---:|---:|---:|---:|
| current (`team2`) | 90.22% | 88% | 100% | 72% | 82% |
| electabuzz_core | 90.22% | 90% | 86% | 82% | 72% |
| **`weavile_sneasel_swinub`** | **90.00%** | 90% | 80% | **96%** | 84% |
| weavile_sneasel | 84.00% | 82% | 70% | 88% | 84% |
| kadabra_sneasel_swinub | 80.89% | 76% | 70% | 76% | 92% |

`weavile_sneasel_swinub` was the only build that traded the old counter chain
for a redundant Ice/priority core without losing the overall screen mean. It
keeps Slaking in slot 0, Alakazam and Ralts, and replaces Starmie with Weavile
plus Staraptor + Pichu with Sneasel + Swinub at the same 40-point cost.

Full official-engine runs, excluding `troll`:

| Variant | Old team (0–499) | `team5` (0–499) | Old team (500–699) | `team5` (500–699) |
|---|---:|---:|---:|---:|
| public_canonical | 88.8% | 91.4% | 91.0% | 93.0% |
| offensive | 94.6% | 96.0% | 92.5% | 96.5% |
| defensive | 96.4% | 81.8% | 95.5% | 83.0% |
| speed | 95.8% | 93.6% | 95.5% | 91.0% |
| status | 93.2% | 89.8% | 91.5% | 90.0% |
| glaceon | 93.6% | 96.4% | 97.0% | 97.5% |
| salamence | 73.8% | 94.2% | 76.0% | 97.5% |
| glaceon_salamence | 94.6% | 98.2% | 94.5% | 98.5% |
| glaceon_for_roserade_salamence | 76.8% | 82.2% | 77.5% | 85.0% |
| **Overall / mean** | **89.73%** | **91.51%** | **90.11%** | **92.44%** |

Details: `logs/official_eval_team5_candidate_0_499.json` and
`logs/official_eval_team5_candidate_500_699.json`; holdout baseline:
`logs/official_eval_current_500_699.json`. Zero policy fallbacks in all runs.

The tradeoff is real: `team5` gives up roughly 12–15 points on defensive and
small amounts on speed/status, but gains 20+ points on the Salamence swaps that
were the old team's worst rows. Since Salamence is rumoured and the old team's
Giratina-specific weakness no longer matters, `team5` was promoted to
`team.json`. The old 91.8% real-simulator figure is retired; with Cynthia's
battle policy enabled, `team2 + policy2` scored 64.4% and `team5 + policy4`
69.2% on the real simulator (§14).

## 11. Reliability-tuned policy4 — 2026-11-26

A battle log showed Weavile taking a 4× Fighting hit from Lucario, so several proactive-switch rules were tested on the official engine with `team.json` unchanged. Broad lethal-threat switching was a major regression (74.22% and 74.44% on seeds 0–49 versus 90.00% baseline). Restricting the rule to 4× super-effective incoming damage plus a safe-switch filter reduced the damage: 89.33% on the screen and 91.31% over seeds 0–499, still below the 91.51% baseline. The changed battles almost always had Weavile switch away from Lucario instead of landing Brick Break, leaving the replacement unable to finish the job.

The actual issue was move selection after a switch: Alakazam chose 70%-accuracy Focus Blast over Psychic and missed repeatedly. `policy4` keeps the original switch logic and adds a 60-point penalty to moves below 85% accuracy (plus an 8-point bonus at 95%+). Full official-engine runs, excluding `troll`:

| Variant | policy3 0–499 | policy4 0–499 | policy3 500–699 | policy4 500–699 |
|---|---:|---:|---:|---:|
| public_canonical | 91.40% | 91.60% | 93.00% | 95.00% |
| offensive | 96.00% | 96.00% | 96.50% | 96.50% |
| defensive | 81.80% | 80.80% | 83.00% | 84.50% |
| speed | 93.60% | 93.80% | 91.00% | 91.50% |
| status | 89.80% | 89.80% | 90.00% | 90.00% |
| glaceon | 96.40% | 96.40% | 97.50% | 97.50% |
| salamence | 94.20% | 94.20% | 97.50% | 97.50% |
| glaceon_salamence | 98.20% | 98.20% | 98.50% | 98.50% |
| glaceon_for_roserade_salamence | 82.20% | 82.80% | 85.00% | 85.50% |
| **Overall** | **91.51%** | **91.51%** | **92.44%** | **92.94%** |

Across all 700 seeds the reliability fix is +9 wins (91.78% → 91.92%) with zero fallbacks. It is flat on the development half and +0.50 points on the holdout, so `policy4` was promoted with `team5` unchanged. Details: `logs/official_eval_policy4_0_499.json` and `logs/official_eval_policy4_500_699.json`.

## 12. Haunter anti-Lucario build — `team6` (user-requested)

A user-supplied real-simulator log (seed 91557) showed Lucario using Extreme Speed on three consecutive turns, killing Slaking and Alakazam before they could act. `team6` replaces Sneasel (7 pts) with Haunter (6 pts) and keeps Swinub as the 2-cost priority-Ice slot, for **39/40 points**. Haunter is Ghost/Poison: immune to Normal (Extreme Speed) and Fighting (Aura Sphere), and its Lv50 Speed 115 beats Lucario's 110. All four moves (shadow-ball, energy-ball, psychic, thunderbolt) are Gen-4 legal and simulator-supported; the official validator accepts the team.

Local official-engine screen, 50 seeds × eight non-troll variants with `policy4`:

| Variant | `team5` | `team6` |
|---|---:|---:|
| public_canonical | 90.0% | 82.0% |
| offensive | 90.0% | 86.0% |
| defensive | 82.0% | 86.0% |
| speed | 92.0% | 80.0% |
| status | 82.0% | 84.0% |
| glaceon | 98.0% | 96.0% |
| salamence | 96.0% | 76.0% |
| glaceon_salamence | 98.0% | 98.0% |
| **Overall** | **91.0%** | **86.0%** |

On the Giratina/Lucario troll variant over the same seeds, `team5` scored 84% and `team6` 60%. Diagnostics:
- Replacing Sneasel removes the strong priority-Ice answer to Garchomp and Salamence; Salamence drops 20 points.
- Haunter is 2× weak to Ground (Poison typing), so Garchomp's Earthquake (122 Speed > 115) one-shots it before it can act — observed directly in seed 2 of `public_canonical`.
- A control with Misdreavus (pure Ghost, same 7-pt cost) scored 73.8%, confirming the loss is mostly the loss of Sneasel's role, not only Haunter's Ground weakness.
- Keeping Sneasel and dropping Weavile to fit Haunter scored 82.2%, so Haunter does not mix well with this core under the current policy.

`team6` was promoted to `team.json` per the user's explicit request despite the local regression, because the real simulator does not reproduce local seeds exactly and the user's log is direct evidence of the Extreme Speed failure mode. It needs a 500-simulation real-simulator run before any performance claim. Results: `logs/official_eval_haunter_baseline50.json`, `logs/official_eval_haunter_candidate50.json`, `logs/official_eval_misdreavus50.json`, `logs/official_eval_haunter_keep_sneasel50.json`, `logs/official_eval_haunter_baseline_troll50.json`, `logs/official_eval_haunter_candidate_troll50.json`.

A follow-up `versions/policies/policy5.py` made the forced-switch scorer penalize sub-85%-accuracy OHKOs (matching move selection, where `policy4` already penalizes Focus Blast). Against a Lucario that has only used Extreme Speed, this changes the forced-switch scores from Alakazam 767 / Haunter 588 to Haunter 588 / Alakazam 527, so Haunter becomes the preferred switch-in. On the 50-seed benchmark, however, `team6 + policy5` still scored 86.0% and `team5 + policy5` 90.8% versus 91.0% for `team5 + policy4`; `policy5` was not promoted. Note: Slaking is not locked out of switching in either policy or the engine — it is eligible for forced and proactive switches like every other active Pokémon.

## 13. Hybrid screen, switch experiment, and `team12` — 2026-11-27

Eight numbered hybrids were built by mixing the `team2` counter chain with the `team5`/`team6` priority and anti-Lucario cores. All are official-engine legal and ≤40 points. They were screened on seeds 0–49 with the nine private-style variants plus published `public_bot`; `troll` was kept only as a diagnostic row. The primary mean excludes `troll`.

| Arm | Composition | Non-troll mean | `public_bot` | `troll` |
|---|---|---:|---:|---:|
| `team2 + policy2` | Starmie/Alakazam/Staraptor/Ralts/Pichu core | 90.22% | 84% | 72% |
| `team5 + policy4` | Weavile/Sneasel/Swinub core | **90.44%** | **94%** | **84%** |
| `team6 + policy4` | Haunter/Swinub core | 84.22% | 86% | 60% |
| `team7` | `team2` core + Sneasel/Swinub | 78.89% | 82% | 70% |
| `team8` | `team5` Weavile + Staraptor/Pichu | 79.56% | 76% | 68% |
| `team9` | `team2` core + Haunter/Swinub | 73.11% | 66% | 46% |
| `team10` | `team7` with Pichu instead of Swinub | 78.22% | 82% | 64% |
| `team11` | `team9` with Kirlia instead of Ralts | 77.78% | 72% | 48% |
| `team12` | `team5` with Pichu instead of Swinub | 89.78% | 92% | 82% |
| `team13` | Weavile/Haunter/Kirlia, no priority Ice | 84.44% | 86% | 62% |
| `team14` | `team9` with Pichu instead of Swinub | 72.89% | 66% | 48% |

`team12` was the only hybrid within a point of `team5`, so it received a full run with `policy4` on the nine non-troll variants:

| Seeds | `team5 + policy4` | `team12 + policy4` | Delta |
|---|---:|---:|---:|
| 0–499 | **91.51%** | 90.69% | −0.82 |
| 500–699 | **92.94%** | 91.78% | −1.16 |

Zero policy fallbacks in both runs. `team12` is slightly better than the old `team2` baseline (89.73% / 90.11%) but clearly below `team5`, so no hybrid was promoted. Screen logs are `logs/official_eval_*_screen50.json`; full logs are `logs/official_eval_team12_policy4_0_499.json` and `logs/official_eval_team12_policy4_500_699.json`.

`versions/policies/policy6.py` tested the requested switching idea: exact opponent Speed from `OPP_STATS`, an outsped + predicted-lethal + best-move-under-50% trigger, and a finisher bonus for priority or guaranteed-OHKO switch-ins. On the same 50-seed screen it regressed the strong teams:

| Team | Baseline policy | `policy6` | Delta |
|---|---:|---:|---:|
| `team2` | 90.22% (`policy2`) | 86.67% | −3.55 |
| `team5` | 90.44% (`policy4`) | 88.22% | −2.22 |
| `team6` | 84.22% (`policy4`) | 84.44% | +0.22 |
| `team7` | 78.89% (`policy4`) | 79.11% | +0.22 |
| `team12` | 89.78% (`policy4`) | 89.78% | 0.00 |

It is rejected and archived at `versions/policies/policy6.py`. The exact opponent-speed lookup is a genuine fix, but the extra switching is not: like the earlier lethal-switch experiments, it gives up too much immediate damage to be worth a possible better matchup. The active `team.json` / `policy.py` pair is unchanged.

## 14. Real simulator with Cynthia's battle policy enabled — 2026-11-27

User-run on the real simulator with **500 combined iterations across public ± Giratina-Altered**, custom policies confirmed loaded, and the exact numbered files from the repo:

| Pair | Real simulator | Local official-engine screen (50 seeds, non-troll) |
|---|---:|---:|
| `team2 + policy2` | **64.40%** | 90.22% |
| `team5 + policy4` | **69.20%** | 90.44% |
| `team6 + policy4` | **64.20%** | 84.22% |

The older 91.8% `team2` figure is **retired**: it came from a run where Cynthia's battle policy was not set. The absolute gap between local and real results is large, but the ordering is consistent — `team5` is best in both. That makes `team5 + policy4` the main candidate for the hidden variants, while promoted `team6 + policy4` is no better than `team2` under the corrected real setup.

Next step: randomized-seed real-sim runs of the public-derived what-if rosters (`salamence`, `glaceon_for_roserade_salamence`, `glaceon_salamence`, `glaceon`) for `team5`, `team6`, and `team2` as control. Those rosters are not private variants; they are locally generated from public data in `tools/official_bench.py`.

## 15. Randomized API benchmark and moveset optimization — 2026-11-27

`tools/api_random_bench.py` starts `launch_ui.py` on a spare port with Cynthia pinned to one public-derived roster and POSTs to `/api/evaluate`. The endpoint takes an explicit seed list; it does not randomize by itself. Each variant therefore uses one reproducible randomized 500-seed list (`seed_base=20261127`), and the same list is reused for every arm. Full per-seed logs are `logs/api_eval_random500_<variant>_<arm>.json`; the aggregate is `logs/api_eval_random500_summary.json`.

| Arm | public_canonical | salamence | glaceon | glaceon_salamence | glaceon_for_roserade_salamence | Mean | Worst |
|---|---:|---:|---:|---:|---:|---:|---:|
| `team2 + policy2` | 88.0% | 71.8% | 96.8% | 95.0% | 76.4% | 85.60% | 71.8% |
| `team5 + policy4` | **93.0%** | 92.8% | 96.8% | **99.0%** | 82.8% | **92.88%** | **82.8%** |
| `team6 + policy4` | 87.8% | 78.0% | 94.2% | 95.8% | 75.6% | 86.28% | 75.6% |
| `team12 + policy4` | 91.4% | 90.6% | 96.0% | 98.8% | 79.6% | 91.28% | 79.6% |
| `team15 + policy4` | 86.8% | **98.2%** | 91.6% | 91.2% | 90.4% | 91.64% | 86.8% |
| `team16 + policy4` | 85.6% | 95.0% | 80.4% | 74.4% | **95.8%** | 86.24% | 74.4% |
| `team17 + policy4` | 86.4% | 98.0% | 91.2% | 91.2% | 89.0% | 91.16% | 86.4% |
| `team18 + policy4` | 91.8% | 95.8% | 92.8% | 93.0% | 68.2% | 88.32% | 68.2% |
| `team19 + policy4` | 91.4% | 95.2% | 93.0% | 91.8% | 65.8% | 87.44% | 65.8% |
| `team20 + policy4` | 93.0% | 92.6% | 83.4% | 83.6% | 71.4% | 84.80% | 71.4% |
| `team21 + policy4` | 84.4% | 83.8% | 93.8% | 98.0% | 71.4% | 86.28% | 71.4% |

The exact damage checks explain why the move swaps behave this way:

- Slaking's `strength` does 50–60% to Gastrodon; `earthquake` only 42–50% and `thunder-punch` does 0. Removing Strength loses the best Gastrodon answer.
- Slaking's `thunder-punch` does 61–73% to Milotic versus 49–58% for Strength, but it is useless against Gastrodon.
- Slaking's `fire-punch` does 56–67% to Glaceon versus 45–54% for Strength. Dropping Fire Punch collapses on `glaceon_for_roserade_salamence` (`team18` 68.2%, `team19` 65.8%, `team20` 71.4%).
- Pichu's `thunderbolt` does only 25–29% to a full-health Milotic and 0 to Gastrodon. It can chip, not reliably finish.
- Alakazam's `energy-ball` does 99–118% to Gastrodon; Ralts's `magical-leaf` does 32–39% to Gastrodon and 13–15% to Milotic.
- Weavile and Sneasel have no damaging Grass or Electric moves in the Gen 4 learnset. Their `ice-punch` is 2× against Gastrodon and Dragons, but neutral against Milotic.

Conclusion: `team15`/`team17` are strong Salamence specializations, and `team16` is the best on `glaceon_for_roserade_salamence`, but none generalizes. `team5 + policy4` still has the best mean and best worst-case row, so no team was promoted. Pichu over Ralts (`team21`) or over Swinub (`team12`) also failed to beat `team5`. The active `team.json` / `policy.py` pair is unchanged.

## 16. Garchomp / Metagross as the dragon answer — 2026-11-27

The user asked whether Alakazam should be replaced by Garchomp or Metagross and the rest rebuilt around one dedicated dragon answer. Seventeen legal teams (`team22`–`team38`) were screened on the official engine over seeds 0–49 with all nine non-troll variants (`logs/official_eval_team*_policy4_dragon_screen50.json`). The five strongest or most diagnostic arms then received a randomized 500-seed API run on the same seed lists used in §15.

The budget makes the idea structurally expensive:

- Slaking (13) + Garchomp/Metagross (11) + Alakazam (8) + the cheapest Ice hitter, Sneasel (7) + two 1-point fillers = **41**. Alakazam and a real Ice hitter cannot coexist with an 11-point dragon answer.
- Slaking (13) + Garchomp/Metagross (11) + Weavile (9) + Sneasel (7) + two 1-point fillers = **42**. Both Ice hitters cannot coexist either.
- A direct Alakazam replacement therefore has to choose between keeping Alakazam or keeping the Ice priority core. `team33`/`team34` keep Alakazam and drop both Ice hitters; `team23`/`team37` keep Weavile and drop Alakazam.

Official-engine screen (50 seeds × nine non-troll variants; abbreviated columns, full logs in `logs/`):

| Team | Cost | Overall | public | defensive | salamence | glaceon_for_roserade_salamence |
|---|---:|---:|---:|---:|---:|---:|
| `team5 + policy4` (control) | 40 | **90.44%** | 90.0% | 82.0% | 96.0% | 86.0% |
| `team23` Garchomp + Weavile + Kirlia/Pichu/Swinub | 39 | 73.56% | 66.0% | 48.0% | 70.0% | 68.0% |
| `team37` Garchomp + Weavile + Kirlia/Pichu/Ralts | 38 | **74.22%** | 66.0% | 48.0% | 72.0% | 72.0% |
| `team33` Garchomp + Alakazam, no Ice hitter | 38 | 74.00% | 56.0% | 68.0% | 86.0% | 68.0% |
| `team26` Garchomp + Sneasel + Kirlia/Pikachu/Swinub | 40 | 71.33% | 62.0% | 54.0% | 72.0% | 60.0% |
| `team27` Metagross + Weavile + Kirlia/Pichu/Swinub | 39 | 58.22% | 54.0% | 42.0% | 54.0% | 42.0% |
| `team34` Metagross + Alakazam, no Ice hitter | 38 | 50.22% | 32.0% | 32.0% | 58.0% | 44.0% |

The remaining candidate archetypes were worse: Garchomp/Metagross with Sceptile or Abomasnow (`team24`, `team25`, `team29`, `team30`) collapsed on public/defensive/status rows, and Metagross with Thunder Punch Slaking (`team28`, `team32`) was the worst of the Weavile arms. `policy5` did not rescue the best arms: `team23` stayed at 73.56% and `team27` moved only 58.22% → 59.11%.

Randomized 500-seed API confirmation:

| Arm | public_canonical | salamence | glaceon | glaceon_salamence | glaceon_for_roserade_salamence | Mean | Worst |
|---|---:|---:|---:|---:|---:|---:|---:|
| `team5 + policy4` | **93.0%** | **92.8%** | 96.8% | **99.0%** | **82.8%** | **92.88%** | **82.8%** |
| `team37 + policy4` | 65.6% | 75.6% | **93.4%** | 90.6% | 68.6% | 78.76% | 65.6% |
| `team23 + policy4` | 66.0% | 74.6% | 93.0% | 90.6% | 69.0% | 78.64% | 66.0% |
| `team33 + policy4` | 63.4% | 87.4% | 89.0% | 93.4% | 59.8% | 78.60% | 59.8% |
| `team26 + policy4` | 62.2% | 70.4% | 87.6% | 91.6% | 45.6% | 71.48% | 45.6% |
| `team34 + policy4` | 42.4% | 59.8% | 75.0% | 82.4% | 34.4% | 58.80% | 34.4% |

Why this happens:

- Alakazam's Energy Ball does **99–118%** to Gastrodon; Kirlia's Magical Leaf does only **43–52%**, Ralts's **32–39%**, and Pichu/Pikachu's Thunderbolt does **0%**.
- Alakazam's Psychic does **60.7–72.4%** to Lucario. Metagross covers Lucario with Earthquake, but Garchomp's best answer is Earthquake too; neither replaces Alakazam's special pressure.
- Pichu Thunderbolt is only **25–29%** to Milotic, Pikachu **32–39%**, while Slaking Strength is **49–58%**. Neither cheap Electric slot closes kills reliably.
- Weavile and Sneasel remain the best dragon hitters: Weavile Ice Punch is **141–169%** vs Salamence and **114–138%** vs Garchomp; Sneasel Ice Punch is **115–136%** / **94–114%**. Dropping either for a 1-point filler loses more than Garchomp/Metagross gains.
- Garchomp and Metagross can hurt dragons, but they cannot cover Grass/Electric roles at the same time. Metagross Ice Punch is **106–125%** vs Salamence and **85–101%** vs Garchomp, yet Metagross has no Grass/Electric move.

Conclusion: the best direct replacement, `team37 + policy4`, is still about **14 points worse** on the screen and **14 points worse** on randomized API mean than `team5 + policy4`. Keeping Alakazam and adding Garchomp (`team33`) is also about 14 points worse because it loses both Ice hitters. No team was promoted during that experiment. The team was later finalized as `team5`; the policy was subsequently promoted from `policy4` to `policy11` in §22, so do not read this old pairing as current.

## 17. Speculative swap-prediction variants — 100 seeds

`data/swap_predictions.csv` is a user-supplied prediction, not confirmed hidden
intel. `tools/swap_predictions.py` turns it into 18 `pred_*` variants; see
`docs/SWAP_PREDICTIONS.md` for construction, aliases, and full split tables.
These runs use the finalized `team5 + policy4` pair, exclude `troll`, and do
not read `variants_private/`.

| Variant | Combined 100-seed win rate |
|---|---:|
| `public_canonical` control | 91% |
| `pred_togekiss_for_milotic` | 99% |
| `pred_umbreon_for_spiritomb` | 99% |
| `pred_tentacruel_for_milotic` | 98% |
| `pred_dragonite_for_garchomp` | 97% |
| `pred_lapras_for_milotic` | 97% |
| `pred_bronzong_for_spiritomb` | 96% |
| `pred_dusknoir_for_spiritomb` | 96% |
| `pred_gallade_for_lucario` | 96% |
| `pred_vaporeon_for_milotic` | 93% |
| `pred_salamence_for_garchomp` | 91% |
| `pred_electivire_for_lucario` | 86% |
| `pred_togekiss_for_gastrodon` | 75% |
| `pred_gengar_for_roserade` | 74% |
| `pred_alakazam_for_roserade` | 71% |
| `pred_first_choice_core` | 60% |
| `pred_alt_core` | 58% |
| `pred_espeon_for_roserade` | 53% |
| `pred_infernape_for_lucario` | 52% |

Logs: `logs/official_eval_predictions_50.json` (seeds 0–49) and
`logs/official_eval_predictions_holdout50.json` (seeds 50–99). The high and low
rows were stable across both halves. These are local what-if results only; at
the time no submission change was justified. Boss-mode replay in §22 later gave
the real-simulator-equivalent evidence that promoted `policy10`'s body as
`policy11`.

## 18. policy7 candidate — narrow Espeon/Infernape fix

`policy7.py` is a non-promoted candidate: `policy4` plus two observation-only
switches described in `docs/POLICY_DESIGN.md`. Team stays `team5`; at the time
the active `policy.py` was `policy4`, and it is now `policy11`. These are local
non-boss official-engine runs; the rows are still prediction-only.

| Variant | policy4, 100 seeds | policy7, 100 seeds | policy4, 200 seeds | policy7, 200 seeds |
|---|---:|---:|---:|---:|
| `public_canonical` | 91% | 91% | 90.0% | 90.0% |
| `pred_espeon_for_roserade` | 53% | **77%** | 47.5% | **77.0%** |
| `pred_infernape_for_lucario` | 52% | **66%** | 49.0% | **63.5%** |
| `pred_alt_core` | 58% | **70%** | 54.0% | **69.5%** |

The 100-seed full sweep across nine public/custom variants and all 18
`pred_*` variants showed no other changed row. Logs:
`logs/official_eval_policy7_predictions_50.json`,
`logs/official_eval_policy7_predictions_holdout50.json`, and
`logs/official_eval_policy7_focus_200.json`. Do not read this as confirmed
hidden-variant intel; promote only with real-simulator evidence.

## 19. Crit-stage sensitivity — 200 seeds, ten variants

`--crit stageN` shifts the shared crit-stage probability table by N stages for
**both** sides; move data is untouched. Stage 0 is the shipped table:

| Mode | Stage 0 | Stage 1 | Stage 2 | Stage 3 | Stage 4 |
|---|---:|---:|---:|---:|---:|
| `stage0` / `normal` | 6.25% | 12.5% | 25% | 33.3% | 50% |
| `stage1` | 12.5% | 25% | 33.3% | 50% | 50% |
| `stage2` | 25% | 33.3% | 50% | 50% | 50% |

Only stage 0 and stage 1 moves occur in these battles. The stage-1 moves are
Weavile's `night-slash`, Sneasel's `shadow-claw`, and Cynthia Garchomp's
`stone-edge`; they go 12.5% → 25% → 33.3%. Every other move goes
6.25% → 12.5% → 25%. `policy.py` hardcodes `CRIT_PROB` at the shipped values,
so the player policy keeps scoring at base odds while Cynthia's `engine.ai_core`
reads the shifted config; this asymmetry is part of the measured effect.

All runs use `team5`, seeds 0–199, and the same ten variants as §9 (`troll`
included only as a diagnostic). Zero policy fallbacks in every run.

### 10-variant screen, `policy4`

| Variant | `stage0` | `stage1` | `stage2` |
|---|---:|---:|---:|
| troll | 83.0% | 86.0% | 88.5% |
| public_canonical | 90.0% | 93.5% | 92.5% |
| offensive | 95.5% | 95.5% | 94.5% |
| defensive | 81.5% | 84.5% | 95.0% |
| speed | 95.0% | 96.5% | 95.5% |
| status | 90.5% | 94.5% | 96.0% |
| glaceon | 98.5% | 95.0% | 94.5% |
| salamence | 94.5% | 96.5% | 94.5% |
| glaceon_salamence | 97.5% | 96.5% | 99.0% |
| glaceon_for_roserade_salamence | 82.5% | 88.0% | 87.0% |
| **Overall** | **90.85%** | **92.65%** | **93.70%** |

`policy7` is effectively identical on this set: every row matches except
`defensive` at `stage1` (84.0% instead of 84.5%), giving 92.60% overall at
`stage1` and the same 90.85% / 93.70% at the endpoints. Wins get shorter as
crits rise — `public_canonical` drops from 12.21 to 11.33 to 10.51 average
turns — and the aggregate first faint is always Slaking.

### Four prediction rows where `policy7` differs

These are the same focus variants used in §18; they are prediction-only, not
hidden-variant evidence.

| Variant / policy | `stage0` | `stage1` | `stage2` |
|---|---:|---:|---:|
| `public_canonical`, `policy4` | 90.0% | 93.5% | 92.5% |
| `public_canonical`, `policy7` | 90.0% | 93.5% | 92.5% |
| `pred_espeon_for_roserade`, `policy4` | 47.5% | 66.5% | 77.0% |
| `pred_espeon_for_roserade`, `policy7` | 77.0% | 88.0% | 89.0% |
| `pred_infernape_for_lucario`, `policy4` | 49.0% | 60.0% | 69.0% |
| `pred_infernape_for_lucario`, `policy7` | 63.5% | 65.5% | 72.0% |
| `pred_alt_core`, `policy4` | 54.0% | 58.0% | 55.5% |
| `pred_alt_core`, `policy7` | 69.5% | 73.0% | 69.0% |
| **Overall, `policy4`** | **60.12%** | **69.50%** | **73.50%** |
| **Overall, `policy7`** | **75.00%** | **80.00%** | **80.62%** |

The `policy7` advantage narrows as crits rise (+29.5 / +21.5 / +12.0 points on
Espeon, +14.5 / +5.5 / +3.0 on Infernape) but never disappears. Both policies
still lose these rows far more often than the canonical roster.

Treat this as a mechanics sensitivity check, not a team or policy promotion
signal. The older `crit50` run in §9 used a different rule (all early stages
floored at 50%) and scored 89.40% over the same seed range, so it is not
directly comparable with `stage2`. Logs:
`logs/official_eval_normal_200_policy4.json`,
`logs/official_eval_critstage1_policy4_200.json`,
`logs/official_eval_critstage2_policy4_200.json`,
`logs/official_eval_normal_200_policy7.json`,
`logs/official_eval_critstage1_policy7_200.json`,
`logs/official_eval_critstage2_policy7_200.json`, and the four matching
`*_focus_*_200.json` files.

## 20. policy8 — guarded version of the policy7 switches (not promoted)

`policy8.py` rewrites policy7's two switches as a small rule table. Espeon →
Weavile/Sneasel now skips when Slaking already has an expected OHKO and checks
that the incoming mon survives Espeon's moves; Garchomp → Weavile/Swinub now
requires an Earthquake survival and a minimum-roll OHKO; candidate choice uses
`_switch_score`. A direct Infernape → Alakazam switch was added first and then
removed: it gave Infernape a free attack before Alakazam moved, a crit OHKOed
the incoming Alakazam, and `pred_alt_core` lost two wins on seeds 0–99.

| Test | `policy4` | `policy7` | `policy8` |
|---|---:|---:|---:|
| 100 seeds × 28 variants (includes troll diagnostic) | 85.50% | 87.29% | 87.29% |
| 200-seed focus, normal crits | 60.12% | 75.00% | 75.00% |
| 200-seed focus, stage1 crits | 69.50% | 80.00% | 80.00% |
| 200-seed focus, stage2 crits | 73.50% | 80.62% | 80.62% |
| 200-seed holdout focus (500–699), normal crits | — | 77.25% | 77.25% |

Every row and every individual seed matches `policy7`; there are zero
`policy8` vs `policy7` result differences in any of the runs above. The guards
therefore add robustness to damaged or burned benches without changing measured
win rate. They were not promotion evidence on their own; `policy8`'s guarded
rule table was carried into `policy10` and promoted as `policy11` only after the
boss-mode replay in §22. `policy7` and `policy8` remain unpromoted candidate
files. Logs:
`logs/official_eval_policy8_screen100_policy4.json` /
`logs/official_eval_policy8_screen100_policy7.json` / the final
`logs/official_eval_policy8_screen100_policy8_v2.json` (the unsuffixed
`..._policy8.json` is the rejected Infernape-rule draft),
`logs/official_eval_normal_focus_policy8_200.json`,
`logs/official_eval_critstage{1,2}_focus_policy8_200.json`, and
`logs/official_eval_holdout_focus_policy{7,8}_200.json`.

## 21. Isolated opponent-speed lookup (policy9 / policy10)

`policy9` adds `_opp_speed()` and uses it in `_switch_score()` instead of
`_speed(opp)`, which defaulted to 100 because the opponent observation has no
raw stats. `policy10` applies the same two edits on top of `policy8`. No other
policy6 changes are included.

| Seeds × 28 variants | Base | + speed lookup | Delta |
|---|---:|---:|---:|
| 0–99 | `policy4` 85.50% | `policy9` 85.54% | +0.04 |
| 0–499 | `policy4` 84.81% | `policy9` 84.89% | +0.08 |
| 0–99 | `policy8` 87.29% | `policy10` 87.32% | +0.03 |
| 0–499 | `policy8` 86.89% | `policy10` 86.96% | +0.07 |
| 500–699 | `policy4` 85.36% | `policy9` 85.38% | +0.02 |
| 500–699 | `policy8` 87.59% | `policy10` 87.61% | +0.02 |

On 500 seeds the changed battles are `pred_bronzong_for_spiritomb` +4,
`pred_first_choice_core` +5, `pred_togekiss_for_milotic` +2, and
`pred_lapras_for_milotic` -1. `policy10` gains one additional alt-core win.
The holdout adds two gains and one loss in each pair, for 13 wins gained and
2 lost across seeds 0–699. The direction is repeatable but the magnitude is
tiny and concentrated in prediction-only rows. Neither candidate was promoted
from non-boss evidence; `policy10`'s body was promoted as `policy11` after the
boss-mode replay in §22. Logs:
`logs/official_eval_policy8_screen100_policy4.json`,
`logs/official_eval_policy8_screen100_policy8_v2.json`,
`logs/official_eval_policy{9,10}_screen100.json`,
`logs/official_eval_policy{4,8,9,10}_screen500.json`, and
`logs/official_eval_policy{4,8,9,10}_screen_holdout200.json`.

## 22. Boss-mode replay and promotion of `policy11`

`tools/official_bench.py --boss` reproduces the real simulator's UI condition
without changing `CynthiaXCustodia/`: `runner.run_battle` receives
`variant="policy"` so `Battle` enables boss damage tuning, while
`_BossConfiguredBot` loads the requested roster config. Smoke test on seeds
0–4: `public_canonical` drops from 100% (non-boss) to 80% (boss), confirming
the switch.

Over 500 seeds × two published rosters (`public_canonical` and the Giratina
`troll` team), all five policies are identical:

| Policy | public_canonical | troll | Combined |
|---|---:|---:|---:|
| `policy4` | 67.6% | 59.2% | 63.4% |
| `policy7` | 67.6% | 59.2% | 63.4% |
| `policy8` | 67.6% | 59.2% | 63.4% |
| `policy9` | 67.6% | 59.2% | 63.4% |
| `policy10` | 67.6% | 59.2% | 63.4% |

There are **zero per-seed differences** between any pair. This is consistent
with the non-boss results: all candidate-specific decisions are on speculative
swap rows, none on the two published rosters.

A 100-seed screen across all 28 public, Glaceon/Salamence, prediction and troll
rows exercises those decisions:

| Policy | Overall (100 × 28) | Changed battles vs `policy4` |
|---|---:|---:|
| `policy4` | 57.64% | — |
| `policy7` | 58.71% | 32 |
| `policy8` | 58.71% | 32, same seeds as `policy7` |
| `policy9` | 57.82% | 5 |
| `policy10` | **58.96%** | 39 |

Every public, Glaceon, Salamence and troll row is still identical. Gains appear
only in `pred_alt_core`, `pred_espeon_for_roserade`,
`pred_infernape_for_lucario`, `pred_bronzong_for_spiritomb`,
`pred_first_choice_core` and `pred_gengar_for_roserade`. `policy10` has one
Espeon loss but 13 net Espeon wins, so it remains the best boss-mode candidate.

The 500-seed confirmation keeps the same shape:

| Policy | Overall (500 × 28) | Changed battles vs `policy4` | Gains / losses |
|---|---:|---:|---:|
| `policy4` | 63.95% | — | — |
| `policy7` | 65.51% | 237 | 228 / 9 |
| `policy8` | 65.51% | 237 | 228 / 9 |
| `policy9` | 64.09% | 19 | 19 / 0 |
| `policy10` | **65.69%** | 261 | 252 / 9 |

Every public, Glaceon, Salamence and troll row is still identical at 500 seeds.
`policy10`'s gains are on `pred_alt_core` +11.6 pts,
`pred_espeon_for_roserade` +19.8, `pred_infernape_for_lucario` +13.6,
`pred_bronzong_for_spiritomb` +2.0, `pred_first_choice_core` +1.2,
`pred_gengar_for_roserade` +0.2 and `pred_togekiss_for_milotic` +0.2. The 9
losses are all Espeon seeds.

The 200-seed holdout (500–699) agrees: `policy4` 62.98% → `policy10` 64.89%,
with 112 wins gained and 5 lost across 5,600 battles. Changed rows are
`pred_alt_core` 48.5% → 59.5%, `pred_espeon_for_roserade` 32.0% → 56.0%,
`pred_infernape_for_lucario` 32.5% → 49.5%, `pred_bronzong_for_spiritomb`
70.5% → 72.0%, and `pred_first_choice_core` 46.0% → 46.0% with one gain and
one loss. Public, Glaceon, Salamence and troll rows are unchanged again.
Across all 700 seeds × 28 variants, `policy4` is 63.67% and `policy10` is
**65.46%**.

`policy10.py` was therefore copied to `policy11.py` with only the status header
changed, then mirrored to `policy.py` and `versions/policies/policy11.py`. The
official policy check passes, and a promoted smoke run on seeds 0–9 matches
`policy10` result-for-result. Logs:
`logs/official_eval_boss_{policy4,policy7,policy8,policy9,policy10}_500.json`,
`logs/official_eval_boss_screen100_{policy4,policy7,policy8,policy9,policy10}.json`,
`logs/official_eval_boss_screen500_{policy4,policy7,policy8,policy9,policy10}.json`,
`logs/official_eval_boss_holdout200_{policy4,policy10}.json`, and
`logs/official_eval_boss_policy_promoted_smoke.json`.

## 23. Current submission — 1000 seeds, non-boss, no troll, 27 variants

The active pair is `team.json` + `policy.py` (`team5` + `policy11`). All three
runs below use seeds 0–999, boss mode off, `troll` excluded, and the same 27
variant aliases: nine non-troll published/custom rosters plus the 18 speculative
`pred_*` rows from `data/swap_predictions.csv`. Each cell is 1000 battles.
The official policy check passes and policy fallbacks are zero in all runs.

| Variant | Normal | Stage 1 | Stage 2 |
|---|---:|---:|---:|
| `public_canonical` | 93.50% | 94.30% | 92.00% |
| `offensive` | 96.30% | 95.90% | 92.70% |
| `defensive` | 82.50% | 84.40% | 94.00% |
| `speed` | 93.70% | 95.10% | 94.60% |
| `status` | 90.00% | 93.70% | 95.00% |
| `glaceon` | 96.60% | 96.80% | 95.70% |
| `salamence` | 94.90% | 95.50% | 93.50% |
| `glaceon_salamence` | 98.50% | 98.10% | 98.60% |
| `glaceon_for_roserade_salamence` | 83.60% | 87.50% | 88.80% |
| `pred_alakazam_for_roserade` | 72.60% | 69.80% | 72.40% |
| `pred_alt_core` | 72.90% | 69.70% | 66.00% |
| `pred_bronzong_for_spiritomb` | 96.70% | 97.40% | 95.80% |
| `pred_dragonite_for_garchomp` | 97.80% | 97.20% | 94.80% |
| `pred_dusknoir_for_spiritomb` | 92.60% | 94.70% | 94.70% |
| `pred_electivire_for_lucario` | 87.90% | 89.90% | 91.20% |
| `pred_espeon_for_roserade` | 77.00% | 86.30% | 85.50% |
| `pred_first_choice_core` | 64.00% | 65.70% | 68.00% |
| `pred_gallade_for_lucario` | 92.50% | 92.20% | 94.40% |
| `pred_gengar_for_roserade` | 71.30% | 77.80% | 78.30% |
| `pred_infernape_for_lucario` | 64.30% | 66.20% | 70.60% |
| `pred_lapras_for_milotic` | 94.30% | 93.30% | 93.10% |
| `pred_salamence_for_garchomp` | 93.70% | 94.80% | 95.10% |
| `pred_tentacruel_for_milotic` | 92.40% | 91.30% | 89.80% |
| `pred_togekiss_for_gastrodon` | 77.40% | 87.20% | 87.40% |
| `pred_togekiss_for_milotic` | 97.60% | 96.80% | 94.70% |
| `pred_umbreon_for_spiritomb` | 98.60% | 97.50% | 96.80% |
| `pred_vaporeon_for_milotic` | 94.80% | 94.40% | 92.00% |
| **Published/custom mean** | **92.18%** | **93.48%** | **93.88%** |
| **`pred_*` mean** | **85.47%** | **86.79%** | **86.70%** |
| **Combined non-troll mean** | **87.70%** | **89.02%** | **89.09%** |

`--crit stageN` shifts crit odds for both sides while `policy11` keeps the
shipped/base crit table in its scoring, so this is a sensitivity check, not a
retune. `pred_*` rows are prediction-only robustness checks. Max policy latency
was 20.69 ms / 20.81 ms / 22.55 ms for normal / stage1 / stage2. Logs:
`logs/official_eval_latest_1000_normal.json`,
`logs/official_eval_latest_1000_stage1.json`, and
`logs/official_eval_latest_1000_stage2.json`, with matching `.txt` files.

## Reproducing

```bash
cd CynthiaXCustodia && python -m engine.policy --check ../policy.py && cd ..
python tools/official_bench.py --seeds 0-99 --out logs/official_eval.json
VARIANTS=public_canonical,offensive,defensive,speed,status,glaceon,salamence,glaceon_salamence,glaceon_for_roserade_salamence,predictions
python tools/official_bench.py --variants "$VARIANTS" --seeds 0-999 --out logs/official_eval_latest_1000_normal.json
python tools/official_bench.py --variants "$VARIANTS" --seeds 0-999 --crit stage1 --out logs/official_eval_latest_1000_stage1.json
python tools/official_bench.py --variants "$VARIANTS" --seeds 0-999 --crit stage2 --out logs/official_eval_latest_1000_stage2.json
python tools/official_bench.py --variants public_canonical,offensive,defensive,speed,status,glaceon,salamence,glaceon_salamence,glaceon_for_roserade_salamence --seeds 0-499 --out logs/official_eval_team5_policy4_0_499.json
python tools/official_bench.py --variants public_canonical,predictions --seeds 0-99 --out logs/official_eval_predictions_100.json
python tools/official_bench.py --crit stage1 --seeds 0-199 --out logs/official_eval_critstage1_200.json
python tools/official_bench.py --crit stage2 --seeds 0-199 --out logs/official_eval_critstage2_200.json
python tools/official_bench.py --boss --seeds 0-499 --out logs/official_eval_boss_policy_500.json
```
