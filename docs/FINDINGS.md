# Consolidated findings — 2026-11-27

This is the single index of what the project has learned. The finalized
submission is now `team.json` = `team5` and `policy.py` = `policy11` (policy10
logic with a corrected status header). Detailed
tables stay in `BENCHMARKS.md`, `TEAM_LIBRARY.md`, `PROGRESSION.md`,
`LOG_ANALYSIS.md`, `POLICY_DESIGN.md`, `EVALUATION_GUIDE.md`, and the speculative
`SWAP_PREDICTIONS.md`.

## 1. Bottom line

- The active pair is **`team5 + policy11`**: Slaking / Weavile / Alakazam /
  Sneasel / Ralts / Swinub, 40 points. The team was finalized after the
  real-simulator comparison; `policy11` was promoted later after boss-mode
  replay. `team6` remains archived as the Haunter anti-Lucario experiment.
- `policy11` is `policy10` with only the status header changed. Under
  `--boss`, it scores **65.69%** over 500 seeds × 28 variants versus `policy4`
  **63.95%**, and **64.89%** versus **62.98%** on holdout seeds 500–699.
  Combined across 700 seeds: 65.46% versus 63.67%, with no regressions on
  public/Glaceon/Salamence/troll rows.
- On the real simulator **with Cynthia's battle policy enabled** over 500
  combined public ± Giratina-Altered iterations: `team2 + policy2` **64.4%**,
  `team5 + policy4` **69.2%**, `team6 + policy4` **64.2%**.
- The older **91.8%** figure for `team2` came from a run where Cynthia's battle
  policy was not set. It is retired as a performance claim.
- Locally, on the official engine and randomized API with boss mode off,
  `team5 + policy4` remains the strongest historical generalized pair:
  **92.88%** mean across five public-derived rosters, worst row **82.8%**.
  `team6 + policy4` is **86.28%** mean there. `policy11`'s non-boss
  official-engine gain was small; its promotion came from boss-mode replay.
- `policy5` and `policy6` are rejected and archived. `policy7`, `policy8` and
  `policy9` remain unpromoted candidates; `policy10`'s body was promoted as
  `policy11` after boss-mode replay.
- The user-supplied swap CSV is stored at `data/swap_predictions.csv` and is
  **prediction-only**. Generated `pred_*` variants scored 52–99% over 100 seeds;
  they did not justify changing the team. Boss-mode replay of those rows did
  provide the evidence that promoted `policy10`'s body as `policy11`.

## 2. The UI/API discrepancy is a variant-string trap

The browser hardcodes `variant: "public"` in
`CynthiaXCustodia/ui/static/js/evaluate.js`. With a participant policy loaded,
`ui/server.py` and `engine/runner.py` rewrite that to `variant="policy"`. The
rewrite is needed for Cynthia's roster fallback, but the `"policy"` string is
also passed to `Battle`, where it enables boss mode:

- Cynthia damage ×1.15
- player damage ×0.85
- enabled on a seed-dependent subset (`GAUNTLET_BOSS_FREQ`, default 3/10)

`launch_ui.py --variant public_canonical` pins the roster, but does not stop the
`"public"` → `"policy"` rewrite when the browser sends its default payload.

Measured with `team5 + policy4`, the same 500 randomized seeds, and the roster
pinned to `public_canonical`:

| Payload `variant` | Effective result | Win rate |
|---|---|---:|
| `public_canonical` | `public_canonical`, no boss mode | **93.0%** |
| `public` (browser default) | `policy` + boss mode | **70.6%** |
| `public` with `GAUNTLET_BOSS_FREQ=0` | `policy`, boss mode disabled | **93.0%** |

That last row isolates the entire gap. Send an explicit non-`public` variant in
`POST /api/evaluate`, as `tools/api_random_bench.py` does, or set
`GAUNTLET_BOSS_FREQ=0` when launching the UI. The default UI number is not
comparable with `tools/official_bench.py` or the §15/§16 tables.

## 3. Benchmark environments

- **Real simulator**: external. Active files are copied into numbered slots.
  Only real logs decide whether a local gain survives.
- **Official local engine**: `CynthiaXCustodia/`; the only engine in this repo.
  `tools/official_bench.py` and `tools/api_random_bench.py` both use it.
- **Removed proxy**: all proxy numbers in `BENCHMARKS.md` §§1–8 are historical
  provenance only. Its stat scaling and move support were stale.
- **Private variants**: `CynthiaXCustodia/variants_private/` is never read or
  tuned against. Public variants and locally defined what-if rosters only.

`tools/api_random_bench.py` uses one reproducible randomized 500-seed list per
variant (`seed_base=20261127`) and reuses it across arms. The endpoint itself
does not randomize; the harness supplies the seed list. Older JSON logs still
record historical root paths such as `team5.json`; those numbered copies were
removed from the root and now live only under `versions/teams/` and
`versions/policies/`, which is where the harness points today.

## 4. Real-simulator results

Corrected run with Cynthia's battle policy enabled:

| Pair | Real-simulator result |
|---|---:|
| `team2 + policy2` | 64.4% |
| `team5 + policy4` | **69.2%** |
| `team6 + policy4` | 64.2% |

A user-supplied loss log (seed 91557, Glaceon/Salamence-style roster) showed
Lucario repeatedly using Extreme Speed through Slaking and Alakazam while
Sneasel arrived too late. That log motivated the Haunter swap in `team6`.

Local official-engine numbers must not be quoted as real-simulator results:
`team5` scored 91.51% on seeds 0–499 and 92.44% on holdout 500–699 with the
local clean-variant setup, but 69.2% on the corrected real run.

## 5. Official-engine and randomized-API results

Authoritative local results, troll excluded:

| Team | Seeds 0–499 | Holdout 500–699 | Note |
|---|---:|---:|---|
| old `team2` | 89.73% | — | nine non-troll variants |
| `team5` | **91.51%** | **92.44%** | zero policy fallbacks |
| `team6` | 86.0% (50-seed screen) | — | Salamence 76% vs `team5` 96%; troll 60% vs 84% |

Randomized 500-seed API means over `public_canonical`, `salamence`, `glaceon`,
`glaceon_salamence`, and `glaceon_for_roserade_salamence`:

| Arm | Mean | Worst row |
|---|---:|---:|
| `team5 + policy4` | **92.88%** | **82.8%** |
| `team15 + policy4` | 91.64% | 86.8% |
| `team12 + policy4` | 91.28% | 79.6% |
| `team17 + policy4` | 91.16% | 86.4% |
| `team18 + policy4` | 88.32% | 68.2% |
| `team19 + policy4` | 87.44% | 65.8% |
| `team21 + policy4` | 86.28% | 71.4% |
| `team6 + policy4` | 86.28% | 75.6% |
| `team16 + policy4` | 86.24% | 74.4% |
| `team2 + policy2` | 85.60% | 71.8% |
| `team20 + policy4` | 84.80% | 71.4% |

The specialists win their target rows but lose generality: `team15`/`team17`
are strong into Salamence, `team16` is strong into
`glaceon_for_roserade_salamence`, but neither beats `team5` overall.

A crit-stage sensitivity screen (`--crit stageN`, 200 seeds × ten variants,
`team5`) moved `policy4` from 90.85% at normal odds to 92.65% at +1 stage and
93.70% at +2 stages, with zero fallbacks. Only `night-slash`, `shadow-claw` and
Garchomp's `stone-edge` start above stage 0. `policy7` was effectively identical
on that set, but on the four prediction rows where it actually differs it stayed
ahead at every stage: 75.00% / 80.00% / 80.62% versus `policy4`'s 60.12% /
69.50% / 73.50%. This is a mechanics check, not promotion evidence; see
`BENCHMARKS.md` §19.

The finalized `team5 + policy11` pair was later screened for 1000 seeds on all
27 non-troll, non-boss variants: nine published/custom rosters plus all 18
speculative `pred_*` rows. Combined win rate is 87.70% at normal crits, 89.02%
at stage 1, and 89.09% at stage 2, with zero policy fallbacks. The
published/custom subset holds 92.18% / 93.48% / 93.88%; the `pred_*` subset is
85.47% / 86.79% / 86.70%. The README has the full per-variant table and
`BENCHMARKS.md` §23 has the logs and caveats.

`policy8` tested two refinements to those switches: HP/KO guards on Espeon,
survival/OHKO guards on Garchomp, and `_switch_score` candidate selection. A
direct Infernape → Alakazam switch was tried first and rejected — the free
switch-in attack lets a crit OHKO Alakazam before it can move, which cost two
wins on `pred_alt_core`. With that rule removed, `policy8` matches `policy7`
exactly on 100 seeds × 28 variants, normal/stage1/stage2 200-seed focus rows,
and a 200-seed holdout focus. The guards are robustness-only, not a measured
win-rate gain; see `BENCHMARKS.md` §20 and `POLICY_DESIGN.md` §`policy8 candidate`.

The isolated opponent-speed lookup from the rejected `policy6` was tested as
`policy9` (on `policy4`) and `policy10` (on `policy8`). Over 500 seeds × 28
variants it adds 0.08 points to `policy4` (84.81% → 84.89%) and 0.07 points to
`policy8` (86.89% → 86.96%), with gains on Bronzong, first-choice-core and
Togekiss-for-Milotic rows and one loss on Lapras-for-Milotic. A 200-seed holdout
adds two gains and one loss per pair (13 wins gained, 2 lost over seeds 0–699),
so the direction is repeatable but tiny and prediction-heavy; neither candidate
was promoted from non-boss evidence. `policy10`'s body was promoted later as
`policy11` after boss-mode replay. See `BENCHMARKS.md` §§21–22.

`official_bench.py --boss` now replays the real simulator's Cynthia-policy mode
headlessly. On 500 seeds × `public_canonical` + published Giratina `troll`, all
five policies produce identical results: 67.6% public, 59.2% troll, 63.4%
combined, with zero per-seed differences. That is expected because every
candidate-specific decision so far is on speculative swap rows, not on those
two rosters. Across 500 seeds × all 28 rows, `policy10` leads at 65.69% versus
`policy4` 63.95%; `policy7`/`policy8` are 65.51% and `policy9` is 64.09%. That
is 252 wins gained and 9 lost for `policy10`, with every gain on a speculative
swap row and no public/Glaceon/Salamence/troll differences. The 200-seed holdout
agrees at 64.89% versus 62.98% (112 gains, 5 losses), so `policy10` was promoted
as `policy11` and `policy.py` now uses that logic. Across 700 seeds × 28
variants, `policy4` is 63.67% and `policy11` is 65.46%. See `BENCHMARKS.md` §22.

## 6. Exact-damage findings

These explain most of the team results:

- Slaking `strength` is its best Gastrodon move. `earthquake` and
  `thunder-punch` are worse or useless there.
- Slaking `fire-punch` is the Glaceon answer; removing it drops
  `glaceon_for_roserade_salamence` to the 65–72% range.
- Slaking `ice-punch` is the Dragon answer; `earthquake` is the Lucario answer.
- Alakazam `energy-ball` does **99–118%** to Gastrodon, effectively an OHKO.
  Kirlia `magical-leaf` does **43–52%**, Ralts **32–39%**, and Pichu/Pikachu
  `thunderbolt` does **0%** to Gastrodon.
- Alakazam `psychic` does **60.7–72.4%** to Lucario.
- Pichu `thunderbolt` does **25–29%** to Milotic and Pikachu **32–39%**;
  Slaking `strength` does **49–58%**. The cheap Electric slots chip but do not
  finish.
- Weavile `ice-punch` does **141–169%** vs Salamence and **114–138%** vs
  Garchomp; Sneasel does **115–136%** / **94–114%**. They are the real Ice
  priority core. Neither can learn a damaging Grass or Electric move in Gen 4.

## 7. Team series and verdicts

### Core and counter chain

`team2` (Slaking/Starmie/Alakazam/Staraptor/Ralts/Pichu) was the original chain.
`team5` (Slaking/Weavile/Alakazam/Sneasel/Ralts/Swinub) generalized better;
`team6` swapped Sneasel for Haunter to answer Lucario's Extreme Speed but gave
up priority Ice and gained a Ground weakness.

### Hybrids and insurance — `team7`–`team14`

All legal. All were screened over 50 seeds × nine non-troll variants. `team12`
(Swinub → Pichu) was closest at 89.78%, then 90.69% / 91.78% on the full run,
still below `team5`'s 91.51% / 92.94%. The other hybrids were 72.89–84.44%.

### Moveset and cheap-Electric experiments — `team15`–`team21`

All legal and confirmed through randomized API runs. Thunder Punch Slaking
helps Milotic and Salamence but loses the Gastrodon answer. Dropping Fire Punch
is especially bad into Glaceon. Pichu over Ralts or Swinub does not close kills.

### Garchomp / Metagross replacement — `team22`–`team38`

Seventeen legal teams screened over 50 seeds × nine non-troll variants, with
the strongest arms confirmed on 500 randomized API seeds.

| Arm | Screen mean | API mean | Verdict |
|---|---:|---:|---|
| `team5 + policy4` control | **90.44%** | **92.88%** | best generalized pair |
| `team37` Garchomp + Weavile + Kirlia/Pichu/Ralts | **74.22%** | 78.76% | best direct replacement, rejected |
| `team23` Garchomp + Weavile + Kirlia/Pichu/Swinub | 73.56% | 78.64% | effectively tied with `team37` |
| `team33` Garchomp + Alakazam, no Ice hitter | 74.00% | 78.60% | keeps Alakazam, loses priority Ice |
| `team26` Garchomp + Sneasel + Kirlia/Pikachu/Swinub | 71.33% | 71.48% | worst row 45.6% |
| `team34` Metagross + Alakazam, no Ice hitter | 50.22% | 58.80% | Metagross diagnostic, rejected |

The 40-point cap is the structural reason. With Slaking fixed in slot 0:

- Slaking 13 + Garchomp/Metagross 11 + Alakazam 8 + Sneasel 7 + two 1-point
  fillers = **41**.
- Slaking 13 + Garchomp/Metagross 11 + Weavile 9 + Sneasel 7 + two 1-point
  fillers = **42**.

A team can keep Alakazam or the Ice core, but not both once an 11-point dragon
answer is added. The best compromise is still ~14 points worse on both the
screen and randomized API mean.

## 8. Policy findings

- `policy4` adds a 60-point penalty to moves below 85% accuracy and an 8-point
  bonus at 95%+. That stops Alakazam from repeatedly choosing 70%-accuracy
  Focus Blast over Psychic. It holds the seeds 0–499 rate at 91.51% and raises
  the holdout from 92.44% to 92.94%, with zero fallbacks.
- `policy5` fixes an inconsistency: forced-switch scoring rewarded low-accuracy
  OHKOs while move scoring penalized them. It flips the switch preference from
  Alakazam to Haunter against Lucario but does not change the 50-seed win rate
  (86.0%). Rejected.
- `policy6` adds exact opponent Speed lookup plus an outsped/lethal/best-move
  trigger. The Speed lookup is a genuine fix; the extra switching regressed
  `team2` 90.22% → 86.67% and `team5` 90.44% → 88.22%. Rejected.
- Broad proactive switching out of super-effective hits fell to 74.2–74.4%.
  The narrow 4×-only version reached 91.31% over seeds 0–499 versus 91.51%
  baseline. In almost every changed battle Weavile leaves Lucario instead of
  landing Brick Break, then a backup mon is stranded. Do not re-add without new
  evidence.
- Slaking is fully eligible for forced and proactive switches. No policy or
  engine lock was ever added.
- Status/support ideas are parked in `STATUS_TECH.md`. In every winning real
  log the 1-point slots never matter; when they appear, the chain has broken.

## 9. Coverage/cost analysis

`findings/` is a deterministic type-coverage and cost-value report, not a battle
simulation and not a source of win-rate claims.

- Best coverage per point: Ralts, 11 super-effective types at 1 point.
- Best raw stats per point: Pichu, 205 BST/point at 1 point.
- Cheapest full 17-type coverage: Tyrogue/Ralts/Feebas/Pichu/Azurill/Sunkern,
  7 points. This only proves that raw coverage favors frail cheap species.
- Best fully evolved coverage value: Sudowoodo, 2.333 SE types/point at 6.
- Best fully evolved team by the report heuristic: Azumarill/Parasect/
  Sudowoodo/Magcargo/Volbeat/Dugtrio, 36 points, 17 SE types.
- `team.json` also scores 17 SE types on this static measure.

High type coverage has not translated into high win rates here. The report
skips low-power moves such as Ice Shard, so priority coverage is understated.
Validate any team with `tools/official_bench.py` before considering it.

## 10. What not to repeat

- Do not quote the old 91.8% real-simulator figure as current or as applying to
  `team5`/`team6`.
- Do not compare the browser's default `"public"` UI result with headless
  benchmark tables; boss mode is on.
- Do not tune against private variants.
- Do not change the lead away from Slaking without a full multi-variant
  re-benchmark; every tested lead permutation was worse.
- Do not rely on removed-proxy damage or move support. `thunder-wave`,
  `will-o-wisp`, and `close-combat` are rejected by the official validator.
- Do not edit `CynthiaXCustodia/`.
- Do not treat `data/swap_predictions.csv` or `pred_*` results as confirmed
  hidden-variant intel.

## 11. Swap predictions

- `data/swap_predictions.csv` is a user-supplied prediction file, not evidence.
- `tools/swap_predictions.py` generates 18 `pred_*` official-bench variants;
  `tools/official_bench.py --variants predictions` runs them.
- On 100 seeds with the finalized `team5 + policy4` pair, the `public_canonical`
  control scored 91%. The strongest predicted single swaps were Togekiss for
  Milotic (99%), Umbreon for Spiritomb (99%), Tentacruel for Milotic (98%),
  Dragonite for Garchomp (97%), and Lapras for Milotic (97%). The weakest were
  Espeon for Roserade (53%) and Infernape for Lucario (52%).
- Full alias list, movesets, split tables, and caveats are in
  `docs/SWAP_PREDICTIONS.md`; logs are
  `logs/official_eval_predictions_50.json` and
  `logs/official_eval_predictions_holdout50.json`.

## 12. Knowledge graph retrieval

The AST-only graph is useful for traversal but bare symbol labels do not explain
what a node does. `tools/annotate_graph.py` now adds short `attributes` to the
high-signal policy/harness nodes, seven curated context nodes (submission
pair, boss mode, promotion bar, prediction rows, graph scope, speed fix, switch
rules), and a `__doc__` attribute for every local Python function node. The
docstring sorts first in `graphify query`'s node info; functions without one
are marked explicitly. `graphify query` searches and displays those attributes,
so an agent can triage a node without reading the whole file. The visual
`graph.html` is regenerated after annotation. Current graph: 562 nodes, 1298
edges, 28 communities. Details and refresh commands are in
`docs/KNOWLEDGE_GRAPH.md`.

## 13. Reproduce

```bash
cd CynthiaXCustodia && python -m engine.policy --check ../policy.py && cd ..
python tools/official_bench.py --variants public_canonical,offensive,defensive,speed,status,glaceon,salamence,glaceon_salamence,glaceon_for_roserade_salamence --seeds 0-49
python tools/official_bench.py --variants public_canonical,predictions --seeds 0-99
python tools/api_random_bench.py --seeds 500 --seed-base 20261127
python tools/official_bench.py --boss --seeds 0-499
```

Omit `troll` from `--variants` for private-style scoring. Full screens and logs
are in `logs/official_eval_*.json` and `logs/api_eval_random500_*.json`;
versions are catalogued in `VERSIONS.csv`.
