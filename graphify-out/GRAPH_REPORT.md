# Graph Report - gauntlet-sim  (2026-11-27)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 555 AST nodes · 1275 AST edges · 28 communities (26 shown, 2 thin omitted)
- 562 nodes · 1298 edges after curated annotations in `graphify-out/graph.json`
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `bbbcf3f3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- api_random_bench.py
- build_report.py
- policy.py
- policy10.py
- policy11.py
- policies/policy.py
- policies/policy10.py
- policies/policy11.py
- policy8.py
- policies/policy8.py
- policy_switch_lethal_rejected.py
- policy7.py
- policies/policy7.py
- policy9.py
- policy6.py
- policies/policy9.py
- policy4.py
- policy2.py
- policy3.py
- policies/policy4.py
- policy5.py
- policy_body.py
- official_bench.py
- swap_predictions.py
- policy1.py
- annotate_graph.py
- _BossConfiguredBot
- save_log.sh

## God Nodes (most connected - your core abstractions)
1. `main()` - 22 edges
2. `_switch_score()` - 11 edges
3. `_switch_score()` - 11 edges
4. `_switch_score()` - 11 edges
5. `_switch_score()` - 11 edges
6. `_switch_score()` - 11 edges
7. `_switch_score()` - 11 edges
8. `_switch_score()` - 10 edges
9. `_switch_score()` - 10 edges
10. `_switch_score()` - 10 edges

## Surprising Connections (you probably didn't know these)
- `build_variant_configs()` --calls--> `build_specs()`  [EXTRACTED]
  tools/official_bench.py → tools/swap_predictions.py
- `build_variant_configs()` --calls--> `entry()`  [EXTRACTED]
  tools/official_bench.py → tools/swap_predictions.py

## Import Cycles
- None detected.

## Communities (28 total, 2 thin omitted)

### Community 0 - "api_random_bench.py"
Cohesion: 0.15
Nodes (7): load_team(), main(), make_seeds(), post_evaluate(), start_server(), stop_server(), wait_for_server()

### Community 1 - "build_report.py"
Cohesion: 0.11
Nodes (28): best_four(), build_legal_pool(), build_move_table(), build_opponent_rosters(), build_species_records(), build_type_chart(), candidate_moves(), coverage_from_moves() (+20 more)

### Community 2 - "policy.py"
Cohesion: 0.21
Nodes (18): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _max_incoming_fraction() (+10 more)

### Community 3 - "policy10.py"
Cohesion: 0.21
Nodes (18): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _max_incoming_fraction() (+10 more)

### Community 4 - "policy11.py"
Cohesion: 0.21
Nodes (18): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _max_incoming_fraction() (+10 more)

### Community 5 - "policies/policy.py"
Cohesion: 0.21
Nodes (18): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _max_incoming_fraction() (+10 more)

### Community 6 - "policies/policy10.py"
Cohesion: 0.21
Nodes (18): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _max_incoming_fraction() (+10 more)

### Community 7 - "policies/policy11.py"
Cohesion: 0.21
Nodes (18): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _max_incoming_fraction() (+10 more)

### Community 8 - "policy8.py"
Cohesion: 0.21
Nodes (17): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _max_incoming_fraction() (+9 more)

### Community 9 - "policies/policy8.py"
Cohesion: 0.21
Nodes (17): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _max_incoming_fraction() (+9 more)

### Community 10 - "policy_switch_lethal_rejected.py"
Cohesion: 0.23
Nodes (16): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_detail(), consider(), _incoming_fraction() (+8 more)

### Community 11 - "policy7.py"
Cohesion: 0.23
Nodes (15): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _move_value() (+7 more)

### Community 12 - "policies/policy7.py"
Cohesion: 0.23
Nodes (15): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _move_value() (+7 more)

### Community 13 - "policy9.py"
Cohesion: 0.26
Nodes (15): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _move_value() (+7 more)

### Community 14 - "policy6.py"
Cohesion: 0.27
Nodes (15): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _move_value() (+7 more)

### Community 15 - "policies/policy9.py"
Cohesion: 0.26
Nodes (15): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _move_value() (+7 more)

### Community 16 - "policy4.py"
Cohesion: 0.27
Nodes (14): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _move_value() (+6 more)

### Community 17 - "policy2.py"
Cohesion: 0.27
Nodes (14): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _move_value() (+6 more)

### Community 18 - "policy3.py"
Cohesion: 0.27
Nodes (14): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _move_value() (+6 more)

### Community 19 - "policies/policy4.py"
Cohesion: 0.27
Nodes (14): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _move_value() (+6 more)

### Community 20 - "policy5.py"
Cohesion: 0.27
Nodes (14): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _move_value() (+6 more)

### Community 21 - "policy_body.py"
Cohesion: 0.29
Nodes (14): _acc_prob(), _acc_stage(), choose_move(), _damage(), _eff(), _incoming_fraction(), _info(), _move_value() (+6 more)

### Community 22 - "official_bench.py"
Cohesion: 0.13
Nodes (5): build_variant_configs(), main(), parse_seeds(), resolve_input(), set_crit_mode()

### Community 23 - "swap_predictions.py"
Cohesion: 0.23
Nodes (4): build_specs(), entry(), _mentioned_species(), _read_rows()

### Community 24 - "policy1.py"
Cohesion: 0.34
Nodes (9): choose_move(), _effective_speed(), _estimate_damage(), _estimate_incoming_threat(), _get_hp(), _get_stat(), _score_switch_target(), _stage_mult() (+1 more)

### Community 25 - "annotate_graph.py"
Cohesion: 0.29
Nodes (5): _docstring_attribute(), _function_docstrings(), main(), merge_attributes(), node_key()

## Knowledge Gaps
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `main()` connect `build_report.py` to `api_random_bench.py`?**
  _High betweenness centrality (0.004) - this node is a cross-community bridge._
- **Should `build_report.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11341463414634147 - nodes in this community are weakly interconnected._
- **Why does `build_specs()` connect `swap_predictions.py` to `official_bench.py`?**
  _High betweenness centrality (0.003) - this node is a cross-community bridge._
- **Should `official_bench.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13157894736842105 - nodes in this community are weakly interconnected._
- **Why does `build_variant_configs()` connect `official_bench.py` to `api_random_bench.py`, `swap_predictions.py`?**
  _High betweenness centrality (0.002) - this node is a cross-community bridge._