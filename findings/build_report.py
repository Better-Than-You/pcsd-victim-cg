"""Cost / type-coverage study for Cynthia's Gauntlet.

Run with the data venv:
    ~/Projects/data_playground/.venv/bin/python findings/build_report.py

Reads only the official simulator data CSVs, public variant JSONs, the what-if
rosters defined in tools/official_bench.py, and the existing team JSONs.
Never reads CynthiaXCustodia/variants_private/. Writes only into findings/.

This is a type-coverage / value analysis, not a battle simulation. It makes no
win-rate claims and does not promote any team.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SIM = ROOT / "CynthiaXCustodia"
DATA = SIM / "cynthia_data"
OUT = ROOT / "findings"
TABLES = OUT / "tables"
CHARTS = OUT / "charts"

BUDGET = 40
TEAM_SIZE = 6
MIN_POWER = 50
FALLBACK_MIN_POWER = 30
MIN_ACCURACY = 85
MAX_CANDIDATES = 20
TOP_N = 25


# ---------------------------------------------------------------------------
# Loading and normalization
# ---------------------------------------------------------------------------

def load_inputs():
    poke = pd.read_csv(DATA / "pokemon.csv")
    costs = pd.read_csv(DATA / "costs.csv")
    moves = pd.read_csv(DATA / "moves.csv")
    learn = pd.read_csv(DATA / "learnsets.csv")
    chart = pd.read_csv(DATA / "type_chart.csv")
    unsupported = set(
        json.loads((SIM / "config" / "unsupported_moves.json").read_text(encoding="utf-8"))[
            "unsupported_moves"
        ]
    )
    return poke, costs, moves, learn, chart, unsupported


def build_legal_pool(poke, costs, learn_map, supported_ids):
    pool = poke.loc[
        (poke["is_default_form"] == 1)
        & (poke["is_legendary"] == 0)
        & (poke["is_mythical"] == 0),
        [
            "identifier",
            "name",
            "type1",
            "type2",
            "hp",
            "attack",
            "defense",
            "sp_atk",
            "sp_def",
            "speed",
            "bst",
            "generation",
            "fully_evolved",
        ],
    ].merge(costs[["identifier", "cost"]], on="identifier", how="left", validate="1:1")
    pool["cost"] = pool["cost"].astype(int)
    assert pool["cost"].between(1, 14).all()
    # Rule 2 needs four supported moves; species like Caterpie and Metapod cannot
    # field a legal team in this engine, so exclude them from the pool.
    playable = {ident for ident, moveset in learn_map.items() if len(moveset & supported_ids) >= 4}
    pool = pool.loc[pool["identifier"].isin(playable)]
    return pool.reset_index(drop=True)


def build_type_chart(chart):
    types = sorted(chart["attacking_type"].unique())
    factors = {
        (str(r.attacking_type).strip(), str(r.defending_type).strip()): float(r.damage_factor) / 100.0
        for r in chart.itertuples()
    }
    matrix = np.array([[factors[(a, d)] for d in types] for a in types], dtype=float)
    return types, {t: i for i, t in enumerate(types)}, matrix, factors


def build_move_table(moves, unsupported, factors, types):
    """Supported damaging moves, with precomputed type masks."""
    df = moves.loc[
        moves["identifier"].isin(set(moves["identifier"]) - unsupported)
        & (moves["learnable_in_gen4"] == 1)
        & (moves["category"].isin(["physical", "special"]))
        & (moves["power"].fillna(0) >= FALLBACK_MIN_POWER)
        & (moves["accuracy"].fillna(100) >= MIN_ACCURACY)
    ].copy()
    df["power"] = df["power"].fillna(0).astype(float)
    df["accuracy"] = df["accuracy"].fillna(100).astype(float)

    vec_by_type = {
        mt: np.array([factors.get((mt, dt), 1.0) for dt in types], dtype=float) for mt in types
    }
    df["se_mask"] = df["type"].map(lambda t: sum(1 << i for i, v in enumerate(vec_by_type[t]) if v >= 2))
    df["neutral_mask"] = df["type"].map(
        lambda t: sum(1 << i for i, v in enumerate(vec_by_type[t]) if v >= 1)
    )
    df["four_mask"] = df["type"].map(lambda t: sum(1 << i for i, v in enumerate(vec_by_type[t]) if v >= 4))
    return df, vec_by_type


def build_opponent_rosters(poke, factors, types):
    """Public variants + what-if rosters already defined in tools/official_bench.py."""
    rosters = {}
    for path in sorted((SIM / "variants").glob("*.json")):
        cfg = json.loads(path.read_text(encoding="utf-8"))
        rosters[path.stem] = [p["species"].lower() for p in cfg["team"]]

    # Mirrored from tools/official_bench.py (CORE_TEAM / SWAP_SPECIES / CUSTOM_SPEC).
    core = [
        "spiritomb",
        "roserade",
        "gastrodon",
        "lucario",
        "milotic",
        "garchomp",
    ]
    swaps = {
        "public_canonical": (),
        "glaceon": ((0, "glaceon"),),
        "salamence": ((5, "salamence"),),
        "glaceon_salamence": ((0, "glaceon"), (5, "salamence")),
        "glaceon_for_roserade_salamence": ((1, "glaceon"), (5, "salamence")),
    }
    for name, spec in swaps.items():
        team = list(core)
        for idx, species in spec:
            team[idx] = species
        rosters[name] = team

    poke_types = {
        str(r.identifier).strip().lower(): tuple(
            t for t in (str(r.type1).strip().lower(), str(r.type2).strip().lower()) if t and t != "nan"
        )
        for r in poke.itertuples()
    }
    missing = {s for team in rosters.values() for s in team} - set(poke_types)
    assert not missing, f"Unknown opponent species: {missing}"

    roster_names = sorted(rosters)
    roster_mask = {name: 0 for name in roster_names}
    species_seen = []
    for name, team in rosters.items():
        for species in team:
            if species not in species_seen:
                species_seen.append(species)
            bit = 1 << species_seen.index(species)
            roster_mask[name] |= bit

    opp_types = [poke_types[s] for s in species_seen]
    opp_se_mask = {}
    opp_hit_mask = {}
    for mv_type in types:
        se = hit = 0
        for idx, target_types in enumerate(opp_types):
            value = 1.0
            for t in target_types:
                value *= factors.get((mv_type, t), 1.0)
            if value >= 1:
                hit |= 1 << idx
            if value >= 2:
                se |= 1 << idx
        opp_se_mask[mv_type] = se
        opp_hit_mask[mv_type] = hit

    return rosters, roster_names, roster_mask, species_seen, opp_se_mask, opp_hit_mask


# ---------------------------------------------------------------------------
# Per-species coverage
# ---------------------------------------------------------------------------

def candidate_moves(ident, learn_map, move_df, strong_only=True):
    known = learn_map.get(ident, set())
    subset = move_df.loc[
        move_df["identifier"].isin(known)
        & (move_df["power"] >= (MIN_POWER if strong_only else FALLBACK_MIN_POWER))
    ]
    if len(subset) >= 4 or not strong_only:
        return subset

    # Species with fewer than four strong moves fall back to 30+ BP moves.
    return move_df.loc[move_df["identifier"].isin(known)]


def pick_move_ids(cand, ident_types):
    """Keep type-diverse, hard-hitting candidates before enumerating 4-move sets."""
    cand = cand.copy()
    cand["stab"] = cand["type"].isin(ident_types).astype(float)
    cand["quality"] = cand["power"] * cand["accuracy"] / 100.0 * (1.0 + 0.5 * cand["stab"])
    by_type = {}
    for row in cand.itertuples():
        by_type.setdefault(row.type, []).append(row)
    chosen = []
    for group in by_type.values():
        chosen.extend(sorted(group, key=lambda r: -r.quality)[:2])
    if len(chosen) < MAX_CANDIDATES:
        chosen_ids = {r.identifier for r in chosen}
        chosen.extend(
            sorted([r for r in cand.itertuples() if r.identifier not in chosen_ids], key=lambda r: -r.quality)
        )
    return [r.identifier for r in chosen[:MAX_CANDIDATES]], {r.identifier: r for r in cand.itertuples()}


def best_four(move_ids, move_rows, ident_types, opp_se_mask, vec_by_type, types):
    move_ids = list(dict.fromkeys(m for m in move_ids if m in move_rows))
    limit = min(4, len(move_ids))
    best_key, best = None, None
    for combo in itertools.combinations(move_ids, limit):
        se = neu = four = opp = 0
        stab_count = 0
        power_score = 0.0
        eff = np.zeros(len(types), dtype=float)
        for m in combo:
            r = move_rows[m]
            se |= r.se_mask
            neu |= r.neutral_mask
            four |= r.four_mask
            opp |= opp_se_mask.get(r.type, 0)
            stab = r.type in ident_types
            stab_count += int(stab)
            power_score += r.power * r.accuracy / 100.0 * (1.5 if stab else 1.0)
            eff = np.maximum(eff, vec_by_type[r.type])
        key = (se.bit_count(), neu.bit_count(), four.bit_count(), stab_count, round(power_score, 2))
        if best_key is None or key > best_key:
            best_key, best = key, (list(combo), se, neu, four, opp, eff)
    return best


def defensive_profile(ident_types, factors, types):
    weak, resist, immune = 0, 0, 0
    per_type = np.zeros(len(types), dtype=float)
    for i, atk in enumerate(types):
        value = 1.0
        for t in ident_types:
            value *= factors.get((atk, t), 1.0)
        per_type[i] = value
        if value == 0:
            immune += 1
        elif value <= 0.5:
            resist += 1
        elif value >= 2:
            weak += 1
    return weak, resist, immune, per_type


def build_species_records(pool, learn_map, move_df, vec_by_type, types, factors, opp_se_mask):
    records = []
    for row in pool.itertuples(index=False):
        ident = row.identifier
        ident_types = tuple(t for t in (row.type1, row.type2) if isinstance(t, str) and t)
        cand = candidate_moves(ident, learn_map, move_df)
        move_ids, move_rows = pick_move_ids(cand, ident_types)
        best = best_four(move_ids, move_rows, ident_types, opp_se_mask, vec_by_type, types)
        weak, resist, immune, def_per_type = defensive_profile(ident_types, factors, types)
        se, neu, four, opp, eff = best[1], best[2], best[3], best[4], best[5]
        records.append(
            {
                "identifier": ident,
                "name": row.name,
                "types": "/".join(ident_types),
                "cost": int(row.cost),
                "bst": int(row.bst),
                "hp": row.hp,
                "attack": row.attack,
                "defense": row.defense,
                "sp_atk": row.sp_atk,
                "sp_def": row.sp_def,
                "speed": row.speed,
                "generation": row.generation,
                "fully_evolved": int(row.fully_evolved),
                "best_moves": ", ".join(best[0]),
                "n_best_moves": len(best[0]),
                "se_types": se.bit_count(),
                "neutral_types": neu.bit_count(),
                "fourx_types": four.bit_count(),
                "weighted_coverage": round(float(eff.sum()), 2),
                "se_per_point": round(se.bit_count() / row.cost, 3),
                "bst_per_point": round(row.bst / row.cost, 2),
                "speed_per_point": round(row.speed / row.cost, 2),
                "weak_types": weak,
                "resist_types": resist,
                "immune_types": immune,
                "opp_se_count": opp.bit_count(),
                "se_mask": se,
                "neutral_mask": neu,
                "opp_se_mask": opp,
                "eff_per_type": eff,
                "def_per_type": def_per_type,
            }
        )
    return records


# ---------------------------------------------------------------------------
# Team evaluation and search
# ---------------------------------------------------------------------------

def score_team(members, n_opponents):
    """members: list of dicts with se_mask/neutral_mask/opp_se_mask/def_per_type/cost."""
    se = neu = opp = 0
    n_types = len(members[0]["def_per_type"]) if members else 17
    weak_sum = np.zeros(n_types, dtype=float)
    cost = 0
    for m in members:
        se |= m["se_mask"]
        neu |= m["neutral_mask"]
        opp |= m["opp_se_mask"]
        weak_sum += m["def_per_type"]
        cost += m["cost"]
    count = len(members)
    se_frac = se.bit_count() / 17
    neu_frac = neu.bit_count() / 17
    opp_frac = opp.bit_count() / n_opponents
    avg_weak = float((weak_sum >= 2).sum()) / count if count else 0.0
    score = 3.0 * se_frac + neu_frac + 1.5 * opp_frac - 0.5 * (avg_weak / 17) - 0.2 * (cost / BUDGET)
    return {
        "score": round(score, 4),
        "se_types": se.bit_count(),
        "neutral_types": neu.bit_count(),
        "opp_se_count": opp.bit_count(),
        "opp_se_frac": round(opp_frac, 4),
        "avg_weak_types": round(avg_weak, 2),
        "cost": cost,
        "size": count,
        "_se": se,
        "_neutral": neu,
        "_opp": opp,
    }


def fill_team(team, records, n_opponents, min_cost=None):
    team = list(team)
    min_cost = min_cost if min_cost is not None else min(r["cost"] for r in records)
    while len(team) < TEAM_SIZE:
        budget = BUDGET - sum(records[i]["cost"] for i in team)
        reserve = (TEAM_SIZE - len(team) - 1) * min_cost
        best_i, best_score = None, -1e9
        for i in range(len(records)):
            if i in team or records[i]["cost"] > budget - reserve:
                continue
            value = score_team([records[k] for k in team + [i]], n_opponents)["score"]
            if value > best_score:
                best_i, best_score = i, value
        if best_i is None:
            break
        team.append(best_i)
    return team


def local_search(team, records, n_opponents, max_iter=12, locked=()):
    team = fill_team(list(team), records, n_opponents)
    for _ in range(max_iter):
        base = score_team([records[i] for i in team], n_opponents)["score"]
        best_score, best_team = base, None
        for pos in range(len(team)):
            if pos in locked:
                continue
            for j in range(len(records)):
                if j in team:
                    continue
                trial = list(team)
                trial[pos] = j
                if sum(records[k]["cost"] for k in trial) > BUDGET:
                    continue
                value = score_team([records[k] for k in trial], n_opponents)["score"]
                if value > best_score + 1e-9:
                    best_score, best_team = value, trial
        if best_team is None:
            break
        team = best_team
    return team


def greedy(records, n_opponents, lead=None, rng=None):
    allowed = [i for i in range(len(records)) if lead is None or i != lead]
    min_cost = min(r["cost"] for r in records)
    team = [lead] if lead is not None else []
    while len(team) < TEAM_SIZE:
        budget = BUDGET - sum(records[i]["cost"] for i in team)
        reserve = (TEAM_SIZE - len(team) - 1) * min_cost
        best_i, best_score = None, -1e9
        for i in allowed:
            if i in team or records[i]["cost"] > budget - reserve:
                continue
            value = score_team([records[k] for k in team + [i]], n_opponents)["score"]
            if value > best_score:
                best_i, best_score = i, value
        if best_i is None:
            break
        team.append(best_i)
    return local_search(team, records, n_opponents, locked=(0,) if lead is not None else ())


def search_teams(records, n_opponents):
    rng = np.random.default_rng(7)
    found = {}

    def add(team):
        key = tuple(sorted(team))
        if len(team) == TEAM_SIZE and key not in found:
            found[key] = team

    add(greedy(records, n_opponents))
    for _ in range(6):
        start = rng.choice(len(records), size=4, replace=False)
        if sum(records[i]["cost"] for i in start) > BUDGET:
            continue
        add(local_search(list(start), records, n_opponents))

    lead_id = next(i for i, r in enumerate(records) if r["identifier"] == "slaking")
    slaking = {}
    lead_team = greedy(records, n_opponents, lead=lead_id)
    if len(lead_team) == TEAM_SIZE:
        slaking[tuple(sorted(lead_team))] = lead_team
    for _ in range(4):
        start = [lead_id] + list(rng.choice([i for i in range(len(records)) if i != lead_id], size=3, replace=False))
        if sum(records[i]["cost"] for i in start) > BUDGET:
            continue
        team = local_search(start, records, n_opponents, locked=(0,))
        if len(team) == TEAM_SIZE:
            slaking[tuple(sorted(team))] = team

    return list(found.values()), list(slaking.values())


def team_frame(team, records, n_opponents, roster_names, roster_mask, label):
    members = [records[i] for i in team]
    metrics = score_team(members, n_opponents)
    row = {
        "label": label,
        "members": ", ".join(m["identifier"] for m in members),
        "cost": metrics["cost"],
        "se_types": metrics["se_types"],
        "neutral_types": metrics["neutral_types"],
        "opp_se_count": metrics["opp_se_count"],
        "opp_se_frac": metrics["opp_se_frac"],
        "avg_weak_types": metrics["avg_weak_types"],
        "score": metrics["score"],
    }
    for name in roster_names:
        bit = roster_mask[name]
        covered = sum(1 for m in members if m["opp_se_mask"] & bit)
        row[f"se_vs_{name}"] = covered
    return row


def coverage_from_moves(ident, move_ids, move_df, vec_by_type, opp_se_mask, types, factors):
    se = neu = four = opp = 0
    eff = np.zeros(len(types), dtype=float)
    used = 0
    rows = move_df.set_index("identifier")
    for m in move_ids:
        if m not in rows.index:
            continue
        r = rows.loc[m]
        se |= r.se_mask
        neu |= r.neutral_mask
        four |= r.four_mask
        opp |= opp_se_mask.get(r.type, 0)
        eff = np.maximum(eff, vec_by_type[r.type])
        used += 1
    return se, neu, four, opp, eff, used


def load_baselines(records, move_df, vec_by_type, types, factors, opp_se_mask, n_opponents, roster_names, roster_mask):
    paths = [
        ("team.json", ROOT / "team.json"),
        ("team5.json", ROOT / "versions/teams/team5.json"),
        ("team6.json", ROOT / "team6.json"),
        ("team2.json", ROOT / "versions/teams/team2.json"),
    ]
    by_ident = {r["identifier"]: r for r in records}
    rows = []
    for label, path in paths:
        payload = json.loads(path.read_text(encoding="utf-8"))
        members = []
        drop_count = 0
        for p in payload["pokemon"]:
            ident = str(p["species"]).lower()
            base = dict(by_ident[ident])
            se, neu, four, opp, eff, used = coverage_from_moves(
                ident, [str(m).lower() for m in p["moves"]], move_df, vec_by_type, opp_se_mask,
                types, factors,
            )
            drop_count += 4 - used
            base.update({"se_mask": se, "neutral_mask": neu, "opp_se_mask": opp, "def_per_type": base["def_per_type"]})
            members.append(base)
        metrics = score_team(members, n_opponents)
        row = {
            "label": label,
            "file": str(path.relative_to(ROOT)),
            "members": ", ".join(str(p["species"]) for p in payload["pokemon"]),
            "cost": metrics["cost"],
            "se_types": metrics["se_types"],
            "neutral_types": metrics["neutral_types"],
            "opp_se_count": metrics["opp_se_count"],
            "opp_se_frac": metrics["opp_se_frac"],
            "avg_weak_types": metrics["avg_weak_types"],
            "score": metrics["score"],
            "unsupported_or_weak_moves_skipped": drop_count,
        }
        for name in roster_names:
            bit = roster_mask[name]
            row[f"se_vs_{name}"] = sum(1 for m in members if m["opp_se_mask"] & bit)
        rows.append(row)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Charts and report
# ---------------------------------------------------------------------------

def plot_scatter(species_df):
    fig, ax = plt.subplots(figsize=(10, 6))
    sc = ax.scatter(
        species_df["cost"], species_df["bst"], c=species_df["se_types"], s=species_df["speed"] * 2.5,
        cmap="viridis", alpha=0.75, edgecolors="black", linewidths=0.25,
    )
    for r in species_df.nlargest(12, "se_per_point").itertuples():
        ax.annotate(r.name, (r.cost, r.bst), fontsize=7, xytext=(3, 3), textcoords="offset points")
    ax.set(xlabel="Species cost (points)", ylabel="Base stat total", title="Cost vs stats: color = offensive type coverage (SE types)")
    fig.colorbar(sc, ax=ax, label="SE types covered")
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(CHARTS / "cost_vs_coverage.png", dpi=150)
    plt.close(fig)


def plot_value_bars(species_df):
    top = species_df.nlargest(20, "se_per_point").sort_values("se_per_point")
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.barh(top["name"], top["se_per_point"], color=plt.cm.plasma(top["cost"] / 14))
    for r in top.itertuples():
        ax.text(r.se_per_point + 0.01, r.name, f"{r.cost}p / {r.se_types} SE", va="center", fontsize=8)
    ax.set(xlabel="Super-effective types per point", title="Best coverage value by species")
    ax.set_xlim(0, top["se_per_point"].max() * 1.25)
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(CHARTS / "top_value_species.png", dpi=150)
    plt.close(fig)


def plot_coverage_heatmap(records, types):
    ranked = sorted(records, key=lambda r: (-r["se_types"], -r["bst_per_point"]))[:25]
    data = np.array([r["eff_per_type"] for r in ranked])
    fig, ax = plt.subplots(figsize=(13, 9))
    im = ax.imshow(data, cmap="RdYlGn_r", vmin=0, vmax=4, aspect="auto")
    ax.set_xticks(range(len(types)), types, rotation=45, ha="right", fontsize=8)
    ax.set_yticks(range(len(ranked)), [f"{r['name']} ({r['cost']}p)" for r in ranked], fontsize=8)
    ax.set_title("Best 4-move coverage: 17 defending types × top species")
    fig.colorbar(im, ax=ax, label="Best effectiveness factor")
    fig.tight_layout()
    fig.savefig(CHARTS / "type_coverage_heatmap.png", dpi=150)
    plt.close(fig)


def plot_defensive_heatmap(records, types):
    ranked = sorted(records, key=lambda r: (r["weak_types"], -r["resist_types"]))[:22]
    data = np.array([r["def_per_type"] for r in ranked])
    fig, ax = plt.subplots(figsize=(13, 9))
    im = ax.imshow(data, cmap="RdYlGn_r", vmin=0, vmax=4, aspect="auto")
    ax.set_xticks(range(len(types)), types, rotation=45, ha="right", fontsize=8)
    ax.set_yticks(range(len(ranked)), [f"{r['name']} ({r['cost']}p)" for r in ranked], fontsize=8)
    ax.set_title("Defensive profile: effectiveness taken from each attacking type")
    fig.colorbar(im, ax=ax, label="Damage multiplier taken")
    fig.tight_layout()
    fig.savefig(CHARTS / "defensive_profile_heatmap.png", dpi=150)
    plt.close(fig)


def plot_competitive_value(viable_df):
    top = viable_df.nlargest(15, "se_per_point").sort_values("se_per_point")
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top["name"], top["se_per_point"], color=plt.cm.viridis(top["bst"] / 700))
    for r in top.itertuples():
        ax.text(r.se_per_point + 0.01, r.name, f"{r.cost}p / {r.bst} BST", va="center", fontsize=8)
    ax.set(xlabel="SE types per point", title="Best coverage value among fully evolved species (BST ≥ 400)")
    ax.set_xlim(0, top["se_per_point"].max() * 1.3)
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(CHARTS / "competitive_value.png", dpi=150)
    plt.close(fig)


def plot_cost_tiers(tier_df):
    fig, ax1 = plt.subplots(figsize=(10, 5))
    ax1.bar(tier_df["cost"], tier_df["n_species"], color="steelblue", alpha=0.8, label="Species")
    ax1.set(xlabel="Cost (points)", ylabel="Legal species", title="Legal pool by cost tier")
    ax2 = ax1.twinx()
    ax2.plot(tier_df["cost"], tier_df["mean_se_types"], color="darkorange", marker="o", label="Mean SE types")
    ax2.set(ylabel="Mean SE types covered", ylim=(0, 17))
    ax1.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(CHARTS / "cost_tiers.png", dpi=150)
    plt.close(fig)


def plot_frontier(species_df):
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.scatter(species_df["cost"], species_df["se_types"], alpha=0.35, s=18, color="teal")
    frontier = species_df.groupby("cost")["se_types"].max().reset_index()
    frontier = frontier[frontier["se_types"] >= frontier["se_types"].cummax()]
    ax.plot(frontier["cost"], frontier["se_types"], color="crimson", marker="o", label="Best SE coverage at cost")
    for r in frontier.itertuples():
        best = species_df[(species_df["cost"] == r.cost) & (species_df["se_types"] == r.se_types)].nlargest(1, "bst")
        if len(best):
            ax.annotate(best.iloc[0]["name"], (r.cost, r.se_types), fontsize=7, xytext=(3, 3), textcoords="offset points")
    ax.set(xlabel="Cost (points)", ylabel="SE types covered", title="Coverage frontier by species cost")
    ax.legend()
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(CHARTS / "coverage_frontier.png", dpi=150)
    plt.close(fig)


def plot_team_comparison(team_df):
    plot_df = team_df.head(8).copy()
    metrics = {
        "Type coverage %": plot_df["se_types"] / 17 * 100,
        "Cynthia roster SE %": plot_df["opp_se_frac"] * 100,
        "Defensive safety %": 100 - plot_df["avg_weak_types"] / 17 * 100,
        "Budget used %": plot_df["cost"] / BUDGET * 100,
    }
    x = np.arange(len(plot_df))
    width = 0.2
    fig, ax = plt.subplots(figsize=(13, 6))
    for i, (label, values) in enumerate(metrics.items()):
        ax.bar(x + (i - 1.5) * width, values, width, label=label)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{r.label}\n({r.cost}p)" for r in plot_df.itertuples()], rotation=25, ha="right", fontsize=8)
    ax.set(ylabel="Percent", ylim=(0, 105), title="Team comparison (baselines and top coverage candidates)")
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(CHARTS / "team_comparison.png", dpi=150)
    plt.close(fig)


def write_readme(species_df, top_df, tier_df, teams_df, baseline_df, lead_df, rosters, records, viable_df, comp_df):
    best = top_df.iloc[0]
    budget_pick = teams_df.sort_values(["cost", "score"], ascending=[True, False]).iloc[0]
    top_team = teams_df.iloc[0]
    basic = species_df.nlargest(5, "bst_per_point")
    viable_best = viable_df.iloc[0]
    comp_team = comp_df.iloc[0]
    lines = [
        "# Coverage and cost findings",
        "",
        "Generated by `findings/build_report.py` using the data venv at",
        "`~/Projects/data_playground/.venv`. Rerun with:",
        "",
        "```bash",
        "~/Projects/data_playground/.venv/bin/python findings/build_report.py",
        "```",
        "",
        "## What this is",
        "",
        "A type-coverage and cost-value study of the legal base-form species in",
        "`CynthiaXCustodia/cynthia_data/`. It is **not** a battle simulation and makes",
        "no win-rate claims. No team here is promoted for submission.",
        "",
        "Only the six public variant JSONs and the what-if rosters already defined in",
        "`tools/official_bench.py` were read. `CynthiaXCustodia/variants_private/` was",
        "never touched, per the repository hard rule.",
        "",
        "## Method",
        "",
        f"- Eligible species: default form, non-legendary, non-mythical, at least four",
        "  supported moves; "
        f"{len(records)} species after that filter.",
        "- Moves: Gen-4-learnable, supported by `config/unsupported_moves.json`, damaging,",
        f"  power ≥ {MIN_POWER} and accuracy ≥ {MIN_ACCURACY} (null accuracy treated as 100).",
        f"  Species with fewer than four such moves fall back to power ≥ {FALLBACK_MIN_POWER}.",
        "- For each species the best legal four-move set was chosen by maximizing, in order,",
        "  super-effective (SE) types covered, neutral-or-better types, 4× types, STAB moves,",
        "  then power × accuracy.",
        "- Defensive profile multiplies the Gen-4 chart across both types; weaknesses are",
        "  multipliers ≥2, resistances ≤0.5, immunities 0.",
        f"- Opponent coverage uses {len(rosters)} rosters from public variants and the",
        "  canonical / Glaceon / Salamence what-if builds in `tools/official_bench.py`.",
        "- Team search is deterministic greedy selection plus local swap search (seven",
        "  starts, seed 7), constrained to six species and 40 points. Score =",
        "  `3·SE_frac + neutral_frac + 1.5·opponent_SE_frac - 0.5·(avg_weak_types/17)",
        "  - 0.2·(cost/40)`. It is a heuristic for this report only.",
        "",
        "## Headline results",
        "",
        f"- Best coverage per point: **{best['name']}** ({best['cost']} "
        f"{'pt' if best['cost'] == 1 else 'pts'}) with",
        f"  {best['se_types']} SE types, {best['se_per_point']} SE types/point.",
        f"- Best raw stats per point: **{basic.iloc[0]['name']}** at",
        f"  {basic.iloc[0]['bst_per_point']} BST/point.",
        f"- Top team by coverage score: **{top_team['members']}** ({top_team['cost']} pts,",
        f"  {top_team['se_types']} SE types, {top_team['opp_se_frac']:.0%} of the Cynthia roster pool).",
        f"- Cheapest full 17-type coverage found: **{budget_pick['members']}**",
        f"  ({budget_pick['cost']} pts). This illustrates that raw coverage alone favors",
        "  very cheap, frail species — the viable subset below is the practical view.",
        f"- Best fully evolved (BST ≥ 400) coverage value: **{viable_best['name']}** at",
        f"  {viable_best['se_per_point']} SE types/point ({viable_best['cost']} pts).",
        f"- Top team within that viable pool: **{comp_team['members']}**",
        f"  ({comp_team['cost']} pts, {comp_team['se_types']} SE types).",
        f"- Baseline `team.json`: {baseline_df.loc[baseline_df['label'] == 'team.json', 'se_types'].iloc[0]}",
        "  SE types (see `tables/teams_baselines.csv` for all baselines).",
        "",
        "## Files",
        "",
        "| Path | Contents |",
        "|---|---|",
        "| `tables/species_value.csv` | Cost efficiency for every legal species |",
        "| `tables/species_coverage.csv` | Best four moves, offensive and defensive coverage |",
        "| `tables/cost_tiers.csv` | Coverage and value summarized by point cost |",
        "| `tables/top_value.csv` | Top species by coverage per point |",
        "| `tables/species_viable.csv` | Fully evolved species with BST ≥ 400 |",
        "| `tables/top_value_viable.csv` | Viable species by coverage per point |",
        "| `tables/teams_top.csv` | Best teams by heuristic coverage score |",
        "| `tables/teams_competitive.csv` | Best teams from the viable pool |",
        "| `tables/teams_slaking_lead.csv` | Same search with Slaking fixed as lead |",
        "| `tables/teams_baselines.csv` | Current and archived teams scored the same way |",
        "| `tables/variant_rosters.csv` | Opponent rosters used for coverage |",
        "| `charts/cost_vs_coverage.png` | Cost vs BST, colored by SE coverage |",
        "| `charts/top_value_species.png` | Top coverage value |",
        "| `charts/competitive_value.png` | Coverage value among viable species |",
        "| `charts/type_coverage_heatmap.png` | Species × defending types |",
        "| `charts/defensive_profile_heatmap.png` | Species × attacking types |",
        "| `charts/cost_tiers.png` | Pool size and coverage by cost |",
        "| `charts/coverage_frontier.png` | Best coverage at each cost |",
        "| `charts/team_comparison.png` | Baselines vs coverage candidates |",
        "",
        "## Caveats",
        "",
        "Coverage counts ignore damage output, speed, switching, policy behavior, and the",
        "battle engine's move support interactions beyond the supported-move list. Low-power",
        "moves (under 50 BP, e.g. Ice Shard) are skipped when scoring baseline teams, so",
        "their priority coverage is understated. High type coverage has historically not",
        "translated to high win rates in this project; validate any team with",
        "`tools/official_bench.py` before considering it.",
        "",
    ]
    (OUT / "README.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    TABLES.mkdir(parents=True, exist_ok=True)
    CHARTS.mkdir(parents=True, exist_ok=True)

    poke, costs, moves, learn, chart, unsupported = load_inputs()
    types, type_index, matrix, factors = build_type_chart(chart)
    move_df, vec_by_type = build_move_table(moves, unsupported, factors, types)
    learn_map = learn.groupby("pokemon")["move"].apply(set).to_dict()
    supported_ids = set(moves.loc[moves["learnable_in_gen4"] == 1, "identifier"]) - unsupported
    pool = build_legal_pool(poke, costs, learn_map, supported_ids)
    (
        rosters, roster_names, roster_mask, opp_species, opp_se_mask, opp_hit_mask
    ) = build_opponent_rosters(poke, factors, types)

    records = build_species_records(pool, learn_map, move_df, vec_by_type, types, factors, opp_se_mask)
    species_df = pd.DataFrame(
        [{k: v for k, v in r.items() if not k.startswith("_") and k not in ("eff_per_type", "def_per_type", "se_mask", "neutral_mask", "opp_se_mask")} for r in records]
    )

    # Opponent coverage per roster for each species.
    for name in roster_names:
        bit = roster_mask[name]
        species_df[f"se_vs_{name}"] = [int(bool(r["opp_se_mask"] & bit)) for r in records]

    tier_df = (
        species_df.groupby("cost")
        .agg(
            n_species=("identifier", "size"),
            mean_bst=("bst", "mean"),
            mean_se_types=("se_types", "mean"),
            mean_se_per_point=("se_per_point", "mean"),
            best_se_per_point=("se_per_point", "max"),
        )
        .round(2)
        .reset_index()
    )
    top_df = species_df.nlargest(50, "se_per_point").reset_index(drop=True)
    top_bst_df = species_df.nlargest(50, "bst_per_point").reset_index(drop=True)

    # Practical subset: fully evolved, BST >= 400. Raw coverage-per-point otherwise
    # rewards one-point babies that would never survive a battle.
    viable_records = [r for r in records if r["fully_evolved"] == 1 and r["bst"] >= 400]
    viable_df = species_df[species_df["identifier"].isin([r["identifier"] for r in viable_records])].copy()
    top_viable_df = viable_df.nlargest(50, "se_per_point").reset_index(drop=True)

    candidates, lead_candidates = search_teams(records, len(opp_species))
    comp_candidates, _ = search_teams(viable_records, len(opp_species))
    comp_rows = [
        team_frame(t, viable_records, len(opp_species), roster_names, roster_mask, f"viable_{i+1}")
        for i, t in enumerate(comp_candidates)
    ]
    comp_rows.sort(key=lambda r: -r["score"])
    comp_df = pd.DataFrame(comp_rows).head(TOP_N).reset_index(drop=True)
    team_rows = [team_frame(t, records, len(opp_species), roster_names, roster_mask, f"candidate_{i+1}") for i, t in enumerate(candidates)]
    team_rows.sort(key=lambda r: -r["score"])
    teams_df = pd.DataFrame(team_rows).head(TOP_N).reset_index(drop=True)
    lead_rows = [team_frame(t, records, len(opp_species), roster_names, roster_mask, f"slaking_lead_{i+1}") for i, t in enumerate(lead_candidates)]
    lead_rows.sort(key=lambda r: -r["score"])
    lead_df = pd.DataFrame(lead_rows).head(12).reset_index(drop=True)

    baseline_df = load_baselines(
        records, move_df, vec_by_type, types, factors, opp_se_mask,
        len(opp_species), roster_names, roster_mask,
    )

    # Legality assertions on every reported team, using the official validator.
    sys.path.insert(0, str(SIM))
    from engine.data import load_all as engine_load_all
    from engine.validator import validate_team as engine_validate

    game = engine_load_all(DATA)
    supported_all = game.supported_moves()

    def filler_moves(ident, chosen):
        options = sorted(game.learnsets.get(ident, set()) & supported_all - set(chosen))
        return options[: max(0, 4 - len(chosen))]

    for df, source in ((teams_df, records), (comp_df, viable_records), (lead_df, records)):
        by_ident = {r["identifier"]: r for r in source}
        for row in df.itertuples():
            ids = [s.strip() for s in row.members.split(",")]
            payload = {
                "pokemon": [
                    {
                        "species": ident,
                        "moves": [m.strip() for m in by_ident[ident]["best_moves"].split(",")]
                        + filler_moves(ident, [m.strip() for m in by_ident[ident]["best_moves"].split(",")]),
                    }
                    for ident in ids
                ]
            }
            legal, errors = engine_validate(payload, data=game)
            assert legal, (row.label, errors)

    for label, path in (
        ("team.json", ROOT / "team.json"),
        ("team5.json", ROOT / "versions/teams/team5.json"),
        ("team6.json", ROOT / "team6.json"),
        ("team2.json", ROOT / "versions/teams/team2.json"),
    ):
        legal, errors = engine_validate(json.loads(path.read_text(encoding="utf-8")), data=game)
        assert legal, (label, errors)

    assert comp_df["cost"].le(BUDGET).all()
    assert all(row.members.startswith("slaking, ") for row in lead_df.itertuples())
    for df in (teams_df, lead_df, baseline_df, comp_df):
        for row in df.itertuples():
            ids = [s.strip() for s in row.members.split(",")]
            assert len(ids) == TEAM_SIZE, (row.label, "team size", ids)
            assert len(set(ids)) == TEAM_SIZE, (row.label, "duplicate species", ids)
            assert row.cost <= BUDGET, (row.label, "over budget", row.cost)
            assert set(ids) <= set(species_df["identifier"]), (row.label, "unknown species", ids)

    poke_types = {
        str(r.identifier).strip().lower(): tuple(
            t for t in (str(r.type1).strip().lower(), str(r.type2).strip().lower()) if t and t != "nan"
        )
        for r in poke.itertuples()
    }
    roster_df = pd.DataFrame(
        [
            {
                "roster": name,
                "n_species": len(team),
                "species": ", ".join(team),
                "distinct_types": len({t for s in team for t in poke_types[s]}),
            }
            for name, team in rosters.items()
        ]
    )

    species_df.to_csv(TABLES / "species_value.csv", index=False)
    species_df.drop(columns=[c for c in species_df.columns if c.startswith("se_vs_")]).to_csv(
        TABLES / "species_coverage.csv", index=False
    )
    tier_df.to_csv(TABLES / "cost_tiers.csv", index=False)
    top_df.to_csv(TABLES / "top_value.csv", index=False)
    top_bst_df.to_csv(TABLES / "top_stats_value.csv", index=False)
    viable_df.to_csv(TABLES / "species_viable.csv", index=False)
    top_viable_df.to_csv(TABLES / "top_value_viable.csv", index=False)
    teams_df.to_csv(TABLES / "teams_top.csv", index=False)
    comp_df.to_csv(TABLES / "teams_competitive.csv", index=False)
    lead_df.to_csv(TABLES / "teams_slaking_lead.csv", index=False)
    baseline_df.to_csv(TABLES / "teams_baselines.csv", index=False)
    roster_df.to_csv(TABLES / "variant_rosters.csv", index=False)

    plot_scatter(species_df)
    plot_value_bars(species_df)
    plot_coverage_heatmap(records, types)
    plot_defensive_heatmap(records, types)
    plot_cost_tiers(tier_df)
    plot_frontier(species_df)
    plot_competitive_value(viable_df)
    comparison = pd.concat([baseline_df, teams_df.head(2), comp_df.head(2)], ignore_index=True)
    plot_team_comparison(comparison)

    write_readme(
        species_df, top_df, tier_df, teams_df, baseline_df, lead_df, rosters, records,
        top_viable_df, comp_df,
    )

    print(f"Legal species: {len(records)} (viable subset: {len(viable_records)})")
    print(f"Top value: {top_df.iloc[0]['name']} ({top_df.iloc[0]['se_per_point']} SE types/point)")
    print(f"Top viable value: {top_viable_df.iloc[0]['name']} ({top_viable_df.iloc[0]['se_per_point']} SE types/point)")
    print(f"Top team: {teams_df.iloc[0]['members']} ({teams_df.iloc[0]['cost']} pts, score {teams_df.iloc[0]['score']})")
    print(f"Top viable team: {comp_df.iloc[0]['members']} ({comp_df.iloc[0]['cost']} pts, score {comp_df.iloc[0]['score']})")
    print(f"Wrote tables, charts and README to {OUT}")


if __name__ == "__main__":
    main()
