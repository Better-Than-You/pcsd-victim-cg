"""Tests for the Cynthia's Gauntlet data layer and team validator."""

import unittest
from collections import Counter
from pathlib import Path

from engine.data import (
    GameData,
    Pokemon,
    Move,
    TypeChart,
    get_unsupported_moves,
    is_move_supported,
    load_all,
    supported_moves,
    unsupported_reason,
    type_effectiveness,
)
from engine.validator import validate_team


class TestDataLayer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Load dataset once for test suite
        cls.data_dir = Path("cynthia_data")
        cls.data = load_all(cls.data_dir)

    def test_counts(self):
        """Check exact counts: 505 Pokémon and 467 moves."""
        self.assertEqual(len(self.data.pokemon), 505, "Expected exactly 505 Pokémon rows")
        self.assertEqual(len(self.data.moves), 467, "Expected exactly 467 moves rows")
        self.assertEqual(len(self.data.costs), 505, "Expected exactly 505 cost rows")
        # 17 types in Gen 4 -> 17 * 17 = 289 combinations
        self.assertEqual(len(self.data.type_chart._chart), 289, "Expected 289 type chart pairs")

    def test_type_effectiveness_multiplication(self):
        """Check type_effectiveness(electric, [water, flying]) == 4x."""
        eff = type_effectiveness("electric", ["water", "flying"], type_chart=self.data.type_chart)
        self.assertAlmostEqual(eff, 4.0, places=4, msg="Electric vs [Water, Flying] should be 4x")

        # Test single type effectiveness
        self.assertAlmostEqual(type_effectiveness("electric", ["water"], self.data.type_chart), 2.0)
        self.assertAlmostEqual(type_effectiveness("electric", ["flying"], self.data.type_chart), 2.0)
        self.assertAlmostEqual(type_effectiveness("electric", ["ground"], self.data.type_chart), 0.0)

    def test_steel_resists_ghost_and_dark(self):
        """Check that in Gen 4, Steel resists Ghost and Dark (0.5x each)."""
        ghost_vs_steel = type_effectiveness("ghost", ["steel"], type_chart=self.data.type_chart)
        dark_vs_steel = type_effectiveness("dark", ["steel"], type_chart=self.data.type_chart)
        self.assertAlmostEqual(ghost_vs_steel, 0.5, places=4, msg="Steel must resist Ghost in Gen 4 (0.5x)")
        self.assertAlmostEqual(dark_vs_steel, 0.5, places=4, msg="Steel must resist Dark in Gen 4 (0.5x)")

    def test_stat_changes_parsing(self):
        """Check proper parsing of semicolon-separated stat_changes."""
        ancient_power = self.data.moves.get("ancient-power")
        self.assertIsNotNone(ancient_power)
        sc = {item.stat: item.stages for item in ancient_power.stat_changes}
        self.assertEqual(sc, {"attack": 1, "defense": 1, "sp_atk": 1, "sp_def": 1, "speed": 1})
        self.assertEqual(ancient_power.stat_chance, 10)

        screech = self.data.moves.get("screech")
        self.assertIsNotNone(screech)
        sc_screech = {item.stat: item.stages for item in screech.stat_changes}
        self.assertEqual(sc_screech, {"defense": -2})

    def test_learnsets_methods_parsing(self):
        """Check proper parsing of pipe-separated methods in learnsets."""
        methods = self.data.learnset_details.get(("abomasnow", "blizzard"))
        self.assertIsNotNone(methods)
        self.assertIn("level-up", methods)
        self.assertIn("machine", methods)

    def test_supported_moves(self):
        """Support is derived from moves.csv fields, including modelled status/setup effects."""
        supp = supported_moves(self.data)

        # Standard pure damage moves should be supported.
        for move in ("earthquake", "surf", "brick-break", "extreme-speed", "stone-edge"):
            self.assertIn(move, supp)

        # Implemented fixed-damage and OHKO moves must be supported.
        for move in (
            "sonic-boom", "dragon-rage", "seismic-toss", "night-shade",
            "guillotine", "horn-drill", "fissure", "sheer-cold",
        ):
            self.assertIn(move, supp, f"Implemented special move '{move}' should be supported")

        # Secondary effects are modelled from CSV fields now.
        for move in (
            "thunderbolt", "ice-beam", "flamethrower", "sludge-bomb",
            "shadow-ball", "psychic", "rock-slide", "ancient-power", "silver-wind",
        ):
            self.assertIn(move, supp)

        # Drain, recoil, and multi-hit moves are supported.
        for move in (
            "giga-drain", "absorb", "mega-drain", "leech-life", "drain-punch",
            "brave-bird", "double-edge", "flare-blitz", "take-down", "wood-hammer",
            "head-smash", "bullet-seed", "icicle-spear", "double-kick", "bonemerang",
            "fury-swipes", "rock-blast",
        ):
            self.assertIn(move, supp)

        # Pure status/setup/healing moves with modelled effects are supported.
        for move in (
            "swords-dance", "dragon-dance", "calm-mind", "nasty-plot", "bulk-up",
            "thunder-wave", "will-o-wisp", "toxic", "spore", "sleep-powder",
            "confuse-ray", "recover", "roost", "soft-boiled", "icy-wind",
            "mud-slap", "rock-tomb", "mud-shot", "close-combat", "superpower",
            "overheat", "draco-meteor", "leaf-storm", "hidden-power",
        ):
            self.assertIn(move, supp, f"Modelled move '{move}' should be supported")

        # Effects that cannot be represented by the CSV columns stay banned.
        for move in (
            "counter", "mirror-coat", "curse", "protect", "substitute",
            "baton-pass", "destiny-bond", "leech-seed", "perish-song", "yawn",
            "dream-eater", "triple-kick", "beat-up", "fake-out", "tri-attack",
            "hyper-beam", "explosion", "struggle",
        ):
            self.assertNotIn(move, supp, f"Unmodelled move '{move}' should be unsupported")

        expected_count = len(self.data.moves) - len(get_unsupported_moves())
        self.assertEqual(len(supp), expected_count)

    def test_supported_moves_effect_categories_and_special_handling_whitelist(self):
        """Supported moves only use categories and special handling the engine models."""
        from engine.data import SPECIAL_HANDLING_WHITELIST, SUPPORTED_EFFECT_CATEGORIES

        supp = supported_moves(self.data)
        self.assertEqual(len(supp), len(self.data.moves) - len(get_unsupported_moves()))
        for m_id in supp:
            m = self.data.moves[m_id]
            self.assertIn(m.effect_category, SUPPORTED_EFFECT_CATEGORIES)
            if m.needs_special_handling:
                self.assertIn(m_id, SPECIAL_HANDLING_WHITELIST)

    def test_unsupported_json_agrees_with_rule(self):
        """Verify that the generated JSON cache exactly agrees with the CSV-derived rule."""
        rule_unsupported = {
            m.identifier for m in self.data.moves.values()
            if unsupported_reason(m) is not None
        }
        json_unsupported = get_unsupported_moves()
        self.assertEqual(
            json_unsupported,
            rule_unsupported,
            f"Mismatch between config/unsupported_moves.json and rule: "
            f"diff={json_unsupported ^ rule_unsupported}"
        )

    def test_unsupported_reason_accepts_identifiers(self):
        """The rule can be queried by identifier as well as by Move object."""
        self.assertIsNone(unsupported_reason("swords-dance"))
        self.assertIsNone(unsupported_reason("thunder-wave"))
        self.assertIsNotNone(unsupported_reason("protect"))
        self.assertIn("unknown", unsupported_reason("not-a-real-move"))

    def test_every_type_has_at_least_five_supported_moves(self):
        """Every Gen 4 type must have at least 5 supported moves."""
        supp = supported_moves(self.data)
        type_counts = Counter(self.data.moves[m_id].type for m_id in supp)
        gen4_types = {
            "normal", "fire", "water", "grass", "electric", "ice",
            "fighting", "poison", "ground", "flying", "psychic", "bug",
            "rock", "ghost", "dragon", "steel", "dark"
        }
        for t in gen4_types:
            count = type_counts.get(t, 0)
            self.assertGreaterEqual(
                count, 5,
                f"Type '{t}' has only {count} supported moves; expected at least 5."
            )

    def test_cynthia_variant_moves_supported(self):
        """Every move across Cynthia's team variants must pass is_move_supported."""
        from engine.cynthia import CYNTHIA_PUBLIC_TEAM, CynthiaBot
        for pokemon in CYNTHIA_PUBLIC_TEAM:
            for move in pokemon["moves"]:
                self.assertTrue(
                    is_move_supported(move),
                    f"Cynthia public team {pokemon['species']} move '{move}' is not supported."
                )

        bot = CynthiaBot(variant="public")
        for pokemon in bot.team:
            for move in pokemon["moves"]:
                self.assertTrue(
                    is_move_supported(move),
                    f"Cynthia bot variant move '{move}' is not supported."
                )


class TestTeamValidator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_all("cynthia_data")
        # Known-good legal team with cost = 40 (Lucario 9, Medicham 6, Quagsire 7, Bibarel 6, Staraptor 8, Pikachu 4)
        # All moves are supported pure damage moves legal in Gen 4.
        cls.known_good_team = [
            {
                "pokemon": "lucario",
                "moves": ["aura-sphere", "dragon-pulse", "extreme-speed", "brick-break"]
            },
            {
                "pokemon": "medicham",
                "moves": ["brick-break", "drain-punch", "strength", "swift"]
            },
            {
                "pokemon": "quagsire",
                "moves": ["earthquake", "surf", "aqua-tail", "stone-edge"]
            },
            {
                "pokemon": "bibarel",
                "moves": ["surf", "strength", "aqua-tail", "pluck"]
            },
            {
                "pokemon": "staraptor",
                "moves": ["aerial-ace", "wing-attack", "pluck", "u-turn"]
            },
            {
                "pokemon": "pikachu",
                "moves": ["quick-attack", "shock-wave", "brick-break", "slam"]
            }
        ]

    def test_accepts_known_good_team(self):
        """Validator must accept the constructed known-good team."""
        is_legal, errors = validate_team(self.known_good_team, data=self.data)
        self.assertTrue(is_legal, f"Known-good team was rejected with errors: {errors}")
        self.assertEqual(errors, [])

    def test_rejects_duplicate_species(self):
        """Validator must reject teams with duplicate species."""
        bad_team = [dict(p) for p in self.known_good_team]
        # Replace slot 6 with a duplicate of slot 1 (lucario)
        bad_team[5] = {
            "pokemon": "lucario",
            "moves": ["aura-sphere", "dragon-pulse", "extreme-speed", "brick-break"]
        }
        is_legal, errors = validate_team(bad_team, data=self.data)
        self.assertFalse(is_legal)
        self.assertTrue(any("duplicate" in err.lower() for err in errors), f"Errors: {errors}")

    def test_rejects_legendaries_and_mythicals(self):
        """Validator must reject Legendary and Mythical Pokémon."""
        bad_team_leg = [dict(p) for p in self.known_good_team]
        # Replace slot 6 with Mewtwo (Legendary)
        bad_team_leg[5] = {
            "pokemon": "mewtwo",
            "moves": ["aura-sphere", "earthquake", "psycho-cut", "brick-break"]
        }
        is_legal, errors = validate_team(bad_team_leg, data=self.data)
        self.assertFalse(is_legal)
        self.assertTrue(any("legendary" in err.lower() for err in errors), f"Errors: {errors}")

        # Replace slot 6 with Mew (Mythical)
        bad_team_myth = [dict(p) for p in self.known_good_team]
        bad_team_myth[5] = {
            "pokemon": "mew",
            "moves": ["aura-sphere", "earthquake", "surf", "dragon-pulse"]
        }
        is_legal, errors = validate_team(bad_team_myth, data=self.data)
        self.assertFalse(is_legal)
        self.assertTrue(any("mythical" in err.lower() for err in errors), f"Errors: {errors}")

    def test_rejects_alternate_forms(self):
        """Validator must reject alternate forms (only base forms allowed)."""
        bad_team = [dict(p) for p in self.known_good_team]
        # Replace slot 6 with Rotom-Wash (alternate form)
        bad_team[5] = {
            "pokemon": "rotom-wash",
            "moves": ["thunderbolt", "shadow-ball", "hydro-pump", "thunder-wave"]
        }
        is_legal, errors = validate_team(bad_team, data=self.data)
        self.assertFalse(is_legal)
        self.assertTrue(any("alternate form" in err.lower() for err in errors), f"Errors: {errors}")

    def test_rejects_illegal_move_not_in_learnset(self):
        """Validator must reject a move that the Pokémon cannot learn in Gen 4."""
        bad_team = [dict(p) for p in self.known_good_team]
        # Give Pikachu a move it cannot learn in Gen 4: hydro-pump
        bad_team[5] = {
            "pokemon": "pikachu",
            "moves": ["quick-attack", "shock-wave", "hydro-pump", "slam"]
        }
        is_legal, errors = validate_team(bad_team, data=self.data)
        self.assertFalse(is_legal)
        self.assertTrue(any("cannot learn" in err.lower() for err in errors), f"Errors: {errors}")

    def test_rejects_team_over_budget(self):
        """Validator must reject a team exceeding the budget cap."""
        # Cynthia's team costs 55 points, which exceeds 40 points
        cynthia_team = [
            {"pokemon": "spiritomb", "moves": ["dark-pulse", "shadow-ball", "silver-wind", "psychic"]},
            {"pokemon": "roserade", "moves": ["energy-ball", "sludge-bomb", "shadow-ball", "extrasensory"]},
            {"pokemon": "gastrodon", "moves": ["surf", "earthquake", "ice-beam", "sludge-bomb"]},
            {"pokemon": "lucario", "moves": ["aura-sphere", "dragon-pulse", "extreme-speed", "shadow-ball"]},
            {"pokemon": "milotic", "moves": ["surf", "ice-beam", "recover", "dragon-pulse"]},
            {"pokemon": "garchomp", "moves": ["dragon-claw", "earthquake", "brick-break", "stone-edge"]},
        ]
        is_legal, errors = validate_team(cynthia_team, data=self.data)
        self.assertFalse(is_legal)
        self.assertTrue(any("exceeds the budget cap" in err.lower() for err in errors), f"Errors: {errors}")

    def test_rejects_unsupported_move(self):
        """Validator must reject a team containing an unsupported move."""
        bad_team = [dict(p) for p in self.known_good_team]
        # Bibarel with Return (Return is unsupported)
        bad_team[3] = {
            "pokemon": "bibarel",
            "moves": ["surf", "strength", "return", "pluck"]
        }
        is_legal, errors = validate_team(bad_team, data=self.data)
        self.assertFalse(is_legal)
        self.assertTrue(any("unsupported" in err.lower() for err in errors), f"Errors: {errors}")

    def test_validator_rejects_each_banned_move(self):
        """Validator must reject each banned move from config/unsupported_moves.json."""
        banned_moves = get_unsupported_moves()
        self.assertEqual(len(banned_moves), len(self.data.moves) - len(supported_moves(self.data)))

        for banned_move in banned_moves:
            bad_team = [dict(p) for p in self.known_good_team]
            # Replace 4th move of slot 1 (lucario) with banned_move
            bad_team[0] = {
                "pokemon": "lucario",
                "moves": ["aura-sphere", "dragon-pulse", "extreme-speed", banned_move]
            }
            is_legal, errors = validate_team(bad_team, data=self.data)
            self.assertFalse(
                is_legal,
                f"Validator should have rejected banned move '{banned_move}', but team was accepted."
            )
            self.assertTrue(
                any("unsupported" in err.lower() for err in errors),
                f"Expected 'unsupported' error for banned move '{banned_move}', got: {errors}"
            )


if __name__ == "__main__":
    unittest.main()
