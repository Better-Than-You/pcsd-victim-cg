# Cynthia's Gauntlet — working repo

Gen 4 singles challenge: submit a legal 6-Pokémon team (≤40 points) and an optional import-free Python battle policy. The score is win rate over hidden seeds and Cynthia variants.

## What we did, briefly

We started from the published roster/API data, built and screened many legal teams, and settled on a 40-point generalized priority core: `team5`. We then tuned an AST-safe damage policy (`policy4`) that fixed Alakazam's low-accuracy Focus Blast habit, tested speculative swap-prediction variants, and finally promoted `policy11` after headless **boss-mode** replay — the same Cynthia-policy condition used by the real simulator. The active submission is `team.json` + `policy.py`. The battle policy is a Python file; there is no `policy.json` in this submission.

The finalized pair is:

- `team.json` — `team5`, the Slaking-led generalized priority core, cost **40/40**.
- `policy.py` — `policy11`, the promoted body of `policy10` with a corrected status header. `policy11.py` and `versions/policies/policy11.py` are identical numbered mirrors; `policy4.py` is the former active baseline.

`team6` (Slaking / Weavile / Alakazam / Haunter / Ralts / Swinub, 39 pts) remains archived at `versions/teams/team6.json` and `team6.json`. It was promoted earlier after loss-log seed 91557 showed Lucario's Extreme Speed sweeping through frail teammates, but the corrected real-simulator run scored 64.2% versus 69.2% for `team5 + policy4`.

## What `team.json` does

`team.json` is a generalist team, not a one-variant counter team. Slot 0 is fixed as Slaking, but Slaking is fully eligible for forced and proactive switches in battle. Abilities, items, weather, EV training and nature effects are disabled by the rules, so the team wins through raw level-50 stats, Gen 4 move accuracy, priority and type coverage.

| Slot | Pokémon | Cost | Moves | Job |
|---:|---|---:|---|---|
| 0 | Slaking | 13 | strength, earthquake, ice-punch, fire-punch | Lead and main breaker. Strength is the reliable neutral STAB hit; Earthquake and Ice Punch cover Rock/Steel/dragons; Fire Punch is the Glaceon answer. Without Truant, its 225 HP / 180 Attack stats make it a real lead rather than a setup slot. |
| 1 | Weavile | 9 | ice-punch, night-slash, brick-break, x-scissor | Fast physical answer to Salamence, Garchomp and Lucario. Ice Punch is the main dragon kill move, Night Slash handles Psychic/Ghost, and Brick Break pressures Lucario and Steel. |
| 2 | Alakazam | 8 | psychic, shadow-ball, energy-ball, focus-blast | Special cleaner. Psychic answers Roserade, Shadow Ball hits Ghost/Psychic, and Energy Ball is a 4× answer to Gastrodon. Focus Blast is present for coverage but the policy avoids it unless it is reliable or a guaranteed KO. |
| 3 | Sneasel | 7 | ice-shard, ice-punch, brick-break, shadow-claw | Cheaper priority Ice slot. Ice Shard finishes dragons and chipped Lucario; Ice Punch/Brick Break/Shadow Claw give it usable direct damage without relying on unsupported setup moves. |
| 4 | Ralts | 1 | psychic, shadow-ball, thunderbolt, magical-leaf | Cheap insurance. It should not be sent into a lethal matchup; the policy only uses it when switch scoring says it survives or when forced. |
| 5 | Swinub | 2 | ice-shard, earthquake, ice-beam, take-down | Two-cost priority Ice plus Ground coverage. It contributes even when it cannot take a hit, which is why it beats a pure baby filler. |

Cost check: 13 + 9 + 8 + 7 + 1 + 2 = **40**. All six species are default-form, non-legendary, non-mythical, and every move is Gen-4-learnable and supported by the official validator. The reason Garchomp/Metagross replacements failed is the 40-point cap: Slaking (13) + a dragon answer (11) + Alakazam (8) + the cheapest real Ice hitter (7) + two 1-point slots already costs 41.

## What `policy.py` does

`policy.py` defines only `choose_move(state)` plus private helpers and static tables. It has no imports, no file/network access, no hidden-state assumptions, and no forbidden builtins. It returns one of:

```python
{"action": "move", "index": 0-3}
{"action": "switch", "index": 0-5}
{"action": "struggle"}
```

It stays around 1 ms per turn after warm-up, far below the 1-second limit. The logic is:

1. **Legal-action first.** With no legal move it picks the best healthy bench Pokémon by forced-switch score; if no switch exists it struggles. The whole function is wrapped so any exception falls back to a legal action.
2. **Exact Gen 4 damage.** `_damage()` reproduces level-50 damage with integer floors at every step, the physical/special split, STAB, the 17-type Gen 4 chart (no Fairy), stat stages, burn/paralysis modifiers and damage rolls. `_info()` supplies Gen 4 power, accuracy, priority and crit rate from a static move table.
3. **Reliability over greed.** `_move_value()` scores expected damage times accuracy. Moves below 85% accuracy take a **-60** penalty and 95%+ moves get **+8**. A minimum-roll KO at ≥90% accuracy gets **+240**; a max-roll KO at ≥70% accuracy gets a smaller accuracy-weighted bonus. Priority, recoil, drain and low PP are adjusted too. This is why Alakazam prefers Psychic over repeatedly missing 70%-accuracy Focus Blast.
4. **Opponent speed and stats.** The observation omits raw opponent stats, so `OPP_STATS` and `_opp_speed()` look up the exact species stats, then apply stat stages and paralysis. Unknown species get conservative defaults. This was the isolated speed fix from `policy9`/`policy10`.
5. **Switch scoring.** `_switch_score()` ranks bench candidates by their best damage fraction, the worst incoming STAB threat, current HP, speed advantage and priority. It heavily penalizes sending a frail mon into a likely KO with no OHKO of its own. Forced switches get a large bonus because any healthy candidate beats a faint.
6. **Narrow tactical switches.** `_TACTICAL_RULES` adds just two guarded rules: Espeon against Slaking can switch to Weavile/Sneasel; Garchomp against Alakazam can switch to Weavile/Swinub/Sneasel when HP, opponent-remaining count, survival and minimum-roll OHKO guards pass. A direct Infernape → Alakazam switch was tested and rejected because it gave Infernape a free attack and a crit could OHKO Alakazam first.
7. **Anti-stall discipline.** Proactive switches require being walled or in danger of a KO, cannot happen two turns in a row, and must beat staying by 35 points. This avoids the 200-turn stall loss.

## Results

### Latest submission and 1000-seed non-boss validation

As of 2026-11-28, the active submission is `team.json` + `policy.py`:

| Artifact | Latest version | What it is |
|---|---|---|
| `team.json` | `team5` | Generalized priority core, Slaking lead, 40/40 points, official validator legal |
| `policy.py` | `policy11` | Promoted body of `policy10` with a corrected status header; import-free and AST-safe |
| Team mirror | `team5.json` | Numbered mirror of the active team |
| Policy mirror | `policy11.py` | Numbered mirror of the active policy |
| Archive | `versions/policies/policy11.py` | Numbered archived active policy |
| Official check | passing | `python -m engine.policy --check` reports `"valid": true` with no fallback calls in these runs |

The table below is the current submission on **1000 seeds per variant**, with **boss mode off** and **`troll` excluded**. It covers all nine non-troll published/custom rosters plus all 18 speculative `pred_*` what-if rosters from `data/swap_predictions.csv`. Each cell is a win rate over 1000 battles.

| Variant | Normal crits | Stage 1 crits | Stage 2 crits |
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

Logs: `logs/official_eval_latest_1000_normal.json`, `logs/official_eval_latest_1000_stage1.json`, and `logs/official_eval_latest_1000_stage2.json`, with matching `.txt` summaries.

Notes:

- `pred_*` rows are prediction-only robustness checks, not confirmed hidden-variant intel.
- The variant names are opponent rosters, not alternate submitted teams; the submitted team is always `team5`.
- `--crit stageN` shifts the shared crit-probability table for both sides. `policy11` still scores moves using the shipped/base crit odds, so these rows measure sensitivity rather than a policy retune.
- Policy fallbacks were zero in all three runs. Max observed policy latency was 20.69 ms at normal crits, 20.81 ms at stage 1, and 22.55 ms at stage 2.

### Real simulator, Cynthia battle policy enabled

500 combined iterations across public and Giratina-Altered rosters:

| Pair | Win rate |
|---|---:|
| `team2 + policy2` | 64.4% |
| `team5 + policy4` | **69.2%** |
| `team6 + policy4` | 64.2% |

The older 91.8% figure for `team2` came from a run where Cynthia's battle policy was not set and is retired as a performance claim. Do not mix that denominator with the boss-mode table below.

### Official engine, boss mode off, troll excluded

| Test | `team5 + policy4` |
|---|---:|
| Seeds 0–499, nine non-troll variants | **91.51%** |
| Holdout seeds 500–699 | **92.94%** |
| Randomized API mean, five public-derived rosters | **92.88%** |

Zero policy fallbacks in the official-engine runs.

### Boss-mode replay and why `policy11` was promoted

`tools/official_bench.py --boss` reproduces the real simulator's UI condition headlessly: `runner.run_battle` receives `variant="policy"` so `Battle` enables boss damage tuning, while `_BossConfiguredBot` pins the requested roster. A smoke check on seeds 0–4 dropped `public_canonical` from 100% non-boss to 80% boss.

Over **500 seeds × 28 variants** (public, Glaceon/Salamence, speculative `pred_*` rows, and the published Giratina troll):

| Policy | Overall | Changed battles vs `policy4` | Gains / losses |
|---|---:|---:|---:|
| `policy4` | 63.95% | — | — |
| `policy7` | 65.51% | 237 | 228 / 9 |
| `policy8` | 65.51% | 237 | 228 / 9 |
| `policy9` | 64.09% | 19 | 19 / 0 |
| `policy10` / promoted `policy11` | **65.69%** | 261 | 252 / 9 |

On 200-seed holdout (500–699), `policy4` scored 62.98% and `policy10` scored **64.89%** (112 gains, 5 losses). Across all 700 seeds × 28 variants: **63.67% → 65.46%**. Every public, Glaceon, Salamence and troll row is identical; the gains are confined to speculative swap rows from `data/swap_predictions.csv`. Those rows are prediction-only robustness checks, not confirmed hidden-variant intel. Troll/Giratina is a published sanity roster and is excluded from private-style scoring.

On the two published rosters only, all five policies were identical at 500 seeds: 67.6% on `public_canonical`, 59.2% on `troll`, 63.4% combined.

## Reproduce

```bash
# Official policy check
cd CynthiaXCustodia && python -m engine.policy --check ../policy.py && cd ..

# Non-boss official-engine screen; omit troll for private-style scoring
python tools/official_bench.py --seeds 0-99 --out logs/official_eval.json

# Current-submission 1000-seed matrix: non-boss, no troll, what-if rows included
VARIANTS=public_canonical,offensive,defensive,speed,status,glaceon,salamence,glaceon_salamence,glaceon_for_roserade_salamence,predictions
python tools/official_bench.py --variants "$VARIANTS" --seeds 0-999 --out logs/official_eval_latest_1000_normal.json
python tools/official_bench.py --variants "$VARIANTS" --seeds 0-999 --crit stage1 --out logs/official_eval_latest_1000_stage1.json
python tools/official_bench.py --variants "$VARIANTS" --seeds 0-999 --crit stage2 --out logs/official_eval_latest_1000_stage2.json

# Speculative swap-prediction variants (not confirmed intel)
python tools/official_bench.py --variants public_canonical,predictions --seeds 0-99
python tools/official_bench.py --list-variants

# Real-simulator-equivalent boss replay
python tools/official_bench.py --boss --seeds 0-499 --out logs/official_eval_boss_policy_500.json

# File a real log as logs/log<seed>_11_5.txt
./save_log.sh ~/Downloads/log.txt
```

`CynthiaXCustodia/` is organizer-supplied and must never be modified. The old reconstructed proxy engine in `simulator/` was removed; historical proxy tables remain in `docs/BENCHMARKS.md` §§1–8 for provenance only.

## Repository layout

The repo root holds the active submission files (`team.json`, `policy.py`), their numbered mirrors (`team5.json`, `policy11.py`), this README, `AGENTS.md`, `VERSIONS.csv`, `save_log.sh`, and the `data/`, `docs/`, `logs/`, `tools/`, `versions/`, and `findings/` directories. All experimental teams and policies live in `versions/teams/` and `versions/policies/`. `VERSIONS.csv` catalogues every version and its status.

A local AST-only graphify index lives in `graphify-out/` with an interactive `graph.html`. It includes curated context nodes and source docstrings on every local Python function node; `docs/KNOWLEDGE_GRAPH.md` has the build/query commands.

## Documentation

AI agents should start with `AGENTS.md`, then `docs/FINDINGS.md` for consolidated results, followed by `docs/BENCHMARKS.md`, `docs/TEAM_LIBRARY.md`, and `docs/PROGRESSION.md`. Policy reasoning is in `docs/POLICY_DESIGN.md`; prediction-only variant work is in `docs/SWAP_PREDICTIONS.md`. Human readers can start with `docs/PROJECT_OVERVIEW.md`. The static coverage/cost report is in `findings/README.md`.
