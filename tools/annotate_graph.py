#!/usr/bin/env python3
"""Add curated, high-signal annotations to graphify's AST-only graph.

The graphify index is built with --code-only because this workspace has no LLM
key or local Ollama server. That keeps node labels mostly bare symbol names,
which is fine for traversal but poor for understanding. This script adds short
`attributes` to existing nodes and a few curated context nodes. graphify query
both searches and displays those attributes, so an agent can see what a node
does without opening the whole file.

Run it after every `graphify update` / `graphify cluster-only`:

    python tools/annotate_graph.py

Every local Python function node also gets its source docstring as `__doc__`.
The leading underscores make it sort first in `graphify query`'s node-info
`attrs={...}` output. Functions without a docstring get an explicit marker.

The script is idempotent and never modifies CynthiaXCustodia/.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_GRAPH = ROOT / "graphify-out" / "graph.json"

POLICY_FILES = (
    "versions/policies/policy4.py",
    "versions/policies/policy7.py",
    "versions/policies/policy8.py",
    "versions/policies/policy9.py",
    "versions/policies/policy10.py",
    "versions/policies/policy11.py",
)

DOC_ATTR = "__doc__"
NO_DOCSTRING = "No docstring in source."
_DOCSTRING_CACHE: dict[str, dict[int, str]] = {}


def _function_docstrings(source_file: str) -> dict[int, str]:
    """Map starting line numbers to normalized docstrings for local Python defs."""
    if source_file not in _DOCSTRING_CACHE:
        found: dict[int, str] = {}
        path = ROOT / source_file
        if path.is_file():
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"))
            except (OSError, SyntaxError):
                tree = None
            if tree is not None:
                for item in ast.walk(tree):
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        doc = ast.get_docstring(item, clean=True)
                        if doc:
                            found[item.lineno] = " ".join(doc.split())
        _DOCSTRING_CACHE[source_file] = found
    return _DOCSTRING_CACHE[source_file]


def _docstring_attribute(node: dict[str, Any]) -> dict[str, str] | None:
    """Return the docstring attribute for a Python function node, if applicable."""
    if not node.get("_callable") or node.get("_callable_class"):
        return None
    source_file = str(node.get("source_file", ""))
    if not source_file.endswith(".py"):
        return None
    match = re.match(r"L(\d+)", str(node.get("source_location", "")))
    if not match:
        return None
    doc = _function_docstrings(source_file).get(int(match.group(1)))
    return {DOC_ATTR: doc or NO_DOCSTRING}


POLICY_ROLES: dict[str, dict[str, str]] = {
    "_damage()": {
        "role": "Exact Gen 4 Lv50 damage floors",
        "why": "Feeds move scores and switch survival/OHKO guards.",
    },
    "_move_value()": {
        "role": "Scores one attack from expected damage",
        "why": "Penalizes <85% accuracy; bonuses for reliable KOs.",
    },
    "_incoming_fraction()": {
        "role": "Worst incoming damage fraction",
        "why": "Used by survival checks before attacking or switching.",
    },
    "_max_incoming_fraction()": {
        "role": "Worst non-crit incoming hit",
        "why": "Feeds policy8/policy10/policy11 switch guards.",
    },
    "_switch_score()": {
        "role": "Ranks bench switch candidates",
        "why": "policy4/7/9 use simpler score; policy8/10/11 add HP and OHKO guards.",
    },
    "_tactical_switch()": {
        "role": "Narrow Espeon/Garchomp switch rules",
        "why": "policy7 is unguarded; policy8/10/11 add damage guards.",
    },
    "_target_can_ohko()": {
        "role": "Checks candidate KO on incoming threat",
        "why": "Prevents guarded switches into a Pokemon that survives and hits back.",
    },
    "_opp_speed()": {
        "role": "Exact opponent speed lookup",
        "why": "Uses OPP_STATS, stages and paralysis; added in policy9/10/11.",
    },
    "_opp_stats()": {
        "role": "Species stat lookup for opponent",
        "why": "Observation omits raw opponent stats; unknown species defaults to 100.",
    },
    "_speed()": {
        "role": "Observed speed with stages and status",
        "why": "policy4/7/8 apply it to the opponent via a 100 default; policy9/10/11 add exact lookup.",
    },
    "_acc_prob()": {
        "role": "Move accuracy after stages",
        "why": "Low accuracy is explicitly penalized instead of trusted.",
    },
    "_acc_stage()": {
        "role": "Gen 4 accuracy/evasion stage multiplier",
        "why": "Used by _acc_prob().",
    },
    "_stage()": {
        "role": "Gen 4 stat stage multiplier",
        "why": "Used for attack, defense and speed in damage/speed math.",
    },
    "_eff()": {
        "role": "17-type Gen 4 type effectiveness",
        "why": "No Fairy; Steel resists Ghost/Dark.",
    },
    "_team_types()": {
        "role": "Types from the observation",
        "why": "Supplies attacker/defender types to damage calculations.",
    },
    "_info()": {
        "role": "Normalizes a move dict",
        "why": "Provides power, type, accuracy, crit and priority to damage code.",
    },
    "_opp_hp()": {
        "role": "Opponent HP fraction",
        "why": "Denominator for damage fractions and KO bonuses.",
    },
    "choose_move()": {
        "role": "Policy entry point",
        "why": "Returns a legal move/switch/struggle dict from the public observation.",
    },
}

FILE_MODULE_ROLES: dict[str, dict[str, str]] = {
    "versions/policies/policy4.py": {
        "role": "Former active reliability-tuned policy",
        "why": "Accuracy penalty baseline; superseded by policy11 after boss-mode replay.",
        "status": "archived",
    },
    "versions/policies/policy7.py": {
        "role": "policy4 plus two narrow switches",
        "why": "Repairs Espeon/Infernape prediction rows; narrow rules carried forward.",
        "status": "candidate",
    },
    "versions/policies/policy8.py": {
        "role": "policy7 switches with guards",
        "why": "Matches policy7 win-for-win; guarded rule table carried forward.",
        "status": "candidate",
    },
    "versions/policies/policy9.py": {
        "role": "policy4 plus exact opponent speed",
        "why": "Isolates policy6's speed fix; tiny non-boss gain, carried forward.",
        "status": "candidate",
    },
    "versions/policies/policy10.py": {
        "role": "policy8 plus exact opponent speed",
        "why": "Boss-mode winner; its body was promoted as policy11 with a header-only edit.",
        "status": "promoted-as-policy11",
    },
    "versions/policies/policy11.py": {
        "role": "Active submission policy archive",
        "why": "policy10 body with corrected status header; active copy is policy.py.",
        "status": "promoted",
    },
}

TOOL_ROLES: dict[tuple[str, str], dict[str, str]] = {
    ("tools/official_bench.py", "official_bench.py"): {
        "role": "Headless official-engine benchmark",
        "why": "Paired seeds, public/what-if aliases, crit-stage sensitivity. Never reads private variants.",
    },
    ("tools/official_bench.py", "_ConfiguredBot"): {
        "role": "Pins roster config for a benchmark alias",
        "why": "Separates alias roster from Cynthia AI settings.",
    },
    ("tools/official_bench.py", "_BossConfiguredBot"): {
        "role": "Boss-mode roster pin",
        "why": "runner sees variant='policy' while CynthiaBot loads the alias roster.",
    },
    ("tools/official_bench.py", "build_variant_configs()"): {
        "role": "Writes public/prediction configs to /tmp",
        "why": "pred_* rows are speculative CSV what-ifs, not confirmed intel.",
    },
    ("tools/official_bench.py", "set_crit_mode()"): {
        "role": "Shifts crit-stage table for both sides",
        "why": "stage0/1/2 are sensitivity checks, not tuning targets.",
    },
    ("tools/official_bench.py", "main()"): {
        "role": "Benchmark driver and JSON report writer",
        "why": "Use --boss to reproduce the real-simulator's Cynthia policy mode.",
    },
    ("tools/api_random_bench.py", "api_random_bench.py"): {
        "role": "UI API benchmark harness",
        "why": "The UI rewrites public to policy when a participant policy is loaded.",
    },
    ("tools/api_random_bench.py", "main()"): {
        "role": "Runs paired seed evaluations through /api/evaluate",
        "why": "Starts one UI server per roster alias; arms are team+policy pairs.",
    },
    ("tools/api_random_bench.py", "make_seeds()"): {
        "role": "Deterministic randomized seed list",
        "why": "Same seed list is used for every arm in a variant.",
    },
    ("tools/api_random_bench.py", "post_evaluate()"): {
        "role": "POSTs team, seeds, variant and policy source",
        "why": "variant='public' triggers boss mode server-side.",
    },
}

CONCEPT_NODES: list[dict[str, Any]] = [
    {
        "id": "curated_submission_pair",
        "label": "SUBMISSION: team5 + policy11 (active)",
        "attributes": {
            "role": "Finalized submission pair",
            "evidence": "Boss-mode 65.69% over 500 seeds x 28 variants and 64.89% on holdout; policy4 was 63.95%/62.98%.",
            "status": "policy.py is policy11; policy4 is archived.",
        },
        "targets": [("versions/policies/policy11.py", "policy11.py"), ("tools/official_bench.py", "main()")],
    },
    {
        "id": "curated_boss_mode",
        "label": "BOSS MODE: runner variant=policy",
        "attributes": {
            "mechanism": "UI rewrites public to policy when policy_code is present.",
            "effect": "Battle enables boss damage tuning on ~30% of seeds.",
            "rosters": "public_canonical and troll (published Giratina) are both fair to test.",
            "harness": "official_bench.py --boss reproduces this headlessly.",
            "result": "policy10/11 body: 65.69% vs policy4 63.95% over 500 seeds x 28 variants.",
        },
        "targets": [
            ("tools/official_bench.py", "_BossConfiguredBot"),
            ("tools/official_bench.py", "main()"),
            ("tools/api_random_bench.py", "api_random_bench.py"),
        ],
    },
    {
        "id": "curated_promotion_bar",
        "label": "PROMOTION BAR: real-simulator evidence",
        "attributes": {
            "role": "Decision rule for policy changes",
            "why": "Boss-mode replay is the real-simulator condition; pred_* rows alone are not enough.",
            "candidates": "policy10 met the bar and was promoted as policy11; policy7/8/9 remain candidates.",
        },
        "targets": [("versions/policies/policy10.py", "policy10.py"), ("versions/policies/policy11.py", "policy11.py"), ("tools/official_bench.py", "official_bench.py")],
    },
    {
        "id": "curated_prediction_rows",
        "label": "PREDICTION ROWS: pred_* what-ifs",
        "attributes": {
            "source": "data/swap_predictions.csv",
            "status": "Prediction only, never confirmed hidden-variant intel.",
            "use": "Robustness checks; do not promote on these rows alone.",
        },
        "targets": [
            ("tools/official_bench.py", "build_variant_configs()"),
            ("tools/swap_predictions.py", "build_specs()"),
        ],
    },
    {
        "id": "curated_graph_scope",
        "label": "GRAPH SCOPE: AST-only index",
        "attributes": {
            "covers": "Active root policy, tool Python code, and versions/policies/; not engine internals or docs.",
            "why": "No LLM key or Ollama; graphify extract used --code-only.",
            "refresh": "graphify update --force; cluster-only; python tools/annotate_graph.py",
        },
        "targets": [
            ("tools/official_bench.py", "official_bench.py"),
            ("tools/api_random_bench.py", "api_random_bench.py"),
        ],
    },
    {
        "id": "curated_speed_lookup",
        "label": "ISOLATED SPEED FIX: policy9 / policy10 / policy11",
        "attributes": {
            "change": "_opp_speed() replaces _speed(opp) in _switch_score().",
            "effect": "13 wins gained, 2 lost over seeds 0-699; mostly prediction rows.",
            "status": "Tiny in non-boss runs; promoted via policy10/policy11 after boss-mode replay.",
        },
        "targets": [
            ("versions/policies/policy9.py", "_opp_speed()"),
            ("versions/policies/policy10.py", "_opp_speed()"),
            ("versions/policies/policy11.py", "_opp_speed()"),
            ("versions/policies/policy9.py", "_switch_score()"),
        ],
    },
    {
        "id": "curated_switch_rules",
        "label": "NARROW SWITCH RULES: policy7 / policy8 / policy10 / policy11",
        "attributes": {
            "change": "Espeon/Slaking and Garchomp/Alakazam tactical switches.",
            "guard": "policy8/10/11 require HP, survival and OHKO conditions.",
            "rejected": "Direct Infernape -> Alakazam gives Infernape a free attack.",
        },
        "targets": [
            ("versions/policies/policy7.py", "_tactical_switch()"),
            ("versions/policies/policy8.py", "_tactical_switch()"),
            ("versions/policies/policy10.py", "_tactical_switch()"),
            ("versions/policies/policy11.py", "_tactical_switch()"),
        ],
    },
]


def node_key(node: dict[str, Any]) -> tuple[str, str]:
    return str(node.get("source_file", "")), str(node.get("label", ""))


def merge_attributes(node: dict[str, Any], attrs: dict[str, str]) -> bool:
    current = node.get("attributes")
    if not isinstance(current, dict):
        current = {}
    changed = any(current.get(k) != v for k, v in attrs.items())
    current.update(attrs)
    node["attributes"] = current
    return changed


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--graph", type=Path, default=DEFAULT_GRAPH)
    args = ap.parse_args()
    graph_path = args.graph.resolve()
    data = json.loads(graph_path.read_text(encoding="utf-8"))
    nodes = data["nodes"]
    links = data["links"]
    by_key: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for node in nodes:
        by_key.setdefault(node_key(node), []).append(node)

    annotated = 0
    for src in POLICY_FILES:
        module_nodes = by_key.get((src, src), [])
        for node in module_nodes:
            annotated += int(merge_attributes(node, FILE_MODULE_ROLES[src]))
        for label, attrs in POLICY_ROLES.items():
            for node in by_key.get((src, label), []):
                annotated += int(merge_attributes(node, attrs))

    for key, attrs in TOOL_ROLES.items():
        for node in by_key.get(key, []):
            annotated += int(merge_attributes(node, attrs))

    for node in nodes:
        doc_attrs = _docstring_attribute(node)
        if doc_attrs:
            annotated += int(merge_attributes(node, doc_attrs))

    existing_ids = {node["id"] for node in nodes}
    existing_links = {(link["source"], link["target"], link.get("relation")) for link in links}
    for concept in CONCEPT_NODES:
        node = next((n for n in nodes if n.get("id") == concept["id"]), None)
        if node is None:
            node = {
                "id": concept["id"],
                "label": concept["label"],
                "_origin": "curated",
                "file_type": "context",
                "source_file": "curated",
                "source_location": "",
                "community_name": "curated context",
                "norm_label": concept["label"].lower(),
            }
            nodes.append(node)
            existing_ids.add(node["id"])
        annotated += int(merge_attributes(node, concept["attributes"]))
        if node.get("label") != concept["label"]:
            node["label"] = concept["label"]
            node["norm_label"] = concept["label"].lower()
            annotated += 1

        for target_key in concept["targets"]:
            candidates = by_key.get(target_key, [])
            if not candidates:
                continue
            target_id = candidates[0]["id"]
            triple = (concept["id"], target_id, "curated_context")
            if triple in existing_links:
                continue
            links.append(
                {
                    "source": concept["id"],
                    "target": target_id,
                    "relation": "curated_context",
                    "_origin": "curated",
                    "confidence": "CURATED",
                    "confidence_score": 1.0,
                    "context": "context",
                    "source_file": "curated",
                    "source_location": "",
                    "weight": 1.0,
                }
            )
            existing_links.add(triple)

    graph_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(
        f"Annotated {annotated} node(s); graph now has {len(nodes)} nodes and "
        f"{len(links)} edges."
    )


if __name__ == "__main__":
    main()
