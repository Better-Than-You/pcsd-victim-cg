# Policy design

Submission: `policy.py` is the only policy file at the repo root; `versions/policies/policy11.py` is the identical numbered archive. `versions/policies/policy4.py` is the former active baseline and `versions/policies/policy2.py` is an older active version. It defines only `choose_move(state)` plus private helpers and static tables. No imports, no I/O, no forbidden builtins; it passes the official `python -m engine.policy --check`.

## Observation contract

From `CynthiaXCustodia/engine/battle.py::Battle.observation()`:

```
turn, active_pokemon, bench, opponent_active, opponent_remaining_count,
legal_actions, battle_history
```

Own active keys: `species`, `types`, `stats` (`hp/atk/def/spa/spd/spe`), `current_hp`, `max_hp`, `hp_percent`, `status`, `stat_stages` (`attack/defense/sp_atk/sp_def/speed/accuracy/evasion`), `moves` (with `identifier`, `pp`, etc.).

Opponent active keys are intentionally limited: `species`, `types`, `hp_percent`, `status`, `stat_stages`, `known_moves`. No bench, seed, variant, or exact HP.

Bench entries include their own index, stats, HP, status, stages, and moves.

## Static tables

- `OPP_STATS`: level-50, IV31/EV0 stats for all default-form species with BST ≥ 430, plus `giratina-altered`. Tuple order `(hp, atk, def, spa, spd, spe)`.
- `MOVE_INFO`: type, category, power, accuracy, priority, crit rate for every supported damaging move, plus `shadow-force` and `shadow-bone`, which Cynthia can use but participants cannot.
- `TYPE_CHART`: non-1.0 multipliers only.
- `CRIT_PROB`, `RECOIL_MOVES`, `DRAIN_MOVES`.

These tables were generated from the CSV data package; the generator artifacts are preserved in `tools/provenance/`. The removed proxy engine's `simulator/cynthia_data` copy is no longer used.

## Decision flow

1. Read `legal_actions`. If empty, return `struggle`.
2. If no legal move remains, pick the best healthy bench Pokémon via `_switch_score(..., forced=True)`; otherwise fall back to a legal struggle/action.
3. For every legal move, compute `_move_value`: exact min/avg/max damage using the engine's floor-by-floor formula, crit probability, accuracy stages, STAB, and type effectiveness. Score is expected fraction of opponent HP plus bonuses for guaranteed KO, near-KO, and priority; small penalties for recoil, low PP, and drains. `policy4` adds a 60-point penalty below 85% accuracy and an 8-point bonus at 95%+ accuracy, which stops Alakazam from repeatedly choosing missed Focus Blast over Psychic.
4. **Proactive switching** only when:
   - cooldown allows it (`turn - _last_switch_turn >= 2`), and
   - the best move does <14% of opponent HP (walled), **or** the predicted incoming hit is lethal and the best move does <32% (in danger), and
   - the best bench switch beats `stay_score` by >35 points.
5. Otherwise return the highest-scoring move.
6. Any exception falls back to a legal move/struggle.

## Behaviours observed in real logs

- Almost no voluntary switches occur. Every switch in the six supplied wins follows a faint. This is desirable: proactive switching gives Cynthia a free attack.
- Turn-1 actions can be "wrong" if Cynthia leads a previously unrevealed type — e.g. Strength into Giratina for 0 damage — but her send-out turn does not attack, so the cost is only PP.
- The policy correctly never sends Ralts or Pichu into a healthy Cynthia Pokémon in any winning log.

## Tuning status

Threshold sweeps on the proxy showed no improvement: switch margins 15/35/55, cooldowns 1/2/3, and walled threshold 0.20 all held at 85.0%; more aggressive danger threshold dropped to 83.3%.

Proactive switching out of predicted super-effective hits was revisited on the official engine in 2026-11-26 after a user log highlighted Weavile vs Lucario. Broad lethal-threat switching dropped to 74.2–74.4% on seeds 0–49 (baseline 90.0%); a narrow 4×-only rule with a safe-switch filter reached 89.3% on the screen and 91.31% over seeds 0–499 (baseline 91.51%). In almost every changed battle, Weavile switches away from Lucario instead of landing Brick Break, then Alakazam/Ralts/Sneasel are stranded without chip damage. Adding the accuracy penalty recovers some of that, but still trails the reliability-only policy. Do not add these switches without new evidence. Status/support ideas that would require a policy change are parked in `docs/STATUS_TECH.md`.

`versions/policies/policy6.py` (2026-11-27) tested the "outsped and about to be KO'd" version of that idea. It also fixes a quiet weakness in the active policy: `_speed(opp)` used the opponent observation's missing `stats` field and defaulted to 100, so `policy6` looks up exact species Speed from `OPP_STATS` and applies stages/paralysis. It then adds an outsped + predicted-lethal + best-move-under-50% trigger and rewards bench mons that can finish with priority or a guaranteed OHKO. The 50-seed screen was a regression on the strong teams: `team2` 90.22% → 86.67%, `team5` 90.44% → 88.22%, with only +1 win on `team6`/`team7` and no change on `team12`. It is rejected and archived, but the exact opponent-speed lookup is worth carrying into any future switch experiment.

## Team-3 specialization

`versions/policies/policy3.py` is the same AST-safe damage engine as `versions/policies/policy2.py`, with one team-specific addition: `TEAM3_SUPPORT_MOVES` contains `thunder-wave`, `will-o-wisp`, `recover`, and `calm-mind`, and `_move_value` scores them at zero. That is intentional. Across 600 proxy battles with a status-aware variant, every deliberate use of those moves occurred in a loss. Keeping the support moves on `versions/teams/team3.json` preserves proxy legality only — the official engine rejects that team — and the measured best play is still to spend the turn on damage.

## policy7 candidate — not promoted

`versions/policies/policy7.py` is `policy4` plus two very narrow switches aimed only at the weak
prediction rows. It is archived as a candidate; its rules were carried into
`policy8`, `policy10` and `policy11`. `policy.py` now uses `policy11`.

- If the opponent is Espeon and Slaking is active, switch to Weavile (or the
  next available Dark/Ice option). Espeon's Psychic does 90–106 damage, or
  180–212 on the engine's 2× crit, so it can end the Slaking chain after chip;
  Weavile is immune to Psychic and Night Slash does 138–164 to Espeon.
- If the opponent is Garchomp and Alakazam is active below 60% HP with at least
  three Cynthia Pokémon still unaccounted for, switch to Weavile. Garchomp's
  Earthquake does 130–154 to Alakazam, an OHKO, while Weavile's Ice Punch does
  208–252 to Garchomp. Keeping Alakazam alive matters because Psychic does
  174–206 to Infernape, an OHKO.

The `opponent_remaining_count >= 3` guard is what prevents collateral damage in
variant rows where Garchomp appears late; switching on HP alone hurt rows such
as Lapras-for-Milotic and Togekiss-for-Milotic. Over 200 seeds, the candidate
moves prediction-only Espeon from 47.5% to 77.0%, Infernape from 49.0% to 63.5%,
and the all-swap `pred_alt_core` from 54.0% to 69.5%; `public_canonical` stays
at 90.0%. A 100-seed full sweep showed no regression outside those three rows.

## policy8 candidate — not promoted

`versions/policies/policy8.py` is `policy7` with the same two switches rewritten as a small rule
table with damage guards. It is archived as a candidate; `policy.py` uses
`policy11`. The changes are:

- Espeon/Slaking now targets Weavile or Sneasel only (Ralts' Psychic does just
  17–21%), skips the switch if Slaking already has an expected OHKO, and verifies
  the incoming candidate survives Espeon's revealed or likely moves.
- Garchomp/Alakazam keeps the <60% HP and ≥3-opponents guards, but checks that
  the candidate survives Earthquake at the maximum roll and KOs Garchomp at the
  minimum roll. Sneasel fails the OHKO check, so Weavile and Swinub are used.
- Candidate choice uses `_switch_score` instead of fixed list order. The
  two-turn switch cooldown is unchanged.

A direct Infernape → Alakazam switch was implemented and then removed. It gave
Infernape a free attack before Alakazam moved; a crit OHKOed the incoming
Alakazam and regressed `pred_alt_core` by two wins on seeds 0–99. `policy7`'s
indirect preservation of Alakazam — letting Weavile chip Infernape before the
forced switch — is the better line.

Verification: official policy check passes; 100 seeds × 28 variants matches
`policy7` win-for-win (87.29% overall, zero per-seed differences); 200-seed
focus matches exactly at normal crits and at stage1/stage2. The guards therefore
improve robustness to damaged or burned benches without changing measured
win rate on these seeds. That was not promotion evidence by itself; the guarded
rule table was carried into `policy10` and promoted as `policy11` after the
boss-mode replay below. `policy7` and `policy8` remain unpromoted candidate
files.

## policy9 / policy10 candidates — policy10 body promoted as `policy11`

`versions/policies/policy9.py` isolates `policy6`'s exact opponent-speed lookup without its
rejected broad-switch changes. The only functional edits are a `_opp_speed()`
helper and replacing `_speed(opp)` with that lookup in `_switch_score()`.
`versions/policies/policy10.py` applies the same two edits on top of `policy8`.

On 100 seeds × 28 variants the lookup changes only three seeds: two losses
become wins (`pred_bronzong_for_spiritomb`, `pred_first_choice_core`) and one
win becomes a loss (`pred_lapras_for_milotic`). That is `policy4` 85.50% →
`policy9` 85.54%, and `policy8` 87.29% → `policy10` 87.32%.

The 500-seed confirmation keeps the same direction: `policy4` 84.81% →
`policy9` 84.89%, with 11 wins gained and 1 lost across 14,000 battles. Gains
appear in `pred_bronzong_for_spiritomb` (+4), `pred_first_choice_core` (+5),
and `pred_togekiss_for_milotic` (+2); the single loss is
`pred_lapras_for_milotic`. The same effect stacks on `policy8`: `policy10`
86.96% vs `policy8` 86.89% over 500 seeds, with the same changes plus one
extra alt-core win.

The 200-seed holdout (500–699) keeps the direction: `policy4` 85.36% →
`policy9` 85.38% and `policy8` 87.59% → `policy10` 87.61%, with two gains and
one loss in each pair. Across seeds 0–699 that is 13 wins gained and 2 lost
for the speed lookup — a real but very small local-engine effect, concentrated
in prediction rows and far below the bar for promotion in non-boss benchmarks.

Boss-mode replay changes that conclusion. With `--boss`, the same 500 seeds ×
28 variants give `policy4` 63.95%, `policy7`/`policy8` 65.51%, `policy9` 64.09%
and `policy10` **65.69%**. `policy10` gains 252 battles and loses 9; no public,
Glaceon, Salamence, or troll row changes at all. The gains are the same narrow
prediction rows seen in non-boss runs, but they survive and grow under the real
simulator's boss damage tuning.

The 200-seed holdout agrees: `policy4` 62.98% → `policy10` 64.89%, with 112
gains and 5 losses and no public/Glaceon/Salamence/troll changes. Across 700
seeds × 28 variants the rates are 63.67% versus **65.46%**. `versions/policies/policy10.py` was
therefore copied to `versions/policies/policy11.py` with only the status header changed and
promoted to `policy.py`; the official check passes and a promoted smoke run
matches `policy10` on seeds 0–9. `policy9`, `policy7` and `policy8` remain
unpromoted candidate files, although their narrow rules are included in
`policy11`. See `BENCHMARKS.md` §22 for the full tables and logs.

## policy11 — active submission

`versions/policies/policy11.py` is `policy10.py` with a corrected status header only; every
function body is byte-identical. It is archived there and active as `policy.py`.
It keeps `policy4`'s sub-85% accuracy penalty,
`policy8`'s guarded Espeon/Garchomp switches, and `policy9`/`policy10`'s exact
opponent-speed lookup. Promotion was based on boss-mode replay, not on the
prediction rows alone.

## Validation checklist after any edit

```bash
cd CynthiaXCustodia && python -m engine.policy --check ../policy.py && cd ..
python tools/official_bench.py --seeds 0-99 --out logs/official_eval.json
```

Keep decisions under 1 second; current latency is ~1 ms after warm-up.
