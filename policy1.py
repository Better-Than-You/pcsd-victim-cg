"""
Cynthia's Gauntlet - Gen 4 Tactical Battle Policy (policy.py)
- Strict Gen 4 17x17 type chart (no Fairy; Steel resists Ghost/Dark)
- Exact Gen 4 Lv50 damage & speed-tier calculations (no abilities/items)
- Guaranteed KO & priority move selection
- Smart forced and proactive switching with anti-loop protection
"""

from typing import Any, Dict, List, Optional, Tuple

# Full Gen 4 17x17 Type Chart (attacking_type -> {defending_type: multiplier})
# Only non-1.0 multipliers are stored for fast O(1) lookup.
TYPE_CHART: Dict[str, Dict[str, float]] = {
    "normal":   {"rock": 0.5, "ghost": 0.0, "steel": 0.5},
    "fire":     {"fire": 0.5, "water": 0.5, "grass": 2.0, "ice": 2.0, "bug": 2.0, "rock": 0.5, "dragon": 0.5, "steel": 2.0},
    "water":    {"fire": 2.0, "water": 0.5, "grass": 0.5, "ground": 2.0, "rock": 2.0, "dragon": 0.5},
    "electric": {"water": 2.0, "electric": 0.5, "grass": 0.5, "ground": 0.0, "flying": 2.0, "dragon": 0.5},
    "grass":    {"fire": 0.5, "water": 2.0, "grass": 0.5, "poison": 0.5, "ground": 2.0, "flying": 0.5, "bug": 0.5, "rock": 2.0, "dragon": 0.5, "steel": 0.5},
    "ice":      {"fire": 0.5, "water": 0.5, "grass": 2.0, "ice": 0.5, "ground": 2.0, "flying": 2.0, "dragon": 2.0, "steel": 0.5},
    "fighting": {"normal": 2.0, "ice": 2.0, "poison": 0.5, "flying": 0.5, "psychic": 0.5, "bug": 0.5, "rock": 2.0, "ghost": 0.0, "dark": 2.0, "steel": 2.0},
    "poison":   {"grass": 2.0, "poison": 0.5, "ground": 0.5, "rock": 0.5, "ghost": 0.5, "steel": 0.0},
    "ground":   {"fire": 2.0, "electric": 2.0, "grass": 0.5, "poison": 2.0, "flying": 0.0, "bug": 0.5, "rock": 2.0, "steel": 2.0},
    "flying":   {"electric": 0.5, "grass": 2.0, "fighting": 2.0, "bug": 2.0, "rock": 0.5, "steel": 0.5},
    "psychic":  {"fighting": 2.0, "poison": 2.0, "psychic": 0.5, "dark": 0.0, "steel": 0.5},
    "bug":      {"fire": 0.5, "grass": 2.0, "fighting": 0.5, "poison": 0.5, "flying": 0.5, "psychic": 2.0, "ghost": 0.5, "dark": 2.0, "steel": 0.5},
    "rock":     {"fire": 2.0, "ice": 2.0, "fighting": 0.5, "ground": 0.5, "flying": 2.0, "bug": 2.0, "steel": 0.5},
    "ghost":    {"normal": 0.0, "psychic": 2.0, "ghost": 2.0, "dark": 0.5, "steel": 0.5},
    "dragon":   {"dragon": 2.0, "steel": 0.5},
    "dark":     {"fighting": 0.5, "psychic": 2.0, "ghost": 2.0, "dark": 0.5, "steel": 0.5},
    "steel":    {"fire": 0.5, "water": 0.5, "electric": 0.5, "ice": 2.0, "rock": 2.0, "steel": 0.5},
}

RECOIL_MOVES = {
    "brave-bird", "double-edge", "flare-blitz", "head-smash",
    "take-down", "submission", "volt-tackle", "wood-hammer",
}

SETUP_MOVES = {
    "dragon-dance", "swords-dance", "calm-mind", "nasty-plot",
    "bulk-up", "agility", "rock-polish", "tail-glow",
}

RECOVERY_MOVES = {
    "recover", "soft-boiled", "roost", "milk-drink", "slack-off", "moonlight", "synthesis",
}

# Track consecutive switches to prevent infinite switch loops (200-turn limit)
_CONSECUTIVE_SWITCHES = 0


def _type_eff(move_type: str, defender_types: List[str]) -> float:
    m_type = (move_type or "").lower()
    chart = TYPE_CHART.get(m_type, {})
    mult = 1.0
    for d_type in defender_types or []:
        mult *= chart.get((d_type or "").lower(), 1.0)
    return mult


def _stage_mult(stage: int) -> float:
    stage = max(-6, min(6, int(stage or 0)))
    return (2.0 + stage) / 2.0 if stage >= 0 else 2.0 / (2.0 - stage)


def _get_stat(mon: Dict[str, Any], key: str, default: float = 100.0) -> float:
    if not mon:
        return default
    stats = mon.get("stats") or mon.get("base_stats") or {}
    val = stats.get(key)
    if val is None:
        val = mon.get(key)
    return float(val) if val is not None else default


def _get_hp(mon: Dict[str, Any]) -> Tuple[float, float]:
    if not mon:
        return 100.0, 100.0
    cur = mon.get("current_hp", mon.get("hp", 100.0))
    mx = mon.get("max_hp", mon.get("hp", 100.0))
    return float(cur or 0.0), max(1.0, float(mx or 100.0))


def _effective_speed(mon: Dict[str, Any]) -> float:
    spe = _get_stat(mon, "speed", _get_stat(mon, "spe", 100.0))
    stages = mon.get("stat_stages") or mon.get("stages") or {}
    spe *= _stage_mult(stages.get("speed", stages.get("spe", 0)))
    status = (mon.get("status") or "").lower()
    # Gen 4 paralysis reduces speed to 25%
    if status in ("par", "paralysis", "paralyzed"):
        spe *= 0.25
    return spe


def _estimate_damage(
    attacker: Dict[str, Any],
    defender: Dict[str, Any],
    move: Dict[str, Any],
) -> Tuple[float, float, float]:
    """Returns (min_dmg, max_dmg, expected_dmg) under Gen 4 Lv50 mechanics."""
    power = float(move.get("power") or 0)
    category = (move.get("category") or "").lower()
    if power <= 0 or category == "status":
        return 0.0, 0.0, 0.0

    m_type = (move.get("type") or "normal").lower()
    eff = _type_eff(m_type, defender.get("types") or [])
    if eff == 0.0:
        return 0.0, 0.0, 0.0

    # Determine physical vs special
    is_special = category == "special"
    atk_key = "sp_atk" if is_special else "attack"
    def_key = "sp_def" if is_special else "defense"

    atk_stat = _get_stat(attacker, atk_key, 100.0)
    def_stat = _get_stat(defender, def_key, 100.0)

    a_stages = attacker.get("stat_stages") or attacker.get("stages") or {}
    d_stages = defender.get("stat_stages") or defender.get("stages") or {}
    atk_stat *= _stage_mult(a_stages.get(atk_key, 0))
    def_stat *= _stage_mult(d_stages.get(def_key, 0))

    # Gen 4 Burn halves physical attack
    status = (attacker.get("status") or "").lower()
    if not is_special and status in ("brn", "burn", "burned"):
        atk_stat *= 0.5

    # Gen 4 Level 50 damage formula: ((2*50/5 + 2) * Power * A / D) / 50 + 2
    base_dmg = ((22.0 * power * (atk_stat / max(1.0, def_stat))) / 50.0) + 2.0

    # STAB
    atk_types = [(t or "").lower() for t in (attacker.get("types") or [])]
    stab = 1.5 if m_type in atk_types else 1.0

    max_dmg = base_dmg * stab * eff
    min_dmg = max_dmg * 0.85

    acc = move.get("accuracy")
    acc_prob = 1.0 if acc is None else min(1.0, max(0.0, float(acc) / 100.0))
    expected_dmg = ((min_dmg + max_dmg) * 0.5) * acc_prob
    return min_dmg, max_dmg, expected_dmg


def _estimate_incoming_threat(attacker: Dict[str, Any], defender: Dict[str, Any]) -> float:
    """Estimate worst-case % HP damage opponent can deal to defender."""
    opp_moves = attacker.get("moves") or []
    _, def_max_hp = _get_hp(defender)

    if opp_moves:
        best_pct = 0.0
        for mv in opp_moves:
            _, max_d, _ = _estimate_damage(attacker, defender, mv)
            best_pct = max(best_pct, max_d / def_max_hp)
        return best_pct

    # Fallback if opponent moves are hidden: assume 95 BP STAB attacks
    opp_types = attacker.get("types") or ["normal"]
    best_pct = 0.0
    for t in opp_types:
        for cat in ("physical", "special"):
            fake_mv = {"type": t, "power": 95, "category": cat, "accuracy": 100}
            _, max_d, _ = _estimate_damage(attacker, defender, fake_mv)
            best_pct = max(best_pct, max_d / def_max_hp)
    return best_pct


def _score_switch_target(candidate: Dict[str, Any], opp: Dict[str, Any]) -> float:
    """Score how good a bench Pokemon is against the current opponent."""
    cur_hp, max_hp = _get_hp(candidate)
    if cur_hp <= 0:
        return -1e9

    hp_frac = cur_hp / max_hp
    opp_hp, _ = _get_hp(opp)

    # 1. Best offensive output against opponent
    best_off_pct = 0.0
    for mv in candidate.get("moves") or []:
        if mv.get("pp", 1) <= 0:
            continue
        _, _, exp_d = _estimate_damage(candidate, opp, mv)
        best_off_pct = max(best_off_pct, exp_d / max(1.0, opp_hp))

    # 2. Worst-case incoming damage from opponent
    incoming_pct = _estimate_incoming_threat(opp, candidate)

    # 3. Speed advantage
    outspeeds = _effective_speed(candidate) > _effective_speed(opp)
    speed_bonus = 0.25 if outspeeds else 0.0

    # Heavy penalty if candidate gets OHKO'd on switch-in without outspeeding & OHKOing back
    ohko_penalty = -1.2 if incoming_pct >= hp_frac else 0.0

    # Penalize dead-weight low-HP fillers unless no one else is left
    stat_bulk = (max_hp / 160.0) * 0.15

    return (best_off_pct * 1.4) - (incoming_pct * 1.1) + speed_bonus + ohko_penalty + (hp_frac * 0.3) + stat_bulk


def choose_move(state: Dict[str, Any]) -> Dict[str, Any]:
    global _CONSECUTIVE_SWITCHES
    try:
        legal_actions: List[Dict[str, Any]] = state.get("legal_actions") or []
        if not legal_actions:
            return {"action": "struggle"}

        move_actions = [a for a in legal_actions if a.get("action") == "move"]
        switch_actions = [a for a in legal_actions if a.get("action") == "switch"]

        active = state.get("active_pokemon") or {}
        opp = state.get("opponent_active") or {}
        team = state.get("team") or state.get("my_team") or state.get("party") or []

        # --- 1. FORCED SWITCH (no legal moves available) ---
        if not move_actions:
            _CONSECUTIVE_SWITCHES = 0
            if switch_actions:
                best_sw = switch_actions[0]
                best_score = -1e9
                for sw in switch_actions:
                    idx = sw.get("index", 0)
                    cand = team[idx] if 0 <= idx < len(team) else None
                    score = _score_switch_target(cand, opp) if cand else -100.0
                    if score > best_score:
                        best_score = score
                        best_sw = sw
                return best_sw
            return legal_actions[0]

        # --- 2. EVALUATE ALL LEGAL MOVES ---
        my_hp, my_max_hp = _get_hp(active)
        opp_hp, opp_max_hp = _get_hp(opp)
        my_moves = active.get("moves") or []
        we_outspeed = _effective_speed(active) > _effective_speed(opp)
        incoming_pct = _estimate_incoming_threat(opp, active)

        best_move_action = move_actions[0]
        best_move_score = -1e9
        best_move_exp_pct = 0.0

        for act in move_actions:
            idx = act.get("index", 0)
            if idx < 0 or idx >= len(my_moves):
                continue
            mv = my_moves[idx]
            name = (mv.get("name") or mv.get("identifier") or "").lower().replace(" ", "-")
            priority = int(mv.get("priority") or 0)
            acc = mv.get("accuracy")
            acc_prob = 1.0 if acc is None else min(1.0, max(0.0, float(acc) / 100.0))

            min_d, max_d, exp_d = _estimate_damage(active, opp, mv)
            exp_pct = exp_d / max(1.0, opp_hp)
            best_move_exp_pct = max(best_move_exp_pct, exp_pct)

            score = exp_pct * 100.0

            # Guaranteed KO bonus: strongly favor 100% accurate KOs over risky 70% moves
            if min_d >= opp_hp:
                score += 200.0 * acc_prob
                if priority > 0:
                    score += 30.0
                if name in RECOIL_MOVES:
                    score -= 15.0  # Prefer non-recoil KO if available
            elif max_d >= opp_hp:
                # Possible KO roll
                score += 60.0 * acc_prob
                if priority > 0 and not we_outspeed:
                    score += 25.0

            # Setup move valuation (e.g., Dragon Dance / Swords Dance / Calm Mind)
            if name in SETUP_MOVES:
                # Only set up if we comfortably survive 2 hits and aren't already KOing
                if incoming_pct < (my_hp / my_max_hp) * 0.45 and best_move_exp_pct < 0.85:
                    score = 95.0
                else:
                    score = -50.0

            # Recovery move valuation
            if name in RECOVERY_MOVES:
                hp_frac = my_hp / my_max_hp
                if hp_frac < 0.50 and incoming_pct < 0.45:
                    score = 90.0
                else:
                    score = -60.0

            if score > best_move_score:
                best_move_score = score
                best_move_action = act

        # --- 3. PROACTIVE SWITCH CHECK ---
        # Switch only if we are walled (e.g. 0x immunity or <18% dmg) and haven't looped
        if switch_actions and _CONSECUTIVE_SWITCHES < 2 and best_move_exp_pct < 0.18:
            best_sw = None
            best_sw_score = -1e9
            for sw in switch_actions:
                idx = sw.get("index", 0)
                if 0 <= idx < len(team):
                    sc = _score_switch_target(team[idx], opp)
                    if sc > best_sw_score:
                        best_sw_score = sc
                        best_sw = sw
            # Only switch if the bench target actually has a solid positive matchup
            if best_sw is not None and best_sw_score > 0.35:
                _CONSECUTIVE_SWITCHES += 1
                return best_sw

        _CONSECUTIVE_SWITCHES = 0
        return best_move_action

    except Exception:
        # Never crash -> fall back to first legal action
        legal = state.get("legal_actions") or []
        return legal[0] if legal else {"action": "struggle"}
