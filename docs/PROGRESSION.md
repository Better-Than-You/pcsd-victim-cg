# Progression log

Chronological record of decisions, evidence, and reversals. Numbers below are from the former local proxy unless explicitly marked **real sim** or **official engine**. The proxy engine has been removed; those tables are historical provenance only.

## 1. Reading the original log

`logs/log792963_1_1.txt` (policy 1 / team 1) fought Giratina-Altered despite a `Variant: public` header. Source of the mismatch: the local runner remaps `public` → `policy` when a custom policy is passed. The public `policy` variant is the Giratina team.

That log was also a **loss**: Slaking killed Giratina, died to Lucario's Extreme Speed, Starmie and Staraptor traded, then Milotic Surf one-shot Ralts (253, crit) and Pichu (118). This established the team's central weakness: the two 1-point fillers cannot survive a hit once the counter chain breaks.

## 2. Auditing the original artifacts

- `versions/teams/team1.json`: legal, cost 40/40 — Slaking 13, Starmie 9, Alakazam 8, Staraptor 8, Ralts 1, Pichu 1.
- `versions/policies/policy1.py`: used guessed observation keys and contained dead setup/recovery logic. It scored 46.7% mean across six public variants.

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

Eight archetypes were built and validated; they now live in `versions/teams/`. On 50 seeds × 6 public variants with the curated policy:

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

Artifacts were numbered `versions/teams/team2.json` / `versions/policies/policy2.py`, and `save_log.sh` was added to file real logs as `log<seed>_2_2.txt`.

**Real sim, user-reported at the time: 91.8% win rate over 500 simulations** for `team2`, with and without Giratina-Altered present. This superseded the proxy numbers at the time, but was later retired: the user confirmed Cynthia's battle policy was not set in that run. With the policy enabled, `team2 + policy2` scored 64.4% over 500 combined public ± Giratina iterations (§14).

## 9. Log analysis follow-up

Six logs were supplied as "3 wins, 3 losses", but all six are wins; the duplicate `temp` file was removed. Analysis of the six wins and the single older loss is in `docs/LOG_ANALYSIS.md`. The immediate blocker is obtaining genuine losing logs before attempting to close the remaining 8.2%.

## 10. CSV-driven status/setup engine rewrite

The old local engine treated every pure status move as unsupported. That contradicted the rulebook, which lists status conditions, stat changes, flinching, and healing as supported. The support rule was rewritten to derive from `moves.csv` fields (`effect_category`, `ailment`, `ailment_chance`, `stat_changes`, `stat_chance`, `healing`, `flinch_chance`, etc.) rather than the stale JSON ban list.

- `engine.data.is_move_supported()` now checks the CSV-derived rule; `config/unsupported_moves.json` is regenerated as a cache: 284 supported / 183 unsupported.
- Setup/status/healing moves (`swords-dance`, `dragon-dance`, `calm-mind`, `nasty-plot`, `bulk-up`, `thunder-wave`, `will-o-wisp`, `toxic`, `spore`, `recover`, `roost`, stat-drop moves) are legal and now resolve in battle.
- Complex effects that need state not present in the CSV (`substitute`, `protect`, `baton-pass`, `destiny-bond`, `curse`, `fake-out`, `leech-seed`, `perish-song`, `yawn`, conditional charge/semi-invulnerability moves, etc.) stay unsupported.
- Battle now models sleep/freeze/paralysis/confusion/flinch pre-move checks, secondary ailments/stat drops/flinch on damaging moves, end-of-turn burn/poison/Toxic damage, and CSV-driven healing. New log events and observation counters were added.
- `engine.ai_core` status scoring was corrected to use CSV fields and the right Electric immunity check.
- All 106 runnable unittest tests pass; four pytest-dependent modules could not be run because `pytest` is not installed in this environment.

Because RNG draw order and support changed, all older proxy numbers are stale. `versions/teams/team2.json` + `versions/policies/policy2.py` rebenchmarked unchanged at **86.8% mean** over 100 seeds × six public variants (90 / 54 / 96 / 98 / 89 / 94). See `docs/BENCHMARKS.md` §6.

## 11. Team-specific status policy experiment

A status-aware policy was written specifically for `status_lite`: it treated status/setup/healing as intentional turns, added safe Recover/Calm Mind windows, added Ground immunity for Thunder Wave, and penalised voluntary Ralts/Pichu switches. It did not improve the mean (83.7% versus 82.8% for the earlier status policy and 83.7% for `policy2`).

Loss diagnosis showed why: every deliberate Recover/Calm Mind/Thunder Wave/Will-O-Wisp use occurred in a loss, while `status_lite` also dropped Starmie Psychic (183 observed uses), Alakazam Focus Blast (178) and Ralts Magical Leaf (13). A tighter team, `versions/teams/team3.json` / `status_insurance`, keeps all four core damage sets intact and puts status only on the 1-point insurance slots. It scores the same 86.8% as team2. `versions/policies/policy3.py` is team-specific but deliberately suppresses those support turns; no tested status rule beat the damage-only baseline. See `docs/BENCHMARKS.md` §7.

## 12. Archive and generalist build

Numbered versions and archetypes now live only in `versions/teams/` and `versions/policies/`; the former `old_teams/`, `old_policies/`, and `teams/` duplicate folders were removed. `team.json` + `policy.py` remain the active submission.

A user request for "general Pokémon like Garchomp or Metagross" led to a screen of pseudo-legendary cores with the existing damage policy. Garchomp + Starmie + Alakazam + Staraptor + Kirlia + Pichu (`versions/teams/team4.json`) was the best generalist at 63.2% mean over 100 seeds × six variants, versus 86.8% for the submission. The official engine also rejects its `close-combat`. Garchomp + Metagross cores collapsed to ~29% because two 11-point mons force three frail slots. Loss logs show why: Garchomp is 4× weak to Ice Beam and Cynthia's Gastrodon/Milotic both carry it, so the lead is often one-shot before trading. Slaking's 225 HP / 180 Atk has no legal general-team replacement under the 40-point cap. See `docs/BENCHMARKS.md` §8.

## 13. Official-engine generalist build — `team5`

The updated intel rules out the Giratina troll variant and confirms Glaceon in one private variant, with Salamence rumoured. That changes the target: the old team's 73.8–76.8% Salamence rows matter more than its 74.0% troll row. I screened 27 legal 40-point builds on the official engine using seeds 0–49 and nine non-troll variants. Single swaps with Sneasel, Weavile, Glaceon, Froslass, Rotom or Electabuzz all lost too much elsewhere; the only build that held the screen mean while fixing Salamence was the redundant priority core:

Slaking / Weavile / Alakazam / Sneasel / Ralts / Swinub (`versions/teams/team5.json`, 40 points). It keeps Slaking, Alakazam and Ralts, replaces Starmie with Weavile, and replaces Staraptor + Pichu with Sneasel + Swinub's priority Ice core.

Full official comparison with `troll` excluded: old team 89.73% over seeds 0–499 versus `team5` 91.51%; on holdout seeds 500–699, 90.11% versus 92.44%. Zero policy fallbacks. `team5` gives up defensive/speed/status matchups (e.g. defensive 81.8% vs 96.4%) but gains 20+ points on Salamence swaps (94.2% vs 73.8%). It was promoted to `team.json`; the old 91.8% real-simulator figure was later retired because Cynthia's battle policy was not set, and the corrected real-sim run puts `team5 + policy4` at 69.2% versus `team2 + policy2` at 64.4%. See `docs/BENCHMARKS.md` §§10 and 14.

## 14. Policy reliability fix — `policy4`

A user log highlighted Weavile sitting in against Lucario and taking a 4× Fighting hit, so proactive switching was tested on the official engine. Broad "incoming hit can KO" switching fell to 74.2–74.4% on seeds 0–49 (baseline 90.0%). Narrowing it to 4× super-effective hits with a safe-switch filter recovered most of the loss but still scored 91.31% over seeds 0–499 versus 91.51% baseline. The changed battles were almost all Weavile-vs-Lucario turns where switching away gave up Brick Break chip damage and left Alakazam, Ralts or Sneasel unable to finish.

The underlying issue was move choice after a switch: Alakazam repeatedly picked 70%-accuracy Focus Blast over Psychic and missed. `policy4` keeps the original switch rules and adds a 60-point penalty to moves below 85% accuracy plus an 8-point bonus at 95%+. Official engine, troll excluded: 91.51% on seeds 0–499 (same as baseline) and 92.94% on holdout 500–699 (baseline 92.44%), with zero fallbacks. Across 700 seeds that is +9 wins. `policy4` was promoted to `policy.py`, archived as `versions/policies/policy4.py`; the rejected switch policy is preserved as `versions/policies/policy_switch_lethal_rejected.py`. See `docs/BENCHMARKS.md` §11.

## 15. Haunter anti-Lucario build — `team6` (user-requested)

A user-supplied real-simulator loss log (seed 91557, Glaceon/Salamence-style roster) showed Lucario spamming Extreme Speed through Slaking and Alakazam while Sneasel only arrived on turn 12 in a lost game. The user asked for Haunter in Sneasel's place: Ghost typing nullifies Normal/Fighting (Lucario's entire STAB set), and Haunter's Lv50 Speed 115 beats Lucario's 110. I built `team6` (Slaking/Weavile/Alakazam/Haunter/Ralts/Swinub, 39 pts), verified legality and the policy check, and benchmarked it on the official engine. It scored **86.0%** over 50 seeds × eight non-troll variants versus **91.0%** for `team5` (Salamence 76% vs 96%, speed 80% vs 92%), and 60% vs 84% on the troll variant. The cause: losing Sneasel's priority-Ice answer to Garchomp/Salamence, plus Haunter's 2× Ground weakness to Garchomp's Earthquake. A pure-Ghost Misdreavus control at the same cost was worse still (73.8%), and keeping Sneasel while dropping Weavile to fit Haunter scored 82.2%. I reported the regression and asked before promoting; the user supplied the log as justification, so I promoted `team6` to `team.json` and archived `team5`. Real-simulator revalidation is still required — local seeds do not reproduce the supplied log exactly. See `docs/BENCHMARKS.md` §12.

A `versions/policies/policy5.py` experiment aligned the forced-switch scorer with move selection by penalizing low-accuracy OHKOs (Alakazam's Focus Blast was scored as a guaranteed KO for switching but penalized when actually choosing a move, which is why Alakazam was selected over Haunter against Lucario). The fix flipped the switch preference to Haunter but did not change the 50-seed win rate (86.0%), so it was not promoted. Slaking is fully switchable in both policies and in the engine; no lock was added.

## 16. Hybrid screens, moveset optimization, and randomized API checks

After `team6` was promoted, eight mix-and-match hybrids (`team7`–`team14`) were screened on seeds 0–49 across nine non-troll variants. `team12` (Swinub → Pichu inside `team5`) was the only close arm; a full run put it at 90.69% / 91.78% versus `team5`'s 91.51% / 92.94%, so it was rejected. `policy6`, which corrected the opponent-speed lookup in forced-switch scoring, was also rejected after extra switching regressed the screen.

Seven more teams (`team15`–`team21`) tested Slaking Thunder Punch and cheap Electric insurance through `POST /api/evaluate`. The API does not randomize internally, so `tools/api_random_bench.py` generates one reproducible randomized 500-seed list per variant and reuses it for every arm. `team15`/`team17` are strong Salamence specialists, `team16` is strong on Glaceon-for-Roserade-Salamence, but `team5 + policy4` still has the best five-variant mean (92.88%) and worst-case row (82.8%). Nothing was promoted. See `docs/BENCHMARKS.md` §15.

## 17. Garchomp / Metagross as a dedicated dragon answer

The user asked whether Alakazam should be replaced by Garchomp or Metagross and the rest rebuilt around one dragon answer. Seventeen legal teams (`team22`–`team38`) were screened; the strongest were confirmed with randomized 500-seed API runs. The best direct replacement, `team37` (Slaking/Garchomp/Weavile/Kirlia/Pichu/Ralts), scored 74.22% on the 50-seed screen and 78.76% API mean, roughly 14 points below `team5 + policy4` on both measures. `team23` was nearly identical, and the diagnostic `team33`, which keeps Alakazam but drops both Ice hitters, was also ~14 points worse.

The reason is the 40-point cap. Slaking (13) + Garchomp/Metagross (11) + Alakazam (8) + the cheapest real Ice hitter (7) + two 1-point slots costs 41; Slaking + Garchomp/Metagross + Weavile + Sneasel + two 1-point slots costs 42. A team can keep Alakazam or the Ice core, but not both. Alakazam's Energy Ball is an effective OHKO on Gastrodon and its Psychic pressures Lucario; Kirlia's Magical Leaf and Pichu/Pikachu's Thunderbolt are much weaker substitutes. `policy5` did not rescue the best arms. No team was promoted during that experiment and `team.json` / `policy.py` remained `team6` + `policy4` at the time. See `docs/BENCHMARKS.md` §16.

## 18. Finalized `team5 + policy4` and swap predictions

After the corrected real-simulator comparison, the user finalized `team5 +
policy4`: Slaking / Weavile / Alakazam / Sneasel / Ralts / Swinub, 40 points.
`versions/teams/team5.json` was copied back to `team.json`; `versions/teams/team_current.json` was also
refreshed. `team6` remains archived at `versions/teams/team6.json`, with its
local regression and 64.2% corrected real-simulator result preserved in the
record. Numbered root copies were later removed; the root now holds only the
active `team.json` and `policy.py`. `save_log.sh` defaulted new logs to policy 4 / team 5 at the time and
now defaults to policy 11 / team 5 after §19.

The user also supplied a swap-prediction CSV, moved unchanged to
`data/swap_predictions.csv`. It is explicitly prediction-only. I added
`tools/swap_predictions.py`, 18 `pred_*` benchmark aliases, a `predictions`
group in `tools/official_bench.py`, and a 100-seed screen on two disjoint seed
halves. The `public_canonical` control scored 91% overall. Predicted high rows
included Togekiss-for-Milotic (99%), Umbreon-for-Spiritomb (99%), and
Tentacruel-for-Milotic (98%); low rows included Espeon-for-Roserade (53%) and
Infernape-for-Lucario (52%). Nothing here is confirmed hidden intel and no
submission change followed from the non-boss screen. See
`docs/SWAP_PREDICTIONS.md` and `docs/BENCHMARKS.md` §17.

## 19. Boss-mode promotion of `policy11`

The real simulator is the local engine with Cynthia's battle policy enabled, so
`tools/official_bench.py --boss` was added to reproduce that condition
headlessly. The harness passes `variant="policy"` to `runner.run_battle` while
`_BossConfiguredBot` pins the requested roster config. A smoke check showed
`public_canonical` dropping from 100% non-boss to 80% boss on seeds 0–4.

On 500 seeds × the two published rosters (`public_canonical` and Giratina
`troll`), `policy4`, `policy7`, `policy8`, `policy9` and `policy10` were
identical at 67.6% / 59.2%, because all candidate-specific decisions are on
speculative swap rows. Extending the same boss-mode test to all 28 rows changed
the picture: `policy4` 63.95%, `policy7`/`policy8` 65.51%, `policy9` 64.09%, and
`policy10` **65.69%**, with 252 wins gained and 9 lost and no
public/Glaceon/Salamence/troll differences. The 200-seed holdout agreed
(62.98% → 64.89%, 112 gains and 5 losses), so `versions/policies/policy10.py` was copied to
`versions/policies/policy11.py` with only the status header changed and promoted to `policy.py`.
The active pair is now `team5 + policy11`; `policy4` remains archived as the
former active baseline. See `docs/BENCHMARKS.md` §22.
