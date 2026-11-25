# Progression log

Chronological record of decisions, evidence, and reversals. Numbers below are from the local proxy unless explicitly marked **real sim**.

## 1. Reading the original log

`logs/log792963_1_1.txt` (policy 1 / team 1) fought Giratina-Altered despite a `Variant: public` header. Source of the mismatch: the local runner remaps `public` → `policy` when a custom policy is passed. The public `policy` variant is the Giratina team.

That log was also a **loss**: Slaking killed Giratina, died to Lucario's Extreme Speed, Starmie and Staraptor traded, then Milotic Surf one-shot Ralts (253, crit) and Pichu (118). This established the team's central weakness: the two 1-point fillers cannot survive a hit once the counter chain breaks.

## 2. Auditing the original artifacts

- `old_teams/team1.json`: legal, cost 40/40 — Slaking 13, Starmie 9, Alakazam 8, Staraptor 8, Ralts 1, Pichu 1.
- `policy1.py`: used guessed observation keys and contained dead setup/recovery logic. It scored 46.7% mean across six public variants.

## 3. Building the curated policy

Generated static lookup tables from the official CSVs:

- `OPP_STATS` — level-50 stats for all default-form species with BST ≥ 430 plus Giratina-Altered.
- `MOVE_INFO` — type, category, power, accuracy, priority, crit rate for every supported damaging move, plus two opponent-only moves (`shadow-force`, `shadow-bone`).

The policy uses exact floor-by-floor damage, full type chart, speed/stage/paralysis math, priority, recoil/drain adjustments, expected-damage move scoring, guaranteed-KO bonuses, and selective switching.

Validation: `valid: true`, latencies `67.75, 0.99, 0.55` ms.

Policy comparison on the original team (50 seeds × 6 variants):

| Policy | Mean |
|---|---:|
| baseline | 49.3% |
| policy1 | 46.7% |
| official example `best_policy.py` | 79.0% |
| **curated** | **85.0%** |

The curated policy was kept.

## 4. Screening team archetypes

Eight archetypes were built and validated in `teams/`. On 50 seeds × 6 public variants with the curated policy:

| Team | Mean |
|---|---:|
| **team_current** | **85.0%** |
| team_official_best | 36.0% |
| team_eval_default | 34.7% |
| team_c_speed | 31.3% |
| team_b_coverage | 21.7% |
| team_e_special | 18.0% |
| team_a_generalist | 11.3% |
| team_d_bulky | 5.0% |

Surprise result: the original team beat every "optimised" example. Its cheap fillers are harmless because the policy avoids sending them into lethal matchups.

## 5. Testing lead order

Cynthia shuffles her lead; the player's slot 0 is fixed. Rotating each member into slot 0:

| Lead | Mean |
|---|---:|
| **Slaking** | **85.0%** |
| Alakazam | 78.0% |
| Ralts | 75.3% |
| Staraptor | 74.0% |
| Starmie | 71.7% |
| Pichu | 67.0% |

Alakazam was better only against Giratina (50% vs 42%) but worse everywhere else. Slaking stayed in slot 0.

## 6. Targeted anti-Giratina swaps

Sneasel's `night-slash` is not Gen-4-learnable in this dataset; it was replaced with `x-scissor` and the teams were revalidated.

| Team | Mean | Giratina variant |
|---|---:|---:|
| team_current | 85.0% | 42% |
| team_f_priority | 70.3% | 46% |
| team_h_no_alakazam | 57.0% | 32% |
| team_g_haunter | 47.7% | 26% |

Priority Ice / Sneasel bought +4 points on Giratina but cost 15+ elsewhere. Rejected.

## 7. Policy threshold sweep

Switch margin (15/35/55), cooldown (1/2/3), walled threshold (0.14/0.20) all left the mean at exactly 85.0%. Making the danger threshold more aggressive (`best_frac < 0.45`) dropped it to 83.3%. Conclusion: the default thresholds are already at a stable optimum on the proxy; stop tuning them without real-loss evidence.

## 8. Submission packaging and real result

Artifacts were numbered `team2.json` / `policy2.py`, and `save_log.sh` was added to file real logs as `log<seed>_2_2.txt`.

**Real sim, user-reported: 91.8% win rate over 500 simulations**, with and without Giratina-Altered present. This is the headline result and supersedes the proxy numbers.

## 9. Log analysis follow-up

Six logs were supplied as "3 wins, 3 losses", but all six are wins; `temp` is a duplicate of one of them. Analysis of the six wins and the single older loss is in `docs/LOG_ANALYSIS.md`. The immediate blocker is obtaining genuine losing logs before attempting to close the remaining 8.2%.
