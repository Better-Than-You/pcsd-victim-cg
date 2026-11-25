
# Extra opponent-only moves used by Cynthia's public variants but banned from
# participant teams. They still need to be scored when she uses them.
MOVE_INFO["shadow-force"] = ("ghost", "physical", 120, 100, 0, 0)
MOVE_INFO["shadow-bone"] = ("ground", "physical", 160, 85, 0, 0)

# Full Gen 4 type chart, stored as non-1.0 multipliers only.
TYPE_CHART = {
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
    "brave-bird", "double-edge", "flare-blitz", "head-smash", "take-down",
    "submission", "volt-tackle", "wood-hammer", "jump-kick", "light-of-fire",
}
DRAIN_MOVES = {
    "giga-drain", "drain-punch", "bullet-seed", "megahorn-drain", "absorb", "mega-drain",
}
CRIT_PROB = {0: 0.0625, 1: 0.125, 2: 0.25, 3: 0.3333333, 4: 0.5}

_last_switch_turn = -10
_switch_streak = 0


def _eff(move_type, def_types):
    chart = TYPE_CHART.get((move_type or "").lower())
    if not chart:
        return 1.0
    mult = 1.0
    for dt in def_types or []:
        mult *= chart.get((dt or "").lower(), 1.0)
    return mult


def _stage(stage):
    s = int(stage or 0)
    if s > 6:
        s = 6
    elif s < -6:
        s = -6
    if s >= 0:
        return (2.0 + s) / 2.0
    return 2.0 / (2.0 - s)


def _acc_stage(stage):
    s = int(stage or 0)
    if s > 6:
        s = 6
    elif s < -6:
        s = -6
    if s >= 0:
        return (3.0 + s) / 3.0
    return 3.0 / (3.0 - s)


def _team_types(mon):
    return [str(t).lower() for t in (mon.get("types") or [])]


def _speed(mon):
    st = mon.get("stats") or {}
    spe = float(st.get("spe") or st.get("speed") or 100)
    stages = mon.get("stat_stages") or {}
    spe *= _stage(stages.get("speed", 0))
    status = str(mon.get("status") or "").lower()
    if status in ("par", "paralysis", "paralyzed"):
        spe *= 0.25
    return spe


def _opp_stats(opp):
    species = str(opp.get("species") or "").lower()
    tuple_stats = OPP_STATS.get(species)
    if tuple_stats:
        return {
            "hp": tuple_stats[0], "atk": tuple_stats[1], "def": tuple_stats[2],
            "spa": tuple_stats[3], "spd": tuple_stats[4], "spe": tuple_stats[5],
        }
    # Unknown species: conservative all-round estimate.
    return {"hp": 150, "atk": 110, "def": 100, "spa": 110, "spd": 100, "spe": 100}


def _opp_hp(opp, stats):
    pct = float(opp.get("hp_percent") or 100.0)
    return max(1.0, round(float(stats["hp"]) * pct / 100.0))


def _info(move):
    ident = str(move.get("identifier") or move.get("name") or "").lower()
    data = MOVE_INFO.get(ident)
    if data:
        return {
            "identifier": ident, "type": data[0], "category": data[1],
            "power": data[2], "accuracy": data[3], "priority": data[4],
            "crit": data[5],
        }
    return {
        "identifier": ident,
        "type": str(move.get("type") or "normal").lower(),
        "category": str(move.get("category") or "physical").lower(),
        "power": float(move.get("power") or 0),
        "accuracy": move.get("accuracy"),
        "priority": int(move.get("priority") or 0),
        "crit": 0,
    }


def _acc_prob(info, attacker_stages, defender_stages):
    acc = info.get("accuracy")
    if acc is None:
        return 1.0
    ast = int((attacker_stages or {}).get("accuracy", 0)) - int((defender_stages or {}).get("evasion", 0))
    p = (float(acc) / 100.0) * _acc_stage(ast)
    if p < 0.0:
        return 0.0
    if p > 1.0:
        return 1.0
    return p


def _damage(a_stats, a_stages, a_types, a_status, d_stats, d_stages, d_types, info, roll):
    """Exact Gen 4 Lv50 damage with integer floors at every step."""
    power = float(info.get("power") or 0)
    if power <= 0:
        return 0.0
    mtype = str(info.get("type") or "normal").lower()
    eff = _eff(mtype, d_types)
    if eff <= 0.0:
        return 0.0

    category = str(info.get("category") or "physical").lower()
    burned = str(a_status or "").lower() in ("brn", "burn", "burned")
    if category == "special":
        a = float(a_stats.get("spa") or a_stats.get("sp_atk") or 100)
        d = float(d_stats.get("spd") or d_stats.get("sp_def") or 100)
        a_stage = (a_stages or {}).get("sp_atk", 0)
        d_stage = (d_stages or {}).get("sp_def", 0)
        burned = False
    else:
        a = float(a_stats.get("atk") or 100)
        d = float(d_stats.get("def") or 100)
        a_stage = (a_stages or {}).get("attack", 0)
        d_stage = (d_stages or {}).get("defense", 0)

    a = int(a * _stage(a_stage))
    d = max(1, int(d * _stage(d_stage)))
    step1 = int(int(22.0 * power * a / d) / 50.0)
    if burned:
        step1 = int(step1 * 0.5)
    step3 = step1 + 2
    step5 = int(step3 * float(roll) / 100.0)
    if mtype in a_types:
        step5 = int(step5 * 1.5)
    return float(int(step5 * eff))


def _move_value(active, opp, opp_stats, opp_stages, move, opp_hp):
    a_stats = active.get("stats") or {}
    a_stages = active.get("stat_stages") or {}
    a_types = _team_types(active)
    d_types = _team_types(opp)
    info = _info(move)

    min_d = _damage(a_stats, a_stages, a_types, active.get("status"), opp_stats, opp_stages, d_types, info, 85)
    max_d = _damage(a_stats, a_stages, a_types, active.get("status"), opp_stats, opp_stages, d_types, info, 100)
    avg_d = _damage(a_stats, a_stages, a_types, active.get("status"), opp_stats, opp_stages, d_types, info, 93)

    cp = CRIT_PROB.get(int(info.get("crit") or 0), 0.0625)
    avg_d *= (1.0 + cp)
    acc = _acc_prob(info, a_stages, opp_stages)
    exp_d = avg_d * acc
    frac = exp_d / max(1.0, opp_hp)

    score = frac * 100.0
    if min_d >= opp_hp and acc >= 0.90:
        score += 240.0
    elif max_d >= opp_hp and acc >= 0.70:
        score += 55.0 * acc
    if int(info.get("priority") or 0) > 0 and frac >= 0.50:
        score += 45.0
    ident = info.get("identifier", "")
    if ident in RECOIL_MOVES and min_d < opp_hp:
        score -= 18.0
    if ident in DRAIN_MOVES and min_d < opp_hp:
        score += 6.0
    if int(move.get("pp") or 0) <= 3 and min_d < opp_hp:
        score -= 10.0
    return score, frac, min_d, max_d, exp_d, info


def _incoming_fraction(opp, opp_stats, opp_stages, target):
    """Worst-case fraction of target HP lost to the opponent's next attack."""
    target_hp = max(1.0, float(target.get("current_hp") or target.get("max_hp") or 100))
    t_stats = target.get("stats") or {}
    t_stages = target.get("stat_stages") or {}
    t_types = _team_types(target)
    d_types = _team_types(opp)
    best = 0.0

    known = opp.get("known_moves") or []
    for ident in known:
        info = _info({"identifier": ident})
        d = _damage(opp_stats, opp_stages, d_types, opp.get("status"), t_stats, t_stages, t_types, info, 93)
        d *= _acc_prob(info, opp_stages, t_stages)
        if d > best:
            best = d

    # Before moves are revealed, assume 95-BP STAB of either category.
    if not known:
        for dtype in d_types:
            for category in ("physical", "special"):
                fake = {"type": dtype, "category": category, "power": 95, "accuracy": 100, "priority": 0, "crit": 0}
                d = _damage(opp_stats, opp_stages, d_types, opp.get("status"), t_stats, t_stages, t_types, fake, 93)
                if d > best:
                    best = d
    return best / target_hp


def _switch_score(mon, opp, opp_stats, opp_stages, forced):
    if mon.get("fainted") or float(mon.get("current_hp") or 0) <= 0:
        return -1e9
    m_stats = mon.get("stats") or {}
    m_stages = mon.get("stat_stages") or {}
    m_types = _team_types(mon)
    d_types = _team_types(opp)
    opp_hp = _opp_hp(opp, opp_stats)

    best_frac = 0.0
    best_min = 0.0
    best_prio = 0
    for move in mon.get("moves") or []:
        if int(move.get("pp") or 0) <= 0:
            continue
        info = _info(move)
        d = _damage(m_stats, m_stages, m_types, mon.get("status"), opp_stats, opp_stages, d_types, info, 93)
        d *= _acc_prob(info, m_stages, opp_stages)
        frac = d / max(1.0, opp_hp)
        if frac > best_frac:
            best_frac = frac
        min_d = _damage(m_stats, m_stages, m_types, mon.get("status"), opp_stats, opp_stages, d_types, info, 85)
        if min_d > best_min:
            best_min = min_d
        if int(info.get("priority") or 0) > 0:
            best_prio = 1

    incoming = _incoming_fraction(opp, opp_stats, opp_stages, mon)
    max_hp = max(1.0, float(mon.get("max_hp") or 100))
    hp_frac = float(mon.get("current_hp") or 0) / max_hp
    faster = _speed(mon) > _speed(opp)

    score = best_frac * 100.0 - incoming * 100.0 * 0.85
    score += hp_frac * 25.0 + (max_hp / 200.0) * 8.0
    if faster:
        score += 18.0
    if best_prio and best_frac >= 0.35:
        score += 12.0
    if incoming >= hp_frac and best_frac < 0.90:
        score -= 130.0
    if best_min >= opp_hp:
        score += 100.0 + (80.0 if faster else 0.0)
    if forced:
        score += 500.0  # any healthy candidate beats a faint
    return score


def choose_move(state):
    global _last_switch_turn, _switch_streak
    try:
        legal = state.get("legal_actions") or []
        if not legal:
            return {"action": "struggle"}

        move_actions = [a for a in legal if a.get("action") == "move"]
        switch_actions = [a for a in legal if a.get("action") == "switch"]
        turn = int(state.get("turn") or 0)
        if turn <= 1:
            _last_switch_turn = -10
            _switch_streak = 0

        active = state.get("active_pokemon") or {}
        opp = state.get("opponent_active") or {}
        bench = state.get("bench") or []
        bench_map = {}
        for b in bench:
            bench_map[int(b.get("index", -1))] = b

        opp_stats = _opp_stats(opp)
        opp_stages = opp.get("stat_stages") or {}
        opp_hp = _opp_hp(opp, opp_stats)

        # Forced replacement / no usable move: pick the best healthy bench mon.
        if not move_actions:
            if switch_actions:
                best_action = switch_actions[0]
                best_score = -1e9
                for act in switch_actions:
                    idx = int(act.get("index", -1))
                    mon = bench_map.get(idx)
                    score = _switch_score(mon, opp, opp_stats, opp_stages, True) if mon else -1e8
                    if score > best_score:
                        best_score = score
                        best_action = act
                _last_switch_turn = turn
                return best_action
            for act in legal:
                if act.get("action") == "struggle":
                    return act
            return legal[0]

        best_move_action = move_actions[0]
        best_score = -1e9
        best_frac = 0.0
        own_moves = active.get("moves") or []

        for act in move_actions:
            idx = int(act.get("index", -1))
            if idx < 0 or idx >= len(own_moves):
                continue
            score, frac, _min_d, _max_d, _exp_d, _info = _move_value(
                active, opp, opp_stats, opp_stages, own_moves[idx], opp_hp
            )
            if score > best_score:
                best_score = score
                best_frac = frac
                best_move_action = act

        # Proactive switch: only when walled or about to be KO'd, and never
        # two turns in a row (protects against the 200-turn stall loss).
        if switch_actions and turn - _last_switch_turn >= 2:
            my_hp = max(1.0, float(active.get("current_hp") or 100))
            my_max = max(1.0, float(active.get("max_hp") or 100))
            incoming = _incoming_fraction(opp, opp_stats, opp_stages, active)
            walled = best_frac < 0.14
            in_danger = incoming >= (my_hp / my_max) and best_frac < 0.32
            if walled or in_danger:
                best_sw = None
                best_sw_score = -1e9
                for act in switch_actions:
                    idx = int(act.get("index", -1))
                    mon = bench_map.get(idx)
                    if not mon:
                        continue
                    score = _switch_score(mon, opp, opp_stats, opp_stages, False)
                    if score > best_sw_score:
                        best_sw_score = score
                        best_sw = act
                stay_score = best_score - incoming * 100.0 * 0.5
                if best_sw is not None and best_sw_score > stay_score + 35.0:
                    _last_switch_turn = turn
                    return best_sw

        _switch_streak = 0
        return best_move_action
    except Exception:
        legal = state.get("legal_actions") or []
        for act in legal:
            if act.get("action") == "struggle":
                return act
        return legal[0] if legal else {"action": "struggle"}
