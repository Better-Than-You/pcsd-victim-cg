"""Headless benchmark against the official CynthiaXCustodia simulator.

This harness imports the simulator package in ``CynthiaXCustodia/`` directly, so
results use the official engine (validator, damage, Cynthia AI). The former
local proxy in ``simulator/`` has been removed.

It never reads or tunes against ``CynthiaXCustodia/variants_private/``.
Publicly shipped variants and locally defined, intel-driven "what-if" variants
(no legendaries/mythicals, Glaceon/Salamence swaps, crit-boosted RNG) are used
only for robustness checks. ``--crit stageN`` shifts every move's crit-stage
probability table by N stages (N=0 is normal, 1 and 2 are boosted) for both
sides. These are sensitivity checks, not tuning targets.

Example:
    python tools/official_bench.py --variants troll,public_canonical,offensive \
        --seeds 100 --out logs/official_eval.json
    python tools/official_bench.py --variants predictions \
        --seeds 50 --out logs/official_eval_predictions.json
    python tools/official_bench.py --crit stage1 --seeds 0-199 \
        --out logs/official_eval_critstage1.json
    python tools/official_bench.py --boss --variants public_canonical,troll \
        --seeds 0-499 --out logs/official_eval_boss_policy4.json
"""

from __future__ import annotations

import argparse
import json
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIM = ROOT / "CynthiaXCustodia"
import sys

sys.path.insert(0, str(SIM))

# engine.data resolves cynthia_data/ relative to the process working directory.
import os

os.chdir(SIM)

from engine import runner
from engine.config import get_mechanics, set_mechanics_path
from engine.cynthia import CynthiaBot as _OfficialCynthiaBot
from engine.data import load_all
from engine.policy import check_policy_file, load_policy_callable
from engine.validator import validate_team
from swap_predictions import (
    CSV_PATH as PREDICTION_CSV,
    PREDICTION_NOTE,
    build_specs as build_prediction_specs,
    entry as prediction_entry,
)

VARIANTS_DIR = SIM / "variants"
TMP_VARIANTS = Path("/tmp/opencode/gauntlet_official_variants")
TMP_CONFIG = TMP_VARIANTS / "mechanics.json"

# Cynthia's D/P/Pt core (the canonical public team), with only supported moves.
CORE_TEAM = [
    {"species": "spiritomb", "moves": ["dark-pulse", "shadow-ball", "silver-wind", "psychic"]},
    {"species": "roserade", "moves": ["sludge-bomb", "energy-ball", "shadow-ball", "extrasensory"]},
    {"species": "gastrodon", "moves": ["earthquake", "surf", "ice-beam", "sludge-bomb"]},
    {"species": "lucario", "moves": ["aura-sphere", "dragon-pulse", "flash-cannon", "extreme-speed"]},
    {"species": "milotic", "moves": ["hydro-pump", "surf", "ice-beam", "dragon-pulse"]},
    {"species": "garchomp", "moves": ["earthquake", "dragon-claw", "stone-edge", "brick-break"]},
]

# Intel-driven "0-2 swaps" from the published D/P/Pt core.
SWAP_SPECIES = {
    "glaceon": {"species": "glaceon", "moves": ["ice-beam", "shadow-ball", "water-pulse", "quick-attack"]},
    "salamence": {
        "species": "salamence",
        "moves": ["dragon-claw", "aerial-ace", "fire-blast", "earthquake"],
    },
}

# (variant name, team slot indexes to replace, replacement keys)
CUSTOM_SPEC = {
    "public_canonical": (),
    "glaceon": ((0, "glaceon"),),
    "salamence": ((5, "salamence"),),
    "glaceon_salamence": ((0, "glaceon"), (5, "salamence")),
    # Roserade -> Glaceon, Garchomp -> Salamence: a second distinct placement.
    "glaceon_for_roserade_salamence": ((1, "glaceon"), (5, "salamence")),
}

PUBLISHED = {"troll": "policy.json", "public_bot": "public.json"}
CRIT_BASE = [0.0625, 0.125, 0.25, 1.0 / 3.0, 0.5]
TMP_CONFIG_STAGE = "mechanics_stage{n}.json"


def resolve_input(path: str) -> Path:
    """Resolve CLI paths against the repo root, not the simulator working dir."""
    p = Path(path)
    return (p if p.is_absolute() else ROOT / p).resolve()


def parse_seeds(spec: str) -> list[int]:
    seeds: list[int] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            lo, hi = part.split("-", 1)
            seeds.extend(range(int(lo), int(hi) + 1))
        else:
            seeds.append(int(part))
    return seeds


def build_variant_configs() -> tuple[dict[str, Path], dict]:
    """Write what-if variant configs to /tmp (never into variants_private/).

    The ``pred_`` aliases come from data/swap_predictions.csv and are predictions
    only. They keep the published Cynthia AI settings and change just the roster.
    """
    TMP_VARIANTS.mkdir(parents=True, exist_ok=True)
    overrides: dict[str, Path] = {}
    base = json.loads((VARIANTS_DIR / "public.json").read_text(encoding="utf-8"))
    for name, alias in PUBLISHED.items():
        overrides[name] = VARIANTS_DIR / alias

    prediction_specs, prediction_skipped = build_prediction_specs(CORE_TEAM)
    all_specs = dict(CUSTOM_SPEC)
    all_specs.update(prediction_specs)
    for name, swaps in all_specs.items():
        cfg = json.loads(json.dumps(base))
        cfg["variant"] = name
        if name in prediction_specs:
            cfg["prediction_note"] = PREDICTION_NOTE
        team = [dict(p) for p in CORE_TEAM]
        for idx, key in swaps:
            team[idx] = (
                dict(SWAP_SPECIES[key]) if key in SWAP_SPECIES else prediction_entry(key)
            )
        cfg["team"] = team
        path = TMP_VARIANTS / f"{name}.json"
        path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
        overrides[name] = path

    metadata = {
        "csv": str(PREDICTION_CSV),
        "note": PREDICTION_NOTE,
        "aliases": sorted(prediction_specs),
        "skipped": prediction_skipped,
    }
    return overrides, metadata


class _ConfiguredBot(_OfficialCynthiaBot):
    """CynthiaBot with an explicit config path for each benchmark alias."""

    overrides: dict[str, Path] = {}

    def __init__(self, variant: str = "public", config_path=None):
        super().__init__(variant=variant, config_path=self.overrides.get(variant, config_path))


class _BossConfiguredBot(_OfficialCynthiaBot):
    """Boss-mode CynthiaBot: keep the alias roster but pass variant='policy' to Battle.

    The UI's /api/evaluate rewrites variant='public' to 'policy' whenever a
    participant policy is loaded. runner.run_battle then gives Battle the
    'policy' variant, which enables boss damage tuning, while launch_ui pins
    CynthiaBot to the requested roster config. This class reproduces that split
    headlessly: ``runner`` sees 'policy' (boss on), CynthiaBot loads the alias's
    roster config, and no private-variant path is consulted.
    """

    overrides: dict[str, Path] = {}
    alias: str = "public_canonical"

    def __init__(self, variant: str = "policy", config_path=None):
        super().__init__(variant=variant, config_path=self.overrides.get(self.alias, config_path))


def set_crit_mode(mode: str) -> None:
    """Point the engine at a mechanics.json with the requested crit probabilities.

    ``stageN`` shifts the shipped crit-stage table left by N stages for both
    sides: a stage-0 move uses probability ``base[N]`` and a stage-1 move uses
    ``base[N+1]``, capped at the last entry. ``stage0`` is the normal table.
    This leaves move data untouched and is written to a separate temp config so
    it cannot overwrite the ``crit25``/``crit50`` floor-based modes.
    """
    if mode in ("normal", "stage0"):
        set_mechanics_path(None)
        get_mechanics(reload=True)
        return
    cfg = json.loads((SIM / "config" / "mechanics.json").read_text(encoding="utf-8"))
    if mode.startswith("stage"):
        offset = int(mode[5:])
        if not 0 <= offset < len(CRIT_BASE):
            raise ValueError(f"Crit stage offset out of range: {offset}")
        base = cfg["crit_stage_probabilities"]
        cfg["crit_stage_probabilities"] = [
            base[min(i + offset, len(base) - 1)] for i in range(len(base))
        ]
        out_path = TMP_VARIANTS / TMP_CONFIG_STAGE.format(n=offset)
    elif mode.startswith("crit"):
        p_base = float(mode[4:]) / 100.0
        cfg["crit_stage_probabilities"] = [
            min(1.0, p_base),
            min(1.0, max(p_base, 0.25)),
            min(1.0, max(p_base, 0.5)),
            min(1.0, max(p_base, 2.0 / 3.0)),
            1.0,
        ]
        out_path = TMP_CONFIG
    else:
        raise ValueError(f"Unknown crit mode: {mode}")
    TMP_VARIANTS.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    set_mechanics_path(out_path)
    get_mechanics(reload=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--team", default=str(ROOT / "team.json"))
    ap.add_argument("--policy", default=str(ROOT / "policy.py"))
    ap.add_argument("--no-policy", action="store_true", help="Use the built-in baseline policy")
    ap.add_argument(
        "--variants",
        default="troll,public_canonical,offensive,defensive,speed,status,glaceon,salamence,glaceon_salamence",
        help="Comma-separated benchmark variant aliases",
    )
    ap.add_argument("--seeds", default="0-99", help="Seed spec, e.g. 0-99 or 1,3,7")
    ap.add_argument(
        "--crit",
        default="normal",
        help="normal, stage0/stage1/stage2 (+N crit stages for both sides), crit25, crit50, ...",
    )
    ap.add_argument("--out", default="", help="Write detailed JSON results here")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument(
        "--boss",
        action="store_true",
        help="Force runner's battle variant to 'policy' (Cynthia boss mode) while keeping each alias roster",
    )
    ap.add_argument(
        "--list-variants",
        action="store_true",
        help="List published, custom, and prediction variant aliases and exit",
    )
    args = ap.parse_args()

    if args.list_variants:
        overrides, metadata = build_variant_configs()
        print("published:", ", ".join(PUBLISHED))
        print("custom:", ", ".join(CUSTOM_SPEC))
        print("group 'predictions':", ", ".join(metadata["aliases"]))
        print("prediction source:", metadata["csv"])
        print("prediction note:", metadata["note"])
        for skipped in metadata["skipped"]:
            print(
                "skipped prediction:",
                f"{skipped['candidate']} for {skipped['public']} ({skipped['reason']})",
            )
        return

    team_path = resolve_input(args.team)
    if not team_path.is_absolute():
        team_path = (ROOT / team_path).resolve()
    team = json.loads(team_path.read_text(encoding="utf-8"))

    data = load_all()
    legal, errors = validate_team(team, data=data)
    if not legal:
        raise SystemExit(f"Illegal team {team_path}: {errors}")
    cost = sum(data.costs.get(p["species"], 0) for p in team["pokemon"])

    policy = None
    chk: dict = {}
    if not args.no_policy:
        policy_path = resolve_input(args.policy)
        chk = check_policy_file(policy_path)
        if not chk["valid"]:
            raise SystemExit(f"Policy check failed: {chk['errors']}")
        policy = load_policy_callable(policy_path, sandbox=False)

    overrides, prediction_metadata = build_variant_configs()
    _ConfiguredBot.overrides = overrides
    _BossConfiguredBot.overrides = overrides
    if args.boss:
        runner.CynthiaBot = _BossConfiguredBot
    else:
        runner.CynthiaBot = _ConfiguredBot
    set_crit_mode(args.crit)

    variants: list[str] = []
    for token in args.variants.split(","):
        token = token.strip()
        if not token:
            continue
        if token == "predictions":
            variants.extend(prediction_metadata["aliases"])
        else:
            variants.append(token)

    seeds = parse_seeds(args.seeds)
    results: dict[str, dict] = {}
    for variant in variants:
        calls = [0]

        def monitored(obs):
            calls[0] += 1
            return policy(obs)

        t0 = time.time()
        wins = 0
        turns_wins: list[int] = []
        losses: list[dict] = []
        faints: Counter[str] = Counter()
        fallbacks: Counter[str] = Counter()
        per_seed: list[dict] = []
        if args.boss:
            _BossConfiguredBot.alias = variant
        battle_variant = "policy" if args.boss else variant
        for seed in seeds:
            res = runner.run_battle(
                team, seed=seed, variant=battle_variant, policy=(monitored if policy else None)
            )
            if "error" in res:
                raise SystemExit(f"Battle error in {variant} seed {seed}: {res['errors']}")
            won = res["result"] == "win"
            wins += int(won)
            if won:
                turns_wins.append(res["turns"])
            else:
                losses.append(
                    {
                        "seed": seed,
                        "turns": res["turns"],
                        "reason": res["end_reason"],
                        "survivors_b": res["survivors_hp"]["b"],
                    }
                )
            if res.get("first_faint_a"):
                faints[str(res["first_faint_a"])] += 1
            for fb in res.get("policy_fallbacks", []):
                fallbacks[str(fb.get("reason"))] += 1
            per_seed.append(
                {
                    "seed": seed,
                    "result": res["result"],
                    "turns": res["turns"],
                    "reason": res["end_reason"],
                }
            )
        n = len(seeds)
        summary = {
            "variant": variant,
            "battle_variant": battle_variant,
            "boss_mode": bool(args.boss),
            "seeds": n,
            "wins": wins,
            "win_rate_pct": round(100.0 * wins / n, 2) if n else 0.0,
            "avg_turns_in_wins": round(sum(turns_wins) / len(turns_wins), 2) if turns_wins else 0.0,
            "first_faints_a": faints.most_common(6),
            "policy_fallbacks": dict(fallbacks),
            "policy_calls": calls[0],
            "elapsed_s": round(time.time() - t0, 2),
            "loss_seeds": [d["seed"] for d in losses],
            "loss_reasons": dict(Counter(d["reason"] for d in losses)),
            "per_seed": per_seed,
        }
        results[variant] = summary
        if not args.quiet:
            print(
                f"{variant:28s} {wins:3d}/{n}  {summary['win_rate_pct']:6.2f}%  "
                f"turns={summary['avg_turns_in_wins']:5.2f}  "
                f"fallbacks={sum(fallbacks.values()):3d}  "
                f"first_faint={faints.most_common(1)[0][0] if faints else '-'}  "
                f"{summary['elapsed_s']:5.1f}s",
                flush=True,
            )

    overall_wins = sum(r["wins"] for r in results.values())
    overall_n = sum(r["seeds"] for r in results.values())
    overall = {
        "team": str(team_path),
        "team_cost": cost,
        "policy": None if args.no_policy else str(policy_path),
        "policy_check": chk,
        "crit_mode": args.crit,
        "boss_mode": bool(args.boss),
        "seed_spec": args.seeds,
        "prediction_source": prediction_metadata["csv"],
        "prediction_note": prediction_metadata["note"],
        "prediction_aliases": prediction_metadata["aliases"],
        "prediction_skipped": prediction_metadata["skipped"],
        "overall_win_rate_pct": round(100.0 * overall_wins / overall_n, 2) if overall_n else 0.0,
        "variants": results,
    }
    if args.out:
        out_path = Path(args.out)
        if not out_path.is_absolute():
            out_path = ROOT / out_path
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(overall, indent=2), encoding="utf-8")
        if not args.quiet:
            print(f"Wrote {out_path}", flush=True)
    if not args.quiet:
        print(
            f"OVERALL: {overall_wins}/{overall_n} = {overall['overall_win_rate_pct']:.2f}%"
        )


if __name__ == "__main__":
    main()
