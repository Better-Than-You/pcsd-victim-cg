# Benchmark results

Sections 1–8 are historical results from the removed local proxy engine. That reconstruction was **not** the real competition engine and its stat scaling differed from real logs; keep these tables only for provenance. The authoritative results are the official-engine runs in §§9–11. The user-reported real-simulator result was **91.8% over 500 runs for the old `team2`**; the promoted `team5` / `policy4` pair has not yet been measured there.

Historical proxy variants: `public_canonical`, `policy` (Giratina-Altered), `offensive`, `defensive`, `speed`, `status`. `variants_private/` was never used.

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

The status/setup rewrite changed which moves are legal and added new RNG draws for secondary effects, so the tables above are stale. The current submission pair (`team2.json` + `policy2.py`) was rebenchmarked unchanged after the rewrite:

| Team / policy | Public | Giratina | Offensive | Defensive | Speed | Status | Mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| **team2 + policy2** | 90 | 54 | 96 | 98 | 89 | 94 | **86.8** |

The Giratina variant remains the main local weakness. Treat all numbers in this file as directional only.

## 7. Team-specific status policy — 100 seeds × 6 variants

`team3.json` / `status_insurance` keeps Slaking, Starmie, Alakazam and Staraptor exactly as in team2, so no damage coverage is lost. Ralts and Pichu carry `thunder-wave` / `will-o-wisp`.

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

A 50-seed screen found Garchomp was the best pseudo-legendary core (67.3%), ahead of Salamence (51.0%), Metagross (38.0%), Dragonite (32.7%) and Tyranitar (17.7%). A Garchomp + Metagross core scored 29.3% with a Garchomp lead and 27.3% with a Metagross lead. Leading Kirlia instead of Garchomp gave a marginal 69.3% on 50 seeds but was not adopted. Proxy numbers only; the submission's real-simulator 91.8% still stands.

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
The 74.0% troll result is below the user-reported 91.8% real-simulator figure
and is not part of final scoring — the updated intel says the Giratina troll
team will not appear in a private variant. The Salamence placements that keep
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
`team.json`. The old 91.8% real-simulator result belongs to `team2` and does
not transfer; revalidate the promoted pair on the real simulator.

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

## Reproducing

```bash
cd CynthiaXCustodia && python -m engine.policy --check ../policy.py && cd ..
python tools/official_bench.py --seeds 0-99 --out logs/official_eval.json
python tools/official_bench.py --variants public_canonical,offensive,defensive,speed,status,glaceon,salamence,glaceon_salamence,glaceon_for_roserade_salamence --seeds 0-499 --out logs/official_eval_team5_policy4_0_499.json
```
