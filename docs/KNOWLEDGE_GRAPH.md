# Knowledge graph (graphifyy)

A local graphify index exists at `graphify-out/graph.json`. The CLI binary is
`graphify` (installed by the `graphifyy` package). The graph was built with
AST-only extraction because this environment has no LLM API key and no local
Ollama server:

```bash
graphify extract . --code-only --no-cluster --out .
graphify cluster-only . --no-label
python tools/annotate_graph.py
graphify export html --graph graphify-out/graph.json
```

The current graph has 562 nodes, 1298 edges, 28 communities, and the interactive
`graphify-out/graph.html`. Open `graph.html` in a browser to inspect it. The
OpenCode plugin at `~/.opencode/plugins/graphify.js` reminds the agent that the
graph exists before the first shell command of a session.

The index predates the root cleanup: it still contains nodes for the former root
copies of the numbered policies. `tools/annotate_graph.py` now targets
`versions/policies/` paths, so rerun the commands above to refresh the graph
before relying on those nodes.

## What it covers

- Python files at the repo root and in `tools/`, `findings/`, and
  `versions/policies/` — every numbered policy, the benchmark harness, and the
  swap-prediction generator.
- Module-level nodes for the official engine imports used by the harness. The
  `CynthiaXCustodia/` directory is excluded by the repo's ignore rules, so the
  graph is **not** a source of truth for engine internals. Read the engine source
  directly when mechanics matter.
- Markdown docs are skipped in `--code-only` mode. Benchmark numbers and
  findings still live in `docs/` and `logs/`; use the graph for code navigation,
  not as a replacement for those records.

## Curated annotations

AST extraction alone produces bare labels such as `_move_value()` and
`_switch_score()`. That is enough to traverse edges but not enough to explain
what a node does. `tools/annotate_graph.py` adds short `attributes` to the
high-signal nodes, seven `curated context` nodes, and a `__doc__` attribute to
every local Python function node. The docstring sorts first in the query's
`attrs={...}` node info; functions without a docstring show
`__doc__="No docstring in source."`. Curated context nodes are:

- `SUBMISSION: team5 + policy11 (active)`
- `BOSS MODE: runner variant=policy`
- `PROMOTION BAR: real-simulator evidence`
- `PREDICTION ROWS: pred_* what-ifs`
- `GRAPH SCOPE: AST-only index`
- `ISOLATED SPEED FIX: policy9 / policy10 / policy11`
- `NARROW SWITCH RULES: policy7 / policy8 / policy10 / policy11`

`graphify query` both searches and displays these attributes, so an agent can
identify a node's role without opening the source file. `graphify explain` does
not print attributes; use `query` for the annotated view.

Example output line:

```text
NODE _opp_speed() [src=policy9.py loc=L226 community=policy9.py attrs={__doc__="No docstring in source.", role="Exact opponent speed lookup", why="Uses OPP_STATS, stages and paralysis; added in policy9/10/11."}]
```

## Fast retrieval

```bash
graphify query "which policy is active submission and why" --budget 1800 --depth 2
graphify query "boss mode official bench" --budget 1800 --depth 2
graphify query "policy9 exact opponent speed lookup" --budget 1500 --depth 2
graphify explain "_tactical_switch()"
graphify path "_move_value()" "choose_move()"
graphify affected "_opp_speed()"
graphify god-nodes --top 10
```

Raise `--budget` when the CLI reports truncated nodes, or narrow with `--seed` /
`--context`. `graphify-out/GRAPH_REPORT.md` is for broad architecture only;
focused questions should use `query` so the agent reads a small subgraph.

## Refreshing

After code edits:

```bash
graphify update . --force
graphify cluster-only . --no-label
python tools/annotate_graph.py
```

When new files are added or the graph is missing:

```bash
graphify extract . --code-only --no-cluster --out . --force
graphify cluster-only . --no-label
python tools/annotate_graph.py
```

`graphify update` drops the curated nodes/attributes because it rebuilds from
AST, so always rerun the annotation script and then `graphify export html`. The
annotation script is idempotent; `export html` refreshes the visualization from
the annotated graph.

Never let graphify overwrite `CynthiaXCustodia/` or treat the graph as approval
to modify the official engine.
